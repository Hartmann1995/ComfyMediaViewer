use std::io::Read;
use std::path::Path;

fn fnv1a_128(path: &Path) -> Option<(u64, u128)> {
    let mut f = std::fs::File::open(path).ok()?;
    let mut buf = [0u8; 65536];
    let mut len = 0u64;
    let mut h: u128 = 0x6c62272e07bb014262b821756295c58d;
    const PRIME: u128 = 0x0000000001000000000000000000013b;
    loop {
        let n = f.read(&mut buf).ok()?;
        if n == 0 {
            break;
        }
        len += n as u64;
        for &b in &buf[..n] {
            h ^= b as u128;
            h = h.wrapping_mul(PRIME);
        }
    }
    Some((len, h))
}

fn main() {
    let sidecar = Path::new("binaries/ComfyMediaViewer-x86_64-pc-windows-msvc.exe");
    println!("cargo:rerun-if-changed={}", sidecar.display());
    if let Some((len, hash)) = fnv1a_128(sidecar) {
        println!("cargo:rustc-env=CMV_BACKEND_STAMP={len}:{hash:032x}");
    } else {
        println!("cargo:rustc-env=CMV_BACKEND_STAMP=");
    }
    tauri_build::build()
}
