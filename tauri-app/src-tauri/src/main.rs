#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

//! ComfyMediaViewer 桌面壳（Tauri 2）
//!
//! 架构：Tauri 窗口 + 现有 Python 后端（PyInstaller exe）作为 sidecar。
//! - 单实例保护（ε-10 / 7-6）：第二实例在插件 init 阶段即退出，后端尚未 spawn
//! - 启动时探测空闲端口（从 8765 起依次尝试；全部被占则明确报错）
//! - spawn 后端 exe（--port <p> --no-browser，隐藏控制台窗口），并把它挂进一个
//!   「壳一消失就杀树」的 Job Object（第 22 级 P1-1：强杀 / 关机也不留孤儿）
//! - 轮询端口就绪后把 WebView 从启动页导航到 http://127.0.0.1:<p>
//!   （ε-10 / 7-7：就绪判定不再是「TCP 能连上」，而是 /api/info 响应带
//!    `Server: MediaViewer/` 头；第 22 级 P1-4 再加一条**一次性令牌**：
//!    壳通过环境变量共享密钥，并校验后端对随机质询返回的 HMAC-SHA256）
//! - 后端就绪后持续监控存活（ε-10 / 7-9）：进程退出且端口上没有 CMV 服务时
//!   在壳页弹横幅并落盘 shell.log；若端口上仍有服务（后端自重启接管）则静默
//! - 应用退出或 panic 时终止后端进程树，不留孤儿进程

#[cfg(all(not(debug_assertions), dev))]
compile_error!("Desktop release builds require --features custom-protocol.");

use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::os::windows::io::AsRawHandle;
use std::os::windows::process::CommandExt;
use std::path::{Path, PathBuf};
use std::process::{Child, Command};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Mutex, OnceLock};
use std::time::{Duration, Instant};

use tauri::{Emitter, Manager, RunEvent, WebviewWindow};

#[derive(Clone, Default, serde::Serialize)]
struct StartupStatus {
    url: Option<String>,
    error: Option<String>,
}
static STARTUP_STATUS: Mutex<StartupStatus> = Mutex::new(StartupStatus { url: None, error: None });

#[tauri::command]
fn desktop_startup_state() -> StartupStatus {
    STARTUP_STATUS.lock().unwrap_or_else(|e| e.into_inner()).clone()
}

#[tauri::command]
fn desktop_frontend_loaded() {
    trace("frontend: 应用 iframe 已完成加载");
}

fn native_startup_error(message: &str) {
    // 弹框之前先落盘：弹框里写的那句「详细记录：程序旁的 ComfyMediaViewer-startup.log」
    // 必须当场成立，不能等进程退出（失败路径常常直接 exit）。
    dump_boot_log(message);
    #[link(name = "user32")]
    extern "system" {
        fn MessageBoxW(hwnd: *mut std::ffi::c_void, text: *const u16, title: *const u16, flags: u32) -> i32;
    }
    let body: Vec<u16> = format!("{message}\n\n详细记录：程序旁的 ComfyMediaViewer-startup.log")
        .encode_utf16().chain(Some(0)).collect();
    let title: Vec<u16> = "ComfyMediaViewer 启动失败".encode_utf16().chain(Some(0)).collect();
    unsafe { MessageBoxW(std::ptr::null_mut(), body.as_ptr(), title.as_ptr(), 0x10); }
}


// Fail before creating WebView: a low-integrity EXE can read existing AppData
// files but cannot deploy its backend or write WebView state there. An HTML
// error is unreliable when that same restriction prevents WebView rendering.
fn probe_startup_directory(dir: &Path) -> std::io::Result<()> {
    std::fs::create_dir_all(dir)?;
    let path = dir.join(format!(".cmv-startup-write-probe-{}-{}", std::process::id(), new_token().map_err(std::io::Error::other)?));
    let mut file = std::fs::OpenOptions::new().write(true).create_new(true).open(&path)?;
    let result = file.write_all(b"ComfyMediaViewer startup write check");
    drop(file);
    // This is exclusively the temporary file just created above, never user data.
    let cleanup = std::fs::remove_file(&path);
    result.and(cleanup)
}

fn check_startup_storage() -> Result<(), String> {
    let base = std::env::var_os("LOCALAPPDATA")
        .map(PathBuf::from).ok_or("无法定位 Windows 用户数据目录 LOCALAPPDATA")?;

    // 后端目录**强制**：写不进去就一定部署不了 sidecar，白屏是必然结局，早拦早说。
    let backend = base.join("ComfyMediaViewer").join("backend");
    probe_startup_directory(&backend).map_err(|error| format!(
        "启动前写入检查失败：{}\n原因：{error}\n\n当前程序：{}\n\n\
         请将发布 ZIP 重新解压到桌面上的新文件夹，再运行其中的 EXE。\n\
         不要只移动已解压的 EXE：它可能保留原目录的低完整性标记。\n\
         关闭后台进程不能解决目录写入权限问题。",
        backend.display(), std::env::current_exe().unwrap_or_default().display()
    ))?;

    // WebView 缓存目录**只告警**：这里写不进去时 WebView2 往往会自己换目录，
    // 强行拦下会变成「以前能开、现在直接报错」（组策略锁 %LOCALAPPDATA% 的场景）。
    let ui = base.join("cf.mediaviewer.desktop");
    if let Err(error) = probe_startup_directory(&ui) {
        append_shell_log(&format!(
            "[startup-write-probe] WebView 缓存目录不可写（不阻断）：{} — {error}",
            ui.display()
        ));
    } else {
        trace("startup-write-probe: 后端与 WebView 目录均可写");
    }
    Ok(())
}

/// 后端 exe 直接嵌入壳内（单文件绿色版），首次启动释放到 LOCALAPPDATA
#[cfg(not(test))]
const BACKEND_BYTES: &[u8] =
    include_bytes!("../binaries/ComfyMediaViewer-x86_64-pc-windows-msvc.exe");
#[cfg(test)]
const BACKEND_BYTES: &[u8] = b"";
/// 后端释放目录（与应用数据目录同根，子目录 backend 不与 json 数据冲突）
const BACKEND_EXE_NAME: &str = "ComfyMediaViewer.exe";
/// Win32 CREATE_NO_WINDOW：后台进程不弹控制台窗口
const CREATE_NO_WINDOW: u32 = 0x0800_0000;
const CREATE_SUSPENDED: u32 = 0x0000_0004;
static EXITING: AtomicBool = AtomicBool::new(false);
/// 后端端口就绪等待上限（PyInstaller 自解压首次启动可能较慢）
const BACKEND_TIMEOUT: u64 = 60;
/// 端口探测起始值（与后端默认端口一致）
const PORT_START: u16 = 8765;
/// 端口探测尝试数量
const PORT_TRIES: u16 = 50;
/// 身份探测（/api/info）的读/写超时
const PROBE_TIMEOUT_MS: u64 = 1500;
const PROBE_CONNECT_TIMEOUT_MS: u64 = 150;
/// 后端存活监控的轮询周期（7-9）
const MONITOR_POLL_MS: u64 = 2000;
const BACKEND_RECOVERY_GRACE: Duration = Duration::from_secs(25);
/// 后端用这份共享密钥签名本机身份探测的随机质询。
const SHELL_TOKEN_ENV: &str = "CMV_SHELL_TOKEN";
const PROBE_NONCE_HEADER: &str = "X-CMV-Probe-Nonce";
const SHELL_PROOF_HEADER: &str = "X-CMV-Shell-Proof";
/// 释放出来的后端 exe 路径：杀进程前用它核对「这个 pid 还是不是我的后端」。
static BACKEND_EXE: OnceLock<PathBuf> = OnceLock::new();
/// 本次启动的一次性令牌（空 = 不做令牌校验，只用于单元测试路径）。
static SHELL_TOKEN: OnceLock<String> = OnceLock::new();
/// 「壳一消失就把整棵后端树杀掉」的 Job Object 句柄（转成 usize 存）。
/// 句柄**故意不主动关闭**：进程以任何方式结束（含任务管理器强杀、关机）时由内核
/// 关闭它，JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE 随即终止整棵树 —— 这是 P1-1 的核心。
static BACKEND_JOB: OnceLock<usize> = OnceLock::new();

/// 最薄的 Win32 绑定：只声明本文件真正用到的那几个（不引 windows-sys，
/// 避免为 6 个调用点新增一整条依赖链，也让 Cargo.lock 保持不动）。
mod win32 {
    use std::ffi::c_void;

    pub type Handle = *mut c_void;

    #[repr(C)]
    #[derive(Default)]
    pub struct BasicLimit {
        pub per_process_user_time: i64,
        pub per_job_user_time: i64,
        pub limit_flags: u32,
        pub min_working_set: usize,
        pub max_working_set: usize,
        pub active_process_limit: u32,
        pub affinity: usize,
        pub priority_class: u32,
        pub scheduling_class: u32,
    }

    #[repr(C)]
    #[derive(Default)]
    pub struct IoCounters {
        pub read_ops: u64,
        pub write_ops: u64,
        pub other_ops: u64,
        pub read_bytes: u64,
        pub write_bytes: u64,
        pub other_bytes: u64,
    }

    #[repr(C)]
    #[derive(Default)]
    pub struct ExtendedLimit {
        pub basic: BasicLimit,
        pub io: IoCounters,
        pub process_memory_limit: usize,
        pub job_memory_limit: usize,
        pub peak_process_memory: usize,
        pub peak_job_memory: usize,
    }

    pub const JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE: u32 = 0x0000_2000;
    pub const JOBOBJECT_EXTENDED_LIMIT_INFORMATION_CLASS: i32 = 9;
    pub const PROCESS_QUERY_LIMITED_INFORMATION: u32 = 0x1000;

    #[repr(C)]
    pub struct ThreadEntry {
        pub size: u32,
        pub usage: u32,
        pub id: u32,
        pub owner_pid: u32,
        pub base_priority: i32,
        pub priority_delta: i32,
        pub flags: u32,
    }

    #[link(name = "kernel32")]
    extern "system" {
        pub fn CreateJobObjectW(attrs: *mut c_void, name: *const u16) -> Handle;
        pub fn SetInformationJobObject(
            job: Handle,
            class: i32,
            info: *mut c_void,
            len: u32,
        ) -> i32;
        pub fn AssignProcessToJobObject(job: Handle, process: Handle) -> i32;
        pub fn OpenProcess(access: u32, inherit: i32, pid: u32) -> Handle;
        pub fn QueryFullProcessImageNameW(
            process: Handle,
            flags: u32,
            buf: *mut u16,
            size: *mut u32,
        ) -> i32;
        pub fn OpenEventW(access: u32, inherit: i32, name: *const u16) -> Handle;
        pub fn CloseHandle(obj: Handle) -> i32;
        pub fn CreateToolhelp32Snapshot(flags: u32, pid: u32) -> Handle;
        pub fn Thread32First(snapshot: Handle, entry: *mut ThreadEntry) -> i32;
        pub fn Thread32Next(snapshot: Handle, entry: *mut ThreadEntry) -> i32;
        pub fn OpenThread(access: u32, inherit: i32, thread: u32) -> Handle;
        pub fn ResumeThread(thread: Handle) -> u32;
        pub fn TerminateJobObject(job: Handle, exit_code: u32) -> i32;
        pub fn MoveFileExW(existing: *const u16, new: *const u16, flags: u32) -> i32;
    }
    pub const MOVEFILE_REPLACE_EXISTING: u32 = 0x1;
    pub const MOVEFILE_WRITE_THROUGH: u32 = 0x8;
}

#[link(name = "bcrypt")]
extern "system" {
    fn BCryptGenRandom(algorithm: usize, buffer: *mut u8, size: u32, flags: u32) -> i32;
    fn BCryptHash(algorithm: usize, secret: *const u8, secret_size: u32,
                  input: *const u8, input_size: u32, output: *mut u8, output_size: u32) -> i32;
}

fn hex_string(bytes: &[u8]) -> String {
    use std::fmt::Write as _;
    let mut result = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        let _ = write!(result, "{byte:02x}");
    }
    result
}

fn new_token() -> Result<String, String> {
    const BCRYPT_USE_SYSTEM_PREFERRED_RNG: u32 = 2;
    let mut bytes = [0u8; 16];
    let status = unsafe {
        BCryptGenRandom(0, bytes.as_mut_ptr(), bytes.len() as u32,
                        BCRYPT_USE_SYSTEM_PREFERRED_RNG)
    };
    if status >= 0 {
        Ok(hex_string(&bytes))
    } else {
        Err(format!("无法生成后端探测密钥（BCrypt {status:#x}）"))
    }
}

fn shell_proof(token: &str, nonce: &str) -> Option<String> {
    const BCRYPT_HMAC_SHA256_ALG_HANDLE: usize = 177;
    let mut output = [0u8; 32];
    let status = unsafe {
        BCryptHash(BCRYPT_HMAC_SHA256_ALG_HANDLE, token.as_ptr(), token.len() as u32,
                   nonce.as_ptr(), nonce.len() as u32, output.as_mut_ptr(), output.len() as u32)
    };
    (status >= 0).then(|| hex_string(&output))
}

/// 后端子进程句柄的全局托管；None = 后端未成功启动
struct BackendProc(Mutex<Option<Child>>);

/// 后端 pid（spawn 成功即登记）。panic hook 拿不到 Tauri state，
/// 用全局槽让「任何路径的 panic」都能杀掉后端（ε-10 / 7-9）。
static BACKEND_PID: OnceLock<u32> = OnceLock::new();

/// 后端端口（spawn 前登记）。P0-11 的退出兜底需要它：壳内「重启程序」= 后端自己起
/// 新进程接管（同端口），此时壳登记的 pid 已经死了，只能按端口反查新后端真实 pid。
static BACKEND_PORT: OnceLock<u16> = OnceLock::new();

/// 从 PORT_START 起找一个当前空闲的端口；全部被占返回 None（ε-10 / 7-7：
/// 旧实现返回 PORT_START 兜底，等于明知被占还用，后端必 bind 失败白等 60 秒）。
fn pick_port() -> Option<u16> {
    for i in 0..PORT_TRIES {
        let p = PORT_START + i;
        if TcpListener::bind(("127.0.0.1", p)).is_ok() {
            return Some(p);
        }
    }
    None
}

/// 磁盘上那份后端，跟壳里嵌的是不是同一份。
///
/// ⚠️ 判据必须是**内容**，不能是**大小**：PE 段对齐（FileAlignment）会把小幅差异吸收掉，
/// 两版后端**长度完全相同**是完全可能的。那时「比大小」会认定磁盘上那份已经是最新的，
/// 于是用户拿到新壳、却继续跑上一版后端 —— 表现为「更新完界面 / 功能没变化」，
/// 而且极难排查（版本号、文件时间、体积看着都对）。
/// 代价只是启动时多读一次（约 15 MB，走系统缓存，十几毫秒）。
fn backend_is_current(current: Option<&[u8]>, embedded: &[u8]) -> bool {
    matches!(current, Some(cur) if cur == embedded)
}

const EMBEDDED_STAMP: &str = env!("CMV_BACKEND_STAMP");

fn file_mtime_key(meta: &std::fs::Metadata) -> Option<(u64, u32)> {
    let dur = meta.modified().ok()?.duration_since(std::time::UNIX_EPOCH).ok()?;
    Some((dur.as_secs(), dur.subsec_nanos()))
}

fn stamp_matches(target: &Path, stamp_path: &Path) -> bool {
    if EMBEDDED_STAMP.is_empty() {
        return false;
    }
    let Ok(meta) = std::fs::metadata(target) else { return false };
    if meta.len() as usize != BACKEND_BYTES.len() {
        return false;
    }
    let Some((secs, nanos)) = file_mtime_key(&meta) else { return false };
    let Ok(saved) = std::fs::read_to_string(stamp_path) else { return false };
    saved.trim() == format!("{}:{secs}:{nanos}:{EMBEDDED_STAMP}", meta.len())
}

fn write_stamp(target: &Path, stamp_path: &Path) {
    if EMBEDDED_STAMP.is_empty() {
        return;
    }
    if let Ok(meta) = std::fs::metadata(target) {
        if let Some((secs, nanos)) = file_mtime_key(&meta) {
            let _ = std::fs::write(stamp_path, format!("{}:{secs}:{nanos}:{EMBEDDED_STAMP}", meta.len()));
        }
    }
}

fn replace_file_atomic(src: &Path, dst: &Path) -> std::io::Result<()> {
    let src_w: Vec<u16> = src.as_os_str().to_string_lossy().encode_utf16().chain(Some(0)).collect();
    let dst_w: Vec<u16> = dst.as_os_str().to_string_lossy().encode_utf16().chain(Some(0)).collect();
    let flags = win32::MOVEFILE_REPLACE_EXISTING | win32::MOVEFILE_WRITE_THROUGH;
    let mut last_err = std::io::Error::other("MoveFileExW failed");
    // Defender 实时扫描刚落盘的未签名 44MB exe 时可能短暂持有共享锁：短退避重试，绝不先删旧版
    for attempt in 0..6 {
        let ok = unsafe { win32::MoveFileExW(src_w.as_ptr(), dst_w.as_ptr(), flags) };
        if ok != 0 {
            return Ok(());
        }
        last_err = std::io::Error::last_os_error();
        let code = last_err.raw_os_error().unwrap_or(0);
        // 32 = ERROR_SHARING_VIOLATION, 5 = ERROR_ACCESS_DENIED (AV scan lock)
        if (code == 32 || code == 5) && attempt < 5 {
            std::thread::sleep(Duration::from_millis(150 * (attempt as u64 + 1)));
            continue;
        }
        break;
    }
    Err(last_err)
}

/// 释放嵌入的后端 exe：%LOCALAPPDATA%\ComfyMediaViewer\backend\ComfyMediaViewer.exe。
/// 热启动先校 .stamp（零 44MB 读盘/缺页）；不一致才落回全量字节比对并原子替换。
fn ensure_backend_extracted() -> Result<(PathBuf, bool), String> {
    if EXITING.load(Ordering::Acquire) {
        return Err("桌面窗口正在退出".into());
    }
    let base = std::env::var("LOCALAPPDATA")
        .map_err(|_| "无法定位 LOCALAPPDATA".to_string())?;
    let dir = PathBuf::from(base)
        .join("ComfyMediaViewer")
        .join("backend");
    std::fs::create_dir_all(&dir)
        .map_err(|e| format!("创建后端目录失败: {e}"))?;
    let target = dir.join(BACKEND_EXE_NAME);
    let stamp = dir.join(".backend.stamp");
    if stamp_matches(&target, &stamp) {
        trace("ensure_backend: 命中版本指纹缓存（跳过 44MB 读盘比对）");
        return Ok((target, false));
    }
    trace("ensure_backend: 开始读已部署后端");

    let current = std::fs::read(&target).ok();
    let redeploy = !backend_is_current(current.as_deref(), BACKEND_BYTES);
    trace(&format!(
        "ensure_backend: 比对完成（已读 {} 字节，需重写={}）",
        current.as_ref().map(|c| c.len()).unwrap_or(0),
        redeploy
    ));
    if !redeploy {
        write_stamp(&target, &stamp);
        return Ok((target, false));
    }
    if EXITING.load(Ordering::Acquire) {
        return Err("桌面窗口正在退出".into());
    }
    let tmp = dir.join(".backend.tmp");
    if tmp.exists() {
        let _ = std::fs::remove_file(&tmp);
    }
    if let Err(e) = std::fs::write(&tmp, BACKEND_BYTES) {
        let _ = std::fs::remove_file(&tmp);
        return Err(format!("写入后端失败: {e}"));
    }
    trace("ensure_backend: 临时文件已写完");
    if EXITING.load(Ordering::Acquire) {
        let _ = std::fs::remove_file(&tmp);
        return Err("桌面窗口正在退出".into());
    }
    if let Err(e) = replace_file_atomic(&tmp, &target) {
        let _ = std::fs::remove_file(&tmp);
        return Err(format!(
            "部署后端失败：无法原子替换旧版后端（{e}）。\
             若有旧的 ComfyMediaViewer 进程仍在运行占用该文件，请在任务管理器中结束它后重试。\
             目标文件：{}",
            target.display()
        ));
    }
    write_stamp(&target, &stamp);
    trace("ensure_backend: 原子替换完成");
    Ok((target, true))
}

/// 桌面壳自己的 exe 所在目录 —— 也就是用户「放程序的地方」。
///
/// ⚠️ 这个值**只**用来传 `--app-dir`，让后端知道自己跑在壳里（`server.py` 的
/// `in_shell` ⇒ 重启时用普通子进程、保持父子关系，壳才杀得掉）。
///
/// 它**不会**把数据目录搬到程序目录旁边：后端的数据目录判据是「exe 同目录有没有
/// `portable.flag`」（`_resolve_data_dir`），而桌面版默认不投放那个标记 ⇒ 数据仍在
/// `%LOCALAPPDATA%\ComfyMediaViewer`。旧注释把这两件事混成一句「由壳告诉后端程序
/// 目录，避免数据落 C 盘」，与实际行为不符（P2-5）；要便携就把 `portable.flag`
/// 放到**壳 exe 同目录**，后端会按它把数据放进程序目录下的 cmv-data。
fn app_dir() -> Option<PathBuf> {
    std::env::current_exe()
        .ok()
        .and_then(|p| p.parent().map(|d| d.to_path_buf()))
}

fn spawn_backend(port: u16, children: &Mutex<Option<Child>>) -> Result<(), String> {
    let (path, redeploy) = ensure_backend_extracted()?;
    trace(&format!("spawn_backend: 磁盘文件就位（本次重写={redeploy}），准备 CreateProcess"));
    let _ = BACKEND_EXE.set(path.clone());
    let mut cmd = Command::new(&path);
    cmd.args(["--port", &port.to_string(), "--no-browser", "--strict-port"]);
    cmd.env("CMV_PORTABLE_PROMPT", portable_prompt_name());
    if let Some(dir) = app_dir() {
        cmd.arg("--app-dir").arg(dir);
    }
    if let Some(tok) = SHELL_TOKEN.get() {
        cmd.env(SHELL_TOKEN_ENV, tok);
    }
    // Hold the same lock as exit across process creation, job attachment and registration.
    let mut guard = children.lock().unwrap_or_else(|error| error.into_inner());
    if EXITING.load(Ordering::Acquire) {
        return Err("桌面窗口正在退出".into());
    }
    let mut child = cmd
        .creation_flags(CREATE_NO_WINDOW | CREATE_SUSPENDED)
        .spawn()
        .map_err(|e| format!("后端启动失败: {e}"))?;
    if let Err(error) = attach_backend_to_job(&child) {
        append_shell_log(&format!(
            "[warn] {error}。后端继续启动，退出时使用进程树清理。"
        ));
    }
    let start_result = if EXITING.load(Ordering::Acquire) {
        Err("桌面窗口正在退出".into())
    } else {
        resume_backend(&child)
    };
    if let Err(error) = start_result {
        let _ = child.kill();
        let _ = child.wait();
        return Err(error);
    }
    if EXITING.load(Ordering::Acquire) {
        stop_backend(&mut child);
        return Err("桌面窗口正在退出".into());
    }
    trace(&format!("spawn_backend: 子进程已创建 pid={}", child.id()));
    let _ = BACKEND_PID.set(child.id());
    *guard = Some(child);
    Ok(())
}

fn attach_backend_to_job(child: &Child) -> Result<(), String> {
    let existing = BACKEND_JOB.get().copied();
    let job = match existing {
        Some(handle) => handle,
        None => create_kill_on_close_job().ok_or("无法创建后端 Job Object")?,
    };
    let ok = unsafe {
        win32::AssignProcessToJobObject(job as win32::Handle, child.as_raw_handle() as win32::Handle)
    };
    if ok == 0 {
        let error = std::io::Error::last_os_error();
        if existing.is_none() {
            unsafe { win32::CloseHandle(job as win32::Handle) };
        }
        return Err(format!("无法将后端加入 Job Object：{error}"));
    }
    let _ = BACKEND_JOB.set(job);
    Ok(())
}

fn resume_backend(child: &Child) -> Result<(), String> {
    use std::os::windows::io::FromRawHandle;
    const TH32CS_SNAPTHREAD: u32 = 4;
    const THREAD_SUSPEND_RESUME: u32 = 2;
    unsafe {
        let snapshot = win32::CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
        if snapshot as isize == -1 {
            return Err(format!("无法查找后端主线程：{}", std::io::Error::last_os_error()));
        }
        let snapshot = std::os::windows::io::OwnedHandle::from_raw_handle(snapshot);
        let mut entry: win32::ThreadEntry = std::mem::zeroed();
        entry.size = std::mem::size_of_val(&entry) as u32;
        let mut found = win32::Thread32First(snapshot.as_raw_handle(), &mut entry);
        let mut resumed = false;
        let mut last_error = None;
        while found != 0 {
            if entry.owner_pid == child.id() {
                let handle = win32::OpenThread(THREAD_SUSPEND_RESUME, 0, entry.id);
                if handle.is_null() {
                    last_error = Some(std::io::Error::last_os_error());
                } else {
                    let thread = std::os::windows::io::OwnedHandle::from_raw_handle(handle);
                    match win32::ResumeThread(thread.as_raw_handle()) {
                        u32::MAX => last_error = Some(std::io::Error::last_os_error()),
                        0 => {}
                        _ => resumed = true,
                    }
                }
            }
            entry.size = std::mem::size_of_val(&entry) as u32;
            found = win32::Thread32Next(snapshot.as_raw_handle(), &mut entry);
        }
        if resumed {
            Ok(())
        } else if let Some(error) = last_error {
            Err(format!("无法恢复后端线程：{error}"))
        } else {
            Err("未找到可恢复的后端线程".into())
        }
    }
}

fn request_graceful_shutdown() {
    let (Some(&port), Some(token)) = (BACKEND_PORT.get(), SHELL_TOKEN.get()) else {
        return;
    };
    let addr = std::net::SocketAddr::from(([127, 0, 0, 1], port));
    if let Ok(mut stream) = TcpStream::connect_timeout(&addr, Duration::from_millis(300)) {
        let _ = stream.set_read_timeout(Some(Duration::from_millis(400)));
        let _ = stream.set_write_timeout(Some(Duration::from_millis(400)));
        let req = format!(
            "POST /api/shutdown HTTP/1.1\r\n\
             Host: 127.0.0.1:{port}\r\n\
             Content-Type: application/json\r\n\
             X-CMV-Shell-Token: {token}\r\n\
             Content-Length: 2\r\n\
             Connection: close\r\n\r\n{{}}"
        );
        let _ = stream.write_all(req.as_bytes());
        let mut buf = [0u8; 128];
        let _ = stream.read(&mut buf);
    }
}

fn stop_backend(child: &mut Child) {
    // 先通知后端优雅退出（运行 finally 并让 PyInstaller 自清 %TEMP%\_MEI*），最多等 1.5s，超时再强杀
    if matches!(child.try_wait(), Ok(None)) {
        request_graceful_shutdown();
        let deadline = Instant::now() + Duration::from_millis(1500);
        while Instant::now() < deadline {
            if !matches!(child.try_wait(), Ok(None)) {
                return;
            }
            std::thread::sleep(Duration::from_millis(40));
        }
    }
    let job_stopped = BACKEND_JOB.get().is_some_and(|&job| {
        unsafe { win32::TerminateJobObject(job as win32::Handle, 1) != 0 }
    });
    if !job_stopped && matches!(child.try_wait(), Ok(None)) && !kill_backend_tree(child.id()) {
        let _ = child.kill();
    }
    let _ = child.wait();
}

fn create_kill_on_close_job() -> Option<usize> {
    unsafe {
        let job = win32::CreateJobObjectW(std::ptr::null_mut(), std::ptr::null());
        if job.is_null() {
            return None;
        }
        let mut info = win32::ExtendedLimit::default();
        info.basic.limit_flags = win32::JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        let ok = win32::SetInformationJobObject(
            job,
            win32::JOBOBJECT_EXTENDED_LIMIT_INFORMATION_CLASS,
            &mut info as *mut _ as *mut std::ffi::c_void,
            std::mem::size_of::<win32::ExtendedLimit>() as u32,
        );
        if ok == 0 {
            let _ = win32::CloseHandle(job);
            return None;
        }
        // 句柄不关：它的生命周期 = 壳进程的生命周期，这就是兜底本身。
        Some(job as usize)
    }
}

fn probe_backend_identity(port: u16) -> bool {
    probe_identity_with(port, SHELL_TOKEN.get().map_or("", String::as_str))
}

fn probe_is_cmv(port: u16) -> bool {
    probe_identity_with(port, "")
}

fn probe_identity_with(port: u16, token: &str) -> bool {
    probe_info(port, token, false).is_some()
}

fn probe_info(port: u16, token: &str, read_body: bool) -> Option<Vec<u8>> {
    let timeout = Duration::from_millis(PROBE_TIMEOUT_MS);
    let deadline = Instant::now() + timeout;
    let nonce = new_token().ok()?;
    let addr = std::net::SocketAddr::from(([127, 0, 0, 1], port));
    let connect_timeout = Duration::from_millis(PROBE_CONNECT_TIMEOUT_MS);
    let mut stream = TcpStream::connect_timeout(&addr, connect_timeout).ok()?;
    stream.set_write_timeout(Some(deadline.checked_duration_since(Instant::now())?)).ok()?;
    write!(stream, "GET /api/info HTTP/1.0\r\nHost: 127.0.0.1\r\n{PROBE_NONCE_HEADER}: {nonce}\r\n\r\n").ok()?;

    read_probe_response(|buffer| {
        let remaining = deadline.checked_duration_since(Instant::now())
            .ok_or(std::io::ErrorKind::TimedOut)?;
        stream.set_read_timeout(Some(remaining))?;
        stream.read(buffer)
    }, token, &nonce, read_body)
}

fn read_probe_response(
    mut read: impl FnMut(&mut [u8]) -> std::io::Result<usize>,
    token: &str,
    nonce: &str,
    read_body: bool,
) -> Option<Vec<u8>> {
    let mut response = Vec::new();
    let mut buffer = [0u8; 2048];
    let head_end = loop {
        if let Some(end) = response.windows(4).position(|w| w == b"\r\n\r\n") {
            break end;
        }
        if response.len() >= 8192 {
            return None;
        }
        let count = read(&mut buffer).ok()?;
        if count == 0 {
            return None;
        }
        response.extend_from_slice(&buffer[..count]);
    };
    if head_end > 8192 {
        return None;
    }
    let head = std::str::from_utf8(&response[..head_end]).ok()?;
    let mut lines = head.split("\r\n");
    let mut status = lines.next()?.split_ascii_whitespace();
    if !matches!(status.next()?, "HTTP/1.0" | "HTTP/1.1") || status.next()? != "200" {
        return None;
    }
    let mut server = None;
    let mut proof = None;
    let mut length = None;
    for line in lines {
        let (name, value) = line.split_once(':')?;
        if name.eq_ignore_ascii_case("Server") {
            if server.replace(value.trim()).is_some() {
                return None;
            }
        } else if name.eq_ignore_ascii_case(SHELL_PROOF_HEADER) {
            if proof.replace(value.trim()).is_some() {
                return None;
            }
        } else if name.eq_ignore_ascii_case("Content-Length") {
            if length.replace(value.trim().parse::<usize>().ok()?).is_some() {
                return None;
            }
        }
    }
    let product = server?.split_ascii_whitespace().next()?.to_ascii_lowercase();
    if product.strip_prefix("mediaviewer/")?.is_empty() {
        return None;
    }
    if !token.is_empty() {
        let expected = shell_proof(token, nonce)?;
        let actual = proof?;
        if actual.len() != expected.len() {
            return None;
        }
        let difference = actual.bytes().zip(expected.bytes())
            .fold(0u8, |acc, (a, b)| acc | std::hint::black_box(a ^ b));
        if difference != 0 {
            return None;
        }
    }
    if !read_body {
        return Some(Vec::new());
    }
    let body_start = head_end + 4;
    let length = length?;
    if length > 65536 || response.len() - body_start > length {
        return None;
    }
    while response.len() - body_start < length {
        let remaining = (length - (response.len() - body_start)).min(buffer.len());
        let count = read(&mut buffer[..remaining]).ok()?;
        if count == 0 {
            return None;
        }
        response.extend_from_slice(&buffer[..count]);
    }
    Some(response.split_off(body_start))
}

/// 等后端的三种结局。旧实现只回 bool，于是「后端启动即崩」和「后端慢」在
/// 用户那里长得一模一样：都是转圈 60 秒后一句「未就绪」（P1-3）。
enum WaitOutcome {
    Ready,
    /// 子进程自己退出了（附退出码）—— 再等下去也不会有端口
    ChildExited(Option<i32>),
    Timeout,
}

fn portable_prompt_name() -> String {
    format!(r"Local\CMV.PortableChoice.{}", std::process::id())
}

fn portable_prompt_open(name: &[u16]) -> bool {
    // 只需要确认对话框持有的事件仍存在，不触发事件。最后一个句柄关闭时自动销毁。
    let handle = unsafe { win32::OpenEventW(0x0010_0000, 0, name.as_ptr()) };
    if handle.is_null() {
        return false;
    }
    unsafe { win32::CloseHandle(handle) };
    true
}

/// 轮询直到后端端口就绪且身份匹配（ε-10 / 7-7：不再只看 TCP 可连）。
///
/// P1-3：每一轮都顺手看一眼子进程。后端因为 bind 失败 / 缺运行库 / 被杀软拦下
/// 而立刻退出时，`try_wait()` 会马上给出退出码，这里立即返回而不是对着空端口
/// 白等满 60 秒（用户看到的差别是「1 秒内报错」和「转圈一分钟」）。
fn wait_backend(children: &Mutex<Option<Child>>, port: u16, timeout_secs: u64) -> WaitOutcome {
    let timeout = Duration::from_secs(timeout_secs);
    let prompt: Vec<u16> = portable_prompt_name().encode_utf16().chain(Some(0)).collect();
    let mut start = Instant::now();
    while !EXITING.load(Ordering::Acquire) {
        if portable_prompt_open(&prompt) {
            start = Instant::now();
        } else if start.elapsed() >= timeout {
            break;
        }
        if probe_backend_identity(port) {
            return WaitOutcome::Ready;
        }
        if let Ok(mut guard) = children.lock() {
            if let Some(c) = guard.as_mut() {
                if let Ok(Some(status)) = c.try_wait() {
                    return WaitOutcome::ChildExited(status.code());
                }
            }
        }
        // 2026-11-05：轮询间隔 300ms → 120ms。后端就绪时刻与「壳发现就绪」之间
        // 原本平均有 150ms 的固定延迟（最坏 300ms），用户感知就是「多等半拍」。
        // 本机回环 probe 一次是微秒级，120ms 对 CPU 毫无压力。
        std::thread::sleep(Duration::from_millis(120));
    }
    WaitOutcome::Timeout
}

/// P2-7：同区间是否已经有一台 CMV 在跑（便携版独立 exe / 上一轮留下的孤儿）。
///
/// 单实例插件只认「同一个 identifier 的壳」，认不出独立版 exe；而两个 PyInstaller
/// onefile 会互相清扫对方的 `_MEI*` 解包目录 ⇒ 其中一个中途崩。壳没法管住独立版，
/// 但至少要在 shell.log 里说清楚，别让用户对着「莫名其妙的 404 / 崩溃」猜。
/// 端口上是否真有监听者（本地 bind 试探，微秒级，不发任何网络包）。
///
/// 2026-10-20：`find_other_cmv` 曾经对 49 个端口直接 `TcpStream::connect`（**无超时**）。
/// 在安全软件 / 防火墙丢弃未知端口 SYN 的机器上，每个空端口要等一个 SYN 重传周期
/// （实测 ~2 秒）⇒ 启动白卡 **100 秒**（壳日志 1.1s → 101s 全耗在这）。
/// 先 bind 探一次就能把「根本没人监听」的端口全部跳过，只有被占的才值得连过去问身份。
fn port_in_use(port: u16) -> bool {
    TcpListener::bind(("127.0.0.1", port)).is_err()
}

fn find_other_cmv(skip: u16) -> Option<u16> {
    (PORT_START..PORT_START.saturating_add(PORT_TRIES))
        .filter(|p| *p != skip)
        .filter(|p| port_in_use(*p))
        .find(|p| probe_is_cmv(*p))
}

/// 按 pid 杀后端进程树（taskkill /T）。PyInstaller onefile 的引导进程是
/// 壳 spawn 的直接子进程，整棵树归它带，/T 可以一并收掉。
/// ε-10 / 7-9：抽出来共用 —— 正常退出（RunEvent::Exit）与 panic hook 同一条路。
///
/// 第 22 级两处加固：
/// - P2-1：杀之前先核对「这个 pid 现在还是不是我的后端」。pid 会被系统回收复用，
///   而 `/F /T` 是整棵树强杀 —— 对着一个复用了的 pid 下手就是杀掉别人的程序。
///   拿不到映像路径（已退出 / 无权限）时按「不是我的」处理，宁可漏杀不错杀。
/// - P1-2：`taskkill` 不再走 `CreateProcess` 的相对搜索（壳 exe 同目录、当前目录
///   都排在 System32 之前 ⇒ 放一个同名 exe 就能借壳执行），改用绝对路径；
///   `status.success()` 必须检查，失败要落日志并让调用方走 `child.kill()` 兜底。
fn kill_backend_tree(pid: u32) -> bool {
    if let Some(want) = BACKEND_EXE.get() {
        match process_image(pid) {
            Some(got) if same_path(&got, want) => {}
            Some(got) => {
                append_shell_log(&format!(
                    "[kill-skip] pid={pid} 的映像是 {}，不是本程序的后端，跳过（防 pid 复用误杀）",
                    got.display()
                ));
                return false;
            }
            None => {
                append_shell_log(&format!(
                    "[kill-skip] pid={pid} 已退出或不可查询，跳过（不猜 pid 去 taskkill）"
                ));
                return false;
            }
        }
    }
    match Command::new(taskkill_path())
        .args(["/PID", &pid.to_string(), "/T", "/F"])
        .creation_flags(CREATE_NO_WINDOW)
        .output()
    {
        Ok(o) if o.status.success() => true,
        Ok(o) => {
            append_shell_log(&format!(
                "[kill-failed] taskkill pid={pid} 失败（退出码 {:?}）",
                o.status.code()
            ));
            false
        }
        Err(e) => {
            append_shell_log(&format!("[kill-failed] taskkill 无法执行：{e}"));
            false
        }
    }
}

/// `%SystemRoot%\System32\taskkill.exe` 的绝对路径。
///
/// 不用裸 `taskkill`：`Command::new` 最终走 `CreateProcessW`，它的搜索顺序是
/// 「应用程序目录 → 当前目录 → System32 → …」——**在 System32 之前**，
/// 也就是说壳 exe 旁边或工作目录里放一个 taskkill.exe，就能被壳执行（P1-2）。
fn taskkill_path() -> PathBuf {
    match std::env::var("SystemRoot") {
        Ok(root) => PathBuf::from(root).join("System32").join("taskkill.exe"),
        Err(_) => PathBuf::from("taskkill.exe"),
    }
}

/// 查进程映像的完整路径。查询失败（进程已退出 / 权限不足）返回 None。
fn process_image(pid: u32) -> Option<PathBuf> {
    unsafe {
        let h = win32::OpenProcess(win32::PROCESS_QUERY_LIMITED_INFORMATION, 0, pid);
        if h.is_null() {
            return None;
        }
        let mut buf = [0u16; 1024];
        let mut n = buf.len() as u32;
        let ok = win32::QueryFullProcessImageNameW(h, 0, buf.as_mut_ptr(), &mut n);
        let _ = win32::CloseHandle(h);
        if ok == 0 || n == 0 {
            return None;
        }
        Some(PathBuf::from(String::from_utf16_lossy(
            &buf[..n as usize],
        )))
    }
}

/// 把路径折成「同一个文件的可比形式」—— 只在 `canonicalize` 拿不到时兜底用。
///
/// 需要抹平的差异（都真出现过，或一定会出现）：
///   · 大小写：Windows 不区分（`C:\Users` / `c:\users`）
///   · 分隔符：`\` 与 `/` 等价
///   · `\\?\`、`\\?\UNC\` 前缀（长路径与会话命名空间）
///   · 末尾分隔符、`.` 与 `..` 段
///   · 8.3 短名（`PROGRA~1`）—— **这条本条函数处理不了**，只能靠 `canonicalize`；
///     所以它只是兜底，不是主判据。
///
/// 只折叠词法、不碰磁盘：调用点可能拿到一个「已经不存在」的路径（旧后端被换掉），
/// 那里任何 I/O 都会失败，不能把「查不到」当成「不是同一个」。
fn norm_path_text(s: &str) -> String {
    let t = s.replace('/', "\\");
    // `\\?\UNC\srv\share`（不区分大小写）→ `\\srv\share`；`\\?\C:\x` → `C:\x`
    let t = if t.len() >= 8 && t.is_char_boundary(8) && t[..8].eq_ignore_ascii_case(r"\\?\UNC\") {
        format!(r"\\{}", &t[8..])
    } else if let Some(rest) = t.strip_prefix(r"\\?\") {
        rest.to_string()
    } else {
        t
    };
    let unc = t.starts_with(r"\\");          // UNC 根 `\\srv\share` 要保住两个前导反斜杠
    let has_drive = t.len() >= 2 && t.as_bytes()[0].is_ascii_alphabetic() && t.as_bytes()[1] == b':';
    let abs = t.starts_with('\\') || has_drive;
    let mut parts: Vec<&str> = Vec::new();
    for seg in t.split('\\') {
        match seg {
            "" | "." => {}                       // 连续分隔符 / 当前目录
            ".." => {
                // 不弹出 Windows 盘符根（如 C:\..\foo → c:\foo）
                let min_len = if has_drive { 1 } else { 0 };
                if parts.len() > min_len && parts.last().map_or(false, |x| *x != "..") {
                    parts.pop();
                } else if !abs {
                    parts.push("..");            // 相对路径的 `..` 要留着
                }
            }
            x => parts.push(x),
        }
    }
    let mut out = String::new();
    if unc {
        out.push_str(r"\\");                     // UNC 根保住两个前导反斜杠
    } else if !has_drive && abs {
        out.push('\\');
    }
    out.push_str(&parts.join("\\"));
    if out.len() == 2 && out.ends_with(':') {   // 卷根 `C:` → `C:\`
        out.push('\\');
    }
    out.make_ascii_lowercase();
    out
}

/// 判断两个路径是不是**同一个文件**。
///
/// X6（2026-10-28）：原来只有 `eq_ignore_ascii_case`。`want` 来自 `%LOCALAPPDATA%`
/// 拼接、`got` 来自 `QueryFullProcessImageNameW`，两条路径只要有一处写法不同
/// （junction / 8.3 短名 / `\\?\` / `..`），比较就为假 ⇒ `kill_backend_tree` 跳过杀进程
/// ⇒ 孤儿后端占着 backend exe ⇒ 换版时报「部署后端失败」，用户侧只看到「双击没反应」。
///
/// 先走 `canonicalize`（它按文件句柄取最终路径，能解开 junction/符号链接/短名），
/// 两侧都成功才用它；任一失败（路径已删、被独占、无权限）就退回词法折叠 ——
/// **绝不因为「查不到」就把两个路径判成不同**，那会让本来能杀掉的进程漏杀。
fn same_path(a: &Path, b: &Path) -> bool {
    if let (Ok(ca), Ok(cb)) = (std::fs::canonicalize(a), std::fs::canonicalize(b)) {
        return norm_path_text(&ca.to_string_lossy()) == norm_path_text(&cb.to_string_lossy());
    }
    norm_path_text(&a.to_string_lossy()) == norm_path_text(&b.to_string_lossy())
}

fn query_backend_pid(port: u16) -> Option<u32> {
    let body = probe_info(port, SHELL_TOKEN.get()?, true)?;
    backend_pid_from_body(&body)
}

fn backend_pid_from_body(body: &[u8]) -> Option<u32> {
    let document: serde_json::Value = serde_json::from_slice(body).ok()?;
    u32::try_from(document.get("pid")?.as_u64()?).ok().filter(|&pid| pid != 0)
}

/// P0-11 的退出兜底：端口上仍有 CMV 服务（后端自重启接管了新进程）时，按端口反查
/// 真实 pid 再杀树。
///
/// 为什么必须有这一步：壳内「重启程序」起的新后端虽然也是普通子进程（见后端
/// `restart_self` 的 P1-35），但它的父进程（旧后端）随后 `os._exit(0)` 走了 ——
/// 壳登记的 pid 成了死号，`taskkill /PID <死号>` 必然失败且错误被吞。结果是新后端
/// 常驻成孤儿、并一直锁着 `%LOCALAPPDATA%\...\backend\ComfyMediaViewer.exe`，
/// 下次换版时 `remove_file` 报「部署后端失败」，用户以为打包坏了。
fn kill_backend_by_port() {
    let Some(&port) = BACKEND_PORT.get() else {
        return;
    };
    match query_backend_pid(port) {
        Some(pid) => {
            let ok = kill_backend_tree(pid);
            append_shell_log(&format!(
                "[exit] 兜底：端口 {port} 上仍是 CMV 服务（后端自重启接管），按端口反查 pid={pid} 并杀树（{}）",
                if ok { "成功" } else { "未成功，见上一条 kill-skip/kill-failed" }
            ));
        }
        None => {}
    }
}

#[derive(Default)]
struct BackendOutage {
    since: Option<Instant>,
    banner: bool,
}

impl BackendOutage {
    fn observe(&mut self, now: Instant, available: bool) -> Option<bool> {
        if available {
            self.since = None;
            return std::mem::take(&mut self.banner).then_some(false);
        }
        let since = *self.since.get_or_insert(now);
        if !self.banner && now.duration_since(since) >= BACKEND_RECOVERY_GRACE {
            self.banner = true;
            return Some(true);
        }
        None
    }

    fn poll_interval_ms(&self) -> u64 {
        if self.since.is_some() && !self.banner { 250 } else { MONITOR_POLL_MS }
    }
}

/// ε-10 / 7-9：后端死透（进程退出且端口上没有 CMV 服务）时的壳页提示。
///
/// 此时启动页已收起、iframe 里是应用页面 —— 在壳顶层注入一条置顶横幅
/// （壳页与 iframe 跨源，应用侧 JS 死不了也改不了这条横幅；Tauri 顶层 eval 可靠）。
/// 同时落盘 shell.log，保证「后端是什么时候死的」事后可查。
fn notify_backend_down(win: &WebviewWindow, port: u16) {
    append_shell_log(&format!(
        "[backend-down] 后端进程已退出且端口 {port} 上无 CMV 服务，已在壳页提示用户重启"
    ));
    let dom = "(function(){ \
        if (document.getElementById('backendDownBanner')) return; \
        var b = document.createElement('div'); \
        b.id = 'backendDownBanner'; \
        b.style.cssText = 'position:fixed;top:0;left:0;right:calc(var(--winctrl-w, 46px) * 3);z-index:90;\
background:#b3261e;color:#fff;font:13px/1.6 system-ui,sans-serif;\
padding:8px 16px;text-align:center;box-sizing:border-box;'; \
        b.textContent = '\\u26a0 后端进程已退出，页面功能不可用 \\u2014\\u2014 请重启程序'; \
        (document.body || document.documentElement).appendChild(b); \
    })()";
    let _ = win.eval(dom);
}

/// 在启动页上报告错误（启动页始终可访问，用 eval 注入文本）。
///
/// P1-36：旧实现 `window.__bootError && window.__bootError('…')` 会**短路吞掉**消息，
/// 而且 `eval` 的返回值被 `let _ =` 丢掉 ⇒ 调用方**永远不知道消息没送出去**。
/// spawn_backend 失败发生在 Builder 之前，此时壳页脚本可能尚未解析，
/// `window.__bootError` 还是 undefined ⇒ 消息永久丢失，用户只看到遮罩永久转圈。
///
/// 现在：① 轮询等待 `__bootError` 就绪（最多 ~5s）再调；② 若始终就绪不了，
/// 退化为**直接改 DOM** 把错误写到启动页上（不依赖任何脚本）；③ 把结果记进
/// `SHELL_ERR` 并落盘一份日志，保证「消息有没有送到」可查。
fn report_splash_error(win: &WebviewWindow, msg: &str) {
    STARTUP_STATUS.lock().unwrap_or_else(|e| e.into_inner()).error = Some(msg.to_string());
    let esc = js_single_quoted(msg);
    // 重试投递：壳页可能尚未解析完，eval 会失败；最多重试约 5s
    //
    // A18（2026-11-05 审计复核）：`win.eval()` 的 `Result` 只表示「这段脚本被接受
    // 执行」，**不表示 DOM 真的被改到了**。旧脚本里每个 `if (b)` / `if (e)` 都可以
    // 全部落空，末尾照样 `return 'OK'` ⇒ 首次即 break，用户屏幕上什么都没有。
    // 拿不到脚本返回值（Tauri 的 eval 只回 `()`），所以改成**不依赖壳页结构**：
    // 找不到 `#bootErr` 就自己建一个挂上去，错误至少一定能显示出来。
    for _ in 0..50 {
        let dom = format!(
            "(() => {{ \
                 var b = document.getElementById('boot'); \
                 if (b) b.classList.add('failed'); \
                 var e = document.getElementById('bootErr'); \
                 if (!e) {{ \
                     e = document.createElement('div'); \
                     e.id = 'bootErr'; \
                     e.style.cssText = 'margin:18px auto 0;max-width:560px;padding:14px 18px;border-radius:10px;background:rgba(220,60,60,.14);color:#ffb4b4;font:13px/1.6 ui-monospace,monospace;white-space:pre-wrap;word-break:break-word;text-align:left;'; \
                     var host = document.getElementById('boot') || document.body; \
                     if (host) host.appendChild(e); \
                 }} \
                 if (e) {{ e.textContent = '{}'; e.classList.add('show'); }} \
                 var t = document.getElementById('bootStage'); \
                 if (t) t.textContent = '启动失败'; \
                 return (e && e.textContent) ? 'OK' : 'NO-TARGET'; }})()",
            esc
        );
        if win.eval(&dom).is_ok() {
            break;
        }
        std::thread::sleep(Duration::from_millis(100));
    }
    // 落盘留痕，便于事后核对「消息有没有送到」；界面报错同样算「没顺利启动」
    append_shell_log(&format!("[splash-error] {msg}"));
    dump_boot_log(msg);
}

/// 把任意文本塞进 JS **单引号**字符串字面量（P2-4）。
///
/// 只转义 `\` 和 `'` 是不够的：裸换行（`\n` / `\r`）在单引号字面量里是语法错误，
/// U+2028 / U+2029 在旧解析器里也算行终止符 ⇒ `win.eval` 直接返回 Err，
/// 重试 50 次（5 秒）后放弃，用户只见遮罩一直转 —— 正是 P1-36 想根治的症状复发。
/// 现在按白名单走：控制字符与行分隔符一律转成 `\uXXXX`。
fn js_single_quoted(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 8);
    for ch in s.chars() {
        match ch {
            '\\' => out.push_str("\\\\"),
            '\'' => out.push_str("\\'"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{2028}' => out.push_str("\\u2028"),
            '\u{2029}' => out.push_str("\\u2029"),
            c if (c as u32) < 0x20 || c as u32 == 0x7f => {
                out.push_str(&format!("\\u{:04x}", c as u32))
            }
            c => out.push(c),
        }
    }
    out
}

/// 壳自己的日志（P1-36 配套）。
///
/// 落盘策略（2026-11-10 改「正常启动也会在 exe 旁留文件」）：
///   · 本次启动的日志先在内存里攒一份尾部（`BOOT_TAIL`），几十行，开销可忽略；
///   · 常驻那份**只写** `%LOCALAPPDATA%\ComfyMediaViewer\shell.log`，超过 256 KB 轮转一代；
///   · 程序旁的 `ComfyMediaViewer-startup.log` **只在不顺利时**由 `dump_boot_log()` 写出 ——
///     便携 exe 旁边不该在正常启动后凭空多一个文件，但白屏时又必须留得下证据。
const SHELL_LOG_MAX: u64 = 256 * 1024;
const BOOT_TAIL_MAX: usize = 400;

static BOOT_TAIL: std::sync::Mutex<Vec<String>> = std::sync::Mutex::new(Vec::new());
static BOOT_DUMPED: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
static SHELL_LOG_LOCK: std::sync::Mutex<()> = std::sync::Mutex::new(());
static SHELL_LOG_PATH_CACHE: OnceLock<Option<PathBuf>> = OnceLock::new();

fn shell_log_path() -> Option<PathBuf> {
    SHELL_LOG_PATH_CACHE.get_or_init(|| {
        let base = std::env::var_os("LOCALAPPDATA")?;
        let dir = PathBuf::from(base).join("ComfyMediaViewer");
        let _ = std::fs::create_dir_all(&dir);
        Some(dir.join("shell.log"))
    }).clone()
}

fn rotate_shell_log(path: &std::path::Path) {
    let too_big = std::fs::metadata(path).map(|m| m.len() > SHELL_LOG_MAX).unwrap_or(false);
    if !too_big {
        return;
    }
    let bak = path.with_extension("log.1");
    let _ = std::fs::remove_file(&bak);
    let _ = std::fs::rename(path, &bak);
}

fn append_shell_log(line: &str) {
    if let Ok(mut tail) = BOOT_TAIL.lock() {
        if tail.len() >= BOOT_TAIL_MAX {
            tail.remove(0);
        }
        tail.push(line.to_string());
    }
    let Some(path) = shell_log_path() else { return };
    let _guard = SHELL_LOG_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    rotate_shell_log(&path);
    let timestamp = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_secs()).unwrap_or(0);
    if let Ok(mut f) = std::fs::OpenOptions::new().create(true).append(true).open(&path) {
        let _ = writeln!(f, "[unix={timestamp} pid={}] {line}", std::process::id());
    }
}

/// 把**本次启动**的完整日志写到程序旁，只在真出事时调。
///
/// 幂等：一个进程只写一次（首个失败点最有信息量，后面的多半是它的连锁反应）。
/// 程序目录不可写（Program Files / 只读介质）时不留空文件，把线索转到 AppData 那份。
fn dump_boot_log(reason: &str) {
    use std::sync::atomic::Ordering;
    if BOOT_DUMPED.swap(true, Ordering::SeqCst) {
        return;
    }
    let Some(dir) = app_dir() else { return };
    let path = dir.join("ComfyMediaViewer-startup.log");
    let Ok(mut f) = std::fs::OpenOptions::new().create(true).append(true).open(&path) else {
        append_shell_log(&format!(
            "[boot-log] 程序目录不可写，完整启动日志见 shell.log（原因：{reason}）"
        ));
        return;
    };
    let timestamp = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_secs()).unwrap_or(0);
    let _ = writeln!(
        f,
        "\n==== unix={timestamp} pid={} 启动未顺利完成：{reason} ====",
        std::process::id()
    );
    if let Ok(tail) = BOOT_TAIL.lock() {
        for l in tail.iter() {
            let _ = writeln!(f, "{l}");
        }
    }
}

/// 进程起点。启动慢的排查必须能分段落账，否则「壳加载 / 释放后端 / 后端自启 /
/// 等就绪」四段在日志里是同一个黑盒（2026-10-20 实测吃过这个亏）。
static BOOT_T0: std::sync::OnceLock<std::time::Instant> = std::sync::OnceLock::new();

fn boot_mark() -> u128 {
    BOOT_T0.get_or_init(std::time::Instant::now).elapsed().as_millis()
}

/// 打一行启动阶段日志（带毫秒偏移）。只在启动路径上用，开销可忽略。
fn trace(stage: &str) {
    append_shell_log(&format!("[boot] +{}ms {}", boot_mark(), stage));
}

fn open_external_url(url: &str) {
    #[link(name = "shell32")]
    extern "system" {
        fn ShellExecuteW(hwnd: usize, operation: *const u16, file: *const u16,
                         parameters: *const u16, directory: *const u16, show: i32) -> isize;
    }
    let verb: Vec<u16> = "open".encode_utf16().chain(std::iter::once(0)).collect();
    let target: Vec<u16> = url.encode_utf16().chain(std::iter::once(0)).collect();
    let result = unsafe {
        ShellExecuteW(0, verb.as_ptr(), target.as_ptr(), std::ptr::null(), std::ptr::null(), 1)
    };
    if result <= 32 {
        append_shell_log(&format!("[navigation] 无法打开系统浏览器（{result}）"));
    }
}

fn main() {
    // 启动计时起点。放在第一行：后面每一段都要能对上账。
    let _ = BOOT_T0.set(std::time::Instant::now());
    trace(&format!("main 进入，pid={}，production={}", std::process::id(), !tauri::is_dev()));
    trace(&format!("exe={:?}; LOCALAPPDATA={:?}", std::env::current_exe(), std::env::var_os("LOCALAPPDATA")));

    if let Err(error) = check_startup_storage() {
        append_shell_log(&format!("[startup-storage-error] {error}"));
        native_startup_error(&error);
        std::process::exit(1);
    }
    // P1-4：本次启动的一次性令牌。必须在任何 spawn / 探测之前就位 —— 探测要拿它
    // 核对后端回显，spawn 要把它交给后端。
    match new_token() {
        Ok(token) => { let _ = SHELL_TOKEN.set(token); }
        Err(error) => {
            native_startup_error(&error);
            std::process::exit(1);
        }
    }

    // ε-10 / 7-9：panic 路径清理。unwind 不走 RunEvent::Exit，后端会成孤儿；
    // hook 里拿不到 Tauri state，用 BACKEND_PID 全局槽兜底（未 spawn 过则 no-op）。
    // 注意：panic 期间再 spawn taskkill 在 Windows 上可行（纯 CreateProcess）。
    std::panic::set_hook(Box::new(|info| {
        append_shell_log(&format!("[panic] {info}"));
        if let Some(&job) = BACKEND_JOB.get() {
            unsafe { let _ = win32::TerminateJobObject(job as win32::Handle, 1); }
        }
        if let Some(pid) = BACKEND_PID.get() {
            let _ = kill_backend_tree(*pid);
        }
        // P0-11：panic 前若发生过「后端自重启接管」，登记的 pid 已失效 ——
        // 同样按端口兜底，避免带一个孤儿后端一起崩掉。
        kill_backend_by_port();
        native_startup_error(&format!("桌面初始化异常：{info}"));
    }));

    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![desktop_startup_state, desktop_frontend_loaded])
        // ε-10 / 7-6：单实例保护。⚠️ 必须是第一个注册的插件 —— 第二实例在插件
        // init 阶段（build 内）就检测到已有实例并 exit(0)，此时 setup 还没跑、
        // 后端尚未 spawn ⇒ 不会出现两个壳各起一份后端、写同一份 cmv-data。
        .plugin(tauri_plugin_single_instance::init(|app, _args, _cwd| {
            trace("收到重复启动请求，激活已有窗口");
            // 又双击了一次：把已有窗口带到前台，而不是让用户面对「点了没反应」
            if let Some(w) = app.get_webview_window("main") {
                let _ = w.show();
                let _ = w.unminimize();
                let _ = w.set_focus();
            }
        }))
        .manage(BackendProc(Mutex::new(None)))
        .setup(move |app| {
            trace("setup 进入");
            let profile = app.path().app_local_data_dir()?;
            trace(&format!("window: 开始创建 WebView，缓存目录={}", profile.display()));
            let config = app.config().app.windows.iter().find(|w| w.label == "main")
                .ok_or("main window config not found")?.clone();
            let win = tauri::WebviewWindowBuilder::from_config(app, &config)?
                .data_directory(profile)
                .on_navigation(|url| {
                    url.username().is_empty() && url.password().is_none() && url.port().is_none()
                        && matches!((url.scheme(), url.host_str()),
                            ("http" | "https", Some("tauri.localhost")) | ("tauri", Some("localhost")))
                })
                .on_new_window(|url, _| {
                    if matches!(url.scheme(), "http" | "https") {
                        open_external_url(url.as_str());
                    }
                    tauri::webview::NewWindowResponse::Deny
                })
                .on_page_load(|_, payload| {
                    trace(&format!("webview: {:?} {}", payload.event(), payload.url()));
                })
                .build()?;
            trace("window: 主窗口创建完成");
            let handle = app.handle().clone();

            // 后台线程：端口选择 → spawn → 等就绪 → 导航 → 持续监控，不阻塞 UI 线程
            std::thread::spawn(move || {
                trace("后台线程启动");
                // ε-10 / 7-7：端口全忙直接报错（旧实现回退 PORT_START 必然白等）
                let Some(port) = pick_port() else {
                    report_splash_error(
                        &win,
                        &format!("端口 {PORT_START} 起连续 {PORT_TRIES} 个全部被占用，无法启动后端"),
                    );
                    return;
                };
                trace(&format!("端口选定 {port}"));
                if let Some(other) = find_other_cmv(port) {
                    report_splash_error(&win, &format!(
                        "另一个 ComfyMediaViewer 实例正在端口 {other} 运行，请先关闭该实例再启动桌面版。"
                    ));
                    return;
                }
                if EXITING.load(Ordering::Acquire) {
                    return;
                }
                // P0-11：登记端口。退出时若端口上仍有 CMV 服务（后端自重启接管），
                // 壳登记的 pid 已失效，只能靠这个端口反查新后端 pid 再杀。
                let _ = BACKEND_PORT.set(port);
                let state = handle.state::<BackendProc>();
                if let Err(error) = spawn_backend(port, &state.0) {
                    if !EXITING.load(Ordering::Acquire) {
                        report_splash_error(&win, &error);
                    }
                    return;
                }

                match wait_backend(&state.0, port, BACKEND_TIMEOUT) {
                    WaitOutcome::Ready => {
                        trace("后端就绪，开始导航 iframe");
                        let url = format!("http://127.0.0.1:{port}");
                        STARTUP_STATUS.lock().unwrap_or_else(|e| e.into_inner()).url = Some(url.clone());
                        let _ = win.emit("cmv-startup-ready", url);
                    }
                    // 用户取消便携目录选择弹窗（portable_data.CANCELED_EXIT_CODE = 42）：静默退出，不误报崩溃
                    WaitOutcome::ChildExited(Some(42)) => {
                        trace("用户取消了便携目录选择，桌面壳正常退出");
                        EXITING.store(true, Ordering::Release);
                        handle.exit(0);
                        return;
                    }
                    // P1-3：后端起来了又立刻死（bind 失败 / 缺运行库 / 被杀软拦）——
                    // 立刻报，并把退出码与日志位置写清楚，不再白等满 60 秒。
                    WaitOutcome::ChildExited(code) => {
                        report_splash_error(
                            &win,
                            &format!(
                                "后端进程启动后立即退出（退出码 {}），端口 {port} 未就绪。\
                                 详细原因见 %LOCALAPPDATA%\\ComfyMediaViewer\\logs\\cmv.log（便携模式下见 cmv-data\\logs\\cmv.log）",
                                code.map(|c| c.to_string()).unwrap_or_else(|| "未知".into())
                            ),
                        );
                        return;
                    }
                    WaitOutcome::Timeout => {
                        if let Some(mut child) = state.0.lock().unwrap_or_else(|e| e.into_inner()).take() {
                            stop_backend(&mut child);
                        }
                        if EXITING.load(Ordering::Acquire) {
                            return;
                        }
                        report_splash_error(
                            &win,
                            &format!("后端在 {BACKEND_TIMEOUT} 秒内未就绪（端口 {port}）"),
                        );
                        return;
                    }
                }

                let mut child_dead = false;
                let mut outage = BackendOutage::default();
                while !EXITING.load(Ordering::Acquire) {
                    if !child_dead {
                        let mut guard = state.0.lock().unwrap_or_else(|e| e.into_inner());
                        let Some(child) = guard.as_mut() else { return };
                        match child.try_wait() {
                            Ok(None) => {}
                            result => {
                                child_dead = true;
                                append_shell_log(&format!("[backend-exit] pid={} {result:?}", child.id()));
                            }
                        }
                    }
                    if child_dead {
                        let was_unavailable = outage.since.is_some();
                        let available = probe_backend_identity(port);
                        match outage.observe(Instant::now(), available) {
                            Some(true) => notify_backend_down(&win, port),
                            Some(false) => {
                                let _ = win.eval("document.getElementById('backendDownBanner')?.remove()");
                            }
                            None => {}
                        }
                        if available && was_unavailable {
                            append_shell_log(&format!("[backend-monitor] 端口 {port} 已恢复"));
                        }
                    }
                    std::thread::sleep(Duration::from_millis(outage.poll_interval_ms()));
                }
            });
            Ok(())
        })
        .build(tauri::generate_context!())
        .unwrap_or_else(|error| {
            append_shell_log(&format!("[build-error] {error}"));
            native_startup_error(&format!("无法创建桌面窗口：{error}"));
            std::process::exit(1);
        })
        .run(|app, event| {
            match &event {
                RunEvent::ExitRequested { code, .. } => append_shell_log(&format!("[exit-requested] code={code:?}")),
                RunEvent::WindowEvent { label, event: tauri::WindowEvent::CloseRequested { .. }, .. } =>
                    append_shell_log(&format!("[window-close-requested] {label}")),
                RunEvent::WindowEvent { label, event: tauri::WindowEvent::Destroyed, .. } =>
                    append_shell_log(&format!("[window-destroyed] {label}")),
                _ => {},
            }
            if let RunEvent::Exit = event {
                EXITING.store(true, Ordering::Release);
                append_shell_log("[exit] 桌面事件循环退出，开始清理后端");
                let state = app.state::<BackendProc>();
                let child = state.0.lock().unwrap_or_else(|e| e.into_inner()).take();
                if let Some(mut child) = child {
                    stop_backend(&mut child);
                }
                kill_backend_by_port();
            }
        });
}


#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn portable_choice_wait_ends_when_dialog_handle_closes() {
        #[link(name = "kernel32")]
        extern "system" {
            fn CreateEventW(attrs: *mut std::ffi::c_void, manual: i32, signaled: i32,
                            name: *const u16) -> win32::Handle;
        }
        let name: Vec<u16> = portable_prompt_name().encode_utf16().chain(Some(0)).collect();
        assert!(!portable_prompt_open(&name));
        let event = unsafe { CreateEventW(std::ptr::null_mut(), 1, 1, name.as_ptr()) };
        assert!(!event.is_null());
        assert!(portable_prompt_open(&name));
        unsafe { win32::CloseHandle(event) };
        assert!(!portable_prompt_open(&name));
    }

    #[test]
    fn startup_probe_preserves_existing_files() {
        let root = std::env::temp_dir().join(format!("cmv_probe_{}", new_token().unwrap()));
        std::fs::create_dir_all(&root).unwrap();
        let existing = root.join("existing.txt");
        std::fs::write(&existing, b"keep").unwrap();
        probe_startup_directory(&root).unwrap();
        assert_eq!(std::fs::read(&existing).unwrap(), b"keep");
        assert_eq!(std::fs::read_dir(&root).unwrap().count(), 1);
        std::fs::remove_file(existing).unwrap();
        std::fs::remove_dir(root).unwrap();
    }

    #[test]
    fn startup_probe_reports_unwritable_destination() {
        let file = std::env::temp_dir().join(format!("cmv_probe_file_{}", new_token().unwrap()));
        std::fs::write(&file, b"keep").unwrap();
        assert!(probe_startup_directory(&file).is_err());
        assert_eq!(std::fs::read(&file).unwrap(), b"keep");
        std::fs::remove_file(file).unwrap();
    }

    #[test]
    fn missing_needs_write() {
        assert!(!backend_is_current(None, b"abcd"));
    }

    #[test]
    fn identical_skips() {
        assert!(backend_is_current(Some(b"abcd"), b"abcd"));
    }

    /// 这条就是修掉的那个坑：长度一样、内容不同。
    /// 旧判据（比长度）会把它判成「已是最新」，于是永远不更新。
    #[test]
    fn same_len_different_content_needs_write() {
        assert!(!backend_is_current(Some(b"abcd"), b"abce"));
    }

    /// ε-10 / 7-7：端口全忙必须返回 None（旧实现回退 PORT_START = 明知被占还用）。
    #[test]
    fn pick_port_returns_none_when_all_busy() {
        // 占住整条探测链上**当前空闲**的端口；bind 失败的端口说明已被系统真实服务
        // 占用（本机 8765..8814 区间不一定干净）—— 那个端口本来就不空闲，
        // 跳过即可。这里绝不能 unwrap：测试断言的是 pick_port 的行为，不是机器干净。
        let listeners: Vec<TcpListener> = (0..PORT_TRIES)
            .filter_map(|i| TcpListener::bind(("127.0.0.1", PORT_START + i)).ok())
            .collect();
        assert!(pick_port().is_none());
        drop(listeners);
    }

    /// ε-10 / 7-7：没有监听者的端口身份探测必须为假。
    #[test]
    fn probe_fails_on_dead_port() {
        // 找一个当前空闲端口（bind 探测后立即 drop）
        let l = TcpListener::bind(("127.0.0.1", 0)).unwrap();
        let p = l.local_addr().unwrap().port();
        drop(l);
        assert!(!probe_backend_identity(p));
    }

    fn check_response(response: &str, token: &str, nonce: &str, body: bool) -> Option<Vec<u8>> {
        let mut cursor = std::io::Cursor::new(response.as_bytes());
        read_probe_response(|buf| {
            let take = buf.len().min(13);
            cursor.read(&mut buf[..take])
        }, token, nonce, body)
    }

    #[test]
    fn probe_identity_matches_server_header() {
        let header = "HTTP/1.1 200 OK\r\nsErVeR: MediaViewer/2.12.7 Python/3.12\r\n\r\n";
        assert!(check_response(header, "", "", false).is_some());
        for invalid in [
            "HTTP/1.1 403 Forbidden\r\nServer: MediaViewer/2.12.7\r\n\r\n",
            "HTTP/1.1 200 OK\r\nX-Server: MediaViewer/2.12.7\r\n\r\n",
            "HTTP/1.1 200 OK\r\nServer: MediaViewer/2.12.7\r\n",
        ] {
            assert!(check_response(invalid, "", "", false).is_none());
        }
    }

    #[test]
    fn probe_requires_matching_hmac_in_headers() {
        let nonce = new_token().unwrap();
        assert_eq!(nonce.len(), 32);
        let expected = shell_proof("token", &nonce).unwrap();
        let head = "HTTP/1.0 200 OK\r\nServer: MediaViewer/2.13.10\r\n";
        let proof = format!("{SHELL_PROOF_HEADER}: {expected}");
        let valid = format!("{head}{proof}\r\n\r\n");
        assert!(check_response(&valid, "token", &nonce, false).is_some());
        assert!(check_response(&valid, "wrong", &nonce, false).is_none());
        for invalid in [
            format!("{head}\r\n\r\n{proof}\r\n"),
            format!("{head}{proof}extra\r\n\r\n"),
            format!("{head}\r\n"),
        ] {
            assert!(check_response(&invalid, "token", &nonce, false).is_none());
        }
    }

    #[test]
    fn pid_uses_only_a_complete_json_body() {
        let nonce = new_token().unwrap();
        let proof = shell_proof("token", &nonce).unwrap();
        let body = r#"{"nested":{"pid":17},"pid":4321}"#;
        let head = format!(
            "HTTP/1.0 200 OK\r\nServer: MediaViewer/2.13.10\r\n{SHELL_PROOF_HEADER}: {proof}\r\nContent-Length: {}\r\n\r\n",
            body.len()
        );
        let valid = check_response(&format!("{head}{body}"), "token", &nonce, true).unwrap();
        assert_eq!(backend_pid_from_body(&valid), Some(4321));
        assert!(check_response(&head, "token", &nonce, true).is_none());
        assert_eq!(backend_pid_from_body(br#"{"nested":{"pid":17}}"#), None);
        assert_eq!(backend_pid_from_body(br#"{"pid":4321}extra"#), None);
    }

    #[test]
    fn monitor_waits_for_handoff_and_clears_a_reported_outage() {
        let mut outage = BackendOutage::default();
        let start = Instant::now();
        assert_eq!(outage.observe(start, false), None);
        assert_eq!(outage.poll_interval_ms(), 250);
        assert_eq!(outage.observe(start + Duration::from_secs(24), true), None);
        let second_outage = start + Duration::from_secs(30);
        assert_eq!(outage.observe(second_outage, false), None);
        assert_eq!(outage.observe(second_outage + BACKEND_RECOVERY_GRACE, false), Some(true));
        assert_eq!(outage.poll_interval_ms(), MONITOR_POLL_MS);
        assert_eq!(outage.observe(second_outage + Duration::from_secs(27), false), None);
        assert_eq!(outage.observe(second_outage + Duration::from_secs(29), true), Some(false));
        assert_eq!(outage.observe(second_outage + Duration::from_secs(30), true), None);
    }

    #[test]
    fn a_suspended_process_runs_after_job_attachment_and_resume() {
        let mut child = Command::new(taskkill_path().with_file_name("cmd.exe"))
            .args(["/d", "/c", "exit", "23"])
            .creation_flags(CREATE_NO_WINDOW | CREATE_SUSPENDED)
            .spawn().unwrap();
        let suspended = matches!(child.try_wait(), Ok(None));
        let started = attach_backend_to_job(&child).and_then(|()| resume_backend(&child));
        let deadline = Instant::now() + Duration::from_secs(3);
        let mut exit_code = None;
        if started.is_ok() {
            while Instant::now() < deadline {
                if let Ok(Some(status)) = child.try_wait() {
                    exit_code = status.code();
                    break;
                }
                std::thread::sleep(Duration::from_millis(10));
            }
        }
        if exit_code.is_none() {
            let _ = child.kill();
            let _ = child.wait();
        }
        assert!(suspended);
        started.unwrap();
        assert_eq!(exit_code, Some(23));
    }

    #[test]
    fn shell_hmac_matches_reference_vector() {
        assert_eq!(
            shell_proof("key", "The quick brown fox jumps over the lazy dog").as_deref(),
            Some("f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8"),
        );
    }

    /// P2-4：错误文案里的换行 / U+2028 必须被转义，否则 `win.eval` 里是语法错误，
    /// 启动失败提示会静默丢失（用户只看到遮罩一直转）。
    #[test]
    fn js_escape_handles_newlines() {
        let s = js_single_quoted("a\nb\r'c'\\d\u{2028}e");
        assert!(!s.contains('\n') && !s.contains('\r'));
        assert!(!s.contains('\u{2028}'));
        assert_eq!(s, "a\\nb\\r\\'c\\'\\\\d\\u2028e");
    }

    /// P1-1：Job Object 建得出来，且 `SetInformationJobObject` 认我们的结构体尺寸
    /// （cbJobObjectInformationLength 不对时该 API 直接失败）。
    #[test]
    fn kill_on_close_job_is_created() {
        let job = create_kill_on_close_job().expect("Job Object 创建失败");
        unsafe {
            let _ = win32::CloseHandle(job as win32::Handle);
        }
    }

    /// P2-1：杀进程前的归属校验依赖 `process_image` —— 至少要对**当前进程**查得出
    /// 自己的 exe，且路径比较不吃大小写。
    #[test]
    fn process_image_matches_self() {
        let me = process_image(std::process::id()).expect("查不到自身映像路径");
        let exe = std::env::current_exe().unwrap();
        assert!(same_path(&me, &exe), "me={} exe={}", me.display(), exe.display());
    }

    // ---------- X6：路径身份判定（2026-10-28） ----------
    // 这组用例守的是「别把同一个文件判成两个」：漏判的后果是孤儿后端占着 exe、
    // 换版时报「部署后端失败」，用户只看到「双击没反应」。

    /// 纯词法折叠：大小写 / 分隔符 / `\\?\` 前缀 / `.` `..` / 末尾分隔符。
    #[test]
    fn norm_path_text_folds_common_spellings() {
        assert_eq!(norm_path_text(r"C:\Users\X\App.exe"), r"c:\users\x\app.exe");
        assert_eq!(norm_path_text(r"C:/Users/X/App.exe"), r"c:\users\x\app.exe");
        assert_eq!(norm_path_text(r"C:\Users\X\App.exe\\"), r"c:\users\x\app.exe");
        assert_eq!(norm_path_text(r"C:\Users\X\.\App.exe"), r"c:\users\x\app.exe");
        assert_eq!(norm_path_text(r"C:\Users\Y\..\X\App.exe"), r"c:\users\x\app.exe");
        assert_eq!(norm_path_text(r"\\?\C:\Users\X\App.exe"), r"c:\users\x\app.exe");
        assert_eq!(norm_path_text(r"\\?\UNC\srv\share\App.exe"), r"\\srv\share\app.exe");
        // 卷根不能被削成 `c:`
        assert_eq!(norm_path_text(r"C:\"), r"c:\");
        // 相对路径的 `..` 要保留（否则 `a\..\..\b` 会被折成 `b`）
        assert_eq!(norm_path_text(r"a\..\..\b"), r"..\b");
    }

    /// 两个路径**都不存在**时 canonicalize 必失败 ⇒ 走词法兜底，仍要判对。
    /// （真实场景：旧后端已被换掉，`want` 是个已删除的路径。）
    #[test]
    fn same_path_lexical_fallback_on_missing_paths() {
        let a = Path::new(r"C:\cmv-not-exist-7f3a\backend\ComfyMediaViewer.exe");
        assert!(same_path(a, Path::new(r"c:/cmv-not-exist-7f3a/BACKEND/ComfyMediaViewer.exe")));
        assert!(same_path(a, Path::new(r"\\?\C:\cmv-not-exist-7f3a\backend\ComfyMediaViewer.exe")));
        assert!(same_path(a, Path::new(r"C:\cmv-not-exist-7f3a\other\..\backend\ComfyMediaViewer.exe")));
        assert!(!same_path(a, Path::new(r"C:\cmv-not-exist-7f3a\backend\Other.exe")));
        // 只有前缀相似：不能被「去掉 \\?\ 后前缀匹配」骗过去
        assert!(!same_path(a, Path::new(r"C:\cmv-not-exist-7f3a\backend\ComfyMediaViewer.exe.bak")));
    }

    struct PathFixture(PathBuf);

    impl PathFixture {
        fn new(suffix: &str) -> Self {
            let root = std::env::temp_dir().join(format!(
                "cmv_sp_{}_{}_{}", std::process::id(), suffix, new_token().unwrap()
            ));
            std::fs::create_dir(&root).unwrap();
            Self(root)
        }
    }

    impl Drop for PathFixture {
        fn drop(&mut self) {
            let _ = std::fs::remove_dir(self.0.join("link"));
            let _ = std::fs::remove_dir_all(&self.0);
        }
    }

    /// 真文件：`..` 写法与大小写写法都要判成同一个。
    #[test]
    fn same_path_real_file_with_dot_segments() {
        let fixture = PathFixture::new("a");
        let root = &fixture.0;
        let sub = root.join("sub");
        std::fs::create_dir_all(&sub).unwrap();
        let f = root.join("app.exe");
        std::fs::write(&f, b"x").unwrap();
        let dotted = sub.join("..").join("app.exe");
        assert!(same_path(&f, &dotted), "f={} dotted={}", f.display(), dotted.display());
        let upper = root.join("APP.EXE");
        assert!(same_path(&f, &upper));
        let other = root.join("other.exe");
        assert!(!same_path(&f, &other));
    }

    /// junction：两条字符串不同、文件是同一个 —— 这正是修复前会漏杀的形态。
    /// `mklink /J` 不需要管理员权限；万一环境不支持就跳过（打印原因，不算失败）。
    #[test]
    fn same_path_resolves_junction() {
        let fixture = PathFixture::new("j");
        let root = &fixture.0;
        let real = root.join("real");
        std::fs::create_dir_all(&real).unwrap();
        let f = real.join("app.exe");
        std::fs::write(&f, b"x").unwrap();
        let link = root.join("link");
        let out = std::process::Command::new("cmd")
            .args(["/C", "mklink", "/J"])
            .arg(&link)
            .arg(&real)
            .creation_flags(CREATE_NO_WINDOW)
            .output();
        let ok = matches!(&out, Ok(o) if o.status.success());
        if !ok {
            eprintln!("[skip] 本机不支持 mklink /J，跳过 junction 用例：{:?}", out.map(|o| o.status));
            return;
        }
        let via_link = link.join("app.exe");
        assert!(same_path(&via_link, &f),
                "link={} real={}", via_link.display(), f.display());
        // 词法上它们显然不同：证明判据不是靠字符串
        assert_ne!(norm_path_text(&via_link.to_string_lossy()),
                   norm_path_text(&f.to_string_lossy()));
    }

    #[test]
    fn norm_path_text_handles_lowercase_unc_and_drive_root_parent() {
        assert_eq!(norm_path_text(r"\\?\unc\Srv\Share\App.exe"), r"\\srv\share\app.exe");
        assert_eq!(norm_path_text(r"\\?\Unc\Srv\Share\Dir\..\App.exe"), r"\\srv\share\app.exe");
        assert_eq!(norm_path_text(r"C:\..\Windows\App.exe"), r"c:\windows\app.exe");
        assert_eq!(norm_path_text(r"C:\..\..\"), r"c:\");
    }

    #[test]
    fn replace_file_atomic_overwrites_existing_target() {
        let fixture = PathFixture::new("atomic");
        let root = &fixture.0;
        let dst = root.join("backend.exe");
        let src = root.join("backend.exe.tmp");
        std::fs::write(&dst, b"old-binary").unwrap();
        std::fs::write(&src, b"new-binary-v2").unwrap();
        replace_file_atomic(&src, &dst).unwrap();
        assert_eq!(std::fs::read(&dst).unwrap(), b"new-binary-v2");
        assert!(!src.exists());
    }

    #[test]
    fn stamp_matches_tracks_size_and_mtime() {
        let fixture = PathFixture::new("stamp");
        let root = &fixture.0;
        let target = root.join("dummy.exe");
        let stamp = root.join(".backend.stamp");
        std::fs::write(&target, BACKEND_BYTES).unwrap();
        assert!(!stamp_matches(&target, &stamp));
        write_stamp(&target, &stamp);
        if EMBEDDED_STAMP.is_empty() {
            assert!(!stamp_matches(&target, &stamp));
        } else {
            assert!(stamp_matches(&target, &stamp));
            std::fs::write(&target, b"different-len").unwrap();
            assert!(!stamp_matches(&target, &stamp));
        }
    }
}
