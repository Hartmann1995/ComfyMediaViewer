# ComfyMediaViewer 更新日志

> 版本规则（2026-09-07 起生效）：**功能性更新 +0.1**（V1.2 → V1.3）；**BUG 修复 +0.0.1**（V1.2 → V1.2.1）；同一版本内既有新功能又有修复时，按功能版本号计；用户独立指定版本号时以指定为准。

---

> ## 🔧 未发版 · 修复 · 详情栏 LoRA 按段分组（2026-12-04）

> **本批内容**（只改源码、未打包；下次发版统一升 `APP_VERSION`）：
>
> | # | 类型 | 内容 | 验证 |
> |---|---|---|---|
> | 1 | 界面 | 多段图的 LoRA **按采样段分组**（第 1 段 / 第 2 段 / 未标注段），**经典 / 暗房两套皮肤都生效**，不再平铺成一栏 | 自建两段夹具**双皮肤 35/35**；单段图 10/10 用例与旧实现**逐字节相同** |
> | 2 | 界面 | 暗房皮肤「采样链路」与「N 段」计数之间补 6px 间距 | 实测间距 **0 → 6px**、下边距 3 → 6px |
> | 3 | 解析 | `parsed.models[i]` 新增 `loras`（该段 model 链上读到的加载器）；`PARSER_VER` **29 → 30** | `meta_stages` / `meta_models` / `models_ui` / `prompt_lora*` / `skin_switch` / `btier_ui` 共 8 门全绿 |

> **① LoRA 为什么以前分不开**：`parsed.loras` 是**一张平表** —— 主采样器那条链读一遍，
> 再把其余各段的链补进去（2026-11-24 的跨段补齐）。这解决了「第二段的 LoRA 全丢」，
> 但 10 条 LoRA 混在一栏里，仍然看不出哪条属于第一段。二采图（MOSS 起稿 → Krea 收尾）
> 恰恰最需要看清这一层：第二段往往换的是**另一整套** LoRA。
> 现在给每段补一份 `models[i].loras`，界面按段分三组显示；提示词 `<lora:…>` 标签与
> WeiLin 槽位表不挂在任何 model 链上，归到「未标注段」—— 宁可单列一组，也不假装能归段。
> 平表 `parsed.loras` **一个字节都没动**：索引 / 搜索 / 导出 / 单段卡仍然吃它。
>
> **两套皮肤都得改，因为详情栏是两条独立管线**：暗房走 `renderMetaDarkroom → metaLoras`，
> 经典走 `renderMetaClassic → legacyMetaLoras`（190e86f 的冻结副本）。第一版只改了暗房，
> 经典皮肤下 10 条 LoRA 仍然混在一栏 —— 同一份数据两副样子。现在把「解析 + 归段 + 未标注段
> 兜底」抽成两版共用的 `loraSplit()`，各自只管行内 HTML（经典用纯文本权重、暗房用刻度徽章）。
> 经典层是冻结副本，这次动的不是「样子」而是**信息缺失**（CSS 补不出归属关系），所以只做
> 结构性最小增补，并在 `viewer.css` 补了 `.lorabox-byseg` 的基础版式；单段图不产生任何新节点。

> **② 那 6px 是怎么丢的**：不是新皮肤没写。覆盖层里 `.st-flow>.lh` 本来就有
> `display:flex; gap:8px`，但生成器会给「新皮肤删掉的 `.sgtab>.lh`」补一条**全属性
> `revert`**（display / gap / margin-bottom 全量），两者**特异性相同**（1 id + 2 class）
> 而 revert 排在后面 ⇒ 新皮肤那条被整条抹掉：`display` 回到 `block`、`gap` 回到 `0`，
> 标题与计数首尾相接，界面上读作「采样链路2 段」。修法是把选择器升一格
> （`.sgtab.st-flow`）压过 revert，并按状态补丁逐条收口 —— 没有去重排生成器的
> 通用输出顺序（那会动到 2000 多行产物的先后，风险远大于收益）。

> **③ 为什么要动 `PARSER_VER`**：老索引里的 `parsed` 没有 `models[i].loras`，
> 不升版就不会重建 —— 已入库的图仍按平表显示，用户会以为「改了一点效果都没有」。
> 代价是升级后首次启动会重扫一遍图库。

---

> ## 🎨 V2.13.9 · 经典皮肤回归 + 界面打磨（2026-12-04 · 修复版）

> **本版发什么**：V2.13.8（12-01 打包）之后累计的**四批「只改源码 · 未打包」**改动，
> 加一轮真机验收反馈的修复。核心是一句话：**新界面不再强制替换 —— 经典皮肤回到默认，
> 「暗房工作台」降为可选主题**，并把验收里暴露的排版 / 几何问题逐条修掉。
> `APP_VERSION` 2.13.8 → **2.13.9**（用户指定按修复号发，未按「功能 +0.1」计）。

> | # | 类型 | 内容 | 门禁 |
> |---|---|---|---|
> | 1 | 界面 | B 档视觉优化：毛玻璃浮层令牌、5 套过 WCAG AA 强调色、一体式胶囊搜索条、自绘 select 箭头、卡片 / 目录卡 / 大图检视器精修 | 双主题 × 5 色 / 3 视口 × 3 字号；test_cmv_* 26/26 |
> | 2 | 皮肤 | 暗房工作台从「直接替换」改为**可选皮肤**：经典层 12 个 CSS 与 V2.13.8 逐字节一致，新皮肤作覆盖层挂在 `html[data-skin="darkroom"]` | skin_switch 30/30 |
> | 3 | 隐私 | 剪贴板被其它程序占用时给出**可定位**的原因（占用者进程 pid），重试窗口 0.6s → 1.2s | 剪贴板体检 + lb_copyfile 29/0 |
> | 4 | 界面 | 真机验收修复五项：文件夹卡文字溢出 / 暗房详情栏三处 / 侧栏把手统一 / 把手压「视图」/ 生成参数标签网格 | sidebar_fold 22/22 · ui_b2_tgl 96/0 等 13 门 |
> | 5 | 界面 | 收口两项遗留：多段采样卡并入同一套标签网格；侧栏收放途中卡片末端跳 65px | 逐帧轨迹 + 7 门 |
> | 6 | 门禁 | `justified_20261104` 的 S2 由固定 3.2s 改轮询（既有 flaky，干净基线 3 次红 2 次） | 改后 3 连绿 |

> ### B. 暗房工作台变成可选皮肤（2026-12-03）

> **为什么改**：V2.13.8 把新界面直接替换了老界面，而用户的反馈是「经典版用惯了」。
> 现在默认 `classic`，暗房挂在 `html[data-skin="darkroom"]` 覆盖层下 —— **一条规则都不命中经典层**。

> - `css/skin-darkroom.css` 由 `dev/gen_skin_darkroom.py` 做**规则级 diff 生成**：把新皮肤改动过的
>   347 条规则按皮肤作用域重新声明；对新皮肤删掉的属性写 `revert`；keyframes 同名冲突加 `dr-` 前缀。
>   **不手改产物，要改就改生成器。**
> - `js/skin.js`：同步阻塞、在样式表之前执行，只做「读 localStorage → 写 `<html data-skin>`」，
>   避免暗房皮肤先闪一帧经典版。
> - `js/viewer.js`：详情栏按皮肤分派 —— classic 走冻结的老管线（`legacy*` 前缀，不再改动），
>   darkroom 走新检视栏。
> - 设置 → 外观新增「界面风格」下拉，选择持久化在 localStorage（`mv.skin`）。

> ### C. 真机验收修复（2026-12-04）

> | 病灶 | 根因 | 修法 |
> |---|---|---|
> | 经典版「无媒体目录」文件夹卡文字被切断 | `.dc` 没有 `max-width/nowrap/ellipsis`，窄卡里比卡片还宽，被 `overflow:hidden` 从中间截断 | 补省略号 + 卡片左右各 4px 内边距；`--card-min 140px` 下 `.dc` 宽 88.5 / scrollWidth 101 |
> | 暗房详情栏提示词展不开 | 覆盖层 `#meta .mfold>.ptxt`（1-3-1）压过经典的 `.mfold.open>.ptxt`（1-3-0） | 覆盖层补 `.open/.short` 的 `max-height:none` + `mask:none`；展开高度 122.4 → 1223.1 |
> | 暗房 LoRA 表头带死箭头 | 「Civitai ↗」是 **HTML 文本**，而表头本身点不动 | 改成纯「Civitai」 |
> | 暗房采样参数折行 | `.st-mid` 是 `wrap` + `space-between`，窄面板里步数 / CFG 整体掉第二行 | 改 `nowrap`，两对间距 14px、对内 4px |
> | 侧栏把手与暗房位置不一致 | 经典层是贴侧栏右缘外侧的 20×56 竖条 | 改成面板内右上角 28×28，收起态落进左缘 8px；窄屏抽屉同步 (8,42)，并补回可见胶囊底 |
> | 收起后把手压住「视图」 | `#gridBar` 只有 `padding-left:--pad-page(16px)`，没人给把手让位 | 经典层补让位规则；≤900 抽屉模式**无条件**预留（把手 fixed 浮在左上角，不收起也压） |
> | 生成参数标签不一致、排版散 | 模型 / 采样器 / 步数是裸值，只有 CFG / Seed 带标题；`space-between` 把两块顶到两端 | 五项统一「标签 + 值」两列网格，标签列定宽 44px，步数 · CFG 并排 |
> | 多段采样卡仍是旧布局 | `metaStageFlow` 没跟着改 | 每段 = 段头（徽章 + 「第 N 段」）+ 同一套网格；实测两段各 5 字段、标签列 1332 / 1479.5 逐行对齐、零溢出 |
> | 侧栏收放途中卡片先冲再弹回 | 瀑布流宽高是内联值，重排延到 dur+60 ⇒ 内联 width 337.5→272.5、left 369.5→304.5（整片左跳 65px） | `justified` 抽出同步版 `relayoutNow()`，`navFold` 当帧重排后由 FLIP 补位移；复验全程单调、末端零跳变 |

> ### D. 剪贴板：把「打不开」变成可定位

> 用户反馈「剪贴板打不开」。排查排除了三条岔路（会话 / 窗口站错、进程被杀没释放、真被独占），
> `GetClipboardViewer()` 定位到元凶是**安全软件的剪贴板保护**（实测腾讯电脑管家 `QQPCTray.exe`）——
> 它用 `NULL` 句柄打开剪贴板，`GetOpenClipboardWindow()` 返回 0，只能靠查看器链找到它。

> - 重试 12×50ms（0.6s）→ 20×60ms（1.2s），并保留 `ERROR_ACCESS_DENIED` 错误码。
> - 失败文案按情形分流：能拿到占用者就给**进程 pid**，拿不到就说明「多半是安全软件的剪贴板保护」，
>   不再是一句含糊的「剪贴板不可用」。
> - 新增 `dev/clip_doctor.py` 体检工具（剪贴板序号 / 打开结果 / 占用者 / 查看器链首进程）。

> ### E. 验证与产物

> - 定向门禁 13 门 + 收口 7 门全绿；`--tier quick` 153 门 0 失败
>   （4 项 rc=2 为无打包 exe / 无外接图库的环境缺料）。
> - 桌面版三层重建：PyInstaller sidecar → 覆盖 `binaries` →
>   `cargo clean` + `cargo build --release --features custom-protocol`。
> - 差异窗口四格反证 + 起 sidecar 读 HTTP 核对 10 条锚点（版本四连 / 让位规则 / 网格 / 箭头已撤）。

> ### A. 图库界面 B 档视觉优化（2026-12-02，已随本版发版）

> **本批内容**（已随 V2.13.9 发版；落地时未改动 APP_VERSION，统一在发版时升）：
>
> | # | 类型 | 内容 | 验证 |
> |---|---|---|---|
> | 1 | 界面 | B 档前端视觉优化：毛玻璃浮层令牌、5 套过 WCAG AA 强调色预设、一体式胶囊搜索条与 / 提示、自绘 <select> 箭头、卡片/目录卡/批量选中与大图检视器精修 | Playwright（双主题 × 5 色、3 视口 × 3 字号、静态零阴影零模糊）+ test_cmv_* 26/26 |

> - **令牌与主题**：在 tokens.css 新增毛玻璃浮层令牌（--surface-glass / --glass-edge / --hairline / --sel-glow / --select-chev）与 5 套过 WCAG AA 对比度的强调色预设（钴蓝 / 紫罗兰 / 翡翠青 / 琥珀金 / 玫瑰粉），设置页「外观」新增强调色选择器并支持键盘方向键与 localStorage 持久化；亮色主题同步清理对毛玻璃浮层的实底覆盖，并保持对比页与视频条固定深色且联动强调色。
> - **交互与布局**：全站 <select> 统一自绘细线箭头并同步重算分类下拉宽度（mvFitCatSelect）；搜索条 #qbox 升级为一体式胶囊并附 / 快捷键提示（聚焦或输入后隐藏，窄屏隐藏 #qmode 不留孤线）；#batchBar / #catMenu / #rootMenu / #vidBar / Toast 与弹窗遮罩启用毛玻璃与轻量入场动效，菜单贴边定位改用 offsetWidth/offsetHeight 避免缩放帧偏差；batch.js 哨兵补齐 S.view.length 守卫。
> - **卡片与大图**：恪守 .card 静态 box-shadow: var(--sh-0) 与卡片内零 backdrop-filter；悬停与批量选中改为光学边与外光晕（去掉 inset 100px 发蒙框）；目录卡在网格视图带圆晕图标、列表视图保持 48px 紧凑行；大图详情长提示词折叠带底部渐隐遮罩、翻页按钮与胶片条选中态升级。

---

> ## 🚀 V2.13.8 · 回传带得过去（2026-12-01 · 修复版）

> **本版发什么**：来自协作者 PR #2（`dev/v2.14.0`，7 个提交，2026-12-01 合并）的模板回填链路重构，
> 加两处我方补的修复。核心是一句话：**「回传工作流」以前会静默丢掉大部分采样参数，现在真的写得回去。**
> `APP_VERSION` 2.13.7 → **2.13.8**（本条按用户指定，未按「功能 +0.1」计）。
>
> | # | 类型 | 内容 | 门禁 |
> |---|---|---|---|
> | 1 | 回填 | 采样参数被上游连线提供时，追到值节点去写（原先一律跳过） | 真实库 997 例：修正 161 / 回归 0 |
> | 2 | 回填 | `KSampler Config` 这类配置节点不再被当成第二个采样阶段 | 58 模板：歧义 3 → 1 |
> | 3 | 回填 | 参数按依赖顺序应用，尺寸不再被后一步覆盖 | `test_cmv_templates` 13/13 |
> | 4 | 解析 | 保存链经过色彩匹配节点时「出图尺寸」丢失 | 全库 A/B：228 例 → 0 |
> | 5 | 解析 | MiniMax 的 `av_latent` 采样器漏判，段数少算 | 3 模板回基线 |
> | 6 | 解析 | 多段模板第 2、3 段没有尺寸（补全 9 例） | `meta_stages` 20/0/1 |
> | 7 | 删除 | 回收站索引损坏不再当空表覆盖、还原改锁外重读 | `test_cmv_trash` 13/13 |
> | 8 | 门禁 | 解析回填 66 条全绿（A08b/A09 迁成行为断言） | `p1fix_parsetpl` 66/0 |

> ### 一、回传工作流：参数写在错的地方，等于没写

> ComfyUI 里**连线优先于 widget**。采样节点上的 seed / steps / cfg 一旦被连线，写它的
> `widgets_values` 不生效 —— 真正决定出图的是上游那个「值节点」（`Seed (rgthree)`、
> `easy seed`、`PrimitiveInt`…）。V2.13.7 只是把这类字段**跳过**并回执「模板已通过连线提供该参数」：
> 回执诚实了，但参数一项都没带过去，用户看到的是「回传成功 + 出图 seed 没变」。
>
> 现在沿 link 追到真正持有该值的节点去写：
>
> | 上游节点 | 处理 |
> |---|---|
> | `Seed (rgthree)` / `easy seed` / `PrimitiveInt` / `PrimitiveFloat` / `CR Seed` / `SeedNode` / `PrimitiveNode` | 写它的 `widgets_values[0]` |
> | `Reroute` | 视觉中转，穿透继续追（上限 8 跳） |
> | 表达式（`ComfyMathExpression`）、开关（`ComfySwitchNode` / `easy IndexSwitch`）、rgthree 变量、`CR String To Combo` | 值在运行时才算出来，没有可写落点 —— 按类型给具体原因，不再统一说「已通过连线提供」 |
>
> 多段模板共用同一个值节点时**先收集再统一落地**：数值一致才写，不一致则**两段都不写**。
> 只写前一段会得到「第 1 段是本图参数、第 2 段还是模板值」的半对半错结果，比整组不写更难发现。
>
> **取证口径（重要）**：不能用回执里的 `applied` 判断效果 —— 旧代码也会照写被连线压住的 widget，
> 回执照样说「已写入」。必须按「连线优先」解析**最终生效值**再比。
>
> | 指标 | 改前 | 改后 |
> |---|---|---|
> | 真实生效值命中（58 模板 × 7 夹具 × 采样字段） | 645 / 997 | **806 / 997** |
> | 隔离本次改动的净效应 | — | **修正 161，回归 0** |
> | 单段模板「采样参数全带过去」 | 30 / 58 | **50 / 58** |
>
> 仍带不过去的 8 个模板（回执逐条说明）：rgthree 变量 32 处、开关 24 处、表达式 7 处、
> 字符串转换 6 处、共用节点数值冲突 2 处。变量节点要追 `SetNode`，会波及所有引用该变量的节点，本版不做。

> ### 二、`KSampler Config` 被当成第二个采样阶段

> rgthree 的 `KSampler Config` 名字里含 sampler，被判成第二个采样阶段；它和真正的
> `KSamplerAdvanced` 在拓扑上并列 ⇒ 顺序被判不唯一 ⇒ **整组采样参数按歧义拒写**。
> 实测 `Anima盘丝洞.json`：Seed / 步数 / CFG / 采样器 / 调度器 5 项一项没写，只回一句
> 「无法确定对应关系的采样分支」。
>
> 判据里排除 `config` / `settings` / `params`。这类节点输出的是 STEPS / CFG / SAMPLER 这些标量，
> 不产 LATENT，本就不该参与阶段排序。58 个真实模板里只有这 1 个回执变化，其余 57 个一字未动。
> 剩下 4 个「顺序不唯一」的都是真多分支（`z-photo` 7 个采样器、`肥宅居` 4 个等），拒写合理。

> ### 三、出图尺寸在色彩匹配节点后消失

> 尺寸改成「从保存节点反向回溯」之后，`_pixel_input_ref()` 认识的主图端口只有 `image` / `images`。
> 而 `ColorMatchV2` / `easy imageColorMatch` 的主图端口叫 **`image_target`** ⇒ 回溯在色彩匹配这一脚断掉
> ⇒ 成品尺寸算不出来。全库 12,258 张里 **233 张** `Krea2-2ST-*` 100% 命中，228 张实际丢值
> （前端「出图尺寸」那一行右半截消失）。现在候选端口加上 `image_target` 并排在 `image` 之前 ——
> 排前面是为了跟「被匹配的那张图」，不是跟参考图。
>
> 顺带一处**改进**（不要改回去）：`Krea2-20260716*` 等 9 例，第 2、3 段原先没有 w/h，本版补上了
> `1280×720` / `1920×1080`（核对过工作流：`EmptyLatent 1280×720` → `LatentUpscaleBy 1.5` → `1920×1080`）。

> ### 四、MiniMax 的 `av_latent` 采样器漏判

> 采样器判据原先写死端口名 `latent_image` / `latent`，MiniMax 系节点用的是 `av_latent`
> ⇒ `MiniMax H3全能参考工作流` 采样器 2 → 1、`【MINIMAX-H3】八月最强文戏` 3 → 2，段数少算一段、
> 归因文案也不对。改成「任一输入名含 `latent`」后回到基线。
> 同时确认 `SamplerEulerAncestral`（只是采样器选择对象）与 rgthree `KSampler Config` 的排除是对的。

> ### 五、回收站加固

> | 项 | 改动 |
> |---|---|
> | 索引损坏 | 不再当空表覆盖（会丢掉全部登记），保留原索引并报错 |
> | 还原 | 改成锁外移动 + 索引重读，避免长时间占用数据锁 |
> | 跨卷只读副本 | 清理失败时先去掉只读位再删 |
> | 失败回滚 | 任一环节失败，已移动的文件原地退回并如实回执 |
>
> 新增 6 条单测：索引损坏、并发还原、回滚、只读副本等，合计 `test_cmv_trash` **13/13**。

> ### 六、索引重建

> `PARSER_VER` **28 → 29**（采样依赖顺序、静音节点、高级采样区间变更）。
> 升级后**首次启动会重扫全库**：本机 12,244 张约 **21 秒**，界面显示「正在建立索引」。
> 这是预期行为，不是卡死；退回 2.13.7 会再扫一次（版本号不匹配），索引与收藏不会丢。

> **发版 · 产物与取证（2026-12-01）**：
>
> | 项 | 值 |
> |---|---|
> | 桌面版 | `dist-desktop\ComfyMediaViewer Desktop V2.13.8.exe` · **51,741,184 B** · md5 `2a57097971c08ca9d2c2ae09fc6cc513` |
> | 内嵌 sidecar | 43,697,910 B · md5 `0d7c809f1b8071df742fd9bd9f60d598` |
> | 说明书 | `dist\ComfyMediaViewer V2.13.8使用说明.docx` · 112,543 B（md 为唯一内容源，`build_manual.py` 整体生成；34 表） |
> | 介绍页 | `ComfyMediaViewer V2.13.8 介绍.html` · 33,790 B（旧版移 `backup\intro-v2137\`） |
> | 打包脚本 | `dev\pack_v2138_desktop.py`（`--build` 走全流程；`--verify` 只复跑取证） |
> | GitHub Release | [`v2.13.8`](https://github.com/Hartmann1995/ComfyMediaViewer/releases/tag/v2.13.8) · 2026-12-01 22:52 UTC+8 · 附件 `ComfyMediaViewer-Desktop-V2.13.8.exe` + `ComfyMediaViewer-V2.13.8-Manual.docx` |
>
> **体积**：桌面版 51,732,480 → **51,741,184 B**（+8,704 B）；sidecar 43,689,436 → **43,697,910 B**（+8,474 B）。
> 增量来自新逻辑（连线追源、结构校验）与其测试，属于净增，没有回退瘦身成果。
>
> **四格反证**（首个差异偏移 `at=264`，取 512 B 窗口）：新窗口@新壳 = 6,043,201、旧窗口@新壳 = **-1**、
> 新窗口@旧壳 = -1、旧窗口@旧壳 = 6,043,209。这次四格全部有效（旧壳就是 V2.13.7 正式包，内嵌的正是本轮基线），
> 后两格从「不作判据」升级为直接判据。
>
> **时间线自检 PASS**：进包源码 mtime 全部早于新壳（无「先打包后改码」窗口）。
>
> **运行期取证**（起 sidecar，不开窗口，隔离 `LOCALAPPDATA` + 临时 root）：`Server: MediaViewer/2.13.8`、
> `<title>` V2.13.8、`/css/tokens.css` 含 `--ovl-tx-soft`、`/css/gallery.css` 含 `pointer:coarse`、
> `/css/peek.css` 含 `.86`、**`/api/templates` 200 且列出 58 个模板**（这一条走的是本版新收紧的
> `_template_nodes` 与采样器新判据）、`/api/trash` 返回 200。
>
> **Release 附件校验**：两个 download URL 走 Range 请求回读（HTTP 206），`Content-Range` 总字节与本地一致
> （`0-1023/51741184` / `0-1023/112543`），文件头 `4d5a9000`（MZ）与 `504b0304`（zip）正确；
> 页面渲染含两个附件名、md5 与 `Latest` 标记。
>
> **坑（API 上传，本次新踩）**：上传附件必须走 `uploads.github.com/repos/.../releases/<id>/assets?name=…`，
> 用 `api.github.com` 同一路径会返回 **404 Not Found**（不是 403，容易被误判成权限问题）。
> 中文附件名仍会被静默剥掉，附件名一律 ASCII（沿用 V2.13.7 结论）。

---

> ## 🚀 V2.13.7 · 修复与收口（2026-12-01 · 修复版）

> **本版发什么**：V2.13.6（11-27 打包）之后到 12-01 之间累积的 **6 块**改动，一次发出 ——
> 前 5 块是「只改源码、没打包」的存量，第 6 块是本轮从协作者 PR 合入的删除路径修复。
> `APP_VERSION` 2.13.6 → **2.13.7**（纯修复，按 +0.0.1 计）。
>
> | # | 类型 | 内容 | 门禁 |
> |---|---|---|---|
> | 1 | 打包 | sidecar 瘦身 A 档，剔除 Pillow 的 AVIF 插件（−4.11 MB） | 功能 12 PASS / 0 FAIL |
> | 2 | 解析 | G2 补 `denoise` / Guidance / CLIP 跳层，修 `wv[6]` 从不回传的 BUG | `g23_fields` 19/0 |
> | 3 | 解析 | G3 多段按采样节点分段（`PARSER_VER` 27 → 28） | `meta_stages` 20/0/1 |
> | 4 | 解析 | LoRA 存在对象包装里时整段读不出 | `lora_wrapped_json` 18/0 |
> | 5 | 样式 | 配色四批 C1–C4 + 触屏兜底 / peek 遮罩 / 卡片按钮贴底 | `contrast_wcag` 33/0/4 |
> | 6 | 删除 | 回收站锁超时留孤儿、混淆副本串图、锁超时文案误导 | `test_cmv_trash` 7/7 |

> ### 一、打包瘦身 A 档（sidecar −4.11 MB）

> 对 V2.13.6 的 sidecar 解包 168 个条目逐个计量后，只砍「**代码里根本不存在的支持**」：
>
> | 项 | 数值 |
> |---|---|
> | 砍掉 | `PIL._avif`，未压缩 7.53 MB / 压缩后 4.12 MB（`IMAGE_EXTS` 不含 avif，全库 0 处引用） |
> | sidecar | 48,010,371 → **43,705,839 B**（−4.11 MB，−8.6%） |
> | 桌面 exe | 56,053,248 → **51,748,864 B**（−4.10 MB，−7.7%） |
>
> **坑**：`excludes` 只拦 import 分析，Pillow 的插件是按目录扫描加载的 —— 所以对 `a.binaries` /
> `a.datas` 再按目标名过滤一次（双保险，带命中计数打印，少于预期会立刻看见）。
> **保留 sqlite3**：`lora_links.py:11` 直接 import 它存 LoRA 关系，删掉会在启动阶段
> `ModuleNotFoundError`，且连日志都不写（当日实测踩过）。
> 功能验证 12 PASS / 0 FAIL（服务启动、NSFW 引擎 `available=true`、`/api/nsfw/scan` 跑完、
> jpg/png/webp/gif/bmp 五种缩略图与原图均 200；自建夹具 + 隔离 `LOCALAPPDATA`，未触碰真实图库）。

> ### 二、G2 · 补上三个此前完全没读的采样字段

> | 字段 | 来源 | 说明 |
> |---|---|---|
> | 重绘幅度 `denoise` | KSampler 的 `denoise` | 走 `resolve_num`，**连线喂进来的值也能解**；同时落每段的 `start_at_step` / `end_at_step` |
> | Guidance | positive 条件链上的 `FluxGuidance` | 只在条件链上找，不扫全图 |
> | CLIP 跳层 | `CLIPSetLastLayer.stop_at_clip_layer` | 负整数原样显示（如 `-2`） |
>
> **顺带修一个真 BUG**：回传工作流时 `KSampler` 的 `wv[6]` 是 denoise 槽位，旧代码的注释
> 自己写着这句话，**却从不写它** —— i2i 图回传后 denoise 停在模板作者的默认值，用户以为
> 复现了其实没有。现在补上并计入回执。

> ### 三、G3 · 多段采样按「采样器节点」分段

> 去重键从「模型文件名」换成「采样器节点 id」（`_add_model` → `_add_seg`）：
> 同一节点被扫两遍仍只算一段，但「底模 + 同底模 hires」不再被合并成一段。
> 配套 `_is_sampler_node` 补 `mode in (2,4)`（静音 / 旁路）—— 旧口径靠同模型合并把误判掩盖了，
> 改成按节点分之后，旁路的采样节点会直接多显示一段。回传也从「只写第一个采样节点」改成按段消费。
>
> `PARSER_VER` **27 → 28**，索引已按新规则全库重建（**12,244 张 / 21 秒**）。
>
> | 全库影响面 | 张数 |
> |---|---|
> | 单段采样 | 10,792 |
> | 两段及以上 | **1,449**（1,437 两段 + 12 三段） |
> | 其中「同模型多段」——旧口径全部合并、第二段参数丢失 | **1,364** |
> | 带 `start_at_step` / `end_at_step` | 1,367 |
> | 任一段 denoise ≠ 1 | 113（主采样器 ≠ 1 的 97） |

> ### 四、LoRA 只认数组、不认对象包装 → 整组读不出

> 起因：一张图（`WWYLoraStack`）在界面上一个 LoRA 都不显示。旧代码用
> `if not s.startswith("[")` 判定，**对象包装的 JSON 直接被判死**。
> 改为 `_lora_array_in()`：支持裸数组、`{"loras":[…]}`、`{"lora_stack":[…]}` 与直接 dict；
> 键名认 `loras / lora_list / lora_stack / items / slots / list`，都不中时用「唯一一个数组值」兜底；
> **保留「每项必须有字符串 name」的防线**，防止把权重数组之类的东西当成 LoRA。
> 门禁 `lora_wrapped_json_20261201_check` **18 PASS / 0 FAIL**。

> ### 五、配色四批 + 三处界面缺陷

> | 批 | 改动 | 结果 |
> |---|---|---|
> | C1 | 亮色 `--gold` `#C08A12` → `#A8760A` | 星标压 `--panel3` 2.44:1 → **3.19**（非文字图形要 3:1） |
> | C1 | 亮色 `--tx3` `#646C7A` → `#5E6674` | 静默文本压 `--panel3` 4.23:1 → **4.62**（正文要 4.5:1） |
> | C2 | `peek.css` 21 处裸色：消除 12（收敛到 `--ovl-rgb`，新增 `--ovl-tx-soft` / `--ovl-tx-dim` / `--ovl-err`），保留 9（阴影 / 描边 / 加载失败兜底） | 换主题不再串色 |
> | C3 | 亮色 `--panel3` **只补注释、不改值** | 见下 |
> | C4 | 触屏兜底 / peek 遮罩 / 卡片按钮贴底 | 见下 |
>
> **C3 为什么方向是反的**：原方案想把 `--panel3` 加深来拉开层级，但它其实是**悬停底**，压在上面的是
> 深色 `--tx3` 和金色 `--gold` —— **底越深，这两个的对比度越低**。负控实测（临时改 `#D6DCE8`）
> 门禁从 31/0 直接变 **29/2**。四个候选 × 两项判据的实测表已钉进 `tokens.css` 注释里，防止下次再走这条死路。
>
> **C4 三处界面缺陷**：
> ① **触屏兜底** —— `.star` / `.starcat` / `.crdtags` / `.qacts` 四个入口只由 `:hover` / `:focus-within`
> 解锁，而 `pointer-events:none` 又让元素**收不到点击**，所以在纯触屏上不是「要点两下」而是**永远不存在**。
> 加 `@media (hover:none),(pointer:coarse)` 常显。注意 `.qacts` 嵌在 `.crdtags` 内、自己有另一层
> `opacity:0`，两处都要放。
> ② **peek 遮罩** `.55 → .86` —— 那行「原图还在解码…」压在纯白底（亮色棋盘格 / 解码失败残留的白底图）
> 上只有 **1.80:1**，连纯白字都只有 4.35；换前景色救不了，只能加深遮罩，现为 **5.64:1**。
> ③ **卡片右下角按钮贴底** —— 原先为了避让文件名条抬起一个 `--cap-h`，在 282×188 的小卡片上距底
> **35 px（占卡高 18.6%）**，点缩略图容易误触；去掉后 **7 px（3.7%）**。按钮覆盖在非常态显示的文件名条上，
> 层级 `--z-chip(3) > --z-cap(2)` 不会盖住。
>
> **门禁**：`contrast_wcag_check` 31 → **33 PASS / 0 FAIL / 4 SKIP**（新增 peek 静态判据：解析 `peek.css` 的 α
> 与 `--ovl-rgb` / `--ovl-tx-dim` / `--ovl-err`，代进最坏底色纯白）。
> `g23_fields_20261201_check` **19 PASS / 0 FAIL**（CDP headless 实取参数面板）。
> 负控全部翻红后还原，每次还原逐字节 `sha256` 一致。

> ### 六、删除路径：锁超时不再留孤儿，混淆副本不再串图

> 来自协作者 PR #1（`hotfix/v2.13.7`，2026-12-01 合并）。两条都不是新功能，而是**在特定时序下会静默弄丢东西**的缺陷。

> **① 回收站锁超时留下孤儿**（`trash_move_many`）：旧实现把「移动文件」放在跨进程数据锁里面，
> 锁 3 秒超时直接抛错 —— 但文件**已经搬进 `trash\`**，`index.json` 却没写。这种文件界面上看不见、
> 还原不了、GC 也清不掉，只能手工去 `trash` 目录翻。现在移动完全在锁外，锁只包「读索引 → 登记 → 写盘」；
> 锁超时则把已移动的文件**原地退回**，并如实告诉用户「文件已退回到原位置」。
> 移动同时改成**非覆盖**语义（`os.rename` / `os.link` / `open("xb")`）—— 旧代码走 `shutil.move`，
> 目标重名时会退化成 `copy2`，覆盖掉别人在同一毫秒窗口里新建的同名文件。跨卷复制还会校验
> 「源文件在复制期间未被修改」，不一致就清掉半成品并报错。

> **② 混淆副本串图**（`scramble-worker.js`）：同一 Worker 的多条请求共用 `onmessage`，
> 先回来的 blob 会被两个 Promise 都取走 —— 用户点「生成混淆副本」时，两张图可能得到同一个结果。
> 现在回包带 `requestId`，只认自己那条。

> **③ 锁超时文案**：原文案「另一个 ComfyMediaViewer 实例正在写入…」在**只有一个实例**时是误导
> （实际是索引正在被自己写）。改为「数据目录正忙，暂时无法写入…」。

> **验证**：`tests/test_cmv_trash.py` **7 PASS / 0 FAIL**（真占锁等满 3 秒、跨卷复制、回滚失败、
> 第二块超时仍保留第一块已登记项）；`tests/test_cmv_templates.py` **4 PASS** 覆盖模板回填的
> 非 dict 节点 / 非法 steps / 脏模板 / 两段各自尺寸。CI 增加 `unittest discover` 步骤。
> 另用探针在旧版 `main` 上复现了孤儿（文件已移走且 `index.json` 不存在），新版复跑为「文件原地未动」。

> **发版 · 产物与取证（2026-12-01）**：
>
> | 项 | 值 |
> |---|---|
> | 桌面版 | `dist-desktop\ComfyMediaViewer Desktop V2.13.7.exe` · **51,732,480 B** · md5 `4e6710e0cfdb13b3ac8f9bf5d84a400f` |
> | 内嵌 sidecar | 43,689,436 B · md5 `75dc7823fbb5cb0d90e3a14d9086a19a` |
> | 说明书 | `dist\ComfyMediaViewer V2.13.7使用说明.docx` · 108,825 B（md 为唯一内容源，`build_manual.py` 整体生成；434 段 / 30 表） |
> | 介绍页 | `ComfyMediaViewer V2.13.7 介绍.html` · 33,736 B（旧版移 `backup\intro-v2136\`） |
> | 打包脚本 | `dev\pack_v2137_desktop.py`（`--build` 走全流程；`--verify` 只复跑取证） |
> | GitHub Release | [`v2.13.7`](https://github.com/Hartmann1995/ComfyMediaViewer/releases/tag/v2.13.7) · 2026-12-01 21:17 UTC+8 · 附件 `ComfyMediaViewer-Desktop-V2.13.7.exe` + `ComfyMediaViewer-V2.13.7-Manual.docx` |
>
> **体积**：桌面版 56,053,248 → **51,732,480 B**（−4,320,768 B，−7.7%），瘦身 A 档生效。
>
> **四格反证**（首个差异偏移 `at=264`，取 512 B 窗口）：新窗口@新壳 = 6,043,209、旧窗口@新壳 = **-1**、
> 新窗口@旧壳 = -1、旧窗口@旧壳 = -1。后两格为 -1 是**预期**的：旧壳（V2.13.6 正式包）内嵌的是
> V2.13.5 那份 48 MB sidecar，与本轮基线（43.7 MB）不同源，故只取前两格作判据，后两格如实记录。
>
> **时间线自检 PASS**：进包源码 mtime 全部早于新壳（无「先打包后改码」窗口）。
>
> **运行期取证**（起 sidecar，不开窗口）：`Server: MediaViewer/2.13.7`、`<title>` V2.13.7、
> `/css/tokens.css` 含 `--ovl-tx-soft`、`/css/gallery.css` 含 `pointer:coarse`、`/css/peek.css` 含 `.86`、
> `/api/trash` 返回 200。
>
> **Release 附件校验**：两个 download URL 走 Range 请求回读（HTTP 206），`Content-Range` 总字节与本地一致
> （51,732,480 / 108,825），文件头 `4d5a`（MZ）与 `504b0304`（zip）正确；页面渲染含两个附件名、`Latest` 标记与 md5。
>
> **坑（API 上传）**：附件名用中文（`…-使用说明.docx`）经 Releases API 上传会被 GitHub **静默剥成**
> `ComfyMediaViewer-V2.13.7-.docx`，且不报错 —— 只得删掉重传 ASCII 名 `…-Manual.docx`。
> 另注：`PATCH /releases/tags/<tag>` 返回 404，改 Release 正文必须用 `PATCH /releases/<id>`。

---

> ## 🚀 V2.13.6 · 存量收口（2026-11-27 · 修复 + 增强版）

> **本版发什么**：V2.13.5（11-15 打包）之后到 11-27 之间累积的**全部 7 块**改动，一次发出 ——
> 下面每条原先都标着「未发版」，现在统一改成「已随 V2.13.6 发版」。共 **7 块**：
>
> | # | 类型 | 内容 | 门禁 | 负控 |
> |---|---|---|---|---|
> | 1 | 解析 | 正向走 `ZML_TextInput`（中文 `文本`）的图读不出正向 | `prompt_zmltext_20261123_check` 21/0 | 2 注入点 + e2e 8 PASS |
> | 2 | 解析 | 多段工作流的 LoRA 只读到第一段，且混进关闭臂 | `prompt_lora_multistage_20261124_check` 10/0·5 SKIP | 4 注入点 |
> | 3 | 解析 | LoraManager「LoRA Text Loader」语法串里的 9 条 LoRA 全丢 | `prompt_loratext_20261125_check` 18/0·1 SKIP | 4 注入点 |
> | 4 | 解析 | WebP / JPEG 由写盘节点写的 EXIF 参数读不出来 | `webp_exif_20261127_check` 15/0·6 SKIP | 4 注入点 |
> | 5 | 解析 | 视频的「采样器」显示成一整段正向提示词 | `video_sampler_20261127_check` 14/0 | 4 注入点 |
> | 6 | 增强 | 标签建议词表 51 → 179，五类误标清零，折叠 + 去重 | `tag_suggest_20261127_check` 46/0 | 6 注入点 |
> | 7 | 文档 | README 补齐功能说明并新增 5 张配图（202 行 → 257 行） | — | — |

> **⚠️ 这一版的核心是解析口径连改 5 次**（`PARSER_VER` 22 → 23 → 24 → 25 → 26 → 27），
> 因此升级后**首次启动会重建一次提示词索引**（本机 12,177 张按比例，约数分钟），
> 期间能正常看图，只有提示词搜索会暂时只有部分结果。这是**必须**的：不升版号，界面仍会用旧索引
> 显示空的正向、错的采样器。

> **为什么值得单独发一版**：这 7 块里有 5 块是「**用户拿来一张图说读错了**」驱动出来的
> （11-23 正向空白、11-24 多段 LoRA 丢一半、11-25 LoRA 语法串 9 条全丢、11-27 webp 全空、
> 11-27 视频采样器显示成正文）。它们的共同点是**静默** —— 界面不报错，只显示错的东西或空着，
> 比崩溃更难发现。本版把「读不到」与「本来就没有」彻底分开，并在**宁可空着也不给错**的一侧
> 加了硬护栏（短标识符 / 与正向同文即丢 / 类名不含 sampler 就留空）。

> **三处「不猜」的护栏（视频采样器那批）**：
> ① `_name_ok()`：sampler / scheduler 必须是 ≤48 字符、无换行、无中文的短标识符 —— 正文无论中英文都进不来；
> ② 收尾护栏：`sampler` / `scheduler` 与 `positive` **完全相同** ⇒ 丢弃；
> ③ 引用节点没有名字字段时回填**节点类型**（如 `MiniMaxH3MultiRateSamplerEXPT8`），类名不含 sampler 的留空。

> **回归（全库逐图对比，每批各自基线）**：
>
> | 批 | 样本 | 差异 |
> |---|---|---|
> | ZML 文本输入（23） | 12,032 张 | 13 张（去掉了喂给 LLM 的上下文，并标注「正文不完整」） |
> | 多段 LoRA（24） | 12,076 张 | 0 张 |
> | LoRA 语法串（25） | 12,113 张 | 0 张 |
> | WebP EXIF（26） | 12,177 张 | 0 张（库内无 webp） |
> | 视频采样器（27） | 12,177 张 | **4 张**，只 `sampler` 一字段（正文 → 节点类型） |
> | 标签建议（6） | 12,141 张有正向 | 见该段：零建议 6.4%→1.5%、平均 3.53→9.01 条 |
>
> 说明：五批差异全部集中在「本来读错/读空」的图上，**没有一张是既有正确口径被改坏**。

> **门槛与负控**：本版 6 个新门禁合计 **124 PASS / 0 FAIL / 12 SKIP**（SKIP 全是「样图已从桌面移走」或
> 「库内没有该形态的图」——如实跳过，不当通过；每个 SKIP 都带着缺失的文件路径）；
> 负控 24 个注入点**全部翻红并复绿**，每次还原都逐字节校验（`N4` 排序那条第一版夹具不敏感、
> 换成「水彩 vs 裙装」才咬住，已写入该段）。
> 既有解析门禁全部复跑无回归：lora-tag ALL CLEAN、purity ALL PASS、slottxt 17/0、textn 11/0、
> switch 15/0、wildcard 26/0、runtime 49/0、stringfield 31/0、visual-lora 32/0、count 22/0、zmltext 21/0。

> **本版不发**：网页版单文件 exe（自 V2.12.7 起转储备，仅明确要求时出）、源码 zip（同上）。
> 交付物 = 桌面版 `dist-desktop\ComfyMediaViewer Desktop V2.13.6.exe` + 说明书 docx + 介绍页。

> **发版 · 产物与取证（2026-11-27）**：
>
> | 项 | 值 |
> |---|---|
> | 桌面版 | `dist-desktop\ComfyMediaViewer Desktop V2.13.6.exe` · **56,053,248 B** · md5 `5589a425a953885e60da5656f3ec0aca` |
> | 内嵌 sidecar | 48,010,371 B · md5 `f5c8ffa66729812a9c971d77283be5a5` |
> | 说明书 | `dist\ComfyMediaViewer V2.13.6使用说明.docx` · 105,442 B（md 为唯一内容源，`build_manual.py` 整体生成） |
> | 介绍页 | `ComfyMediaViewer V2.13.6 介绍.html`（旧版移 `backup\intro-v2135\`） |
> | 打包脚本 | `dev\pack_v2136_desktop.py`（默认全流程；`--verify-only` 只复跑取证） |
> | 运行期门禁 | `tests\v2136_desktop_check.py` → 复用 pack 的 `--verify-only`，**20 PASS / 0 FAIL / 0 SKIP** |
>
> **四格反证 PASS**（首个差异偏移处取 512 B 窗口）：新窗口@新壳 = 6,043,209、旧窗口@新壳 = **-1**、
> 旧窗口@旧壳 = 6,043,209、新窗口@旧壳 = **-1** —— 壳里嵌的确实是新 sidecar，且判据自检成立。
> **时间线自检 PASS**：进包源码 mtime 全部早于新壳（无「先打包后改码」窗口）。
>
> **运行期 20 条锚点的关键三条**（其余为版本四连与回归）：
> ① 视频 `sampler` = `MiniMaxH3MultiRateSamplerEXPT8`，**旧包同一文件仍是「生成一段五秒的视频，镜头拉近…」**；
> ② 前端 `tags.js` 有 `穿搭/项链` / `TAG_SUG_SHOW=10` / `g:"skirt"` / `haveLeaf`，**旧包一个都没有**（40,415 B vs 50,676 B）；
> ③ LoRA 图仍 10 条（含 `VINE-MOSS-V1 (1) (0.35)`）、ZML 图仍 1363 字三段且关闭槽没串进来。
>
> **其它门禁**：说明书 docx `tests\v2136_docx_verify.py` **32 PASS / 0 FAIL**；介绍页多视口
> （375 / 640 / 720p / 900p / 1080p / 2K / 4K + 1.5x / 2x DPI）**9/9 PASS**，40 个 item 无溢出。
>
> **dist 收敛**：旧 `V2.13.5.exe` 与 test2~test5 四个试用包一并移入 `backup\desktop-old-20261127\`，
> `dist-desktop\` 只留本版一个；`dist\` 只留本版 docx。
---

> ## 🔧 已随 V2.13.6 发版 · 修复 + 增强 · 大图「标签建议」误标清掉、词表 51 → 179（2026-11-27）

> **起因**：主人问「自带的预设标签页目前是不是少了点，能拓展吗」——
> 指的是大图页左侧「详情 → 标签」输入框下面那排虚线小胶囊（✦ 建议）。
> 它由 `frontend/js/tags.js` 里硬编码的 `SUGGEST_LEXICON`（51 条正则）驱动，
> 只吃正向提示词，命中即出、固定截断 8 条、顺序就是词表顺序。

> **体检（全库 12,141 张有正向提示词，离线统计）**：
> 覆盖率并不低（93.6% 至少 1 条、平均 3.53 条），**问题是错标多、而且全都集中在几条最常见的标签上**：

| 标签 | 旧命中 | 明确错标（样本已排除真阳性） | 原因 |
|---|---|---|---|
| 穿搭/蕾丝 | 3,453 | **976**（该样本组 89%） | `lace` 命中 neck**lace** / brace**let** |
| 穿搭/Cosplay | 380 | **263**（100%） | `cos` 命中 **cos**mic / **cos**tume / **cos**metics；真 cosplay 只有 95 |
| 场景/城市夜景 | 557 | **342**（100%） | `street` 白天也算夜景 |
| 场景/雪景 | 436 | **20**（100%） | `snow` 命中 snow white（角色名） |
| 人物/少女 | 3,848 | `shota` 被算成少女 | 另有 581 张含 `1boy/male`，多数是 1boy+1girl 同框（合理，不算错） |

> 口径说明：上表「错标」不是拿总数乘出来的，而是**先筛出不含真阳性的样本**再数
> （例：蕾丝只看「有 necklace/bracelet 且完全没有独立 lace」的 1,094 张）。

> **修法（A1 收紧 + A2 扩容）**：
> ① 拉丁词一律加 `\b` 词边界（`\blace\b` 天然避开 necklace/bracelet；`\bman\b` 避开 woman）；
> ② `cos` 只认 `cosplay`；③ 夜景必须同时出现 `night` / `neon` / `夜景`；
> ④ `shota` 挪到「人物/男性」，`snow white` 不算雪景，`thighhighs` 不算「腿脚特写」；
> ⑤ 项链 / 手链 / 耳饰单独成标签（它们本来就该有，之前全被「蕾丝」吞了）；
> ⑥ 词表 **51 → 179 条**，补性别、发长、瞳色、兽耳、景别构图、画风流派、天气与室内场景；
> ⑦ 新增 `w` 权重与 `g` 同族标记：排序 = 权重 → 命中位置 → 词表顺序；
>    同族只留**最具体**的一条（穿 short skirt 就不再同时推「裙装」，猫耳不再附带「兽耳」，
>    校服不再附带「制服」，死库水不再附带「泳装」，城市夜景不再附带「夜晚」，海边不再附带「海」）；
> ⑧ 展示 10 条 + 「还有 N 条」折叠，点开可「收起」（旧版死截 8 条、没有出口）；
> ⑨ 已有标签不再重复推 —— **按叶子名**比，库里存着旧的「风格/汉服」时不会再推「穿搭/汉服」
>    （本次大类有改名：风格/汉服·和服·旗袍·洛丽塔·Cosplay → 穿搭/…，场景/泳池海边 → 泳池·海边，
>    人物/高马尾 → 人物/马尾。主人库里标签数为 0，因此不受影响；别人若已在用旧名，靠 ⑨ 不会贴重）。

> **验证**：
> · 新门禁 `tests/tag_suggest_20261127_check.py`：**46 PASS / 0 FAIL / 0 SKIP**
>   （A 段静态 10 条、B 段行为 23 条、C 段全库 12,141 张 12 条）。
>   B 段里前 18 条跑真实 `suggestTagsFromMeta`；**后 5 条用最小 DOM 桩跑 `renderTagSuggestions`**
>   —— 折叠阈值、展开/收起、已有标签按叶子去重都在门禁里，不依赖端口（旧 UI 门禁要起服务，这里跑不了）。
> · 负控 `dev/_negctl_tagsuggest_20261127.py`：**6 个注入点全部翻红、还原逐字节一致、复跑全绿**。
>   N1 蕾丝回裸 `lace`（红 A4/B1a/C1）、N2 夜景重新收 street（红 B1c/C1）、
>   N3 同族过滤退回「比数组引用」（红 A7/B2c/B3a~c）、N4 排序退回词表顺序（红 A8/B4b）、
>   N5 叶子去重失效（红 B8a）、N6 折叠阈值退回 8 条（红 B8c）。
>   ⇒ 其中 N4 是第二版才抓到的：第一版排序夹具用「汉服 vs 裙装」，两者词表顺序恰好也一致，
>   退回词表顺序**不会红**；换成「水彩(18) vs 裙装(7)」这条才真正咬住权重排序。
> · 全库回归（改前 / 改后，逐张跑真实函数）：
>   零建议 **783（6.4%）→ 179（1.5%）**；平均 **3.53 → 9.01 条**；超上限（24）**0 张**。
>   关键标签命中：蕾丝 3,058 → **1,593**（剩下的都是真有蕾丝）、Cosplay 380 → **95**、
>   城市夜景 557 → **100**、雪景 436 → **226**、项链 **1,270**（新）、男性 **1,532**（新）、
>   长发 3,167 / 棕发 1,323 / 摄影写实 1,199 / 短裙 408（旧表全都没有）。
> · 折叠交互已进 B8 门禁：14 条时显示 10 + 「还有 4 条」→ 展开 14 + 「收起」→ 再收回到 10。
> · ⚠️ **没做真实窗口的 UI 实测**：门禁里的 UI 段需要占用服务端口，而主人当时开着
>   ComfyMediaViewer（含 `-test5` 桌面壳），按「有实例即 SKIP」的硬闸没有起进程。
>   面板外观（10 个胶囊的行高/换行）等主人下次关掉应用后可补一次多视口实测。

---

> ## 🔧 已随 V2.13.6 发版 · 修复 · 视频的「采样器」显示成了一整段提示词（2026-11-27）

> **现象**：主人打开 `exp_4v10a_00001.mp4`（MiniMax H3，480×864，8 秒），详情面板里
> 「采样器」一行写着 **「生成一段五秒的视频，镜头拉近，转头看镜头微笑，微风吹拂发丝和花朵」**
> —— 正是这张视频的正向提示词。模型、LoRA、种子都正常，只有这一格串了。

> **原因**：`SamplerCustomAdvanced` 的 `sampler` 是一条连线，指向
> `MiniMaxH3MultiRateSamplerEXPT8`（这类多速率采样器把步数拆成 `video_steps` / `audio_steps`，
> **没有** `sampler_name`）。`resolve_str` 在按键名找不到时的兜底是「跟随首个连线引用」，
> 于是：
> `331`（无名字字段）→ `model` → `327` → `329` → `332`（走空）→ 回头再跟 `av_latent`
> → `333 MiniMaxH3AudioConditioningT8` → `prompt` → `312 PrimitiveStringMultiline`
> → `value` ⇒ **整段正文被当成了采样器名**。
> 采样器名只可能挂在名字类字段上，跟着数据流走必错。

> **修法（三处 + 一道护栏）**：
> ① `resolve_str` 删掉「兜底跟随任意连线」，只按名字类候选键（`sampler_name` / `sampler` /
>    `value` / `string` / `text` / `scheduler`）递归；
> ② 新增 `_name_ok()`：sampler / scheduler 必须是**短 ASCII 标识符**（≤48 字符、无换行、无中文），
>    正文无论中英文都进不来；
> ③ 引用节点确实没有名字字段时，回填**节点类型**（`MiniMaxH3MultiRateSamplerEXPT8`）——
>    宁可显示「这是哪个采样节点」，也不留空、更不显示正文；类名不含 sampler 的仍留空，不猜；
> ④ 收尾护栏：`sampler` / `scheduler` 与 `positive` 完全相同 ⇒ 丢弃（`positive` 定稿在函数后段，
>    `_name_ok` 当时还看不到它）。

> **验证**：
> · 这张视频：`sampler` = 正文 → `MiniMaxH3MultiRateSamplerEXPT8`；正向 32 字、模型、种子不变。
> · 新门禁 `tests/video_sampler_20261127_check.py`：**14 PASS / 0 FAIL / 0 SKIP**
>   （A 段合成工作流 9 条、B 段真实视频 4 条、C 段库内全部 8 个视频 1 条）。
> · 负控 `dev/_negctl_videosampler_20261127.py`：**四项全部翻红并复绿，ALL CLEAN**。
>   N1 是「整组退回修复前」——单独还原兜底跟随**不会**翻红，因为 `_name_ok` 与收尾护栏
>   会各自挡住中文正文（这恰好证明三道防御彼此独立）；把三处一起退回后门禁红 9 条。
> · 全库回归 `dev/_regress_parser_r27.py`：12,177 张 PNG 逐图对比 r26 基线，
>   **差异 4 张**，全是同一批 `exp_4v10a_0000{1..4}.png`，且**只有 `sampler` 一个字段**变化
>   （正文 → 节点类型）；`scheduler` 及其余字段 **0 变化**。
> · 既有解析门禁复跑无回归：webp_exif 21/0、loratext 18/0、multistage 10/0、zmltext 21/0、
>   lora-tag ALL CLEAN、purity ALL PASS、slottxt 17/0、switch 15/0、runtime 49/0。

> **PARSER_VER 26 → 27**：索引里 `sampler` 是旧口径（存着那句正文），不升版则搜索与
> 「按采样器统计」永远带着它。

---

> ## 🔧 已随 V2.13.6 发版 · 修复 · WebP/JPEG 里由写盘节点写的 ComfyUI 参数读不出来（2026-11-27）

> **现象**：主人问桌面的 `Media_005.webp`「是否带元数据」。文件里带得很足 —— EXIF 块
> **20,906 B**（占整个文件 12.8%），整份 API prompt（5,309 B）+ UI workflow（15,557 B）都在；
> 但 CMV 里只显示尺寸 `1088 x 1920`，正向提示词、LoRA、模型**全空**，且不报错。

> **原因一（读不到，主因）**：写盘节点（实测 `JosiaMediaSave`，`图像格式: ⭐ WebP`）把两份 JSON
> 塞进 TIFF 的 **ASCII 标签 `Make`(0x010f) / `Model`(0x0110)**，值形如 `prompt:{"4": …}`。
> 它既不是 A1111 的 `UserComment`(0x9286)，也不是 PNG 的 `tEXt` ——
> `parse_jpeg_meta` 那条路只认 `UserComment`，`png_meta` 那条路根本不进，
> 两条路都不认 ⇒ 数据在文件里、界面上是空的，与「本来就没有参数」无法区分。

> **原因二（多，同图暴露）**：`JosiaLoraStack` 把空槽位写成**字符串 `"None"`**（不是 JSON null），
> `lora_count` 写 6、槽位表却写到 10 ⇒ 界面多出 4 条 `None (0.8)`。
> 旧实现只判 `isinstance(v, str)`，字符串 `"None"` 畅通无阻。

> **原因三（漏，同图暴露）**：`JosiaCheckpointPlus` 的主模型字段叫 `main_model`，类名归一化后是
> `josiacheckpointplus`（既不含 `checkpointloader` 也不含 `unetloader`）⇒ 沿 model 链一个 loader
> 都认不出，模型整行空着。

> **修法**：
> ① `parse_jpeg_meta` 增一条来源 `_comfy_exif_kv`：扫 EXIF 的**字符串值**（含 `ExifIFD` / `GPS` 子 IFD），
>    按**值前缀** `prompt:` / `workflow:` 认（不绑死标签号，写盘节点换标签也能读），
>    JSON 解析失败或顶层不是对象一律不收；剥掉前缀后按 `png_meta` 的键名返回
>    ⇒ 下游 `parse_meta` 一行都不用改（`source` 仍标 `ComfyUI`）。
> ② `_lora_entries_from_loader` 增加 `_lora_name_real()` 过滤 `None`/`null`/`undefined`/空串占位；
>    并新增 `_lora_slot_on()`：`lora_name_N` 若有配套的 `lora_switch_N` / `switch_N` / `enabled_N`
>    且为关，则跳过 —— 否则关掉的槽位仍会被报成生效（与 2026-11-11 那类幻觉同源）。
>    原生 `LoraLoader` 没有开关字段 ⇒ 仍视为启用，不误杀。
> ③ `visit_m` 与 `_sampler_model` 认 `main_model`（限类名含 `checkpoint`/`unet`、且值非空）——
>    防止把任意节点上叫 `main_model` 的字段当成模型。
> ④ `PARSER_VER` 25 → 26（否则旧索引不重建，界面还是空的）。

> **验证**：
> · 这张 webp：LoRA `10 条（含 4 条 None）` → **6 条**；`model` 空 → `Ray_Moss_Artshoot_v1_int8convrot.safetensors`；
>   正向 **844 字**、steps 8 / cfg 1.0 / seed 1102387010184043 / euler + simple 全部读到。
> · 新门禁 `tests/webp_exif_20261127_check.py`：开发时 **21 PASS / 0 FAIL / 0 SKIP**；
>   发版复跑 **15 PASS / 0 FAIL / 6 SKIP**（桌面那张 `Media_005.webp` 已移走，B 段 6 条如实跳过）
>   （A 段合成工作流 6 条、B 段桌面真图 6 条、C 段跨格式与反例 8 条、D 段抹除口径 1 条）。
> · 负控 `dev/_negctl_webpexif_20261127.py`：4 个注入点各自翻红并复绿，源码逐字节还原，
>   **ALL CLEAN**。N1 顺带证明「KV 与 UserComment 并存」那条有分辨力
>   （注入后回落到 `source=A1111/Forge steps=99`，正是旧行为）。
> · 全库回归 `dev/_regress_parser_r26.py`：12,177 张 PNG 逐图对比 r25 基线，
>   **差异 0 / 异常 0**（库内没有 webp，也没有这两个 Josia 节点的图）。
> · 既有解析门禁复跑无回归：loratext 18/0（1 SKIP）、multistage 10/0（5 SKIP）、zmltext 21/0、
>   lora-tag ALL CLEAN、purity ALL PASS、slottxt 17/0（1 SKIP）、switch 15/0。
> · UI 端到端 `dev/_e2e_webpexif_20261127.py`：**本次 SKIP**（主人当时开着 test4，
>   `require_idle()` 硬闸拦下）—— 关掉所有 CMV 窗口后可单跑复验。

---

> ## 🔧 已随 V2.13.6 发版 · 修复 · LoraManager「LoRA Text Loader」的 9 条 LoRA 一条都没读到（2026-11-25）

> **现象**：主人拿来一张 1248×1664 的图（`a958e402….png`），详情面板的 LoRA 区块只有 **1 条**
> `lodestones-8-steps-dmd2-lora.safetensors (0.7)`；工作流里实际是 **10 条**，另外 9 条
> （`moss_anima_pure_text_slider_rank16 (0.8)`、`sky02mossv1 (0.5)` … `moss-masterpieces-moss-timestep (0.4)`）
> 全部静默丢失 —— 界面不报错，看着就像「LoRA 读错了」。

> **原因**：这 9 条不在任何 LoRA 加载器的**槽位表**里，而是一串文本：
> `KSampler#1311.model → …#1529 → LoraLoaderModelOnly#1527 → LoRA Text Loader (LoraManager)#1530
> → ModelSamplingAuraFlow#1328 → UNETLoader#13`；
> `#1530` 只有一个输入 `lora_syntax`，它**连到** `PrimitiveStringMultiline#1531`，
> 后者的 `value` 是 9 个 `<lora:名字:强度>` 标签。
> 旧实现认四类来源（`loras` 数组 / rgthree `lora_N` / `lora_name` / JSON 槽位表），
> 没有一类覆盖「语法串 + 连线」这种形态，于是整批丢掉。

> **修法**：`_lora_entries_from_loader` 增第五条来源 —— 扫键名含 `lora`/`lyco`/`wlr` 的输入，
> 是连线就用 `resolve_str`（`parse_comfy_prompt` 里沿连线取字符串的那个函数）解到上游字符串，
> 再交给既有的 `_split_lora_tags` + `_lora_tag_entry` 解析（与提示词内联标签同一套口径，
> 强度字段、`<lora:名字>` 无强度、`<lyco:…>` 全都走同一份逻辑）。
> 两处调用点（主链 `visit_m`、跨段补齐 `_visit_extra`）都补传 `resolve_str`。

> **⚠️ 刻意不扫 `text`**：LoraManager 的 `text` 槽位是「用过的全部标签」快照，关掉的槽位标签
> 也留在里面。把它当来源就会重演 2026-11-11 那类幻觉（`CLIPTextEncode` 里残留的标签被报成 LoRA）。
> 本批门禁专门有一条负向断言盯着这件事。

> **结果 · 用户样图**：`loras` 1 → **10 条**（顺序 = 主链先撞到的 `LoraLoaderModelOnly` 在前，
> 再按标签出现顺序）；`model` 不变，仍是 `moss_image_sft_int8_convrot.safetensors`。
> 名字自带括号那条 `VINE-MOSS-V1 (1):0.35` 解析成 `VINE-MOSS-V1 (1) (0.35)`，
> 前端回拆正则（非贪婪 + 锚定结尾）还原为 名字 `VINE-MOSS-V1 (1)` / 强度 `0.35`，不会被吃错。

> **全库回归**：12113 张 PNG 逐图比对（r24 基线 = 关掉第五条来源的同一份源码），**差异 0** ——
> 库里只有 8 张图的 UI 工作流带 `lora_syntax`，它们执行时那个节点被绕过、LoRA 走 `loras` 槽位表，
> 所以这批只补了缺失形态，没有改动任何存量图的口径。

> **PARSER_VER 24 → 25**：索引里 `loras` 是旧口径，不升版则搜索与筛选仍按旧值。

> **门禁** `tests/prompt_loratext_20261125_check.py`：**18 PASS / 0 FAIL / 1 SKIP**
> （SKIP = 库内没有真正走第五条的图，真实样本只有桌面那张，属如实跳过）。
> 负控（`dev/_negctl_loratext_20261125.py`）四个注入点各自翻红并复绿：
> N1 关掉第五条来源 ⇒ A1/A4/A5/A8/B1 等 8 条红；N2 调用点不传 `resolve_str` ⇒
> A1/A2/A3/B1/B3 红而 A4（字面量形态）仍绿（证明连线/字面量两条路真的分开走）；
> N3 把 `text` 也纳入扫描 ⇒ A6 红（已关槽位被报出来）；N4 不解析强度 ⇒ A2/A3/B3 红。
> 还原后源码与注入前逐字节相同。

> **顺带修了门禁自身的一个坑**：`tests/prompt_lora_multistage_20261124_check.py` 的
> `from PIL import Image` 原本写在 B 段 else 里，样本图（11/24 那张）不在桌面时 C 段直接
> NameError 被 `except` 吞成「异常 106 张」，报成「剪枝把 model 链路剪断」的假红。已挪到模块级。

> 既有解析门禁复跑无回归：lora-tag ALL CLEAN、purity ALL PASS、slottxt 17/0、
> textn 11/0、switch 15/0、wildcard 26/0、runtime 49/0、stringfield 31/0、visual-lora 32/0、
> count 22/0、zmltext 21/0、multistage 10/0（B 段样本图已不在桌面 ⇒ 5 SKIP）。

---

> ## 🔧 已随 V2.13.6 发版 · 修复 · 多段工作流的 LoRA 只读到第一段（2026-11-24）

> **现象**：主人拿来一张 2016×2016 的双模型图（MOSS 起稿 → Krea 收尾），详情面板只列出 **2 条 LoRA**，
> 而工作流里实际有 6 条：Krea 那一侧的 4 条（`6767` / `676767` / `67676767` / `6767676767`）
> 一条都没出现，Krea 加速 LoRA 也没出现。

> **原因一（漏）**：LoRA 只从**主采样器**那条 `model` 链走一次。两段式工作流里第二段挂在另一条链上 ——
> `KSampler#63.model → LoraManager#24 → Switch#113 → LoraLoaderModelOnly#26 → UNETLoader#34`，
> 第一段那条链压根走不到这里。

> **原因二（多，且是错的）**：`on_true` / `on_false` 型开关（`ComfySwitchNode`）两个分支一起走。
> 这张图有四处这样的开关（基础/微调、快速模式、原版配方/官方加速），于是
> 关闭臂上的 `moss_sft_8step_dmd_lora` 被收了进来，`model` 也记成了没跑过的 `moss_image_sft…`
> （#8 = true，实际跑的是 `moss_image_base_bf16`）。

> **修法三处**：
> ① `_lora_entries_from_loader` 把四条来源分支（`loras` 数组 / rgthree `lora_N` / `lora_name` /
>    JSON 槽位表）从 `visit_m` 里抽出来，供跨段复用；强度是连线引用时用 `resolve_num` 解出真实值
>    （`strength_model: ["18", 0]` → 0.6，早先显示成空）；
> ② LoRA 收集改为「**每段采样器各走一遍自己的 model 链**」，按 stage 顺序合并、按文件去重；
> ③ `_switch_pick` / `_model_ref_filter`：`on_true`/`on_false` 开关能静态解出布尔值就只走选中那一臂，
>    主链、`_sampler_model`、跨段补齐三处都用它。解不出来（运行时才知道）就**不替它选择**，两臂都收。

> **结果 · 用户样图**：`loras` 2 → **6 条**（`67 (0.7)` + Krea 四条 + `krea2_turbo_lora (0.6)`），
> 不含 `moss_sft`；`model` 改为 `moss_image_base_bf16.safetensors`；
> `models` 两段 = `moss_image_base_bf16` + `krea2_raw_fp8_scaled`（原先误记成 `krea2_turbo_fp8`）。

> **全库回归**：12076 张 PNG 逐图比对旧（r23）新（r24）解析器，**差异 0** ——
> 这类开关与双模型结构在存量图里只出现在 106 张上，且它们的 LoRA / 模型本来就读得一样，
> 说明本批只补了缺的那一侧，没有改动别的图的既有口径。

> **PARSER_VER 23 → 24**：索引里 `model` / `loras` 是旧口径，不升版则搜索与筛选仍按旧值。

> **门禁** `tests/prompt_lora_multistage_20261124_check.py`：开发时 **15 PASS / 0 FAIL**；
> 发版复跑 **10 PASS / 0 FAIL / 5 SKIP**（11-24 那张样图已不在桌面，B 段 5 条如实跳过）。
> 负控（`dev/_negctl_lora_multistage_20261124.py`）四个注入点各自翻红并复绿：
> N1 跨段遍历置空 ⇒ A1/B1 等 6 条红；N2 剪枝恒真 ⇒ A3/A4/A6/B1/B2/B4 红；
> N3 强度不解析 ⇒ A5/B3 红；N4 关去重 ⇒ A8 红。还原后源码与注入前逐字节相同。
> 既有解析门禁复跑无回归：slottxt 17/0、purity ALL PASS、textn 11/0、switch 15/0、
> wildcard 26/0、runtime 49/0、stringfield 31/0、zmltext 21/0。

---

> ## 🔧 已随 V2.13.6 发版 · 修复 · 「文本输入」节点的正向提示词读不出来（2026-11-23）

> **现象**：主人拿来一张 2160×3840 的图，详情面板里模型 / 采样器 / 步数 / CFG / 种子 / 负向提示词
> 全都有，唯独**正向提示词是空的**；左上角也没有「没有随图片保存」的提示，就是一片静默的空白。

> **原因**：这张图的正向根本没走 `CLIPTextEncode`——全图唯一的 `CLIPTextEncode` 装的是**负向**。
> 正向链路是 `KSampler.positive → WeiLinPromptUI → ZML_SelectText → ZML_TextInput ×3`
> （画质前缀 / 本体提示词 / 幼态开关，各带一个 `启用N` 开关）。三段正文都放在中文字段 **`文本`** 里，
> 而候选字段只有 `text` / `prompt` / `t5xxl` / `clip_l` / `clip_g` —— 一个都不命中，
> 连线回溯到这三个节点就断了，正向整段消失。

> **修法一**：`visit()` 候选字段里，`class_type` 含 `textinput` 时追加 `文本`。

> **修法二（缺一不可）**：`_is_gen_node` 补上 LLM 扩写类节点（`promptexpand` / `扩写` /
> 独立成词的 `llm`）。它们把给模型的**指令模板**放在 `custom_rule_content` 里、经下游
> `ZML_TextInput` 连进来；不剪枝的话，库里同结构的 13 张 `AG_1780837….png` 会被灌进 5300 字
> 「你是一位专业的NSFW随机提示词生成器…」——把模板当正文，比读空更糟。
> （`llm` 用词边界匹配，`FullMoon…` 这类名字里藏着 llm 的类名不会被误剪。）

> **⚠️ 没有拿 `ShowText.text_0` 兜底**：那张图的 `text_0` 是**上一轮**的显示缓存
> （1882 字里没有本图的提示词），拿它充数就是给错的正文。

> **结果 · 用户样图**：正向 0 → **1363 字**，三段顺序正确（质量 → 正文 → 幼态），
> `启用2=False`（nsfw提示词）与 `启用5=False`（审查）两个槽都不混进来。

> **结果 · 全库回归**：12032 张 PNG 逐图比对旧（r22）新（r23）解析器，**只有 13 张变化**，
> 其余 12019 张每个字段完全一致。那 13 张从「109 字且无任何提示」变成「93 字 +
> 标注不完整」：去掉的是给 LLM 的「已用题材如下…」上下文，同时补上
> `positive_partial` / `positive_node=PromptExpand` / `positive_title`——界面会明说
> 「正文是运行时生成的，这里只是文件里那一段」，不再让用户误以为读到的是全部。

> **PARSER_VER 22 → 23**：旧索引里那批图的 `pos` 是空口径，不升版就不会重建，
> 面板与搜索里仍是空的。

> **门禁** `tests/prompt_zmltext_20261123_check.py`：**21 PASS / 0 FAIL**。
> 负控（`dev/_negctl_zmltext_20261123.py`）拆掉两处改动分别翻红：
> N1 去 `文本` ⇒ A1 + B1..B5 红（正向归零）；N2 去剪枝 ⇒ A3/A5/C1/C3/C4 红（模板污染）；
> 还原后 21/21 复绿。端到端（`dev/_e2e_zmltext_20261123.py`，隔离夹具 + 无头 Edge）**8 PASS**。
> 既有解析门禁复跑无回归：slottxt 17/0、purity ALL PASS、textn 11/0、switch 15/0、
> wildcard 26/0、runtime 49/0、stringfield 31/0。

---

> ## 📖 已随 V2.13.6 发版 · 文档 · README 补齐功能说明并新增 5 张配图（2026-11-16）

> **缘起**：GitHub 首页只写了 11 块功能，实际能力有 30 块。LoRA 跳 C 站、图片混淆、
> 内容检测、批量与并排对比这些「点开就能用」的东西，README 里一个字都没有；
> 另有 6 处只写了一句、5 处写得不准确。

> **新增 4 节（各带图）**：LoRA 出处跳 C 站（`R` / `C` 双站，哈希精确匹配、未命中会明说）、
> 批量选择与并排对比（含「其中 N 张不在当前筛选内」的删除提示、两张时的滑块模式）、
> 图片混淆（小番茄规则、原尺寸无损 PNG、`_混淆` 子目录、可还原；**顶栏「混淆」只换预览不落盘，
> 右键「生成混淆副本」才写文件**）、
> 内容检测（本地离线、隐藏 / 模糊 / 显示三档、阈值即时生效、人工纠正优先）。
> 实拍图 5 张：`scramble` `lora-civitai` `nsfw-detect` `batch` `compare`。

> **初稿写错一处、当天订正**：混淆那段原写「大图页点『混淆』…副本存进 `_混淆` 目录」，
> 把顶栏预览与右键副本混成一件。`viewer.js:transformStageImage()` 只把 Worker 产物塞进
> 内存里的 `_scramblePreviews`，翻页即弃；落盘走的是 `gallery.js:hunxiaoCopy()` →
> `POST /api/save_copy`。与 `doc/使用说明.md` §16 的三行表口径对齐后重写。

> **截图纪律**（`dev/_readme_shot3.py`）：自建演示库 + 临时数据目录 + 无头 Edge
> 1600×1000 @2x；面板局部用 CDP `clip` 按 DOM 坐标裁切，左右各留 18px ——
> 上一版拿 `#side` 的 width 当裁切宽，把「复制正向提示词」和 R/C 胶囊各切掉半格。
> 演示库里的 LoRA 图是随机生成的，查询结果是真实返回的「本机未找到 → 按名字搜」。

> **顺手订正的五处**：① 搜索条件补 `wf:full|prompt|none`、`file:` 同义 `name:`；
> ②「下载时可以抹掉元数据」改为「固定抹掉」，要留原件走大图右键「另存为原件」；
> ③ 查重补「首次约一分多钟、之后走缓存」；④ FAQ 里「LoRA 查询可在设置里关掉」不成立
> （没有这个开关），改成断网时的实际表现；⑤ 快捷键表补 `F5` / `Ctrl+滚轮` /
> `Ctrl+单击` / `Shift+连选`。

> **「还支持」由 3 条改为 6 组**（整理 / 媒体 / 视图 / 大图右键 / 数据 / 其它），
> 把原先完全没提的隐藏文件夹、最近使用、列管理、原比例铺满、分页、便携模式、
> 托盘常驻、启动参数等一并收进去。README 202 → 257 行。

> **没有动版本号、没有重打 exe、tag `v2.13.5` 未移动**：这批只改 `README.md` 与
> `doc/images/`，附件仍是 11-16 第二次重打那个包（54,902,784 B / md5 `af0cfe88…`）。

---

> ## 📦 测试包 V2.13.5-test1 已产出（2026-11-15 · 自维护三件套实机验证）

> **本包 = V2.13.5 正式版 + 下方「未发版 · 自维护与性能」三条**（启动清悬空标签 / 缩略图定期 GC /
> 递归列表一趟遍历）。**版本号不动**，只在产物名上加 `-test1`，与正式版并存、不覆盖。

> **产物**：`dist-desktop\ComfyMediaViewer Desktop V2.13.5-test1.exe` ·
> 54,899,200 B · md5 `3427b93446e5cfbe6d14a31f3fac7e59`

> **打包侧取证**（`dev\pack_v2135_test1.py`，运行期锚点 **19 / 19**）：
> ① 四格反证 PASS —— 新侧车的差异窗口只出现在新壳里（新窗口@新壳命中、旧窗口@旧壳命中，交叉两格全 miss）；
> ② **P8 实测 27.3 秒**（距进程启动）自动摘掉夹具里的悬空标签，同夹具内两条**有效**标签一条没动；
> ③ **反证**：V2.13.5 正式版在**同一夹具、同样等待 30 秒**后悬空标签仍在 —— 确认行为确由本批引入；
> ④ **P1**：`/api/list?rec=1` 在「4 个一级 × 3 个二级 × 2 张」夹具上返回 `dirs=4 / items=24 / 每目录 n=6`，
> 与旧实现逐项一致 —— 提速没有靠少算。
> ⑤ 时间线自检：进包源码的 mtime 全部早于新壳（无「先打包后改码」）。

> ⚠️ **首轮自己的门禁出过一次假绿**：`POST /api/tags op=prune`（A11）排在 P8 取证之前，抢先把夹具里的
> 幽灵标签手动清了 ⇒ 测出「0 秒后移除」，看着通过其实什么都没证明。已把该端点挪到最后（A21），
> 并给 P8 加「距进程启动 ≥ 20 秒才认」的下限；那份假绿产物移入 `backup\desktop-v2135-test1-bad-20261115\`，
> 未留在 `dist-desktop`。

> **测这个包前，建议先退出正在运行的 V2.13.5**：两份共用同一个数据目录（`%LOCALAPPDATA%\ComfyMediaViewer`），
> 同时开会撞跨进程数据锁，日志里会刷「另一个实例正在写入」。

---

> ## 🔁 V2.13.5 桌面包第二次重打（2026-11-16 · 版本号仍不变，替换 Release 附件）

> **为什么再打一次**：16:53 那一轮（下面那段，记作 r2）之后，主人要求把设置 → 关于 →「项目」
> 精简成只留仓库地址与一个跳转按钮 —— 四个次级入口（版本发布 / 问题反馈 / MIT 许可 / 模型说明）
> 与「复制地址」按钮全部撤掉。这条改动动了 `server.py` 的 `ABOUT_LINKS` 与前端三件
> （`index.html` / `settings.js` / `settings.css`），桌面版是编译期把后端与前端一起嵌进壳，
> 不重打就还是旧界面。

> **产物**：`dist-desktop\ComfyMediaViewer Desktop V2.13.5.exe` ·
> **54,902,784 B · md5 `af0cfe88af9a72c5cf879ce3b54924da`**
> （r2 包 54,905,856 B / md5 `bf9386020e768562046ca89bb64cb1fa` 已归档
> `backup\desktop-v2135-r3-20261116\ComfyMediaViewer Desktop V2.13.5 (r2 20261116).exe`）

> **取证**：PyInstaller 22s → 新侧车 46,859,759 B（md5 `8a293f50713c0a33124c73e6c32fe729`）
> → `cargo build --release --features custom-protocol` 79s、0 warning；四格反证 PASS
> （首个差异 @264 · 新窗口@新壳 6,043,217 / 旧窗口@新壳 −1 · 旧窗口@旧壳命中 / 新窗口@旧壳 −1）；
> 时间线 PASS（进包源码 mtime 全早于新壳）；桌面门禁 `tests/v2135_desktop_check.py`
> **30 / 0 / 2 SKIP**（两项 SKIP 仍是缺主人桌面上那张显示节点真图，与代码无关）。

> **本批取证 `dev/_verify_v2135_r3_20261116.py` 19 / 19**，并按断言类型分开做反证：
> 7 条**本批专属口径**在 r2 包上 **7/7 全部翻红** —— `sysinfo.links` 五键（旧）vs 只剩 repo（新）、
> `open_url` 的 `releases` key 200（旧）vs 400（新）、关于页打开按钮 5 个（旧）vs 1 个（新）、
> `data-about-copy` 与 `.about-links` 旧包有、新包无、四个次级入口旧包有、新包无；
> 12 条**共有行为**（版本号 / repo 地址 / 未知 key 400 / 传 URL 400 / 非 JSON 403 / GET 404 /
> `about-repo` / `aboutOpen` / `.about-repo` / 左栏 `#posCnt`+「全库」）在 r2 包上仍全部成立
> —— 说明这批不是把整块功能打坏，而是只删了多余入口。

> **tag**：`v2.13.5` 同步到本段所在提交，Release 的 Source code 与附件继续同源。
> 上一轮（r2）那段记录保留原样，它描述的是已归档的那个包。

---

> ## 🔁 V2.13.5 桌面包重打（2026-11-16 · 版本号不变，替换 Release 附件）

> **为什么重打**：V2.13.5 首次打包（11-15）之后，源码又落了四块 —— 自维护三条（test1 已单独验过）、
> 关于页 GitHub 入口、左栏「库 / 位置」两套口径标注、README 改为面向使用者的写法。
> 前三条此前只改了源码、没进包，本次一并打进，包内代码与仓库源码回到同一时点。

> **产物**：`dist-desktop\ComfyMediaViewer Desktop V2.13.5.exe` ·
> **54,905,856 B · md5 `bf9386020e768562046ca89bb64cb1fa`**
> （旧包 54,899,712 B / md5 `aec2e87a748ea47154930466ab5890b6` 已归档
> `backup\desktop-v2135-repack-20261116\old-shell-v2135-20261115.exe`）

> **取证**：PyInstaller 23s → 新侧车 46,862,975 B（md5 `a351167fc6e8fa2e3e6dbfd12ab57221`）→
> `cargo build --release --features custom-protocol`；四格反证 PASS（首个差异 @264 ·
> 新窗口@新壳 6,043,217 / 旧窗口@新壳 −1，旧壳自检 −1）；桌面门禁 `tests/v2135_desktop_check.py`
> **30 / 0 / 2 SKIP**（两项 SKIP 只因缺主人桌面上那张 TE 显示节点真图，与代码无关）；
> 本批功能取证 `dev/_verify_v2135_repack_20261116.py` **16 / 16**（sysinfo.links 五键齐 ·
> `open_url` dry 只回地址不弹窗 · 未知 key 400 · 直接传 URL 400 · text/plain 403 · GET 404 ·
> 关于页分组与左栏计数位/「全库」标注都从新包真取到）；时间线 PASS（无源文件晚于新壳）。

> `-test1` 测试包已归档 `backup\desktop-v2135-test1-superseded-20261116\`，
> `dist-desktop` 收敛回一个 exe。

> **源码同步（tag）**：`v2.13.5` 原本指向首版提交 `b3217e1`（11-15），本次已更新到本段文档
> 与重打代码所在的最新提交。Release 页「Source code (zip / tar.gz)」按 tag 解析，所以现在
> 下到的源码与附件里的 exe 同源。核对方式：`git ls-remote --tags origin v2.13.5` 与
> `git rev-parse HEAD` 返回同一 sha；`raw.githubusercontent.com/…/v2.13.5/README.md` 已是
> 180 行的使用者版，`doc/CHANGELOG.md` 含本段。若需回退到首版源码：
> `git tag -f v2.13.5 b3217e1 && git push origin refs/tags/v2.13.5 --force`。

---

## 已随 V2.13.5 第二次重打包（2026-11-16）· 调整 · 关于页「项目」只留仓库地址

**用户反馈**：设置里的「项目」东西太多，完全没必要，只要留 GitHub 地址和跳转，其他都删掉。

| 项 | 改前 | 改后 |
|---|---|---|
| 关于页「项目」分组 | 地址 + 「在 GitHub 打开」+「复制地址」，下挂版本发布 / 问题反馈 / MIT 许可 / 模型说明 四个按钮，外加一行说明 | 地址 + 「在 GitHub 打开」 |
| `ABOUT_LINKS` | 5 个 key | 只留 `repo`；**保留枚举结构**，`/api/open_url` 仍只认 key、不接收任意 URL |
| 复制地址 | 独立按钮 | 按钮撤掉；地址本身可整段选中（`user-select:all`），弹窗被拦或后端打不开时仍自动复制并提示，入口不会因此失效 |
| 样式 | `.about-acts` / `.about-links` 两套 | 只留 `.about-acts`；窄屏换行规则不变 |

**没丢的东西**：`LICENSE` 与 `models/nsfw/NOTICE.md` 仍然随包分发，第三方说明在模型目录里，不靠关于页的链接背书。

**验证**：

| 门禁 | 结果 |
|---|---|
| `dev/_verify_about_api.py` | **11 / 11**（`links` 只剩 `repo` · `releases` 已下线 → 400 · 未知 key 400 · 传 URL 400 · 非环回 Host 403 · `text/plain` 403） |
| `tests/about_github_20261116_check.py` | **16 / 16**（项目分组只剩 1 个按钮 · 五个已删入口在页面上无残留 · 弹窗被拦时退回复制 · 360 / 1280 无溢出 · 桌面壳形态仍走后端） |
| `dev/about_github_20261116_negctl.py` | **7 / 7**（5 条注入各自翻红；字节级还原 md5 一致；复绿 11/11 + 16/16） |

**顺带修掉一处门禁假红**：负控 N4 上一轮以「FATAL 连到的页面不对：about:blank」翻红 —— 看着是红的，实际一条断言都没跑到。原因是 CDP 选 target 时用 `sort` 取首个，Edge 启动瞬间只有 `about:blank` 时会被选中；改成只认 URL 前缀命中的 target、找不到继续等。修后 N4 的红来自真断言（8/16），负控结论才成立。

**打包说明**：版号仍是 `2.13.5`（这批不算功能、不改版本号）。桌面版已重打，`dist-desktop\ComfyMediaViewer Desktop V2.13.5.exe` = **54,902,784 B · md5 `af0cfe88af9a72c5cf879ce3b54924da`**，GitHub Release 附件与正文同步替换；`v2.13.5` tag 一并移到本段所在提交，Source code 与附件同源。

---

## 已随 V2.13.5 重打包（2026-11-16）· 修复 · 左栏「库」的口径标注 + 当前目录张数（2026-11-16）

**用户反馈**：左侧栏「库」下面的统计数字，切换目录后似乎不会变。

**排查结论**：不是回归，是同一列里并列了两套口径，而其中一套没有任何标注。

| 区域 | 数据来源 | 口径 |
|---|---|---|
| 库 · 全部 / 图片 / 视频 | `/api/stats` 的 `nav_stats()` | 根目录含子目录的**全库**数，不随当前目录变化（代码注释与 tooltip 本来就如此，接口也不接收 path） |
| 库 · 工作流 | 同一份提示词索引统计 | 全库 |
| 格式 | 前端 `FMT_COUNTS` 现算 | **当前结果集**（跟着目录与筛选变） |

夹具实测（根 2 张 + A 3 张 + B 2 张）：进 A 后网格 3 张、格式 PNG 3，而库 · 全部仍是 9 —— 两者紧邻且无标注，被读成「数字卡住不动」。

**改法**：

| 改动 | 位置 |
|---|---|
| 库区标题加「全库」；6 行 tooltip 用「全库 · 」与「跨目录 · 」区分 | `frontend/index.html`、`frontend/js/settings.js` |
| 「位置」区标题右侧显示「当前 N 项」：与网格同源（`S.items`），跟随「含子文件夹」开关，不受搜索与筛选影响；顶层（改由根按钮的「N 项」承担）与跨目录视图（收藏 / 最近使用 / 已标记）不显示 | `settings.js` 的 `syncPosCnt()`、`index.html` 的 `#posCnt`、`layout.css` 的 `.lh-note` |
| 350ms 轻量轮询补一次比较：同目录内删图 / 新增也会更新，值不变不碰 DOM | `settings.js` 的 `_lightTick` |
| 说明书「界面布局」表两行同步口径 | `doc/使用说明.md`（docx 重新生成，101,931 → 102,051 B） |

**验证**：

| 门禁 | 结果 |
|---|---|
| `tests/leftnav_scope_20261116_check.py` | **23 / 23**（无头 Edge；顶层 / 子目录 / 「含子文件夹」开关 / 搜索态 / 跨目录视图 / 360px 抽屉） |
| `dev/leftnav_scope_20261116_negctl.py` | **6 / 6**（5 条注入各自翻红对应断言；字节级还原 md5 一致；复绿时为 22/22，补 T01d 后单跑 23/23） |
| `dev/v2135_regress.py` | 19 / 20（唯一 FAIL 为 G: 图库未挂载，`rc=2` 环境缺料） |
| `tests/v2135_docx_verify.py` | 38 / 0 |

**顺带说明**：「生成参数」区的计数同样来自全库索引，本次未加标注（不在用户反馈范围内），若要统一口径可下次一并处理。

---

## 已随 V2.13.5 重打包（2026-11-16）· 功能 · 关于页嵌入 GitHub 入口（2026-11-16）

**要解决的事**：桌面上看完图想反馈问题、查更新日志，只能自己去搜索仓库 —— 软件里没有任何入口。

| 项 | 实现 |
|---|---|
| 地址来源 | `server.py` 的 `ABOUT_LINKS` 是唯一来源，`/api/sysinfo` 的 `links` 下发；前端不硬编码，取不到就显示「—」并禁用按钮（不给死链） |
| 打开方式 | 浏览器顶层页走 `window.open`；桌面壳（iframe 内嵌 / Tauri 顶层）`POST /api/open_url`，由本机后端交给系统默认浏览器 |
| 安全边界 | 只认 5 个枚举 key，**接口不接收任意 URL**；固定 https 域名；`_local_direct()` 拦远端 —— 别人访问你的局域网地址时，不会在你屏幕上弹浏览器 |
| 失败兜底 | 弹窗被拦 / 后端打不开 → 自动复制链接并提示，不装死 |
| 入口 | 关于页「项目」分组：仓库地址 + 打开 / 复制，外加版本发布、问题反馈、MIT 许可、模型说明 |

**位置**：设置 → 关于 → 项目。地址以等宽字体整串显示，窄抽屉下省略并保留 `title`，点「复制地址」可取到完整 URL。

**验证**（均为无头 Edge + 自建空夹具 + 隔离 `LOCALAPPDATA`，不碰真实库）：
- `tests/about_github_20261116_check.py` **16 / 16**：浏览器与 iframe 两种形态各走各的路、复制出口、360 / 1280 双视口无溢出
- `dev/_verify_about_api.py` **11 / 11**：枚举、dry-run、未知 key 400、传 URL 400、非环回 Host 403、非 JSON 403
- 负控 `dev/about_github_20261116_negctl.py` **7 / 7**：5 个注入全部翻红、逐字节还原 md5 一致、复绿 11/11 + 16/16
- 既有回归 `dev/v2135_regress.py` **19 / 20**（唯一 FAIL 为「复制提示词」rc=2 环境缺料，与本次无关）

版本号不动（仍 2.13.5），源码已落地、未打包，按惯例随下次发版收口。

---

## 已随 V2.13.5 重打包（2026-11-16）· 自维护与性能 · 启动清标签 / 缩略图定期 GC / 递归列表一趟（2026-11-15）

**三条同属一类毛病：机制本来就有，但只在「某个时机」跑一次，之后就再也不管了。**

| # | 项 | 改前 | 改后 |
|---|---|---|---|
| P8 | 悬空标签 | 只在换根、或用户点左栏「清理」时才清；不点就一辈子躺在 tags.json 里 | 启动后 25 秒在后台清一次；安全阀全部沿用（根不可读一律不动 / 只碰当前根前缀 / 绝对·比例·小样本三道阈值） |
| P6 | 缩略图缓存 GC | 只在启动时跑一次 —— 托盘常驻或开着不关等于**从不清理**，512MB 上限只在下次重启生效 | 启动一次 + 每 6 小时一次；单轮异常只记日志，循环不倒 |
| P1 | 递归列表计数 | 每个子目录单独调 `_count_media()` 走一遍整棵子树，紧接着递归栈又把同一棵树走一遍 | 同一趟栈遍历里按目录累计直接媒体数，结束后自底向上汇总；整棵树只 scandir 一次 |

**P1 实测**：801 个目录 / 4800 张图，`/api/list?rec=1` **171.3 → 110.2 ms（1.55×）**，
`items` / `dirs` 数量逐字一致（4800 / 50）。夹具是一层 50 个目录 × 每个 16 个子目录 ×
每个 6 张 —— 旧实现的重复量随一级目录数线性增长，正是这次量掉的部分。

**语义差异只有两处，且都是旧写法更差的地方**：① junction / 符号链接指向同一目标时，
旧写法每个父目录各算一遍（重复计数），新写法按全局 visited 只算一次 —— 这类被剪掉的
边角条目会退回旧路径补算，保证卡片数字不变；② depth ≥ 10 的极端深树的归属可能差一层
（10 层以上旧写法本身也不保证）。

**验证**：新门禁 `tests/p8p6p1_20261115_check.py` **26 / 0**（静态 7 · 模块行为 9 · 端点 10）；
负控 `dev/p8p6p1_20261115_negctl.py` **9 / 9 咬住** + md5 逐字节还原 + 复绿；
`dev/v2135_regress.py` **20 / 20**。

---

> ## 🚀 V2.13.5 · 存量收口（2026-11-15 · 修复 + 性能版）

> **本版发什么**：V2.13.4（11-11 打包）之后到 11-15 之间累积的**全部「只改源码 · 未打包」**改动，
> 一次发出 —— 下面每条原先都标着「未发版」，现在统一改成「已随 V2.13.5 发版」。共 **9 块**：

> ① **三个真缺陷**：`TE_text_display` 显示节点让提示词读成「上一张图」（还混进负面段与
> `SETTINGS:` 调试尾注，`PARSER_VER` 21→22）；查重扫不到全库（覆盖率上限 25%）且坏图被静默
> 当成「不重复」；六条「每天都会硌一下」的交互缺陷（批量选择跨筛选静默多删 / 视频进度条残留 /
> 打标后快捷键失灵 / 按 P 收起翻页又展开 / 顶栏分辨率为空 / F5 回根目录）。
> ② **两处提速**：提示词搜索不再每次重建 hay（真实库 11941 条 57 → 9 ms）；查重改线程池 +
> 磁盘缓存（单张 42.2 → 7.3 ms，PNG 解码占 93% 的老结论被并行摊掉）。
> ③ **一个补口 + 一处统一**：幽灵标签终于能清（「还有 N 个标签已失效」右侧多了「清理」，
> 带二次确认与三道安全阀）；局域网「复制地址」改走 `mvCopyText` 统一出口
> （`navigator.clipboard` 在 `http://192.168.x.x` 下不存在 ⇒ 那个按钮恰好在唯一需要的场景里必失败）。
> ④ **文档与测试侧**：说明书 PDF 白纸变回彩色（`printBackground` + `print-color-adjust`）、
> V2.13.4 三件套补齐、`p1fix_navview` A06 判据跟上实现（纯测试侧，产品代码零改动）。

> **使用者能感知的五件事**：
>
> ① **有些图的提示词对得上画面了** —— 带文本显示节点的工作流（`TE_text_display`）读出来的是
> **上一张图**的正文。现在优先取 workflow properties 里这一次的真实副本，模板里的
> `POSITIVE / NEGATIVE / SETTINGS` 按标签拆段（只有首行就是标签才认模板），负面已有值不覆盖，
> 用户手改过（`use_edited_text`）一律不动。实测那张 1433 字 → 1594 字，前缀 / 负面 / 尾注全清。
> ② **查重能扫全库了** —— 弹窗加「扫描范围：前 3000 / 全库」；全库约 1.5 分钟、带磁盘缓存后秒级。
> 结论多了分母：状态栏区分「已覆盖全库 / 已达扫描上限」，并把读不出来的张数单独报出来。
> ③ **六处交互不再硌人** —— 批量条如实写「已选 6（5 张不在当前筛选内）」、删除确认框明确
> 警告「筛选外的也会一起删」；视频翻页收掉进度条；打标提交后焦点离开输入框；翻页保留详情面板
> 开合；顶栏分辨率正常显示；F5 回到上次目录（目录没了才回落根）。
> ④ **失效标签能清了** —— 清理按钮二次确认写明「只删记录、不动图片」；盘掉线回
> `409 + unreadable`、安全阀拦下回 `409 + *_guard`，**绝不放行**；换根不误清旧根。
> ⑤ **搜索更快、手机复制地址能用** —— 全库搜索 57 → 9 ms；局域网面板「复制地址」收敛到统一出口。

> **验证**（均为最终跑，逐条对应上面的改动）：

> | 门禁 | 结果 |
> |---|---|
> | `tests/static_check.py`（版本六处 / 资源引用 / 无残留） | **6 / 6** |
> | `tests/display_node_20261115_check.py`（本版核心） | **30 / 0** |
> | `tests/search_hay_20261115_check.py`（P3） | **38 / 0** |
> | `tests/dupes_fast_20261115_check.py`（查重） | **44 / 0** |
> | `tests/p1fix_index_20261019_check.py` | **21 / 21** |
> | `tests/prompt_runtime_20261107_check.py` | **49 / 0** |
> | `tests/meta_compat_20261103_check.py` | **21 / 0** |
> | `tests/p1fix_parsetpl_20261017_check.py` | **66 / 0** |
> | `tests/p1fix_b7stats_20261017_check.py` · `idx_building_check.py` | **57 / 0** · **9 / 9** |
> | `tests/p1fix_navview_20261017_check.py`（A06 已修绿） | **35 / 0** |
> | `tests/pAfix_e5_check.py` · `pAfix_batch_e2_check.py` | **120 / 0** · **92 / 0** |
> | `tests/batchBD_check.py` · `copy_prompt_check.py` · `v4_batchG3_check.py` | **62 / 0** · **26 / 0** · **35 / 0** |
> | `tests/pAfix_e11_check.py` · `pAfix_e12_check.py` | **45 / 0** · **34（ALL PASS）** |
> | `tests/hidden_dirs_20261108_check.py` · `tests/b12_check.py` | **63 / 0** · **193 / 193** |
> | `dev/_probe_ui6_20261115.py`（六条交互实机，headless Edge） | **19 / 0** |
> | `dev/_probe_tag_prune_20261115.py` · `_ui`（后端 · 界面） | **16 / 16** · **18 / 0** |

> 负控（同批）：`dev/display_node_20261115_negctl.py` 6/6 · `dev/search_hay_20261115_negctl.py` 7/7 ·
> `dev/dupes_fast_20261115_negctl.py` 10/10 · `dev/_negctl_ui6_20261115.py` 7/7 ·
> `dev/_negctl_tag_prune_20261115.py` 3/3 —— 全部「按指定注入翻红 + 源码 md5 逐字节还原 + 复跑复绿」。

> 注：更靠下的段落里仍能看到若干「未发版 · …（源码已落地，待随下一版打包）」——那是
> V2.12.9 ~ V2.13.4 期间的**历史留档**，正文里的对照表已逐条标明它们实际随哪一版发出；
> 为不改动史料，标题一律保持原样。本版（V2.13.5）只收口 11-15 这 9 块。

> **产物**：`dist-desktop\ComfyMediaViewer Desktop V2.13.5.exe`（**11-16 重打：54,905,856 B · md5 `bf9386020e768562046ca89bb64cb1fa`**；首版 54,899,712 B / `aec2e87a…` 见顶部「重打」段）＋ `dist\ComfyMediaViewer V2.13.5使用说明.docx`（101,931 B，校验 **38 / 0**）。**首版（11-15）打包取证**：**桌面门禁 `tests/v2135_desktop_check.py` 34 / 0 / 0 SKIP**（含旧包三条反证）、四格反证 PASS（首个差异 @264 —— 新窗口@新壳 6,043,217 / 旧窗口 −1，且旧壳自检 −1）、时间线 PASS、cargo warning 0；`dist-desktop` 与 `dist` 各自收敛到一个文件（V2.13.4 的包与说明书归档 `backup\desktop-converge-20261115\`）。
>
> **说明书正文补齐**（同日 19:10 修订）：首发时 md 只加了「本版亮点」，正文的标签 / 查重 / 批量 / 局域网 / 图片详情 / 快捷键六章仍是旧口径 —— 亮点说「能清失效标签」，读者翻到「五、标签系统」却找不到入口。现已逐条补进对应章节：清理失效标签、查重扫描范围（含「前 3000 张按目录遍历顺序、不保证最新」的诚实说明与缓存判据）、批量条「已选 20（14 张不在当前筛选内）」及删除确认原文、`http://192.168.x.x` 下复制地址修复、翻页保留面板开合 / 打标后快捷键 / 视频翻页收进度条 / 顶栏分辨率、`F5` 回上次目录、搜索 57→10 毫秒实测。docx 由 md 整体重生成（98,624 → 101,931 B），`tests/v2135_docx_verify.py` 同步加 14 条「正文有落点」断言。
>
> **同批还修了三处「内容对、成品烂」的文档缺陷**（19:20）：
> ① 第 509 行把 `PARSER_VER` 写成 **18**（实际 22）；
> ② 「三、浏览图片」那张表在第 4 行没写结尾竖线，后面接了 6 行全角空格续行 ⇒ 表格从这里断裂，后面 18 行在 docx 里变成带竖线的裸文本（现在 5 项右键菜单挪到表后做有序列表，表格恢复 23 行）；
> ③ 生成器不支持「粗体里套代码」，13 处 `**` + 反引号 的写法会把反引号原样漏进成品（另有 1 处粗体跨行未闭合）。已改 `build_manual.py` 的行内解析，并给门禁加了一组「渲染卫生」断言（裸反引号 / 裸粗体记号 / 裸表格行必须为 0），校验数 **33 → 38**，全绿。


> ## 🐞 已随 V2.13.5 发版 · 修复 · 显示节点（TE_text_display）读成「上一张图的提示词」（2026-11-15）
>
> **缘起**：用户桌面 `ComfyUI_01394_.png` 的提示词读出来是
> `POSITIVE: 2girls, …, 森林 / 性行为 …` + `NEGATIVE: …` + `SETTINGS: Quality=…`，
> 而画面是白蕾丝单人室内照 —— 内容、结构、前缀全错。
>
> ### 三条独立的毛病叠在一起
>
> | # | 现象 | 根因 |
> |---|---|---|
> | 1 | 正文是**上一张图**的 | `CLIPTextEncode.text` 连到 `TE_text_display`。该节点在 API prompt 里的 `inputs.text` 是 `widgets_values[0]`，由插件序列化时写回**旧缓存**（`__teTextDisplayInputText` 自锁），本次真实文本只写在 workflow 的 `properties.te_text_display_preview_text` / `_source_text` 里（`onExecuted` 写入） |
> | 2 | 正向里混进一整段负面 | 显示串是模板 `POSITIVE: …\nNEGATIVE: …\nSETTINGS: …`，旧逻辑整段当正向 |
> | 3 | 后缀带一行调试参数 | 同上，`SETTINGS: Quality=高质量, Weights(…)` 是插件输出的一部分，不是提示词 |
>
> ### 改动
>
> | 位置 | 改动 |
> |---|---|
> | `server.py` `_split_display_text` | 按 `POSITIVE/NEGATIVE/SETTINGS` 标签切段；**只有首行就是标签**才认模板（正文里写 `NEGATIVE:` 不误切） |
> | `server.py` `_fix_display_text` | 白名单 class（`*te_text_display*`）：优先取 workflow properties 里的本次副本；没有副本则用切段后的 POSITIVE；负面已有值时不覆盖；`use_edited_text=true` 一律不动 |
> | `server.py` `parse_meta` | 解析出口统一调用 —— 图片 / 视频 / 详情页 / 索引共用一条路，一处收口 |
> | `server.py` `PARSER_VER` | 21 → **22**（否则已索引的老图仍吃旧结果） |
>
> **不动手的三条边界**（都有用例守着）：正向不等于这段显示串 ⇒ 不动；class 不在白名单 ⇒ 不动；
> 用户手动编辑过（`use_edited_text`）⇒ 不动。畸形 workflow 只当作「没有副本」，仍走兜底切段。
>
> ### 效果（那张真图）
>
> | | 改前 | 改后 |
> |---|---|---|
> | 正向长度 | 1433 字 | 1594 字 |
> | 开头 | `POSITIVE: 2girls, …` | `A young woman sits gracefully on a wooden floor, …` |
> | 混入的负面 | 有（模板 NEGATIVE 段） | 无 |
> | 混入的 `SETTINGS:` | 有 | 无 |
>
> ### 验证
>
> | 项 | 结果 |
> |---|---|
> | 新增门禁 `tests/display_node_20261115_check.py` | **30 / 0**（A 静态 5 · B 纯函数 15 · C 端到端解析链 5 · D 端点 5） |
> | 新增负控 `dev/display_node_20261115_negctl.py` | **6 / 6 咬住**，`server.py` md5 逐字节还原、复绿 OK |
> | 既有门禁 | prompt_runtime 49/0 · parsetpl 66/0 · meta_compat 21/0 · meta_stages 24 · meta_compat_02 27/0 · prompt_visual_lora 32/0 · p1fix_b4 全绿 |
>
> ### 顺手修的两处门禁腐烂
>
> - `p1fix_b4` **A5** 判据还断言「装载段里出现 `_idx_entry_ok(`」—— P3 把过滤收进 `_load_idx_map` 后
>   该字符串不在装载段了（功能正常、判据过期）。改成「装载段调用 `_load_idx_map` 且该函数体内有类型闸」。
> - `_p1fix_b4_negctl` 的 **N1 / N3 锚点早已失效**（N3 是 10-28 X2 修复后就烂的，与本次无关）：
>   N1 跟着搬进 `_load_idx_map`，N3 改锚到 `if not NSFW_ENGINE.warm(model):`。现在 4/4 全咬住。
>
> 版本号按用户指定取 **2.13.5**（发版时统一收口）。

---

> ## ⚡ 已随 V2.13.5 发版 · 性能 · 搜索不再每次重建 hay（P3，2026-11-15）
>
> **缘起**：后端审查清单里的 P3。`search_index` 对**全库每条**都做
> `"\n".join((pos, neg, model, loras))` 再 `.lower()`，而绝大多数图在第一个关键词
> 就落选 —— 整段提示词被白复制两遍。本机 11942 条实测：这一步 57 ms，真正干活的
> 部分不到 10 ms。搜索结果页是打字即搜的路径，这笔开销每次按键都要付。
>
> ### 改动
>
> | 位置 | 改动 |
> |---|---|
> | `server.py` `_hay_of` | 新增：四段字段的**唯一**拼法（构造与兜底同源，顺序只写一处） |
> | `server.py` `_index_entry` | 解析每条图时预算 `_low`（小写版），随条目常驻内存 |
> | `server.py` `_strip_derived` | 落盘前剥掉所有 `_` 前缀键 —— **约定「`_` = 只活在内存」**，索引文件不翻倍 |
> | `server.py` `_load_idx_map` | 装载口收拢为函数：过滤坏条目 + 给老缓存补 `_low`（顺带修好被改坏的 `_low`） |
> | `server.py` `search_index` | 直接读 `e.get("_low")`；原始大小写的 hay **只在命中后**才拼（摘要要用） |
> | `server.py` `_index_builder` | 「读缓存文件 + 过滤 + 补 `_low`」整段搬出 `IDX_LOCK`：本来就不该占着锁做几百毫秒的 IO |
>
> ### 实测（真实库 11943 条 / 23.7 MB，离线直调，非估数）
>
> | 查询 | 改前 | 改后 | 提速 | 命中 |
> |---|---|---|---|---|
> | `1girl` | 57.3 ms | 9.1 ms | 6.3× | 3331 |
> | `masterpiece` | 57.6 ms | 9.8 ms | 5.9× | 4724 |
> | `lora` | 61.5 ms | 12.5 ms | 4.9× | 3189 |
> | `a`（几乎全命中） | 51.5 ms | 7.2 ms | 7.2× | 11940 |
>
> 代价（一次性 / 常驻）：
>
> - 装载补 `_low`：**68 ms**，只发生在后台构建线程启动时（原来读 23.7 MB JSON 就要 154 ms）
> - 常驻内存：**+18.3 MB**（`_low` 是索引文本的小写副本）
> - 落盘：剥离后重新序列化 **24,870,069 字节 = 磁盘上原文件字节数，差 0**
>
> ### 验证
>
> | 项 | 结果 |
> |---|---|
> | 新增门禁 `tests/search_hay_20261115_check.py` | **38 / 0**（A 静态 8 · B 纯函数 19 · C 落盘往返 4 · D 端点实测 7，含**重启后**走缓存装载的真实路径） |
> | 新增负控 `dev/search_hay_20261115_negctl.py` | **7 / 7 咬住期望断言**，`server.py` md5 逐字节还原、复绿 OK |
> | 真实库离线核对 `dev/_probe_search_real_20261115.py` | 补漏 0 条 · 两条路径命中数一致 · 落盘字节差 0 |
> | 既有门禁 | `p1fix_index` 21/21 · `pAfix_e11` 45/0 · `pAfix_e12` 34 · `b12` 193/193 · `hidden_dirs` 63/0 · `p1fix_navview` 35/0 · `idx_building` 9/9 · `b7stats` 57/0 · `dupes_fast` 44/0 |
>
> ### 顺手修掉一条既有红
>
> `p1fix_index` 的 **A08** 一直红着：判据仍是「`failed.append(` + `except Exception as ex:`」，
> 而查重那刀已改成线程池（`bad.add(fp)` → 按扫描顺序回填 `failed`）。**判据换形不放松语义** ——
> 仍要求「失败被记下 + 按顺序回填 + 数量回传」三件齐全，负控 A08 注入照样咬住。
>
> ### 刻意没做
>
> - 没把 `_low` 落盘（省 68 ms 装载，换来索引文件翻倍 —— 不值）。
> - 没改摘要的大小区写入口径：`low.find()` 的下标直接用于原文切片，遇到 `ß`/`İ` 这类
>   lower 后长度变化的字符会偏移一位。这是**改前就存在**的行为，本次保持逐字一致，
>   没有顺手改（会改变摘要窗口，属于另一件事）。
>
> 版本号按用户指定取 **2.13.5**（发版时统一收口）。

---

> ## ⚡ 已随 V2.13.5 发版 · 性能 · 查重三连第一刀：覆盖率 + 解码成本 + 结论可信度（2026-11-15）
>
> **缘起**：全面审查后唯一「值得整批返工」的一块。查重同时有三个问题，叠起来会让用户
> 得到一个**假的「没有重复图」结论**：① 扫描预算写死 3000、端点不收参数（11942 张的库
> 只覆盖 25%）；② 每张图整幅解码只为算 9×8（42ms/张，单线程全库 8.4 分钟）；
> ③ 结论有上限却没人说明（组数 100、解码失败只留日志、界面从不显示）。
>
> ### 先量再改：瓶颈不是哈希，是解码
>
> | 环节 | 单张耗时 | 占比 |
> |---|---|---|
> | PNG 解码 | 35.4 ms | 93% |
> | convert("L") | 1.6 ms | 4% |
> | resize 9×8 | 0.7 ms | 2% |
> | exif_transpose | 1.8 ms | 1% |
>
> 所以「把 9×8 算快一点」毫无意义。真正有效的是**线程并行**（PNG 解码在 zlib 里释放 GIL）：
> 1 线程 42.2 → 2 线程 20.8 → 4 线程 11.7 → **8 线程 7.3 ms/张**（5.8 倍）。
>
> **被否决的方案：改用 320px 缩略图算哈希。** 实测本机缩略图命中率只有 15%（`thumbs/`
> 里 7246 个文件只有 1813 个对应当前库），而且缩略图算出的哈希与原图有 **15% 相差 1 位** ——
> 会把「完全重复」悄悄降级成「相似」，让「一键全删」失效。用 15% 的覆盖率换这个代价不值。
> （探针留在 `dev/_probe_dupes_hash_20261115.py`，可复跑。）
>
> ### 改动
>
> | 位置 | 改动 |
> |---|---|
> | `server.py` `_dhash` | 仅在真有 EXIF 方向标记时才 `exif_transpose`（PNG 实测 80/80 无标记，省一次全尺寸复制）；`getdata()` → `tobytes()`。**两者都不改变像素** —— 与旧实现逐张对比 200/200 哈希完全一致 |
> | `server.py` `_dh_*` | 新增 dHash 磁盘缓存 `dupe_hashes.json`（`{path: [mtime_ns, size, hash]}`，带 `ver`）。判重口径与索引一致（`mtime_ns` + `size`，秒级 mtime 抓不住「同一秒内同尺寸覆盖」）；落盘用唯一名 tmp + fsync + replace，写失败只记日志、不影响查重结果 |
> | `server.py` `find_dupes` | 哈希阶段改线程池（`DH_WORKERS = min(8, cpu)`）；结果按**扫描顺序**回填，`failed_names` 与分组因此可复现；`limit<=0` 表示不设上限；只有**未截断**的扫描才 prune 缓存（截断时没扫到 ≠ 文件没了） |
> | `server.py` `/api/dupes` | 新增 `limit` / `near` 参数（`limit=0\\|all` ⇒ 全库），带钳位（`limit ≤ 200000`、`near 0~16`），非整数直接 400；返回值新增 `limit`（0=本次全库） |
> | `frontend/js/extras.js` | 弹窗加「扫描范围：前 3000 张 / 全库」并记进偏好；状态文案区分「已覆盖全库」「已达上限」；**新增「另有 N 张无法解码，未参与比对」**——后端早就返回 `failed`，此前界面从不显示 |
>
> ### 实测
>
> | 场景 | 结果 |
> |---|---|
> | 单张 dHash（真实 4K PNG，200 张抽样） | 42.2 ms → **7.3 ms**（8 线程） |
> | 全库 11942 张首次扫描 | 折算约 **1.5 分钟**（原单线程约 8.4 分钟） |
> | 同库第二次扫描（缓存命中） | 只 stat、不解码；300 张夹具实测 **0.00s**，只重算新增/改动的那几张 |
> | 哈希正确性 | 与旧实现逐张对比 **200/200 完全一致** |
>
> ### 验证
>
> | 项 | 结果 |
> |---|---|
> | 新增门禁 `tests/dupes_fast_20261115_check.py` | **44 / 0**（A 静态 11 · B 纯函数实测 20 · C 前端静态 5 · D 端点实测 8） |
> | 新增负控 `dev/dupes_fast_20261115_negctl.py` | **10 / 10 咬住期望断言**，两文件 md5 逐字节还原、复绿 OK |
> | 新增实机探针 `dev/_probe_dupes_ui_20261115.py`（headless Edge + 自建夹具） | **11 / 0**：弹窗有两个选项、宽屏/720×480 均不溢出、全库模式真的发出 `limit=0`、分组正常渲染 |
> | 既有门禁 `pAfix_e11` · `pAfix_e12` · `b12` · `hidden_dirs` | 45/0 · 34 · 193/193 · 63/0 |
>
> **顺带堵住一个自己踩出来的坑**：缓存落盘起初是无条件的，结果 `pAfix_e12` 把
> `find_dupes` 当普通函数调（夹具在临时目录），一行就把 40 条临时路径写进了用户真实的
> `dupe_hashes.json`。现在只有「扫描根在当前图库内」才落盘，并加了 B20 守这条 ——
> 临时目录里的调用再也不碰真实数据目录。
>
> ### 明确没做
>
> **后台任务 + 进度条 + 取消**（原计划的第二刀）。实测全库首次 1.5 分钟、带缓存后秒级，
> 现有 300 秒超时与「扫描中…」提示已经够用，再引入一套 job 轮询的收益不足以抵消复杂度。
> 若真机上全库首次明显超过两分钟，再补这一刀。
>
> 版本号按用户指定取 **2.13.5**（发版时统一收口）。

---

> ## 🧪 已随 V2.13.5 发版 · 测试 · `p1fix_navview` A06 判据跟上实现（2026-11-15）
>
> F6 门禁里最后一处常红：A06 断言源码含 `const _orig=fileURL(it.path, it);`，
> 而 `_orig` 早在「双层占位图」那批就改成了
> `scramblePreviewFor(it)?.url || img.dataset.source`（viewer.js:611，`dataset.source`
> 在 :579 由 `fileURL(it.path, it)` 赋值）。**不是回归，是判据没跟上实现。**
>
> 改判据时不放松语义：A06 原本守的是两件事 —— ① `_stageImg=img;` 在 `img.src=_orig;`
> 之前；② `_orig` 能追到**本条目自己的路径**（否则舞台会挂上一张不相干的图）。
> 第 ② 条改成「`_orig` 表达式含 `fileURL(it.path, it)`，或含 `img.dataset.source`
> 且该属性在同一分支里确实由 `fileURL(it.path, it)` 赋值、且赋值在 `_orig` 之前」。
>
> 负控 `dev/p1fix_navview_negctl.py` 同步收边（这次没能直接跑，是因为脚本自己的锚点也过期了）：
>
> | 注入 | 问题 | 处理 |
> |---|---|---|
> | N1 | `releaseStageImg` 已加乱序预览 worker 收尾，整段锚点匹配 0 次 | 重锚到当前函数体（去掉 worker 收尾、只保留「不中止」这一处坏写法） |
> | N6 | `img.src=fileURL(...)` 早变成 `img.src=_orig;`，且与登记行之间隔了一大段占位图代码，**单条 old 串不可能连续命中** | 支持「多步注入」（`old` 传成 list of pairs），先把登记行删掉、再把 `_stageImg=img;` 补到 `img.src=_orig;` 之后 —— 仍是「顺序反了」，不是「删掉登记」 |
> | N16 | `img.onerror` 里多了 `dropPh(true);` | 锚点补上该行 |
> | N18（新增） | 旧判据用字面量，天然测不到「`_orig` 指向别处」 | 注入 `const _orig="";`，要求咬住 A06 |
>
> 结果：门禁 **35/0**（原 34/1）；负控 **18/18 咬住期望断言**、复绿 OK、三个文件 md5 逐字节还原一致。
> 产品代码零改动（只动 `tests/p1fix_navview_20261017_check.py` 与 `dev/p1fix_navview_negctl.py`）。**已随 V2.13.5 发版**。

---

> ## 🐞 已随 V2.13.5 发版 · 修复 · 六条交互缺陷（2026-11-15）
>
> **缘起**：全面审查代码（前端交互 / 后端性能 / ComfyUI 场景三路）后，从一堆候选中
> 复核确证了六条「改法在十行以内、但每天都会硌人」的缺陷。版本号不动（审计修复批次）。
>
> ### 1. 批量选中集不随筛选收敛 —— 会删掉屏幕上从没出现过的图
>
> `batchSel` 跨筛选保留是刻意的（换排序 / 翻页不该丢选择），但此前没有任何地方区分
> 「这张在别的页」与「这张已被筛掉」：勾 20 张 → 左栏点「PNG」→ 屏上只剩 6 张 →
> 批量条仍写「已选 20」→ 点删除，确认框也写「删除选中的 20 个文件」⇒ 14 张被一起删掉。
>
> | 位置 | 改动 |
> |---|---|
> | `filters.js` | `applyFilter` 末尾与 `promptSearch` 切片**之前**发布未分页的文件全集（`window.mvPublishVisible`）；时间轴组头行被自然滤掉 |
> | `batch.js` | `batchHiddenCount()` 按全集算差值；批量条改「已选 6（5 张不在当前筛选内）」；删除确认框新增一段「其中 N 个已被当前筛选隐藏，也会一起删除」；导出对话框同步标注 |
>
> 不裁剪 `batchSel`：裁剪会让「先筛选再切回来」莫名其妙丢选择，而选择本身无害 ——
> 有害的是**不告知就删**。
>
> ### 2. 视频翻到图片，进度条留在屏幕上
>
> `#vidBar` 不属于 `stage` 里的节点，此前只有 `closeLb()` 摘它。看一个视频后按 `→` 翻到图片，
> 底部仍挂着上一段的进度/时间/倍速/音量，而源已被 `removeAttribute("src")` 断掉 ——
> 拖进度、点播放全无反应，必须关掉大图才消失。
> 改动：`viewer.js` 的 `releaseStageVideo()` 里补收 `#vidBar`（同时清 `S.vidInfo`、重算提示条避让），
> 这本就是「切条目与关大图共用一份释放逻辑」该覆盖的地方（`onerror` 分支早就手写过同一步）。
>
> ### 3. 打完标签后 `←` `→` `Esc` 失效
>
> 全局快捷键对 `INPUT` 一律让路，而标签提交后 `inp.focus()` 把焦点留在框里。
> **实测修正了原判断**：成功路径下 `tagAdd()` 会 `renderTagPanel()` 重建面板，
> 旧 input 被摘出 DOM、焦点自然落回 `body` —— 那里本来就没问题。
> 真正留得住焦点的是**早退分支**（重复标签 / 标签名非法 / 请求失败），
> 这些分支不重建面板，`focus()` 就真的把焦点扣住了。
> 改动：`tags.js` 两个提交出口都改为 `inp.blur()`。
>
> ### 4. 按 P 收起详情面板，翻页又自己展开
>
> `settings.js` 的 `openLb` wrapper 每次调用都 `toggleSide(false)`，而翻页（←/→、胶片条）
> 也走它。改动：只在**大图原本关着**（真正的一次打开）时展开，翻页保留用户当前开合状态。
>
> ### 5. 大图顶栏分辨率位永远是空的
>
> `settings.js` 在 `_openLbOrig()` 返回的那一刻**同步**读 `S.curMeta`，而 `openLb` 在第一个
> `await` 之前就把它置成 `null`，真正赋值要等 `/api/meta` 回来 ⇒ 读到的必然是 null。
> 改动：等 promise 落定后再填，并复核 `curIdx()` 没被翻页顶掉（与 `openLb` 内部丢弃迟到响应同判据）。
>
> ### 6. F5 之后永远回到根目录
>
> `boot.js` 写死 `load("")`。改动：`load()` 成功时写 `mv.lastPath`，启动读回；
> 目录被删 / 盘没挂载时 `load` 的 `boot` 分支自动回落根目录（只回落一次，不会无限重试）。
> **刻意不恢复搜索词与筛选**：筛选条件是按目录隔离的，开机自动套上一组看不见来源的条件，
> 比回到干净列表更容易让人困惑。
>
> ### 验证
>
> | 项 | 结果 |
> |---|---|
> | 实机探针 `dev/_probe_ui6_20261115.py`（headless Edge + 自建夹具 + 隔离数据目录） | **19 / 0** |
> | 负控 `dev/_negctl_ui6_20261115.py`（七处注入全部回退旧写法） | **7 / 7 如期变红**，6 个文件逐字节还原一致 |
> | `tests/batchBD_check.py` · `pAfix_batch_e2_check.py` · `pAfix_e5_check.py` · `copy_prompt_check.py` · `v4_batchG3_check.py` | 62/0 · 92/0 · 120/0 · 26/0 · 35/0 |
>
> **负控自身踩到的坑**（记在这里，省得下次重犯）：同一文件有两条注入时，
> 原先每个注入点都从磁盘读原始文件再 `replace`，后写的把前一份**整个覆盖**
> ⇒ T4 的注入静默消失，负控里那条永远「没变红」，看起来像修复无效。
> 现改为按文件累积 `pending`，每个注入点都在前一条注入后的结果上做。
>
> `tests/p1fix_navview_20261017_check.py` 当时还剩 1 条既有红（A06 要求 `const _orig=fileURL(...)`，
> 而代码在解混淆预览那批已改成 `scramblePreviewFor(it)?.url || img.dataset.source`）——
> 门禁判据没跟上实现，与本次六条无关。**已于同日单独修绿**，见上一条「测试 · A06 判据跟上实现」。

---

> ## 📄 已随 V2.13.5 发版 · 文档 · PDF 观感修复：白纸变回彩色（2026-11-15）
>
> **缘起**：三件套补完之后用户一句「PDF 的视觉效果比 HTML 差好多」。
> 查下来不是错觉：PDF 里**封面深色渐变、章节编号方块、NOTE 蓝底、卡片渐变、
> 表头底纹、行内代码底全部消失**，只剩白底加细线 —— 和 HTML 是两个东西。
>
> ### 根因
>
> | 层 | 病灶 |
> |---|---|
> | 打印参数 | `Page.printToPDF` 传的是 `printBackground: False` ⇒ 一切 `background` 都不画 |
> | 模板妥协 | `@media print` 里写着「浏览器默认不打印背景色，深底白字会变成一片白」，据此把封面改成了白底 + 细框。**这句话在当时是对的**，但开了 `printBackground` 之后，它就变成了纯粹的损失 |
> | 门禁盲区 | 当时 17 条断言一条都没报 —— 它们只看「文件在不在 / 页数 / 文字在不在」，**看不见颜色** |
>
> ### 改动
>
> | 位置 | 改动 |
> |---|---|
> | `dev/_docgen_v2134.py` | `printBackground` → **True**；A4 加页脚（版本号 + `n / 总数`），手机版不加（窄纸挤） |
> | 模板 `@media print` | 删掉整段「封面退白」妥协，恢复深色渐变；`body` 与 `.cover` 补 `print-color-adjust:exact`（它比 `printBackground` 更硬：实测关掉参数背景照样印得出来，等于双保险）；封面圆角 22px→12px、网格纹理在纸上关掉（34px 网点叠印会发脏） |
> | 目录 | 从 `display:none` 改为**保留**（PDF 阅读器能识别锚点链接，13 章没目录翻起来太费劲）；底色压成极浅蓝白 |
> | 手机版 | 目录改**两列**（单列要 110mm，封面之后只剩 90mm，整块会掉到第 2 页、把封面那页空掉大半） |
>
> ### 页数
>
> | 文件 | 改前 | 改后 |
> |---|---|---|
> | A4 PDF | 14 页 | **15 页**（多出来的正是目录那一页） |
> | 手机版 PDF | 21 页 | **20 页**（目录并回封面页，反而少一页） |
>
> ### 试过但**不采用**的两条（都实测过，写在这里省得以后重犯）
>
> | 试法 | 实测结果 | 结论 |
> |---|---|---|
> | 把目录行距 / 留白再收紧一档 | p1 底部空白 50mm → **72mm**，总空白 728 → 750mm，页数不变 | 目录变矮只是把空白从目录挪到了页尾，负收益 |
> | 图与图注间距压到 1/2mm + 图注 6px | 总空白 728 → **735mm** | 大图翻页像多米诺，前面省下的几毫米会改变后面所有块的位置，省不出整页 |
> | 给 `figure img` 加 `max-height` 104 / 110mm | 页数、空白**一个数字都没变** | 图本身就在 104mm 上下，不是图太大，是「每章一张大图」的结构决定 |
>
> 剩下的页尾空白（p2 / p10 / p11 各 100mm 左右）**是结构性的**，不改内容组织消不掉。
> 已如实记在这儿，不再反复微调。
>
> ### 追加：左侧那条「裁切线」（同日第二轮）
>
> **缘起**：用户「PDF 的画面左侧有一个很生硬的裁切线痕迹，小标题数字左侧的蓝色阴影都被裁切了」。
>
> **实测**：内容框左缘 **13.97mm** 处，灰度从 255 一步跳到 211 —— 一个像素宽，锐利得不像渐变。
>
> **根因**：Chrome 打印只画**页面内容框以内**的像素。原来 `@page` 左右 14mm、`body` 内边距 0，
> 内容框边缘就等于正文边缘；编号方块（`box-shadow:0 5px 14px`）与截图卡片（`0 14px 34px`）
> 的投影本来就该往左晕出去，越线部分被**整块丢弃**，于是留下一条直边。
>
> **改法（A4）**：把侧边留白拆成「`@page` 10mm + `body` 4mm」—— 相加仍是 14mm，
> **版心宽度、分页、页脚位置全不变**（实测页脚与正文都仍从 14.0mm 起），
> 但多出 4mm **内容框以内**的余量；`.shot` 的 34px 模糊在纸上收成 10px（≈2.6mm），正好落在余量内。
>
> **手机版不照搬**：92mm 窄纸放不下 4mm 余量。试过「`@page` 2mm + `body` 3mm」，
> 正文宽度名义不变，但图按页框重排、图高多出 7%，**页数 20 → 22**。
> 改为打印时直接关掉装饰投影（窄纸上本来也看不出立体感），页数保持 **20**。
>
> | 量测项 | 改前 | 改后 |
> |---|---|---|
> | 内容框左缘 | 255 → 211（一像素硬跳） | 255 → 253 → 247 → 239（10mm 起逐格淡出） |
> | A4 页数 | 15 | **15**（不变） |
> | 手机版页数 | 20 | **20**（不变） |
>
> ### 验证
>
> | 项 | 结果 |
> |---|---|
> | `tests/doc_v2134_verify.py` | **23 / 23**（原 17 条 + D15 封面仍深色 / D16 强制输出背景 / D17 提示框与编号保留底色 / D18 生成脚本开着 printBackground / D19 打印留白够投影淡出 / D20 手机版关闭装饰投影） |
> | `dev/_negctl_doc_v2134.py` | **9 / 9**：逐条注入 ⇒ D15 封面改白底红、D16 去 `exact` 红（读到 `economy`）、D17 提示框改纯白红、D18 `printBackground:False` 红、D19 去掉正文内边距红（读到 `0/0 px`）、D20 手机版恢复投影红；**全部目标文件 md5 还原一致** |
> | 目视 | A4 第 1 页（封面 + 目录）、第 3 页（截图 + 编号图例）、手机版第 1 页（封面 + 两列目录 + 第一章开头）与第 3 页，色块、编号、页码均正常；左侧硬边消失 |
>
> **已随 V2.13.5 发版**：程序一行没动，只补文档导出件。

---

> ## 📄 已随 V2.13.5 发版 · 文档 · V2.13.4 三件套补齐（2026-11-15）
>
> **缘起**：`doc/` 下的说明书三件（HTML / A4 PDF / 手机版 PDF）停在 **11-05 的 V2.13.2**，
> 而 `dist/` 里的 docx 已是 V2.13.4 —— 网页版与打印版落后两个版本，缺了局域网、大图右键、
> 像素快查、隐藏文件夹、混淆副本、最近使用 / 收藏分类清理这些新东西。
>
> ### 内容
>
> | 位置 | 改动 |
> |---|---|
> | 新增 **09 手机与另一台电脑** | V2.13.3 的局域网访问（三步进 / 6 位验证码规矩 / 手机只读边界 / 明文 HTTP 提醒）；后续章节 09→10…12→13 |
> | `01 第一次打开` | 常用目录下拉里可点 `×` 删掉（当前正在看的删不了，会说明原因） |
> | `03 找图` | 「不再显示此文件夹」：列表 / 计数 / 搜索 / 标签 / 查重一起跳过，9 秒可撤销 |
> | `04 看图` | 卡片 4 → 7 张：大图右键（复制图片不含元数据 / 含元数据 / 路径 / 查看器 / 另存为 / 混淆 / 定位）、像素快查、提示词读不到的四种成因 |
> | `06 批量整理` | 收藏分类右键重命名 / 删除；最近使用单条移除与整体清空（都只删记录） |
> | `07 清理` | 失效标签的计数口径与换根自动清理；混淆副本（`_混淆\`，原图不动） |
> | `13 数据与 FAQ` | 隐私条目补「局域网默认关闭」；FAQ +3 条（手机为何删不掉 / 标签数字变少 / 噪点副本是什么） |
> | 封面 | 版本号 V2.13.4；meta 加「手机 / 另一台电脑也能看」 |
>
> **刻意没写进去的一条**：11-15 刚做的「失效标签清理按钮」（R13）。
> V2.13.4 的 exe 里还没有这个按钮，文档若写了，用户会去找一个不存在的东西。
> 段落后已按**当前形态**描述（计数口径 + 换根自动清理），等下一版发版时再补按钮。
>
> ### 技术
>
> | 项 | 说明 |
> |---|---|
> | 截图复用 | 旧图目录（`D:\WB\_docshot_1105\img`）已不在，8 张界面图**从旧 HTML 里抽 base64** 复用 —— 两者同出一模板，`@@IMGxx@@` 与图片的出现顺序一一对应 |
> | PDF 打印 | **Edge 已废弃 `--print-to-pdf`**（退出码 0 但一个文件都不产出，旧 `_docpdf_1105.py` 因此失效）⇒ 改走 CDP `Page.printToPDF` + `preferCSSPageSize`，A4 与手机版共用一条路径 |
> | 手机版 | 仍靠注入 `@page{size:92mm 168mm}` 覆写纸张；页数 16 → **20** |
> | 旧版归档 | V2.13.2 三件移入 `backup/doc-v2132-20261115/`，`doc/` 只留当前版本 |
>
> ### 验证
>
> | 项 | 结果 |
> |---|---|
> | `tests/doc_v2134_verify.py`（当时 17 条：存在性 / 页数 / 13 章 / 13 锚点 / 8 图解码 / 新增内容 / 三档视口 / 无脚本异常） | **17 / 17**（当晚又补了 D15~D18 的打印形态断言，见上一节） |
> | `dev/_negctl_doc_v2134.py`（当时 3 条注入逐个跑全门禁） | **3 / 3**：改图片 MIME→D8 红、断一个锚点→D10 红、删「像素快查」→D12 红；产物 md5 还原一致 |
> | 页数 | A4 **15** 页（原 11，其中 1 页是当晚补的目录）、手机版 **20** 页（原 16） |
>
> **已随 V2.13.5 发版**：程序未动，只补 `doc/` 下的文档导出件。

---

> ## 🧹 已随 V2.13.5 发版 · 新功能 · 幽灵标签清理入口（2026-11-15 · R13）
>
> **缘起**：上一轮清账时列出的「唯一一个产品功能缺口」。标签计数口径早在第 16 级
> 就分清了「在图库里看得到的」与「指向已不存在文件的」—— 左栏因此会显示
> 「还有 N 个标签已失效」。但那句话**没有出口**：`prune_tags()` 只在换根迁移时被调用，
> 启动时只清收藏不清标签。用户在应用外删掉图、或把图换成 `.txt` 之后，
> `tags.json` 里那条键永久占着，界面上看得见、清不掉，只能等换根或手工改 JSON。
>
> ### 后端
>
> | 位置 | 改动 |
> |---|---|
> | `POST /api/tags` | 新增 `op:"prune"` → `tag_prune_view()` |
> | `server.py` · `tag_prune_view()` | 主流程：预检根可读 → 记清前失效数 → `prune_tags()` → 回 `removed / before / dangling` |
> | `server.py` · `prune_tags()` | 新增可选出参 `why`，透传给 `_prune_dangling`；写盘失败记 `save_failed` |
> | `server.py` · `_prune_dangling()` | 新增可选出参 `why`，把「为什么没清」写成 `reason`（`unreadable` / `abs_guard` / `ratio_guard` / `small_guard` / `clean` / `ok`） |
> | `server.py` · `_prune_why()` | 新 helper，`why is None` 时零开销（启动时的自动清理完全不受影响） |
>
> **为什么要有 `why`**：改之前三种完全不同的情况 —— 根不可读、安全阀拦下、真没有悬空条目 ——
> 一律 `return []`，调用方只能看到「清理了 0 条」。对启动时的自动清理无所谓，
> 对一个**用户主动点的按钮**就是「点了没反应」，说不清是没东西可清还是盘掉线了。
>
> ### 三道保护（每条都对应「自动清理能做、按钮不能做」的差别）
>
> 1. **根不可读一律不动**：外接盘掉线时 `scandir` 就失败，此时任何「文件不存在」的判断都是假的，
>    一按钮就能把整库标签清空 ⇒ 直接 `409 + reason=unreadable`。
> 2. **只清当前根内的键**：`_prune_dangling` 按 root 前缀过滤，换根后旧根的键一条都不碰
>    —— 那是另一个库的数据，不是「失效」。
> 3. **安全阀照旧生效**（绝对 200 条 / 比例 30% / 小样本 8 条）：拦下时回 `409 + *_guard + candidates`，
>    前端提示「疑似盘未就绪，稍后再试」，**绝不放行**。
>
> ### 前端
>
> | 位置 | 改动 |
> |---|---|
> | `frontend/js/tags.js` · `tagStatsNoteRow()` | 「还有 N 个标签已失效」右侧加「清理」按钮（`.c.act`，`data-act="pruneTags"`） |
> | `frontend/js/tags.js` · `pruneDanglingTags()` | 二次确认（标题/正文说明「只删记录，不动任何图片」）→ 调端点 → toast 报告条数 |
> | `frontend/js/tags.js` · `refreshTagStatsAwait()` | 可 `await` 的统计刷新 —— 清理完必须等新数字到手再 `renderTagNav()`，否则 `tagListCache` 还认为旧数组有效，左栏原样重画旧数字 |
> | `frontend/js/tags.js` · `bindTagNav()` | `[data-act]` 单独绑，**不混进 `[data-t]`**（那条路径会把值当标签名去 toggle） |
> | `frontend/css/tags.css` | `.c.act`：复用计数胶囊外形，提一档前景色 + 细边 + 悬停主色；`cursor:pointer` 只给它（外层行是纯文本，不能给手指光标） |
>
> 旧提示语里的「切换目录或重建索引时会自动清理」是**错的**（只有换根会清），已随这次改动删掉。
>
> ### 验证
>
> | 项 | 结果 |
> |---|---|
> | `dev/_probe_tag_prune_20261115.py`（后端 16 条） | **16 / 16** |
> | `dev/_probe_tag_prune_ui_20261115.py`（界面 18 条，含 4 组视口/左栏宽度几何） | **18 / 18** |
> | `dev/_negctl_tag_prune_20261115.py`（3 条注入逐个跑全探针） | **3 / 3，指定用例均转红，源码 md5 还原一致** |
>
> 覆盖要点：外部删图 → `dangling=2` → 清理后表里只剩存活键、原表已备份（`tags.json.<时间戳>.bak`）、
> 重复清理幂等、不动任何图片文件、换根不误清旧根、超阈值 409 且表一个字节没动、根被改名 409。
>
> **顺带修掉探针自己的一个时序竞态**：`window.__errs` 监听器原先在 `document.readyState`
> 就绪**之前**注入，页面还在导航时会落进上一个 JS 世界（四次里一次），
> U7「全程无脚本异常」偶发报 `MISSING` —— **不是产品异常，是探针误报**。
> 注入已挪到就绪判断之后，连跑 4 次 18/18 稳定。
> ⚠️ 同一写法在 `_probe_recent_ui_20261111.py` 等既有探针里还在，属同族隐患（本次未动）。
>
> **已随 V2.13.5 发版**：本次只加了一个端点与一个按钮。

---

> ## 🐞 已随 V2.13.5 发版 · 修复 · 剪贴板统一出口 + 三条陈旧门禁判据（2026-11-15）
>
> **缘起**：V2.13.4 发版后清账，发现三条门禁长期常红（`pAfix_e5` A38 · `pAfix_batch_e2` A41/B20）。
> 逐条回读源码后定性：**两条是判据陈旧**（产品行为没问题，断言还记着旧类名/旧 DOM 结构），
> **一条是产品真缺口** —— 局域网页的「复制地址」按钮，恰好在该功能唯一的使用场景里失灵。
>
> ### 产品改动（2 处代码 + 1 处死规则）
>
> | 位置 | 改前 | 改后 | 为什么 |
> |---|---|---|---|
> | `frontend/js/settings.js` · `#lanCopy` | 裸调 `navigator.clipboard.writeText` | 走 `window.mvCopyText`（app.js） | `navigator.clipboard` 只在**安全上下文**（https / localhost）存在；局域网 `http://192.168.x.x` 下是 `undefined` ⇒ 这个按钮恰好在它唯一被需要的场景里必失败。`mvCopyText` 内建 textarea + `execCommand("copy")` 兜底，本来就是为这条路径写的 |
> | `frontend/js/viewer.js` · `lbCopyPath()` | 自带一份「writeText + textarea 兜底」（19 行） | 一并走 `mvCopyText`，失败文案仍归本函数 | 同一件事两套实现（V37 同族）：gallery.js / nav.js 能复制、大图这里报失败。收敛后 3 个调用点一个出口 |
> | `frontend/css/viewer.css` · `#meta .row.err` | 规则仍在，但全站已无元素使用 | 删除，只留一句历史指路 | 11-08 起空态 / 读失败已升格为 `.mnote` / `.mnote.bad` 框；留着死规则会被误当现役、且与 `.mnote` 同时命中时打架 |
>
> ### 门禁判据（不是产品问题，是断言跟不上实现）
>
> | 门禁 | 旧判据 | 改后 | 定性 |
> |---|---|---|---|
> | `pAfix_e5` A38 | `<div class="row err">` 字面存在 | `<div class="mnote bad">` | 11-08 升格成 `.mnote` 框；`j.metaError` 分支与 `.mnote.bad` 红框都在 ⇒ 旧断言永远红 |
> | `pAfix_e5` A41 | `#meta .row.err{` 规则存在 | `#meta .mnote.bad{` | 同上（跟着现役出口走，别记死历史类名） |
> | `pAfix_batch_e2` B20 | `#stage img` 的 `alt` 非空 | `#stage img:not(.lb-ph)` 的 `alt` 非空 | 10-31 双层图（占位层 + 原图层）后，`querySelector` 先命中占位层，而它 `alt=""` 是**正确**的装饰图写法；真图层 `img.alt=it.name`（viewer.js:576） |
>
> ### 负控（顺带修掉 6 条静默失效 / 污染源）
>
> - **`pAfix_e5` N10**：锚点含 `$("#filter").value` —— H2 批次删掉 `#filter` 后该串消失 ⇒ 注入命中 0 次，
>   **A9b（库树体内不许有 rootDisplayName）长期无人看守**。另：`settings.js` 是 **CRLF**，而锚点用 `\n` 拼两行，
>   即便串还在也永远命中 0 次 ⇒ 换成单行锚点。
> - **`pAfix_batch_e2` 的 `rd()` 缺 `newline=""`** —— 一旦注入目标落在 CRLF 文件（`settings.js`）上，
>   还原时会把**整个文件 179 KB 的换行符改成 LF**：逻辑没错但字节级 md5 全变，收尾自检报 DIRTY，
>   还把「注入残留」和「换行符被顺手改掉」混成一件事。**已实测踩到一次并逐字节还原**（md5 与事故前一致）。
> - **T1 / T2**：`_ONERR` 锚点缺 10-31 新增的 `dropPh(true);` ⇒ 长期 ERR（A1/A2 无负控）。
> - **T10**：`openLb` 里 `releaseStageVideo();` 有**两处**，只删一处时 A17 仍绿（注入白跑）。
> - **T14**：锚点 `window.addEventListener("resize", closeRootMenu)` 已随「具名句柄 `_rmScrollH`」重构消失。
> - **T19**：`esc(it.name)+'」` 出现 2 次，`n=1` 必然抛错。
>
> ### 验证
>
> | 项 | 改前 | 改后 |
> |---|---|---|
> | `tests/pAfix_e5_check.py` | PASS 119 / **FAIL 1**（A38） | **PASS 120 / FAIL 0** |
> | `tests/pAfix_batch_e2_check.py` | PASS 90 / **FAIL 2**（A41 / B20） | **PASS 92 / FAIL 0** |
> | `dev/pAfix_e5_negctl.py`（A 段 59 条） | 58 成立 / 1 不成立（N10 静默失效） | **59 / 0 · ALL CLEAN** |
> | `dev/pAfix_batch_e2_negctl.py`（21 条） | 16 成立 / **1 不成立 / 4 异常** / settings.js DIRTY | **21 / 0 / 0 · ALL CLEAN** |
> | `node --check` viewer.js / settings.js | —— | 均 OK |
>
> **已随 V2.13.5 发版**：本次只改前端两处复制调用 + 测试侧判据。
> 局域网页「复制地址」的实际修复效果要等下次打包后，在手机用 `http://192.168.x.x` 打开才能验。


---

> ## 🚀 V2.13.4 · 存量收口（2026-11-11 · 功能版）

> **本版发什么**：V2.13.3（11-08 打包）之后到 11-11 之间累积的**全部「只改源码 · 未打包」**改动，一次发出 ——
> 下面每条原先都标着「未发版」，现在统一改成「已随 V2.13.4 发版」。共 **11 块**：

> ① **11-08 三块**：隐藏不想看到的子文件夹 / 收藏分类可重命名·删除 / 图片混淆·解混淆；
> ② **11-09 三块**：第三方 V2.13.2 StartupFixed 合版（桌面壳启动修复 + 局域网白名单 + 混淆只留前端）、
> 软件内拖动缩略图被当成外部原图、像素快查补可见入口；
> ③ **11-10 一块**：启动日志不再往程序旁扔文件；
> ④ **11-11 四块**：第三方开发者包合入（**LoRA 双站链接** + 启动写盘预检）、
> 原生 `CLIPTextEncode` 里的 `<lora:…>` 不再当 LoRA（`PARSER_VER` 20→21）、
> **常用目录可移除**、**「最近使用」可移除单条·清空**（并清掉删根留下的隐藏名单孤儿）。

> **使用者能感知的六件事**：

> ① **每条 LoRA 右边多了两个 C 站入口** —— 分段胶囊 `[R│C] ↗`，固定约 46px。此前的
> 「搜RED ↗ / 搜COM ↗」常驻 73.6px（面板内容宽的 23%），且本地库命中只要 30ms，
> 文案从「搜RED」闪成「RED」只活 34ms —— 用户只看到「搜」闪一下没了，按钮还缩 14px
> 把右邻拽着左移。现在字母恒为 `R` / `C`（站点全称、搜索还是直达、失败原因都写在
> `title` 与 `aria-label`），两个字母各自可点、各自可聚焦，箭头由 CSS `::after` 装饰。
> 有 LoRA 哈希就按哈希精确匹配、没有才按名字搜索；**匹配不上直说**（降到 70% 不透明度），
> 不拿同名结果冒充。后台线程池 2 线程 + 1.5 秒轮询 + 缓存 7 天，不阻塞预览。
> 只把名字或哈希发给 `civitai.com` / `civitai.red`；本地只**只读**打开 LoRA Manager 的
> `settings.json` 与 SQLite（`mode=ro` + `query_only=ON`）。

> ② **不再凭空冒出 LoRA** —— 图里 `CLIPTextEncode` 正文粘着的 `<lora:…>` 只是文字
> （ComfyUI 核心 `encode()` 直接 `clip.encode(text)`，不解析 lora 语法），旧逻辑一律登记成 LoRA。
> 全库 10053 张里 **571 张**带这种标签，其中 **540 张**的标签不在任何加载器 `active` 槽位里
> （共 **1228 条**幻觉）。抽样 1200 张回归：58 张结果变化、**新增 0 条、只减 114 条**。

> ③ **根目录能删了** —— 下拉每项悬停浮出 `×`，点了只摘这一项、菜单保持打开方便连续清理；
> 当前根拒删并说明原因（它还指着索引与缓存表）。路径比较走 `normcase(abspath())`，
> 历史里 `G://a` / `g://a//` / `G:/a` 三种写法都认，重复删除幂等。

> ④ **「最近使用」能清单条、也能一把清空** —— 此前 `recent_clear()` 与 `op:"clear"`
> 后端早就写好，但**整个 `frontend/js` 一次都没调用过**，卡片右键也没有对应项 ——
> 属于「能力做了、入口没接」。现在卡片右键第 2 项即「从最近使用中移除」，
> 设置 → 行为页可清空。只删记录、不碰文件，所以原图已删的死链与换根后的旧记录也能清
> （正是用户最想清的两类）。

> ⑤ **删根不再留隐藏名单孤儿** —— `remove_root()` 一并清掉 `settings.hidden_dirs` 里该根的键
> （空名单不占位、写盘成功才让快照失效）。不清的话这条键再也没有任何界面入口能清到，
> 而目录重新加回常用目录时，旧隐藏项会原地「复活」。

> ⑥ **另外五件** —— 子文件夹可隐藏（7 个遍历点 + 收藏 / 最近 / 已标记统一跳过）、
> 收藏分类可重命名·删除、图片混淆·解混淆（算法搬到前端 Worker，后端 250 行整段删除）、
> 像素快查（`Ctrl` 1:1 镜片）、exe 旁不再冒 `ComfyMediaViewer-startup.log`。

> **验证**：

> | 批次 | 门禁 | 负控 |
> |---|---|---|
> | 本版补口（根目录移除） | `_probe_root_remove_20261111` **8/8** · UI **19/19**（5 视口 × 2 字号） | — |
> | 本版补口（最近使用） | `_probe_recent_manage_20261111` **14/14** · UI **19/19** | `_negctl_recent` 5 条翻红 + 字节还原 |
> | LoRA 解析 | `prompt_lora_tag_20261111_check` **32/32** · 全库 10053 张 + 1200 张抽样 | — |
> | 第三方合入 | 合版 **28/28** · LAN 三套 40/40 · 39/39 · 20/20 · LoRA 链接 13/13 + HTTP + JS | `_negctl_merge_20261111` **4/4** |
> | 隐藏 / 收藏分类 / 混淆 | 63/63 · 61/61 · 34/34 | 4/4 · 6/6 · 5/5 |
> | 像素快查 | 64/64 | — |
> | 桌面壳 | `cargo test --release --features custom-protocol` **17/17** | — |
> | 其它回归 | `root_fix_check` 86/86 · `mv_rootsel_test` · `p1fix_datastore` 31/31 · `pAfix_e6` 112/0 · `favcat_manage` 61/0 · `static_check` 6/6 | — |

> **桌面产物取证**：四格反证 PASS（新旧 sidecar 首个差异 @264；新窗口@新壳 6,043,217 / 旧窗口@新壳 −1；
> 旧窗口@旧壳 6,043,217 / 新窗口@旧壳 −1）+ 壳标记两组对照 PASS（组 A 对 test3、组 B 对 test5，
> 均「新有 / 基线无」）+ **运行期锚点 40/40**（新增 A35~A38：`/api/root/remove` 真删非当前根且二次幂等、
> 当前根 400 拒删、`/api/recent` `op:remove` 真删且幂等、四处前端入口都进包；
> A39/A40 拿 **test8** 后端反证「这两个端点本版才新增」——`/api/root/remove` 404、旧版收到 `op:remove` 仍保留记录）
> + 时间线自检 PASS。

> **发版**：`dist-desktop\ComfyMediaViewer Desktop V2.13.4.exe`
> （**54,885,888 B · md5 `efcb4d4c9132dbd61da412707cbdfa09`**）
> ＋ `dist\ComfyMediaViewer V2.13.4使用说明.docx`
> ＋ `ComfyMediaViewer V2.13.4 源码.zip`（工程根，**109 项 / 约 10.1 MB**：`server.py` 等 10 个根文件（含合版新增的 `lora_links.py`） +
> `frontend/` 36（含本版新增 `lora-links.js` / `peek.js` / `peek.css` / `scramble-worker.js`）+ `doc/` 41 + `tools/` 6 + 桌面端 14 个源文件（壳页三件 + `src-tauri` 源码 + icons×5）+
> NSFW 模型权重 `models/nsfw/nsfwjs.onnx`；**不含** `binaries\*.exe`（15 MB 内嵌后端，是产物不是源码）、
> `target/`、`node_modules/`、`backup/`、`_artifacts/`。校验 `tests/v2134_src_verify.py` **172/172**：
> 包内逐文件 md5 与磁盘一致、无多无少、禁止项为零、**`server.py` 顶层 import 的本机模块都在包内**
> （`lora_links.py` / `nsfw.py` / `ws_client.py`）。
> ⚠️ **本版源码包差点是废的**：合版给 `server.py` 加了一行 `import lora_links`，而白名单还是 V2.12 那 9 个根文件
> ⇒ 解包后直接 `ModuleNotFoundError: No module named 'lora_links'`。**exe 侧完全看不出来**，因为 `.spec` 的
> `hiddenimports` 早就列了它 —— 「exe 能跑」不等于「源码包能跑」。是 `dev/_smoke_srcpack_v2134.py`（真解包 +
> 真起进程 + 真发 HTTP）抓到的；现已补进白名单，并在 `src_verify` 里加了**从源码读依赖**的守卫
> （凡是工程根存在的模块被 `server.py` 顶层 import，就必须在包里），以后再加依赖不会再漏。
> 另：负控 `dev/_negctl_srcpack_v2134.py` **12/12** —— 删文件 / 改内容 / 塞禁止项 / 文档回退 四种破坏全部翻红；
> 冒烟 **11/11**（首页品牌 V2.13.4、`/js/lora-links.js` 200、`/api/list` 列出夹具 3 张、运行期无 Traceback）。
> 解包即运行：`start_dev.bat` 按 `%CMV_PYTHON%` → 同目录 `.venv`/`venv` → PATH 的 `python` 依次找，
> 缺 Pillow 会自动 `pip install --target .pil-fallback` 并挂 `PYTHONPATH`，所以 `.venv` 不必进包。
> `dist-desktop\` 已收敛到一个 exe（9 个历史包归档 `backup\desktop-converge-20261111\`）。
> 版本号 **2.13.4**（六处同步：`APP_VERSION` / `index.html`×3 / `Cargo.toml` / `tauri.conf.json`；
> `Cargo.lock` 随构建刷新为 2.13.4）。
> ⚠️ `PARSER_VER` **21** —— 首次打开按新口径重建一次索引（否则搜索与列表仍吃索引里那批旧幻觉条目）。

> **介绍页重排（同日 · 仅文档）**：`ComfyMediaViewer V2.13.4 介绍.html` 过去是「只往后追加、从不回收」——
> 首屏 `<p>` 一段塞进了 V2.9 → V2.13.4 的**全部**更新日志（单段 6000+ 字），第一个版块标着
> 「V2.10.8 本版亮点」却装着 **30 张 V2.8~V2.10.8 的旧卡**，页尾还散着 V2.10.9 / V2.12.5 / V2.12.7 /
> V2.12.8 四个独立的「本版亮点」段，于是同一页出现 **6 个「本版亮点」**、顺序完全错乱。
> 现改成固定骨架：**首屏（一句话 + 4 个数字 + 锚点导航）→ ① 本版亮点（仅 V2.13.4）→
> ②~⑥ 五个功能分区 → ⑦ 历次版本（13 行，一句话摘要，明细收进 `<details>` 折叠）**。
> 60,762 → 31,1xx B，`本版亮点` 段落 6 → 1。
> 验证：多视口 **9/9**（375 / 640 / 720p / 900p / 1080p / 2K / 4K + DPI 1.5/2）；另补一项折叠态覆盖不到的检查——
> 12 个 `<details>` 全展开后 375 / 1440 两档 **scrollW == vw、零溢出**（38 条明细）。
> 顺带修掉自身引入的 CSS 缺陷：`.item b` 少了 `>`，卡片正文里的加粗词被当成标题逐段折行（截图才看出来）。

> **功能状态（2026-11-11）**：**「只能加不能删」的两处都补齐了**（常用目录、最近使用），
> 并顺手清掉删根留下的隐藏名单孤儿。局域网访问（6 位验证码、远端只读）与 LoRA 双站链接照常可用。

> ## 🕘 已随 V2.13.4 发版 · 「最近使用」可以移除单条 / 清空了，删根不再留隐藏名单孤儿（2026-11-11）

> **现象**：左栏「最近使用」只进不出 —— 打开 / 下载 / 复制过的图一条条累加，满 200 条
> 就静默挤掉最旧的；想清掉某一张（尤其是原图已删的死链）没有任何入口，更没法一次清空。
> 顺带查出：`remove_root()` 只删 `settings.roots`，**不清 `settings.hidden_dirs` 里该根的键** ——
> 那条键从此没有任何界面入口能清到（设置页只列当前根），目录将来重新加回来时旧隐藏项会「复活」。
>
> **先确认不是回归**：`recent_clear()` 后端早就写好了，`POST /api/recent` 也认 `op:"clear"`，
> 但整个 `frontend/js` **一次都没调用过**；卡片右键菜单（`openCardMenu`）里也没有最近使用专属项。
> 属于「能力做了、入口没接」。
>
> **改动**：
> · `server.py`：新增 `_recent_key()` / `recent_remove()`，`POST /api/recent` 支持 `op:"remove"`。
>   只动 `recent.json`、不碰文件，所以**不做 is_file / inside_root 校验** —— 死链（原图已删）
>   与换根后的旧记录正是用户最想清的那两类。路径比较走 resolve + normcase，幂等
>   （本来就不在列表里 → 200 + `removed:false`）；写盘失败如实 500。
>   顺带把空路径挡成 400：`Path('').resolve()` 等于进程 cwd，旧代码会拿它当合法路径继续走。
> · `remove_root()`：删常用目录时一并清掉 `hidden_dirs` 里该根的键（按 `_root_key` 归一比较，
>   大小写 / 分隔符变体都认），空名单不占位；写盘成功才 `_hidden_invalidate()`。
> · `frontend/js/gallery.js`：卡片右键菜单在 `libMode==="recent"` 时多一项
>   「从最近使用中移除」（排第 2，紧跟「打开大图」）；别的视图不出现。
> · `frontend/js/settings.js`：新增 `removeRecent()`（就地摘 `S.items`，不整片重载）；
>   绑定行为页「清空最近使用记录」，清完刷新左栏计数，正在该视图时重拉一次。
> · `frontend/index.html`：设置 → 行为页新增「最近使用」一节 + 清空按钮（提示写明只删记录）。
>
> **验证**：`dev/_probe_recent_manage_20261111.py` **14/14**（移除 / 幂等 / 非法入参 / 死链 /
> 换根后旧记录 / clear / clear 后再移除 / 磁盘落盘；隐藏名单：删根后键消失、当前根不变）；
> `dev/_probe_recent_ui_20261111.py` **18/18**（真 Edge + 真前端：进入最近视图 → 右键菜单第 2 项 →
> 点击后网格与后端同步减少 → 普通视图无此项 → 行为页按钮可见 → 点击后 0 条且磁盘为 `[]` → 空视图，
> 全程无脚本异常）。既有门禁：`root_fix_check` **86/86**、`mv_rootsel_test` PASS、
> `p1fix_datastore` **31/31**、`pAfix_e6` **112/0**、`favcat_manage` **61/0**。已随 **V2.13.4** 发版。

> ## 🗂️ 已随 V2.13.4 发版 · 常用目录可以移除了（2026-11-11）

> **现象**：「根目录」下拉只能加不能删 —— 「选择文件夹…」一选就入库，攒到 8 条上限后
> 新目录把老目录顶掉，想主动清理却没有入口。
>
> **先排除了回归**：查代码确认这个能力从来没做过 —— `roots` 只有 `add_root()`，
> 后端没有删除端点，前端菜单也只有「列表 + 选择文件夹…」两项，没有删除键。
>
> **改动**：
> · `server.py`：新增 `POST /api/root/remove`（配 `remove_root()` / `_root_key()`）。
>   只动 `settings.json` 的 `roots`，不碰 `STATE["root"]`、不碰索引与 NSFW 缓存表。
>   路径比较走 `normcase(abspath())` —— 历史里同一目录可能存成 `G:\a` / `g:\a\` / `G:/a`，
>   按字符串比会「点了没反应」。重复删除幂等（200 + `removed:false`），写盘失败如实回 500。
> · **正在使用的目录不给删**（后端 400 并说明原因）。它还指着索引与缓存表，抹掉也会被
>   前端 `refreshRoots()` 立刻补回菜单 —— 让用户看到「点了没反应」比报错更糟。
> · `frontend/js/nav.js`：每项悬停浮出 `×`，点击只摘这一项、**菜单保持打开**方便连续清理；
>   当前根那一项不渲染删除键。
> · `frontend/css/layout.css`：`.rm-x` 绝对定位在项内右侧，默认 `opacity:0` +
>   `pointer-events:none`（不常驻噪音、也不误接收点击），悬停 / 键盘聚焦时浮出。
>
> **验证**：`dev/_probe_root_remove_20261111.py` **8/8**（端点：正常移除 / 拒删当前根 /
> 幂等 / 非法入参 / 大小写与末尾斜杠变体 / 非环回 Host 被拒 / 真落盘）；`dev/_probe_root_remove_ui_20261111.py`
> **19/19**（真 Edge：删除键只出现在该出现的项上、默认透明、悬停浮出、真实点击后菜单仍开着
> 且 `S.root` 未变、后端同步、`--fsx=1.5` 不溢出、5 档视口 × 2 字号共 10 组不出版口、无脚本异常）。

> ## 🔗 已随 V2.13.4 发版 · 修复：原生 CLIPTextEncode 里的 `<lora:…>` 标签被当成真 LoRA（2026-11-11）

> **现象**：`ComfyUI_12005_.png` 的详情面板显示 `Faded80s (1.45)`，可那张图根本没加载这条
> LoRA；同批 12000 / 12001 也各冒出一两条不存在的条目。
>
> **根因**（两层，都在图里，不在 CMV 的解析流程之外）：
> ① 164 号 `CLIPTextEncode` 正文末尾粘着 `<lora:Faded80s:1.45>` —— 是别处拷来的残留文字。
> ComfyUI 核心 `CLIPTextEncode.encode()` 直接 `clip.encode(text)`，**不解析** lora 语法，
> 标签只是几个普通词。旧逻辑的「标签兜底」不看来源，一律登记成 LoRA。
> ② 真正加载 LoRA 的 357 号 `Lora Loader (LoraManager)` 32 个槽位 `active` 全为 false
> （插件 `py/nodes/lora_loader.py`：`if not lora.get("active", False): continue`，且 `del text`）
> ⇒ 这张图实际一条 LoRA 都没加载，界面显示 1 条属于纯幻觉。
>
> **改动**：`server.py` 新增 `_RAW_CLIP_TEXT_NODES`（`CLIPTextEncode` / `…SDXL` / `…Flux` / `…SD3`
> 四个核心类名精确匹配）与 `_split_lora_tags_node(ct, text)`。`collect_texts.visit()` 里 6 处
> 标签拆分改走新函数：**来源是这几个核心节点时，标签只当文字**（正文照旧剥掉，界面更干净），
> 不登记 LoRA。会解析 lora 语法的自定义节点（A1111 解析器、WeiLin、wildcard 等）行为不变；
> 快照正文（`positive_full`）与 A1111 `parameters` 文本解析也没有节点类型可言，仍走旧口径。
>
> **影响面（全库 10053 张实测 + 1200 张抽样回归）**：571 张的 CLIPTextEncode 带标签，其中
> **540 张**的标签不在任何加载器槽位里（共 1228 条幻觉）。抽样 1200 张：58 张结果变化，
> **新增 0 条、只减 114 条**，逐张核对被移除的条目都确实不在任何 `active` 槽位里。
> `PARSER_VER` 20 → 21（不升版的话，搜索与列表仍吃索引里那批旧条目；重建一次索引即可）。
>
> **门禁**：新增 `tests/prompt_lora_tag_20261111_check.py`（32 项：白名单 / 分派 / 六个调用点 /
> 变体过滤 / 自定义节点不误伤 / 槽位优先 / 样图实测 / A1111 不受影响）。两条旧门禁的用例来源
> 节点从 `CLIPTextEncode` 换成自定义解析节点（`prompt_visual_lora_check` B11、
> `p1fix_parsetpl_20261017_check` B23）—— 它们钉的是「标签与槽位合并而非二选一」，
> 与本次口径不冲突。

> ## 🔗 已随 V2.13.4 发版 · 合入第三方开发者包：LoRA 双站链接 + 启动写入预检（2026-11-11 · 合版）

> 合的是 `ComfyMediaViewer_V2.13.2_Developer_Handoff_20261111.zip`。**只收功能，不收他们的文档与构建记录**
> （`doc/CHANGELOG.md` / `README.md` / `使用说明.md` / `SHA256SUMS.txt` / `mei_owner.txt` 等一律不动；只另存
> `doc/CIVITAI_LINKS.md`、`doc/STARTUP_GUARD.md` 两份功能说明）。

> **① LoRA 双站链接（他们的核心新功能）**
> 大图详情面板的每条 LoRA 右侧加两个 C 站入口（`civitai.red` / `civitai.com`）：图里有 `Lora hashes`
> 就用哈希去 C 站查，没有就按名字搜索；**匹配不到就说匹配不到**，绝不拿同名结果冒充确定匹配。
> 查询走后台线程池（2 线程）+ 1.5 秒轮询（最多 120 次，约 3 分钟），不阻塞预览；命中缓存 7 天。
> **入口排版（2026-11-11 两次调整）**：最终形态是**一个分段胶囊 `[R│C] ↗`**，固定约 46px。
> 原先两个文字链接 `搜RED ↗` / `搜COM ↗` 常驻 73.6px，占面板内容宽的 23%，且每行重复两个蓝色箭头；
> 而且本地库/缓存命中只要 30ms，文案从「搜RED」变「RED」只活 34ms —— 用户只看到「搜」闪一下没了，
> 按钮还缩 14px 把右邻拽着左移。现在：字母恒为 `R` / `C`（站点全称、搜索还是直达、失败原因都写在
> `title` 与 `aria-label`）；两个字母各自可点、各自可聚焦；箭头由 CSS `::after` 装饰，不占 DOM。
> 名字可用宽因此从 193.9px 增到 221.2px（+27px，约多 2.3 个汉字）；`--fsx` 放大到 1.5 仍不溢出。
> 匹配成功不改变外观，只有「确认没匹配上、只能按名搜」才降到 70% 不透明度（`data-state` 供排障）。
> 顺带修掉权重正则的老毛病：负数与科学计数法（`-0.5`、`1e-2`）以前会被当成名字的一部分。
> 新增 `lora_links.py`（解析 / 查库 / 缓存）+ `frontend/js/lora-links.js`（链接与轮询）+ 两个端点
> `POST /api/lora-links`、`POST /api/lora-links/open`。
> **联网边界**：只把 LoRA 的名字或哈希发给 `civitai.com` / `civitai.red`；本地只**只读**打开
> LoRA Manager 的 `settings.json` 与 SQLite（`mode=ro` + `query_only=ON`），不写插件任何东西。
> **打开浏览器**：`/api/lora-links/open` 只在本机可用（远端 403），URL 白名单只放 C 站 models / model-versions /
> search 三类，`javascript:`、`file://`、任意站点一律 400。桌面壳里（iframe）点击被拦截后走这个端点开系统浏览器；
> 普通网页里保持普通链接（中键 / 右键 / 新标签页照旧）。

> **② StartupGuard 启动写入预检（他们的启动加固）**
> 建 WebView **之前**对两个目录做写探针：`%LOCALAPPDATA%\ComfyMediaViewer\backend` 与
> `%LOCALAPPDATA%\cf.mediaviewer.desktop`。解决的问题是「EXE 带低完整性标记 ⇒ 读得到旧后端、写不进新文件 ⇒
> 白屏，且错误页也渲染不出来」。
> **我们对他们的实现做了一处收紧**：只有**后端目录**写不进才弹原生框并 `exit(1)`（那是必然白屏）；
> **WebView 缓存目录**写不进只记一行日志、不阻断 —— 否则哪天 `%LOCALAPPDATA%` 被组策略锁住，
> 就变成「以前能开、现在直接报错」。
> 另收下他们新增的 6 条事件日志（`[backend-exit]` / `[window-close-requested]` / `[window-destroyed]` /
> `[exit-requested]` / `[exit]` 等），从此「用户正常关窗」与「程序自己崩了」在日志里能分开。

> **合版口径**：三方合并（base = V2.13.2 源码包，ours = 本工程，theirs = 本次交付包），冲突 **11 处**：
> `server.py` 8 处全在 LAN 白名单 / `_lan_apply` / `_lan_status` / `_lan_url` / 启动日志——**全取我方**
> （他们那侧是 V2.13.2 老逻辑加自己的 cookie 改造，我方多了 `hidden` / `prefs` / `solo` 三条白名单与
> `_store_lock`，取他们才会退版）；`main.rs` 3 处取我方并追加他们的两个探针函数与启动调用。
> 他们新增的 LoRA 端点**不在冲突块内**，原样保留。
> ⚠️ 前置教训：比较前必须先把 CRLF/LF 归一化，否则 `server.py` 会报一个「4.5 万行」的假冲突。

> **验证**：`python -m py_compile` 通过；`cargo test --release --features custom-protocol` **17/17**
> （含他们两条写探针单测）；`tools/test_lora_links.py` **13/13**、`test_lora_links_http.py` PASS、
> `test_lora_links_js.cjs` PASS；合版门禁 **28/28**、LAN 三套 **40/40 · 39/39 · 20/20**、
> 混淆 **34/34**、大图右键 **35/35**、像素快查 **64/64**、静态门禁 **6/6**；
> 新增 `dev/_probe_lora_ui_20261111.py`（真 Edge + 真前端资源）**20/20**；
> 负控 `dev/_negctl_merge_20261111.py` **4/4** 咬住（放行任意 URL / red 站映射错 / 权重正则回退 / 删脚本引用）。
> 已随 **V2.13.4** 发版。


> ## 🧹 已随 V2.13.4 发版 · 启动日志不再往程序旁扔文件（2026-11-10 · 体验修正）

> **现象**：每双击一次 exe，同目录就多一份 `ComfyMediaViewer-startup.log`（Windows 默认藏扩展名，看着像 txt）。
> **原因**：test4 的启动修复引入了 `append_shell_log()`，它**每次启动都无条件往两处追加** —— 程序目录一份、`%LOCALAPPDATA%\ComfyMediaViewer\shell.log` 一份；而且只追加、不轮转，双击几次就 6 KB 起，永不清理。
> **改法**：启动过程先在内存里攒一份尾部（400 行）；**程序旁那份只在「没顺利启动」时**由 `dump_boot_log()` 写出（弹框 `native_startup_error` / 界面错误横幅 `report_splash_error` / panic 三条出口，一个进程只写一次）；常驻日志只留 AppData 那份，超过 **256 KB 轮转成 `shell.log.1`**（只留一代）；程序目录不可写（Program Files / 只读介质）时不留空文件，改在 shell.log 里记一句「完整日志见 AppData」。
> **效果**：正常启动后 exe 旁边**零新增文件**；白屏时证据照旧 —— 弹框里那句「详细记录：程序旁的 ComfyMediaViewer-startup.log」在弹框之前就已落盘，当场成立。
> **验证**：`cargo build --release --features custom-protocol` 通过；源码里 `ComfyMediaViewer-startup.log` 只剩**一处**写入点（`dump_boot_log` 内），两个调用点都在失败出口。已随 **V2.13.4** 发版（test5 仍是旧行为）。

> ## 📦 测试包 V2.13.3-test5 已产出（2026-11-09 · 像素快查）

> 内容 = **test4 的全部四大件原样** + 唯一的增量：**像素快查**（大图里按 `Ctrl` 开方形镜片看细节）。
> 打包链路与 test4 相同（重打 sidecar → 覆盖 `binaries\` → `cargo clean -p` → `cargo build --release --features custom-protocol`），
> 脚本 `dev/pack_v2133_test5_desktop.py`。

> **取证**：四格反证 PASS（首个差异 @264）；壳标记对照 PASS（`startup_state` / `frontend_loaded` /
> `ComfyMediaViewer-startup.log` 新壳 1/1/2 次、test3 各 0 次 —— 注意本包的「旧」基线有两套：
> 四格反证比 test4，壳标记必须比**修复之前**的 test3，混用会得到「新旧都有」的假 FAIL）；
> 运行期锚点 **22/22**（test4 的 19 条全复跑 + 新增 A20~A22 验 `peek.js` / `peek.css` / `index.html` 三处真进包）；
> 时间线 PASS（源码 mtime 全部早于新壳）。

> ⚠️ 一处踩坑记下来：壳内前端资源是**压缩过**的，`peek100`、`js/peek.js`、`peekTgl` 在 test4/test5 两个壳里
> 明文计数**都是 0**（连 `index.html` 的常量文本都搜不到），所以「新功能是否进壳」不能用字符串 grep 判 ——
> 壳里嵌的只是启动页，真正给用户看的 UI 是壳内 iframe 从 **sidecar 的 HTTP** 取的，
> 因此证据在 A20~A22 与四格反证，不在壳字节里。

> **产物**：`dist-desktop\ComfyMediaViewer Desktop V2.13.3-test5.exe`（53,933,056 B · md5 `75359263101285dfab2d9563f7034a2d`）。
> test1 / test2 / test3 / test4 与正式包 `V2.13.3.exe` 全部原样保留。版本号仍 **2.13.3**，不是正式发版。

> ## 🔍 已随 V2.13.4 发版 · 像素快查补可见入口（2026-11-09 · 体验补强）

> 「按住 Ctrl 悬停放大看细节」上一轮做完了，但**只有手势、屏幕上没有任何痕迹** ——
> 不知道的人永远不会发现。这一轮补齐三个入口（功能本身、像素口径、门禁断言都没改）：

> · **左下角常驻「像素快查」按钮**（大图页，放大镜图标）：点一下进入**跟随模式**，
>   不按 Ctrl 也跟随，指针移到哪就看到哪；再点或 `Esc` 退出。视频 / 无图时自动隐藏。
> · **首次进大图的一次性提示**：「按 Ctrl · 看细节」，4 秒后淡出，
>   `localStorage` 记过就不再出现；一旦找到入口（按 Ctrl 或点按钮）立刻收起。
> · **快捷键面板（`?`）** 补两条：`Ctrl` = 像素快查、`中键` = 钉住镜片 —— 最后的兜底说明。

> 顺手修的一处布局冲突：放大徽标 `#zoomBadge` 原先独立绝对定位在左下角，与按钮抢同一块地方；
> 现在两者收进同一个 `#lbDock` flex 行（徽标在按钮右侧，间距 8px），徽标自身显隐逻辑没动。

> 门禁：`dev/_probe_peek_20261109.py` **64/64** —— 原 48 条 + 发现性 16 条（按钮存在与图标 /
> 关大图后隐藏 / 首次提示文案与位置 / 点击开启与 `aria-pressed` / 不按 Ctrl 跟随 / `Esc` 退出 /
> 再点关闭 / 看过不再弹 / 720p~4K 按钮与徽标不重叠）。已随 **V2.13.4** 发版。

> ## 📦 测试包 V2.13.3-test4 已产出（2026-11-09 · 与第三方合版后的第一份可双击产物）

> 本轮**只发布桌面测试包，未重出源码包**（工程根的 `V2.13.3 源码.zip` 仍停在 test2 那一版）。
> 版本号**不动**（仍 2.13.3）：这是试用包，不是正式发版；test1 / test2 / test3 / 正式包 **原样保留**，五个包并存。

> **桌面试用包** `dist-desktop\ComfyMediaViewer Desktop V2.13.3-test4.exe`
> —— **53,920,768 B**，md5 `b487738738bc08bb90b08ee9fba0d618`

> **这一包装的是「合版」那一批**（明细见下一条目）：桌面壳启动修复（`create:false` + 手动建窗钉
> WebView2 数据目录 + 壳页轮询 `desktop_startup_state` + 原生弹窗/两侧日志 + `custom-protocol`
> 编译兜底）、局域网鉴权重构（只收 Cookie / 黑名单翻白名单）、新图浮窗与自动刷新竞态加固、
> 混淆只留前端一套（`/api/hunxiao` 下线 → `POST /api/save_copy` 只落盘；输出 `.jpg` → `.png` 无损）。

> ⚠️ **两个必须知道的后果**：
> · **手机上的旧局域网链接全部失效**，要重新输一次 6 位验证码配对（换成 Cookie 的代价）；
> · test4 之后混淆的**输出从 `.jpg` 变 `.png`** —— 旧 `_混淆\` 里那些 `.jpg` 仍能正常还原，
>   新产生的一律是 `.png`；`hunxiao_cache\` 不再使用，可以直接删。

> **打包取证**（`dev/pack_v2133_test4_desktop.py`，PyInstaller 21s + cargo 81s）：
> · 四格反证 PASS（首个差异 @264；新窗口@新壳 6,034,613 / 旧窗口@新壳 −1 / 旧窗口@旧壳
>   6,034,613 / 新窗口@旧壳 −1）—— 侧车确实是新打的那份、且只嵌进了新壳；
> · 壳标记对照 PASS（`startup_state` / `frontend_loaded` / `ComfyMediaViewer-startup.log`
>   在 test4 里各 1/1/2 次，在已发布的 test3 里 **0/0/0**）—— 启动修复真的在壳里；
> · 运行期锚点 **19/19**（起新 sidecar 实测）：Server 头与 `/api/info` 版本一致；未开手机访问时
>   `lan_url` / `token` 都是空串；老 `?token=` 在局域网来源不再放行；`POST /api/save_copy` 真把
>   `probe_混淆.png` 写进 `_混淆\`；非 PNG → 400；`/api/hunxiao` → 404 且不产新文件；
>   非环回 Host 写 save_copy → 403；隐藏名单 / 收藏分类 / `del_cat` 非法 mode 400 三条回归全在；
>   worker（`gilbertOrder` + `OffscreenCanvas` + `image/png`）、`hxTransform` + `/api/save_copy`、
>   顶栏两键、newfeed 的 `scope`/`viewGen`、extras 的 `viewGen` 守卫全部在包内；
> · 时间线 PASS（源码 mtime 全部早于新壳）；`static_check` 6/6；`merge_20261109_check` 28/28；
> · `cargo build --release`（不带 feature）被 `compile_error!` 当场咬住，带 feature 通过。
> · 本次发现并补上的一处漏项：`newfeed.js` / `extras.js` 上一轮**只写进了 CHANGELOG，文件其实没拷贝**
>   （两者与 V2.13.2 基线逐字节相同）。已按第三方版本整取并复跑合版门禁 28/28，本包才真正含竞态加固。

> **本包未含**：`dev/_negctl_*` 那类负控不随包；源码 zip 未重打；`lb_copyfile` 的 5 条 B 层用例
> 因「剪贴板被其它程序占用」报 500（环境占用，与本包无关）。

> 想回退直接开 test3 即可（test3 = 合版前；test4 = 合版后）。

> ## 🌀 已随 V2.13.4 发版 · 合版：第三方 V2.13.2 StartupFixed（2026-11-09 · 新功能 + 修复）

> **背景**：第三方开发者基于我们 V2.13.2 源码包改了一版（桌面壳启动修复、局域网鉴权重构、
> 新图浮窗竞态加固、前端 Worker 混淆）。四组改动里两组可直接取、两组与我们的改动撞在同一批
> 文件上，逐 hunk 三方合并。**混淆最终只保留一套实现**（见下）。

> **① 桌面壳启动修复（真修复，整组采纳）**
> · `tauri.conf.json` 主窗口 `"create": false` + `main.rs` 在 setup 里手动
>   `WebviewWindowBuilder::from_config(...).data_directory(app_local_data_dir)` —— 把 WebView2
>   数据目录钉在自己的 AppData，不再因「EXE 落在低完整性目录」写不进去而白屏；
> · 「谁先就绪」的竞态从 Rust 一次性 `eval`（可能早于壳页 DOM 就绪而丢失）改成**壳页主动轮询**
>   `desktop_startup_state`（新增 IPC：`desktop_startup_state` / `desktop_frontend_loaded`）；
> · 所有失败都有可见出口：原生 `MessageBoxW` 弹窗 + 程序旁 `ComfyMediaViewer-startup.log`
>   + `%LOCALAPPDATA%\ComfyMediaViewer\shell.log`（带 pid / unix 时间）；
> · `Cargo.toml` 加 `custom-protocol` feature，并用 `compile_error!` 咬住「release 忘带 feature」
>   —— 打包命令统一改成 `cargo build --release --features custom-protocol`。
> ⚠️ 这套是「可控 + 可诊断」，**不是免疫**：把 EXE 放回低完整性目录仍会复发（对方 README 也这么写）。

> **② 局域网鉴权重构（选择性采纳 + 5 处按我们口径修正）**
> · 凭证传递：**只收 Cookie**，`?token=` query 分支整段删除。换来 URL 永不携带凭证、
>   Cookie 走 `HttpOnly; SameSite=Strict; Max-Age=1y`、日志不再打印令牌。
>   **代价：已经发到手机书签 / 聊天里的旧链接全部失效，需要重新输一次 6 位码配对**（已确认接受）。
> · 访问控制：黑名单 `LAN_REMOTE_DENY` → **白名单** `LAN_READ_PATHS` / `LAN_POST_PATHS`。
>   新端点默认对手机 403 —— 漏配只会「点不动」，不会「删掉图」。
>   按产品语义补了 3 个：`GET /api/hidden`、`POST /api/prefs`、`POST /api/solo`。
> · 本机判定：`_local_direct()` 统一（环回来源 **且** 环回 Host，允许空 Host）；`_remote_readonly()`
>   改成 `not _local_direct()` —— 关掉手机访问、旧监听器余温期也判只读。
> · 配对：`Set-Cookie` 直接下发，回包只给 `{"ok":true,"url":"/"}`，地址栏永远干净；
>   配对状态从 `time.time()` 换 `time.monotonic()` + `_PAIR_LOCK`（改系统时间续不了期）。
> · 局域网 IP：只认 10/8、172.16/12、192.168/16、169.254/16，排除 198.18/15（VPN 段）。
> · **不照抄的 5 处**：`_lan_apply` 保留 `_store_lock` 跨进程锁（对方只用了进程内锁，多实例会整表覆盖）；
>   `_lan_status` 保留 `token` 字段（既有门禁读它，只回本机）；路由补 `readonly/local` 入参
>   （否则远端状态误报）；白名单补齐 3 个端点；关闭时以 `saved` 为准（不谎报成功）。

> **③ 新图浮窗 / 自动刷新竞态加固（整取）**：`newfeed.js` 引入 `scope`（路径 + `#rec`）与
> `S.items` 快照，切目录即清队列，`join()` / `_flushDefer()` / `onDirChange()` 全程校验 scope +
> `viewGen`，目录结构一变就不并入；`extras.js` 一行：自动刷新不再把用户已经切走的视图刷回来。

> **④ 混淆改成「只留前端一套」**（用户 2026-11-09 拍板）：
> · 算法搬到 `frontend/js/scramble-worker.js`（OffscreenCanvas + Gilbert 重排，**PNG 无损、保留 alpha**）；
> · 后端 250 行算法（曲线 / 缓存 / 像素置换 / `hunxiao_cache`）**整段删除**，`/api/hunxiao` 下线；
> · 新增 `POST /api/save_copy`：后端不算像素，只把前端算好的 PNG 按**原命名规则**写进
>   `_混淆\`（桌面壳里 WebView 的 `<a download>` 不保证弹保存框，交给后端落盘才可靠）；
> · 右键两项语义不变（生成 / 还原副本 → 出文件），大图顶栏多了两个「只看预览」的按钮（不生成文件）；
> · 输出格式 `.jpg` → `.png`：混淆↔解混淆现在**逐像素往返（MAE 0）**，含 alpha 的图不再丢透明通道；
> · 上限统一到 **约 3355 万像素**（32×1024×1024，预览与副本同口径）；`hunxiao_cache\` 不再使用，可以直接删。
> · 删算法前先用它生成了三组**黄金样张**（`tests/fixtures/hunxiao/`，含 5×7 / 37×64 退化与长条尺寸），
>   门禁改为「真浏览器跑 worker → 与金样逐像素比对」，防止以后谁改错曲线还能自洽通过。

> **验证**：`merge_20261109_check` **28/28**（壳三件成对 8 / 白名单对账 4 / 真服务 14：老 token 失效、
> Cookie 可进、放行端点 200、非放行 403、远程写 save_copy 403）；`hunxiao_20261108_check` **34/34**
> （金样比对三组尺寸 MAE 全 0 + 落盘 8 条）；回归改动到的 5 个门禁全绿
> （`hidden_dirs` 63 / `favcat` 61 / `dragint` 29 / `lan_mode` 40 / `lan_addr` 20 / `lan_pair` 39 /
> `lb_ctxmenu` 35 / `static_check` 6）；负控 `dev/_negctl_merge_20261109.py` **7/7 咬住**
> （前端方向翻转 / 去掉 PNG 校验 / 副本落回原目录 / 删 create:false / 漏 prefs / 混进 sysinfo /
> `_local_direct` 不看 Host），字节还原 + 复跑复绿。
> `cargo build --release`（不带 feature）被 `compile_error!` 当场咬住；带 feature 构建通过（1m29s）。

> **状态**：源码已落地。**已随 V2.13.4 发版**（版本号按用户指定取 2.13.4）。

> ## 🐞 已随 V2.13.4 发版 · 修复：软件内拖动缩略图被当成外部原图（2026-11-09 · BUG 修复）

> **症状**：在网格里按住一张缩略图拖动，整页亮起「松手打开原图」的遮罩；松手后提示
> 「这些不是可打开的图片：thumb」或「打开图片失败：empty body」。同一张图点开却完全正常。

> **根因**：网格卡片是裸 `<img>`，浏览器默认可拖。拖起时浏览器会造一个**虚拟文件**
> （实测 0 字节、名字 `thumb`、无扩展名、`type` 为空），而拖放层当时只判「types 里有 Files」
> ⇒ 把它当成从资源管理器拖进来的原图，交给 `/api/solo` 上传 —— 0 字节当然发不出去。
> 大图区不受影响：`viewer.css` 早就给 `#stage img` 设了 `-webkit-user-drag:none`。

> **修法**（保留「把图拖到 QQ / 桌面」的能力）：
> · 页内图片 `dragstart` 时给 dataTransfer 打私有类型 `application/x-cmv-item`（值为卡片路径）；
> · 拖放层见到该类型 ⇒ 判为内部拖拽：不亮遮罩、不拦 `dragover`（因此不会派发 drop）、不发请求；
> · 双保险：若私有类型被某个 webview 吞掉，只要「本次拖拽始于页内图片」且「files 全是
>   0 字节、无扩展名」，同样静默忽略；
> · 兜底**只对页内发起的拖拽生效** —— 从资源管理器拖**文件夹**过来也长成伪文件，那种仍会
>   照旧提示「不是可打开的图片」，提示不丢；
> · 拖选中文字 / 拖链接不受影响（只认 IMG / VIDEO 元素）。

> **没做什么**：没有禁掉 `draggable` —— 拖到外部软件仍然可用（外部程序只认 Files，多一个
> 私有类型不影响它收图）；也没有加框选 —— 批量选择仍是单击 / Shift 连选，框选是另一件事。

> ## 🌀 已随 V2.13.4 发版 · 隐藏不想看到的子文件夹（2026-11-08 · 新功能）

> **能干什么**：勾了「含子文件夹」以后，整棵树的图会平铺出来。可有些子目录根本不想在软件里看到
> （备份、临时出图、别人丢进来的物料）。现在可以把这个目录**整棵隐藏**，它不再出现在任何地方。

> **入口**（两个，都不新增常驻控件）：
> · **右键子文件夹卡片** → 「不再显示此文件夹」；
> · 左栏 **位置 → 含子文件夹** 右侧的眼睛按钮 → 直接跳到设置里的清单。
> 隐藏后有 9 秒的 toast 可以**撤销**；平时去 **⚙ 设置 → 行为 → 隐藏的文件夹** 逐条恢复，或「全部恢复」。

> **是「真隐藏」，不是「这一屏不画」**（这是本功能唯一值得强调的一点）：
> 隐藏后列表、**提示词搜索、左栏「全部 / 图片 / 视频 / 工作流」、标签计数、重复图检测、
> 收藏与最近 / 已标记视图**全部按同一份名单跳过 —— 索引在**扫描阶段**就不收这些文件。
> 只过滤列表的话会出现「隐藏了但左栏数字不变、搜索还能搜到」，等于没隐藏。

> **存哪儿**：`settings.json` 的 `hidden_dirs`，**按根目录分组**，条目是**相对根的路径**。
> 所以：换盘符 / 换机器后同结构的目录仍能命中；目录**改名**则失配（宁可漏隐藏，也不误隐藏 ——
> 误隐藏会让图「凭空消失」且找不出原因）。单根上限 200 条。

> **边界**（都已在门禁里锁住）：
> · 根目录本身不能隐藏；根外路径、越界相对串一律拒绝；
> · 从收藏 / 历史进到一个被隐藏的目录时**照常显示**（否则等于把用户锁在门外），并弹一条
>   「这个文件夹在隐藏名单里，已临时显示 · 去管理」，同一路径一次会话只提示一次；
> · 重复隐藏 / 恢复一条本来就不在名单里的目录是幂等的，**不会触发全库重扫**；
> · 隐藏把整个库遮空时索引仍会发布空表（否则会命中「结果为空 ⇒ 疑似盘读不到，拒绝覆盖」的保护，
>   表现就是隐藏完整个库、界面还留着满屏的图）。

> **代价**：每次增删条目会触发一次索引重扫（增量，未变的条目按 mtime+size 直接复用，不删磁盘缓存）。
> 大库上这一次要几十秒，期间提示词搜索会短暂为空 —— 与「重建索引」同一条已知行为。

> **验证**：`tests/hidden_dirs_20261108_check.py` **63/63**（A 静态 22 / B 真写盘 15 / C 实测 26）；
> 负控 `dev/_negctl_hidden_20261108.py` **4/4 咬住**（递归不剪枝 → C8 红 / 索引不剪枝 → C9 红 /
> 收藏视图不跳过 → C10 红 / 前端菜单删掉 → C20 红），逐条字节还原后复跑 **63/63 复绿**。
> 回归：`h2_ghostctl`（左栏多视口无溢出）、`favcat_manage` 61/61、`p0fix_favtok` 20 项、
> `audit_fav_idx` ALL PASS、`static_check` 6/6。

> ## 🌀 已随 V2.13.4 发版 · 收藏分类可重命名 / 删除（2026-11-08 · 新功能）

> **能干什么**：左栏「收藏」分区里的分类，现在可以**改名**和**删除**了。此前分类只有「新建」一个入口 ——
> 建错了只能一张张把图挪走，而服务端虽然有一个「删空分类」的接口，前端从未调用过，于是 0 条的预建分类
> 会永久堆在左栏。

> **入口**（一处右键，没有新增按钮）：**右键左栏任意分类名** → 「重命名…」/「删除…」。
> 分类项 hover 有提示，不用记。

> **删除时先选去向**（非空分类必须选，避免误删收藏）：
> · **移到「默认」** —— 收藏一张不少，只是回到未分类（推荐，默认焦点在「取消」）；
> · **取消收藏** —— 这些图从收藏夹移除，**原图文件不动**；
> · 空分类直接删，不多问一步。
> 弹窗的初始焦点在「取消」上 —— 危险操作按回车不会落到删除键（与删图弹窗同一条规矩）。

> **改名**：一次性把该分类下的收藏全部改挂到新名，图不动。
> 新名与已有分类重名时**不报错，而是先弹「合并」确认** —— 合并后无法自动拆回（没有「撤销合并」的数据依据），
> 所以必须先讲清楚再执行；点「取消」则什么都不变。

> **「默认」不能改也不能删**：它是未分类收藏的兜底容器，删了那些图就没有归处，改名等于把它们塞进某个具名分类。

> **边界**：分类名最多 20 字（输入框限制；服务端上限 32），换行会被压成空格，控制字符直接拒绝；
> 删除/改名都走服务端一次请求 —— 左栏分类、收藏计数、正在看的收藏视图同步刷新。

> **验证**：`tests/favcat_manage_20261108_check.py` **61/61**（A 静态 20 / B 行为 17 / C 真浏览器 24）；
> 负控 `dev/_negctl_favcat_20261108.py` **6/6 咬住**（去掉「默认」保护 / 「移到默认」错写成删收藏 /
> 路由不校验 mode / 左栏不绑右键 / 弹窗少一个去向 / 合并前不确认），每组注入后字节还原、复跑复绿。
> 回归另跑：`p0fix_favtok` 20 项、`audit_fav_idx` ALL PASS、`h2_ghostctl` 全 PASS、`static_check` 6/6。

> **状态**：源码已落地，**未打新包**（版本号仍 2.13.3，与前一批混淆一致）；`V2.13.3 源码.zip` 因此比磁盘旧
> 三个文件（`server.py` / `favorites.js` / `settings.js`），下次打包即恢复一致。

> ## 🌀 已随 V2.13.4 发版 · 图片混淆 / 解混淆（2026-11-08 · 新功能，先做右键版）

> **能干什么**：把一张图打散成乱色块再发出去，防剧透 / 防顺手转发；收到别人发来的小番茄混淆图，
> 也能一键还原。**算法与 https://xiaofanqiejiehunxiao.com/ 逐像素互通**，不是自成一家的近似实现。

> **入口**（两处右键，没有新增按钮）：
> · 网格卡片右键 →「生成混淆副本（小番茄）」/「还原混淆副本」；
> · 大图页右键 → 同上两项（排在「另存为原件」下面）。
> 只对图片显示、只在**本机**显示 —— 副本写在跑服务的这台机器上，手机端点了等于在主机上默默存一份，
> 用户那头什么也拿不到（与「复制文件 / 另存为」同一条口径）。

> **副本怎么落地**（「怎么展示」的答案）：
> · 落在原图同级的 **`_混淆\`** 子目录，原图**一个字节都不动**；
> · 混淆输出 `原名_混淆.jpg`（JPEG 95 / 4:4:4），解混淆输出 `原名_解混淆.png`（无损）；
>   ⚠️ **2026-11-09 起已改为两者都输出 `.png`**（无损），见顶部合版条目；
> · 同名已存在就顺延 `-2` / `-3`；来回多趟不叠后缀（不会出现 `xxx_解混淆_混淆_解混淆…`）；
> · **输出不带任何元数据** —— 混淆图要是还挂着原始提示词，混淆就白做了；
> · 完成后底部提示条：「已生成混淆副本：xxx_混淆.jpg」（11-09 起为 `.png`）+「打开文件夹」按钮，「详情」里是位置 / 尺寸 / 耗时。
> 不在原目录平铺的理由：图库非递归浏览时子目录不混进网格，那片乱色块不会污染正常出图的列表。

> **算法**（颜色值一个都不改，只换位置）：
> ① 广义 Gilbert 空间填充曲线把整张图排成一维序列；② 沿序列整体循环位移 `round(0.6180339887… × 像素总数)`；
> ③ 解混淆就是反向位移 —— 纯可逆，不需要密钥。

> **不依赖 numpy**（2026-11-08 修）：整条链路 —— 曲线生成、曲线缓存、像素置换 —— **一次都不 import numpy**。
> 有 numpy 时置换走向量化（一次搬完），没有时走 `array('I')` 逐像素搬（5.6M 像素约 0.9 秒），
> **两条路的输出逐字节相同**（门禁 B13 钉住）。起因是一次真实事故：源码直启落到系统 Python 3.12
> （只有 Pillow、没有 numpy），点「还原混淆副本」直接 `ModuleNotFoundError` → 界面只剩一句
> 「internal error」，看着像算法崩了，其实是缺依赖。曲线缓存也随之从 numpy 的 `.npy` 换成裸 int32 `.bin`。

> **校准实测**（2026-11-08，用户给的 1840×3072 一对样图）：解混淆 vs 原图 **MAE 2.999 / PSNR 33.13 dB /
> 1-8 下采样相关系数 0.9995**，残差全部来自对方的 JPEG 有损；反向位移的 MAE 是 **65.77**
> ⇒ 方向唯一确定，不是碰巧对上。

> **边界**（写清楚，免得白折腾）：
> · **尺寸一变就废**：混淆图被缩放 / 裁剪过（微信「压缩后发送」、截图、贴进对话被自动缩图）就还原不回来，必须**发文件**；
> · 单张上限 **2000 万像素**（11-09 起统一为 32×1024×1024 ≈ 3355 万，与预览同口径），超了直接拒绝，**不自动缩图**；
> · 混淆 ≠ 加密：规则公开、谁都能还原，只防剧透和顺手转发；
> · 混淆这一趟必然经一次 JPEG 有损：1440 万像素样图 PNG→JPEG→PNG 往返 MAE ≈ 1.7；
> · 曲线首次生成：560 万像素约 2.4 秒、1200 万像素约 5 秒（纯 Python，有没有 numpy 都一样）。
> 之后同尺寸直接读缓存 —— 置换 + 编码：有 numpy 0.3 秒 / 无 numpy 1.1 秒（1200 万像素实测）。
> 缓存是裸 int32 `.bin`，**约 4 字节/像素**（1200 万像素 46 MB），只留最近 6 份；
> v1 时代留下的 `.npy` 会在下次清理时自动删掉。

> **验证**：`tests/hunxiao_20261108_check.py` **48/48**（A 静态 18 / B 算法 16 / C 真浏览器实测 14）；
> 负控 `dev/_negctl_hunxiao_20261108.py` **5/5 咬住**（位移方向翻转 / 曲线换成另一条合法的 / 副本落回原目录 /
> 卡片入口被删掉 / **无 numpy 路径方向翻转**），每组注入后字节还原、复跑复绿。
> 无 numpy 环境另有一份实跑记录：系统 Python 3.12（无 numpy）`dev/_probe_hx_nonumpy_20261108.py` ——
> 解官方样图 **MAE 2.999**、输出 md5 `025e2c45e6a305aecfbd79fc7bef9266`，与 numpy 版**完全一致**。

> **状态**：源码已落地，**已随 V2.13.3-test2 试用包 + V2.13.3 源码包产出**（2026-11-08；版本号仍 2.13.3，未升版）。

> ## 📦 测试包 V2.13.3-test3 已产出（2026-11-08 · 隐藏文件夹 + 收藏分类管理）

> **产出**（版本号仍是 **2.13.3，未升版**；正式包与 test1 / test2 **原样保留**，四个包并存便于对照；
> 本轮**只发布桌面测试包，未重出源码包** —— 工程根的 `V2.13.3 源码.zip` 仍停在 test2 那一版）：
> · 桌面试用包 `dist-desktop\ComfyMediaViewer Desktop V2.13.3-test3.exe` —— **53,849,088 B**，
>   md5 `c18f45eccae0b664b5a455a6090d3559`。

> **比 test2 多什么**（其余同源，混淆 / numpy 修复都在）：
> ① **隐藏不想看到的子文件夹** —— 目录卡右键「不再显示此文件夹」/ 左栏眼睛入口，
>   路径名单存在 `settings.json`，**七个遍历点 + 收藏 / 最近 / 已标记**统一跳过（真隐藏，不是不画），
>   详见上面「🌀 隐藏不想看到的子文件夹」节；
> ② **收藏分类可重命名 / 删除** —— 左栏分类右键；撞名先弹「合并」确认；删除按去向分
>   「移到默认 / 取消收藏」，空分类直接删，详见上面「🌀 收藏分类可重命名 / 删除」节。

> **验证**：
> · 隐藏：`tests/hidden_dirs_20261108_check.py` **63/63**，负控 `dev/_negctl_hidden_20261108.py` **4/4 咬住**；
> · 收藏分类：`tests/favcat_manage_20261108_check.py` **61/61**，负控 `dev/_negctl_favcat_20261108.py` **6/6 咬住**；
> · 桌面试用包：`tests/v2133_test3_desktop_check.py` **46/46** —— A 产物在位（四包并存）/
>   B 四格反证（首个差异 @264）/ C 时间线 / D 起 sidecar 临时副本从 HTTP 真建 `_bak` 目录 →
>   加名单 → 列表与递归项同时消失 → 撤销后回来，再跑一遍 rename_cat / del_cat(mode) / 空分类删除，
>   并复验混淆官方样图 **MAE 2.999**；
> · 负控：`dev/_negctl_test3_desktop_20261108.py` 把三个路径常量整体指向 test1/test2 ⇒
>   **B 段 + C 段各一条翻红**、rc=1，而 D 段仍 **44 项全绿** —— 证明「B 壳里嵌的是谁 / D 这份对不对」分工有效；
> · 回归：`static_check` 6/6；打包期运行期锚点 **13/13**。

> **与 test2 / test1 / 正式包的关系**：前三个包**都没动**，`dist-desktop` 现在共四个 exe；
> test3 = test2 + 隐藏文件夹 + 收藏分类管理。想回退直接开 test2 即可。
> 是否升 2.14.0（这两项都是功能号）另行决定 —— 本次仍是 2.13.3 的试用包。

> ## 📦 测试包 V2.13.3-test2 + 源码包 已产出（2026-11-08 · 含图片混淆）

> **产出**（版本号仍是 **2.13.3，未升版**；正式包与 test1 **原样保留**，三个包并存便于对照）：
> · 桌面试用包 `dist-desktop\ComfyMediaViewer Desktop V2.13.3-test2.exe` —— **53,832,704 B**，
>   md5 `f726654e8da98b6d7e548a9d482510d2`；
> · 源码包 `ComfyMediaViewer V2.13.3 源码.zip` —— 工程根（**同名覆盖**，内容已更新到本批；不含 `dev/` `tests/`）。

> **比 test1 多什么**（其余同源，四批修复都在）：
> ① **图片混淆 / 解混淆** —— 右键卡片与大图各两项，算法与 xiaofanqiejiehunxiao.com 逐像素互通
>   （官方 1840×3072 样图还原 **MAE 2.999**），详见上面「🌀 图片混淆 / 解混淆」节；
> ② **不再依赖 numpy** —— 曲线生成 / 曲线缓存 / 像素置换全部去掉 numpy（有则向量化、无则 `array('I')`），
>   修的就是「源码直启点还原 → internal error」那次事故（真相是 `ModuleNotFoundError: numpy`）。

> **验证**：
> · 混淆：`tests/hunxiao_20261108_check.py` **48/48**（A18/B16/C14），负控 `dev/_negctl_hunxiao_20261108.py` **5/5 咬住**；
> · 桌面试用包：`tests/v2133_test2_desktop_check.py` **43/43** —— A 产物在位 / B 四格反证（首个差异 @264）/
>   C 时间线 / D 起 sidecar 临时副本从 HTTP 复验 ①~⑥（含包内后端真算官方样图，MAE 2.999）；
> · 负控：把 `SHELL` 指向 test1 包 ⇒ **3 条翻红**（B 段两条 + C 段时间线）、rc=1，而 D 段仍绿 ——
>   与 test1 那轮同一个分工（B 验「壳里嵌的就是这份 sidecar」，D 验「这份 sidecar 对不对」）；
> · 源码包：`tests/v2133_src_verify.py` **149/149**（完整性 + 包内逐文件 md5 与磁盘比对 + 禁止项 +
>   本批「混淆 / 去 numpy」8 条源码锚点）。

> **与 test1 / 正式包的关系**：正式包（上午那版）与 test1 **都没动**，`dist-desktop` 现在共三个 exe；
> test2 = test1 + 混淆 + numpy 修复。想回退直接开 test1 或正式包即可。
> 是否升 2.14.0（混淆是功能号）另行决定 —— 本次仍是 2.13.3 的试用包。

> ## 📦 测试包 V2.13.3-test1 + 源码包 已产出（2026-11-08）

> **产出**（版本号仍是 **2.13.3，未升版** —— 这批全是修复与体验调整，不够一个功能号）：
> · 桌面试用包 `dist-desktop\ComfyMediaViewer Desktop V2.13.3-test1.exe` —— 双击即用；
> · 源码包 `ComfyMediaViewer V2.13.3 源码.zip` —— 工程根，**96 项**（其中桌面端 14 个源文件）。

> **装什么**：V2.13.3 正式包（今天上午那版）之后**只改源码、未打包**的四批，两个包同源：
> ① **局域网地址去令牌**（44 → 25 字符，可照着敲进手机）—— 见「🎯 局域网地址去令牌」；
> ② **底部提示条对齐 + 右栏空态黄框**（三元素中线散开 6.5 / 8.4 / 9.7px → 0）—— 见「🧭 提示条对齐 + 空态黄框」；
> ③ **正向提示词「张冠李戴」**（rgthree `any_01` 开关识别 / 下游展示缓存不冒充正文）—— 见「🔎 正向提示词『张冠李戴』」；
> ④ **正向「只读到一部分」**（中文字段名 `文本N` + 槽位开关 + `positive_partial`）—— 见「🧩 正向『只读到一部分』」。

> **验证**：源码包 `tests/v2133_src_verify.py`（完整性 + 逐文件 md5 与磁盘比对 + 禁止项 + 文档/源码锚点）；
> 桌面试用包 `tests/v2133_test1_desktop_check.py` **36/36**（四格反证 + 时间线 + 起 sidecar 用真图复验本批四处修复）；
> 负控 **1/1 咬住**（把门禁指向正式包 ⇒ 3 条翻红、rc=1）。
> 四批各自的门禁与负控见下四节，源码自那之后未再改动，结果可复现。

> **与正式包的关系**：`dist-desktop\ComfyMediaViewer Desktop V2.13.3.exe`（上午那版）**原样保留**，
> test1 是它的增量试用包，不覆盖、不替代；两者并存便于对照复现。是否升 2.13.4 另行决定。

> **源码包口径**：白名单沿用 V2.12.9 起的口径（根文件 + `frontend` / `doc` / `tools` + 桌面端 14 个源文件 + NSFW 模型权重）；
> 不含 `tauri-app/src-tauri/binaries`（内嵌后端 45 MB）、`target`、`gen`；解包后 `start_dev.bat` 可直接源码运行。

> ## 🧩 正向「只读到一部分」（2026-11-08 · 解析修正 · 已随 V2.13.3-test1 产出）

> **问题**（用户附 E639D3B6….png，1744×2304）：提示词读取有误。面板说「正向提示词没有随图片保存」，
> 可工作流里 `文本1` 明明写着 `best quality, highres`。

> **实测结论 —— 这次是真读错了，两处**：
> 链路 `KSampler.positive ← CLIPTextEncode#29 ← ZML_SelectTextV2#54`，#54 的三个槽位是
> `文本1` = `best quality, highres`（**字面量，启用1=True**）、
> `文本2 ← TriggerWord Toggle#53`（本图为空）、`文本3 ← ImageCaptionNode#49`（VLM 反推）。
> ① `_TEXT_EDGE_RE` 只认英文 `text / prompt`，`文本1` 这种中文字段名一个字符都收不到
>    ⇒ 文件里明明存着的前缀整段丢失，正向看起来「一个字都没有」；
> ② 拼装节点 #54 自己既不是字面量持有者、也不是产出者，却被报成「在生成时算出提示词的那个节点」
>    —— 真正的产出者是下游 `ImageCaptionNode#49`（还是张冠李戴，只是换了个节点报）。
> 缓存那段（`best quality, highres,` + `…pink swivel chair…`）仍是**上一张图**的内容，
> 与这张「蓝发机甲少女指镜头」对不上。

> **改法**（`server.py` + `viewer.js`，不动 `PARSER_VER`）：
> · `_TEXT_EDGE_RE` 收录 `文本N`；新增 `_CN_TEXT_SLOT_RE` / `_slot_enabled()`（开关键缺省视为启用）；
> · `collect_texts` 收槽位字面量：按序号拼接；`启用N=False` 的槽**既不收字面量，也不顺着它的连线上溯**；
> · `_text_source_tail` 不再「一见字面量就整支剪枝」：只要还有文本连线就继续追，
>   产出者才能落到 #49，而不是停在 #54；
> · 新增 `positive_partial`：正向非空、但链路里夹着反推 / 打标节点时，也做一次 strict 追溯
>   （只认真顺着文本连线追到的产出者，不许按类名兜底猜；普通工作流零额外开销）；
> · 界面：标题变「正向提示词（不完整）」，正文下补一块黄框「这只是正向提示词的一部分……其余由
>   「✨图像反推提示词（ImageCaptionNode）」在生成时算出」，复制链接同步标注，
>   避免这半截被当成本图配方拿去重跑。**正向完全为空时的文案与行为一个字不变。**

> **门禁**：`tests/prompt_slottxt_20261108_check.py` **24/24**（A 段 16 条合成工作流：
> 全字面量 / 部分可读 / 全反推 / 槽位关闭（字面量与连线两态）/ 静态锚点；B 段真实文件 7 条）；
> 负控 `dev/_negctl_prompt_slottxt_20261108.py` **7/7 咬住** + md5 字节还原 + 复跑复绿，
> 其中 N5（正向非空也允许类名兜底）、N6（不标 partial）是反向验证。
> 既有相关门禁同步复跑：`prompt_runtime` 49/49、`prompt_switch` 19/19、
> `prompt_wildcard` 26/26、`p1fix_parsetpl` 66/66、`toast_align` 25/25。

> **状态**：源码已落地，**已随 V2.13.3-test1 试用包 + V2.13.3 源码包产出**（2026-11-08；版本号仍 2.13.3，未升版）。

> ## 🔎 正向提示词「张冠李戴」（2026-11-08 · 解析修正 · 已随 V2.13.3-test1 产出）

> **问题**（用户附 5B9C944A….png，1080×1920）：右栏黄框说这图的正向提示词没保存，
> 可用户打开原工作流**明明看得见提示词**，于是判成「读取失误」。

> **实测结论 —— 黄框说的是对的，错的是它点名的节点**：
> 链路是 `CLIPTextEncode.text ← Any Switch (rgthree) ← ImageCaptionNode`（✨图像反推提示词），
> VLM 反推的结果当场送进采样器，**确实没有写进 PNG**。用户在工作流里看到的那段中文，
> 是下游 `easy showAnything.text` 缓存的**上一轮**结果 —— 实测它写的是
> 「黑色学院制服 / 纯白墙壁 / 大型显示屏」，与这张「红棒球服 / 窗前街景」完全不是一张图。

> **两个真 BUG**：
> ① `_SWITCH_INPUT_RE` 只认 ImpactSwitch 的 `input\d`，rgthree 的 `any_01` 走不过去，
> 回溯在开关处就断了；
> ② 就算走过去，开关被当成「条件透传」把 via 从 1 降成 2 ⇒ 末端节点不再算文本源，
> 于是面板把生成方写成「Any Switch (rgthree)」—— 张冠李戴，用户当然觉得读错了。

> **改法**（`server.py` + `viewer.js`，不动解析口径 `PARSER_VER`）：
> · `_SWITCH_INPUT_RE` 认 `input1` / `any_01` 两种写法；
> · 开关透传**保持 via=1**（它只搬文本，不改变「这是不是文本上下文」）；
> · 新增 `_downstream_display_cache()`：从下游展示节点（show / display / textbox）取那段残留
>   当缓存，**必须 4 跳内能回溯到产出节点**，否则不取（不拿别的节点凑数）；
> · 新增 `positive_title`（节点 `_meta.title`），界面拼成「✨图像反推提示词（ImageCaptionNode）」，
>   只报类名时用户对着工作流找不到是哪一个节点。
> · 正文**仍然为空** —— 缓存只进「节点缓存（上次运行，仅供参考）」块，绝不冒充本图提示词。

> **门禁**：`tests/prompt_switch_20261108_check.py` **19/19**（A 段合成工作流 15 条，含
> 「开关后接字面量」「ImpactSwitch 的 select 选择」「展示节点接在别处不许凑数」；B 段真实文件 4 条）；
> 负控 `dev/_negctl_prompt_switch_20261108.py` **6/6 咬住** + md5 字节还原 + 复跑复绿，
> 其中 N5 / N6 是反向验证（收得过宽、把缓存写进正文，都必须翻红）。
> 既有相关门禁同步复跑：`prompt_runtime` 49/49、`prompt_wildcard` 26/26、`p1fix_parsetpl` 66/66。

> **状态**：源码已落地，**已随 V2.13.3-test1 试用包 + V2.13.3 源码包产出**（2026-11-08；版本号仍 2.13.3，未升版）。

> ## 🧭 提示条对齐 + 空态黄框（2026-11-08 · 界面修正 · 已随 V2.13.3-test1 产出）

> **问题**（用户截图反馈）：单图打开一张没有配方的图，底部提示条里「文案 / 详情 / 重新选图」七上八下；
> 右栏「这张图没有内嵌生成信息」只是一行灰字，和「大小 / 修改时间」同级，看不出它是结论。

> **根因**（实测，不是目测）：三个元素三种高度，行又是顶部对齐 ——
>
> | 元素 | 改前 | 原因 |
> |---|---|---|
> | 文案 | 20px | 13px × 1.55 |
> | 详情 | **28px** | 没写高度，被全局 `button{min-height:var(--h-ctl)}` 撑起来 |
> | 主按钮 | **26px** | 写死 `calc(26px*var(--fsx))` |
>
> 中线散开 **6.5 / 8.4 / 9.7px**（字号 100 / 130 / 150%），底边散开 **13 / 16.9 / 19.5px**。

> **改法**：整行 `align-items:center`（展开详情时回 `flex-start`，否则 `.tdetail` 撑高后按钮会吊在半空）；
> 删掉图标与「详情」的 `margin-top:2px`；两个按钮统一 `--h-ctl-sm`(24px)，height 与 min-height 都写
> （只写 height 会被全局 min-height 兜回 28）；「详情」字号 10.5 → 12，层级仍是 ghost vs 实心主色。
> 改后：行高 48 → **42**，中线散开 **0**，两按钮等高 24。

> **右栏**：空态复用 `.mnote`（`--warn-bg` 底 + 左侧 3px `--warn` 竖线），主句 `<b>`、原因 `.sub` 独立成块；
> 读失败那条同步换成同构红框 `.mnote.bad`（`--err-bg`）—— 都是「读不到」，不能一个黄框一个灰字。
> 提示条时长 12s → **8s**（右栏黄框已经常驻讲同一件事，不需要盯十几秒）。

> **门禁**：`tests/toast_align_20261108_check.py` **25/25**（A 静态 14 + B 实测 11，跑真应用 + 夹具，真起 headless 量几何）；
> 负控 `dev/_negctl_toast_align_20261108.py` **6/6 咬住** + 字节还原 + 复跑复绿。
> 实测由 `tests/_toast_harness.py` 统一提供（探针与门禁共用一套取数，避免两边量不同的 DOM）；
> 视口 720p / 1080p / 2K × 字号 100 / 130 / 150%。
> 既有 `solo_ui_check` **65/66** —— 唯一红项「复制 prompt」显隐是 11-03 就存在的既有失败（`#btnCopy` 归 `mvLbSyncCopy` 管），本批未碰。

> **状态**：前端已落地（`gallery.css` / `viewer.css` / `viewer.js`），**已随 V2.13.3-test1 试用包 + V2.13.3 源码包产出**。

> ## 🎯 局域网地址去令牌（2026-11-08 · 行为调整 · 已随 V2.13.3-test1 产出）

> **改了什么**：「设置 → 数据 → 局域网访问」面板上**展示和复制**的地址，从
> `http://192.168.1.20:8765/?token=AbCdEfGhIjKl`（44 字符）收成 `http://192.168.1.20:8765/`（25 字符）；
> 本机那一侧的 `url` 同样去掉 `?token=`。改完就是「`http://` + 局域网 IP + 端口」，可以直接照着敲进手机浏览器。

> **为什么**：那串地址就是一份**一年期只读凭证**。以前「复制地址」发到聊天、贴进笔记、
> 或者只是留在浏览器历史里，拿到的人打开就能看整个图库 —— 而它对应的正是用户最想控制的那个口子。
> 现在地址本身不含任何凭证，另一台设备一律走 6 位验证码（5 分钟有效、用一次换新）。

> **影响面（很小）**：
> ① 本机**零影响** —— 环回 + 环回 Host 本来就免令牌（`_local_direct`），桌面壳和电脑上的浏览器照旧直进；
> ② 手机 / 另一台电脑本来就走 6 位码，只是少了「凭链接免码」这条捷径；
> ③ 多设备来回切时要回电脑读一次码 —— 这是唯一能感知到的成本。

> **校验层没有跟着收**（向后兼容）：`_auth_ok` 的 query 令牌分支、`/` 的「带 token → 302 种 cookie」、
> 配对成功后的 `/?token=` 内部跳转**全部保留** ⇒ 已经发出去的旧链接不会变成死链，
> 旧书签打开仍是一次 302 落到干净 URL。`/api/lan` 的 `token` 字段也还在，只是前端不再展示。

> **顺带堵掉一个泄漏面**：启动日志原来会打印 `手机访问: http://<ip>:<port>/?token=…` 和「令牌: …」，
> 而 `cmv.log` 常年被随手贴进 bug 报告。现在日志只报地址 + 「输面板上的 6 位验证码」；
> 托盘 / 自动开浏览器用的本机地址也不再带令牌（环回本来就免令牌）。

> **门禁**：`tests/lan_addr_20261108_check.py` **20/20**（A 段展示层整形 + 兼容性锚点 + 日志不泄漏，B 段真起服务）；
> 负控 `dev/_negctl_lan_addr_20261108.py` **7/7 咬住** + 字节还原（md5 复核）+ 复跑复绿 ——
> 其中 N3/N4 是「收紧过头」的反向验证（删掉 query 令牌分支或 302 种 cookie 必须红），N6/N7 守日志泄漏面。
> 既有局域网三套门禁同步复跑：`lan_mode` 50/50（A5 跟到新写法）、`lan_pair` 39/39、`lan_origin` 29/29。

> **状态**：源码已落地，**已随 V2.13.3-test1 试用包 + V2.13.3 源码包产出**（2026-11-08；版本号仍 2.13.3，未升版）。

> ## 🚀 V2.13.3 · 存量收口（2026-11-08 · 功能版）

> **本版发什么**：V2.13.2（11-03 打包）之后到 11-08 之间累积的**全部「只改源码 · 未打包」**改动，一次发出 ——
> 下面每条原先都标着「未发版」，现在统一改成「已随 V2.13.3 发版」。共 **14 小块**：

> ① **11-04 三块**：新图浮窗 / 外部图片拖进窗口直接打开 / 关大图不再被拽回列表顶部；
> ② **11-05 六块**：MOSS 布局工作流提示词（`PARSER_VER` 19→20）、P2 审计收尾 26 处、§5 四条实测与修复、
> 4.2-17 方案③（开着 ComfyUI 却另开窗口）+ `do_HEAD` 写副作用、低危 P2 收边 13 处、三条常红门禁清理；
> ③ **11-07 三块**：**手机访问（局域网）开通**、正向提示词「读不出来」的四种成因、大图右键「复制文件（含元数据）」；
> ④ **11-08 两块**：**通配符工作流正负向不再同时读空**（含 LoRA 暂存区去重）、**大图右键补齐到 5 项**。

> **使用者能感知的四件事**：

> ① **手机 / 另一台电脑能看了** —— 设置 → 数据 → 局域网访问，开关一开出 6 位验证码，输码即进；
> 远端**只读**（浏览 / 搜索 / 收藏 / 打标签 / 下载可用，删除与换目录被拒），同一 Wi-Fi、不暴露公网。
> 6 位码 5 分钟过期、用一次立刻换新、同来源错 5 次锁 2 分钟、累计错 10 次作废，且只在本机面板可见。

> ② **大图右键 5 项** —— 复制图片（位图）/ 复制文件（含元数据）/ 复制文件路径 / 用默认看图器打开 /
> 另存为原件（原生保存框、字节原样）；带锁的只在本机显示，手机上看不到也调不到。

> ③ **提示词读全了** —— Impact Pack 通配符节点（正文在 `populated_text`，以前正负向会**一起读空**）、
> MOSS 布局工作流（以前先收触发词就 return，正文只读到半截）、开关节点按 `select` 只走选中那一路、
> LoRA 的 `temp_*` 暂存区不再算进结果（同一张图 15 条曾读出 10 条重复）。
> 「读不到」的四种成因分别讲清：打标 / 反推节点给的是**上一轮的缓存**（明确标注、不冒充本张）、
> 随机抽取节点**点名清单文件**、展示节点不算产出者、真正没写提示词的图**如实说没有**。
> 全库复核 49 张空正向：45 张有了说明，4 张确实没有。

> ④ **手感** —— 新图浮窗（边翻老图边看新图）、外部图片拖进窗口直接打开、关大图不再被拽回列表顶部。

> **验证**：

> | 批次 | 门禁 | 负控 |
> |---|---|---|
> | 提示词（通配符） | `prompt_wildcard_20261108_check` **26/26** | 3/3 全翻红 + 字节还原 |
> | 提示词（运行时来源） | `prompt_runtime_20261107_check` **49/49** | 10/10 |
> | 提示词（全库回归） | 11,761 张新旧解析 **0 差异** | — |
> | 大图右键 5 项 | `lb_ctxmenu_20261108_check` **35/35** | 9/9 |
> | 右键多视口 | 探针 **54/54**（1024×600→3840×2160、DPR 1.5/2 + 字号 85%/150%） | — |
> | 复制文件（CF_HDROP） | `lb_copyfile_20261107_check` **29/29** | 8/8 |
> | 局域网 | `lan_mode_20261107_check` **50/50** / `lan_pair` 39/39 / `lan_origin` 29/29 / 本地门禁探针 12/12 | 7/7 |
> | 其它回归 | `pAfix_e13_check` 43/43 · `p1fix_parsetpl` 66/66 · `v2129_expsave` · moss / purity / stringfield / visual_lora 全绿 | — |

> **桌面产物取证**：四格反证 PASS（新旧 sidecar 首个差异 @264；新窗口@新壳 5,980,300 / 旧窗口@新壳 −1；旧窗口@旧壳 5,980,316 / 新窗口@旧壳 −1）
> + 时间线自检（`binaries\*.exe` mtime 早于壳产物）。

> **发版**：`dist-desktop\ComfyMediaViewer Desktop V2.13.3.exe`
> （**53,819,392 B · md5 `49781b24a5734d725bf8737466a6e8aa`**）
> ＋ `dist\ComfyMediaViewer V2.13.3使用说明.docx`；
> `dist-desktop\` 已收敛到一个 exe（**13 个历史包**归档 `backup\desktop-converge-20261108\`）。
> 版本号 **2.13.3**（六处同步：`APP_VERSION` / `index.html`×3 / `Cargo.toml` / `tauri.conf.json`；`Cargo.lock` 随构建刷新为 2.13.3）。
> `PARSER_VER` 仍 **20** —— 本批未改解析口径，不触发全库重建。

> **功能状态（2026-11-07）**：**手机访问（局域网）已开通**——设置 → 数据 → 局域网访问，开启后显示 **6 位配对验证码**，手机或**另一台电脑**打开地址输码即可（不需要摄像头扫码）；远端**只读**（浏览 / 搜索 / 收藏 / 打标签 / 下载可用；删除、换目录、重建索引被拒），仅同一 Wi-Fi、不暴露公网，令牌落盘（进过一次就记住设备）。旧口径「局域网为预留接口」作废。

> ## 🖱 大图右键补齐到 5 项，且「复制图片」排在「复制文件」之前（2026-11-08 · 功能 · 已随 V2.13.3 发版）

> **由来**：11-07 加「复制文件（含元数据）」时接管了原生右键菜单 —— 浏览器不允许往原生菜单里追加
> 项目，只能 `preventDefault()` 后自绘，原生那套「图片另存为 / 在新标签页打开 / 复制图片地址」就
> 一起没了。当时 CHANGELOG 只写了「菜单三项」，没写明这些项消失，是我的记录不全。

> **现在的菜单**（本地 5 项 + 分隔 + 定位；远端 2 项）：

    复制图片（不含元数据）      ← 原「复制图像」，重编码位图，不带元数据
    复制文件（含元数据）        ← 仅本机：服务端把磁盘上那份文件放上剪贴板（CF_HDROP）
    复制文件路径                ← 新增：把路径当文本复制，远端也能用（"把路径发给我"）
    用默认图片查看器打开        ← 新增 · 仅本机：拉起系统关联程序并把窗口带到前台
    另存为原件（保留元数据）    ← 新增 · 仅本机：原生保存框选路径，字节原样复制
    ──────────────
    在文件夹中定位

> **顺序按用户 2026-11-08 指定**：复制图片在前 —— 多数时候只是要贴一张图给别人，要留工作流才走
> 「复制文件」。

> **与顶栏「下载」的区别**（不合并，语义不同）：下载落到设置里的下载目录、且**默认抹掉**内嵌提示词；
> 「另存为原件」由用户在原生保存框里选路径、**字节不动**（PNG 的 tEXt / workflow 都在），存进共享盘 /
> U 盘 / 聊天附件目录时用。弹不出保存框的环境（非 Windows / 无 GUI）自动回落成浏览器原样下载，不报假失败。

> **两个新端点的口径**：`/api/save_as`、`/api/open_external` 都只给本机（`_local_direct` + 进
> `LAN_REMOTE_DENY` 双层），远端点了会在**主机**上弹框/开窗，等于静默无效；前端按 hostname 判据
> 干脆不显示。`open_external` 只认图片 / 视频扩展名 —— 这个入口的语义是「看这张图」，不是
> 「在库里用关联程序拉起任意文件」，root 下混进 .exe / .bat / .lnk 也不给这条捷径。

> **写盘安全**：先落 `.part` 再原子换名，中途失败不留半截文件；目标 = 原文件时不复制（复制到自身
> 会截断），如实回「就是这个文件」。

> **验证**：`tests/lb_ctxmenu_20261108_check.py` **35/35**（15 条纯函数 + 静态顺序/分组断言 +
> 11 条真起服务：越权 404、伪造 Host 403、非 JSON 403、坏 body 400、GET 无路由）；
> 负控 `dev/_negctl_lb_ctxmenu_20261108.py` **9/9** 全翻红、字节还原、复跑全绿（含一条「只撤
> `_local_direct` 不翻红」的预期绿 —— 证明全局 Host 防线在它前面，它是纵深冗余）；
> 多视口探针 `dev/_probe_lb_ctxmenu_20261108.py` **54/54**：7 个视口（1024×600 → 3840×2160，
> 含 DPR 1.5 / 2）+ 4 组字号档（85% / 150%）下菜单都完整落在视口内、无文本溢出、每项中心点
> 命中自身；右下角触发会翻转；连续两次右键菜单不被 `popupMenu` 的 once 监听关掉。
> 顺手修了 `pAfix_e13_check` A16b 的一处**假红**（断言 `find("os._exit(0)")` 命中了注释里的
> 同名文本）与 `lb_copyfile_20261107_check` A12 对旧写法 `if(lbCtxIsLocal())` 的硬编码。

> **依赖 / 版本**：无新增依赖（原生保存框走 comdlg32，本机已有）；版本号仍 **2.13.2**，未打包。

> ## 🔤 通配符提示词工作流：正负向不再同时读空（2026-11-08 · 修复 · 已随 V2.13.3 发版）

> **报障**：用户发来 `Anima_00126_.png`（「又来一张，继续」）。面板上正向、负向**两栏都空**，
> 看起来像这张图压根没写提示词 —— 其实两段正文都在图里，一段 481 字、一段 317 字。

> **根因**：这类工作流的正负向都来自 **Impact Pack 的通配符节点**
> （`ImpactWildcardProcessor` / `ImpactWildcardEncode`）。它的正文放在 `wildcard_text`
>（作者写的模板）与 `populated_text`（实际送进采样器的那份）两个专用字段里，**没有**
> `text` / `prompt` 字段 —— 候选字段表一条都命中不到，两侧于是**一起**读空。
> 中间还隔着 `ImpactSwitch` 这类直通开关（`select` + `input1..inputN`），旧逻辑也不认这种输入名。

> **`populated_text` 到底是不是「本张图的正文」**（有源码依据，不是猜）：
> 排队时 Impact 的 onprompt 钩子（`impact_server.py:552`）在 populate 模式下把 `wildcard_text`
> 的处理结果**写回** `populated_text`，并把 mode 改成 `reproduce`；`doit()`（`impact_pack.py:2700`）
> 直接拿 `populated_text` 当输入。所以 PNG 里那一份就是**这一张**实际用的正文，
> 与 WD14 打标那种「文件里永远是上一轮」的情形要**分开对待**。

> **改法**：① 认这两个字段，**优先 `populated_text`**，为空（节点从没跑过）才退回 `wildcard_text`
> （模板原样呈现，`{a|b}` 不替它猜）；② 直通开关按 `select` 只走被选中那一路 —— 同时接着
> A/B 两条提示词分支时全走会把 A+B 拼成本侧正文；③ `sel_mode` 为真（select 是输入口、运行时才
> 知道选哪路）时不替它选。

> **顺手修的**：同一张图的 LoRA 列表读出 **15 条**，其中 10 条重复 ——
> WeiLin 的 `WeiLinPromptUIOnlyLoraStack` 有两个槽位表：`lora_str` 是真正执行的
> （`load_lora_ing` 只解析它），`temp_lora_str` 是前端「待加入」的暂存区（新增项 + 已生效那堆的副本）。
> 现在跳过 `temp_*` / `tmp_*` / `draft_*` / `pending_*` 这类暂存字段，5 条就是 5 条。

> **验证**：`tests/prompt_wildcard_20261108_check.py` **26/26** —— 15 条合成工作流（含开关选路、
> 字段为空回退、`<lora:…>` 剥离、暂存区跳过）+ 6 条真样本逐字比对 + 5 条真起服务走 `/api/meta`；
> 负控 `dev/_negctl_prompt_wildcard_20261108.py` **3/3** 全部翻红并字节还原；
> 全库回归 `dev/_regress_prompt_wildcard_20261108.py` —— 11,761 张里 **1,073 张**带 Switch 节点，
> 新旧解析结果 **0 差异**（通配符字段与 `temp_lora_str` 全库 0 命中，属于纯新增能力）。

> **依赖 / 版本**：无新增依赖；版本号仍 **2.13.2**，未打包。

> ## 🖼 大图右键「复制文件（含元数据）」（2026-11-07 · 功能 · 已随 V2.13.3 发版）

> **起因**：大图右键原来只有浏览器原生的「复制图像」—— 它把 `<img>` **已解码的像素**重新编码后放上剪贴板
> （Windows 走 CF_DIB），PNG 里的 tEXt 块（ComfyUI 的 workflow / prompt）全部丢失，发给别人的图再拖回
> ComfyUI 就复现不出来。实测同一张图：原生复制产物 **19,967 B**、磁盘原文件 **15,305 B**，且原文件里的
> `tEXt` 在新产物里已经没有了。

> **改法**：大图上的右键由应用接管，菜单三项 ——
> ① **复制文件（含元数据）**：服务端把磁盘上那份文件本身放上剪贴板（`CF_HDROP`，等于资源管理器 Ctrl+C），
>    粘到聊天窗口是**文件**、粘到文件夹是**复制**，字节原样；② **复制图片（不含元数据）**：canvas 重编码，
>    保留「只想贴一张图」的老用法（名字里如实标注含不含元数据）；③ **在文件夹中定位**。

> **三条边界**（都直接放行给系统原生菜单，行为与改动前一致）：视频不接管；**图片处于模糊态（NSFW 未揭开）
> 不接管** —— 复制文件等于绕过遮挡把原图送出去；**远端（手机 / 另一台电脑）不显示「复制文件」**，
> 因为剪贴板是服务端那台机器的，点了在**自己的**机器上粘贴什么都没有（服务端也会 403 兜底）。

> **顺手修的**：`popupMenu` 的关闭监听挂在 document 上（once），**连续第二次右键**会把刚弹出来的菜单立刻关掉
> —— 新的右键菜单打开后加 `stopPropagation()`（旧菜单由 `popupMenu` 开头的 `closeCatMenu()` 收掉）。

> **验证**：`tests/lb_copyfile_20261107_check.py` **29/29** —— 真起服务并**从系统剪贴板读回 CF_HDROP**，
> 与磁盘路径逐字符比对、md5 未变、`tEXt` 仍在；越权 404 / 非 JSON 400 / 伪造 Host 403 / `_local_direct` 真值表。
> 端到端 `dev/_probe_lb_ctxmenu_20261107.py` **14/14**（CDP headless 真右键 → 真点菜单项 → 剪贴板里就是那张图；
> 模糊态与空白处不接管；翻页后复制的是新的那张）。负控 `dev/_negctl_lb_copyfile_20261107.py` **8/8** 翻红并字节还原。

> **依赖 / 版本**：无新增依赖（纯 Win32 API + ctypes）；版本号仍 **2.13.2**，未打包。
> ## 🏷 正向提示词「读不出来」的四种成因：能读的读全，读不到的讲清（2026-11-07 · 修复 · 已随 V2.13.3 发版）

> **报障**：用户拿 `12CADAF8….png` 说「这张图的正向提示词读取有问题」。面板里**连「正向提示词」
> 这一块都不出现** —— 生成参数、负向、LoRA 都在，唯独正向是空的。

> **根因（不是解析器漏读，是文件里根本没有）**：这张图的 `CLIPTextEncode.text` 直连
> **WD14Tagger**，而该节点的 `tags` **不参与本次执行**（`wd14tagger.py:202` 用
> `{"ui":{"tags":…}}` 回传，前端把它写回节点 widget），要等**下一次**排队才被序列化进 PNG。
> 也就是说，文件里那份 tags 永远是**上一次运行**的残留：这张图存着
> `swimsuit / beach / volleyball`，画面却是白裙血剑，一个词都对不上。
> 旧逻辑把打标/反推节点整体剪枝（防「系统提示词被当正文」的老事故），于是正向整段消失，
> 且**什么都不说** —— 看起来就像读取坏了。全库实测（11,761 张索引）：正向为空的 49 张（0.4%），
> 其中 22 张是 Florence2 反推链路，同样成因。

> **改法（只解释、不冒充）**：解析器在「正向确实为空 + 链路里有打标/反推节点」时，额外给
> `positive_src=runtime`、`positive_node=<类名>`、`positive_cache=<节点上次运行的 tags/caption>`；
> **`positive` 保持空**（绝不把上一张图的标签写进正向，也不进搜索索引）。面板上换成一块
> 琥珀色说明：「正向提示词没有随图片保存：它由『WD14Tagger』在生成的那一刻算出来，ComfyUI 只把
> 结果写回节点，不进 PNG」，下面另起一块标题写明「节点缓存（上次运行，仅供参考）」，
> 693 字的标签按 200 字截断 + 展开/收起，复制入口只叫「复制缓存标签」。
> 顶层「复制提示词」维持隐藏（没有正文就不给死按钮）。

> **边界**：只认 `tags` / `caption` 两个语义明确的产出字段 —— `prompt` / `system_prompt` 这类
> **指令**字段一个都不碰（否则重演 7,489 字模板被读进正向的老事故）；打标节点在图里但没接进
> 正向链路时不算数（工作流里留旧节点是常态）；普通字面量工作流零变化。
> **同日又三例（用户连发三张图，成因各不相同）**：
> ② `EFCFF29….png` —— `CLIPTextEncode.text ← RandomPromptPicker`。该节点执行时从
> `krea2_prompts.txt` 里**随机抽一句**，抽中的那句任何地方都没落盘，连「上次残留」都没有；
> 面板说明点名节点并写出清单文件名（「这个节点每次从 krea2_prompts.txt 里挑一句」）。
> ③ 全库复核翻出来的 Qwen-Edit 多角度（42 张）—— 正向要先穿过
> `FluxKontextMultiReferenceLatentMethod` 这类**只搬条件**的透传节点才追得到文本源；
> 只追 text/prompt 会停在那层，于是这批图继续一片空白。同一轮还纠了两处口径：
> `PreviewAny` / `easy showAnything` 这种**展示节点不算产出者**（真正算正文的是上游
> `Florence2Run`），以及「按类名取第一个命中的」会把 `DownloadAndLoadFlorence2Model`
> 当成产出者（全库 22 张全是这句错话）。
> ④ `B0026F7F….png` —— MOSS 布局工作流：`Prompt(LoraManager).text ← MOSS_JSON_Importer.layout_json`，
> 而同一个节点上还挂着 `TriggerWord Toggle.orinalMessage = "miaomiao,, miaomiao,,"`。
> 连线回溯先收着触发词就返回了 ⇒ 正向只剩「miaomiao,, miaomiao,, miaomiao」，6097 字的画面描述
> 一个字没读到。改成「MOSS 正文无条件取，触发词按 LoraManager 自己的顺序排在最前」，
> 与 `*_prompt` 快照的 `_keep` 合并口径一致。

> **全库影响面**（11,761 条索引里正向为空的 49 张）：**45 张现在有说明**
> （Florence2Run 22 / ZML_SelectTextV2 13 / QwenMultiangleCameraNode 10），
> 4 张是真没有提示词（纯放大链路）。正向仍为空的图**依旧不写正文、不进搜索索引**。

> **验证**：`tests/prompt_runtime_20261107_check.py` **48/48**（24 条纯函数 + 24 条 headless Edge 实景：
> 说明块文案、无冒充标题、200 字截断、展开换全文、复制拿全文、普通图不出现说明块；
> 三种「确实为空」的反例 —— 空串字面量 / 入口节点自己的空 text / 连线终点有字面量 ——
> 都不许标成运行时产出）；负控 `dev/_negctl_prompt_runtime_20261107.py` **10/10** 翻红并字节级还原。
> 回归：`v4_batch1` 88/0、`p1bfix_batch_b` 99/0、`meta_compat` 27/21/15、`p1fix_parsetpl` 66/0、
> `output_size` 30/0、`meta_models` 20/0、`meta_stages` 24/0、`copy_prompt` 26/0、`copy_image` 4/4。

> **版本**：无新增依赖；版本号仍 **2.13.2**，`PARSER_VER` 仍 **20**（索引不存这几个新键，无需重建），未打包。


> ## 📱 手机访问（局域网）开通（2026-11-07 · 功能 · 已随 V2.13.3 发版）

> 在 **设置 → 数据 → 局域网访问** 里点「开启」，面板上出现 6 位验证码；另一台设备（手机 / 平板 / 电脑）打开面板上的地址、输入这 6 位数字即可进入；关掉即回到只听本机。
> 版本号这次**没有动**（仍 2.13.2），属源码改动，未打包。

> **为什么以前没开**：手机端一进来 `Sec-Fetch-*` 那套判据就断了 —— Safari / iOS 不发这个头，
> 只能落到 Referer 判据，而 Referer 是局域网地址，被旧口径判成「跨站」，
> 于是 `/api/list`、`/api/stats`、`/api/thumb` 全部 403。**症状是「页面能打开、画廊永远空白」**，
> 而安卓 Chrome 因为带 `Sec-Fetch-Site` 反而一切正常 —— 所以这个坑一直没暴露。
> 实测：`dev/_probe_lan_gate_20261107.py` 改前 5/6（Safari 那例 403），改后 9/9。

> **四批改动**

> 1. **同源判据**（`_origin_trusted`）：本机模式仍只认环回（行为零变化），
>    LAN 模式改判「Origin / Referer 的 host:port 与 Host 头一致」。跨站来源照旧拒绝。
> 2. **入口与令牌**：设置页开关 + **6 位配对验证码**（5 分钟有效、**用一次立刻换新**）+
>    「复制地址」「换一个」「重新生成令牌」；令牌 8 → **12 字符**，并**落盘**（重启免重验）。
>    开关走运行期换绑：`shutdown → server_close → 重新 bind`，不重启进程。
> 3. **手机只读**：按**来源地址**判定（环回=本机全权，非环回=只读），不是令牌档位。
>    拒绝删除 / 回收站清空与还原 / 换根 / 目录枚举 / 推送工作流 / 重建索引 / 推送画布等；
>    **收藏、标签、下载、浏览仍可用**。顶栏显示「只读」标记，被拒时给出可执行的提示。
> 4. **移动端**：大图**单指横滑翻页**（未放大时；放大后横滑仍是平移），`#app` 增加 `100dvh`
>    兜底（iOS 地址栏伸缩不再顶掉底栏）。

> **顺带修的**：托盘在手机访问模式下也创建（此前 `if not args.lan` 直接不建，
> 开了手机访问就找不到退出入口）；换绑失败会自动回退本机监听并把开关关掉，
> 绝不留在「开关是开的、实际连不上」的状态。

> **验证**：`tests/lan_origin_20261107_check.py` **29/29**、`tests/lan_mode_20261107_check.py` **47/47**、
> 端到端 `dev/_probe_lan_toggle_20261107.py` **21/21**（含换绑、重启后令牌不变、关闭后局域网不可达）；
> 负控 `dev/_negctl_lan_origin_20261107.py` **3/3** 翻红并字节还原。

> ### 第 5 批 · 二维码 → 6 位验证码（同日）

> **起因**：另一台**电脑**没有摄像头，扫不了码；12 位随机令牌人眼又敲不动（0/O、1/l 还要辨认）。
> 于是入口改成 **6 位数字**，手机和电脑都能用，顺手把 `segno` 依赖整条链路拆掉。

> **代价与约束**：6 位只有 10⁶ 种，所以必须叠三层：
> ① 5 分钟过期 + **用一次立刻换新**（不可重放）；② 同一来源 60 秒内错 5 次 → 锁 120 秒；
> ③ 同一个码累计错 10 次（跨来源）→ 直接作废换新。验证码**只在本机面板可见**（远程 403），
> 关掉开关即作废。换到的仍是那把「远端只读」令牌 —— 写操作按来源地址判，与非环回无关。

> **验证**：`tests/lan_pair_20261107_check.py` **39/39**；端到端 `dev/_probe_lan_pair_20261107.py` **19/19**
> （真换绑、真 cookie、重放必失败）；「另一台电脑」实景 `dev/_probe_lan_gate_ui_20261107.py` **13/13**
> （CDP headless：不带令牌打开 → 输错有提示 → 输对进画廊、缩略图真渲染、390/1280 两视口不溢出）；
> 界面 `dev/_probe_lan_ui_20261107.py` **13/13**；负控 `dev/_negctl_lan_pair_20261107.py` **8/8** 翻红并字节还原。

> **顺带修掉的**：`/api/lan/rotate` 与 `/api/lan/code` 是裸 POST（无 body ⇒ 浏览器不带 Content-Type），
> 原先没进 `JSON_EXEMPT_PATHS` ⇒ 点「重新生成令牌」必吃 403「forbidden」，按钮等于坏的。

> **依赖变化**：**无新增依赖**（原计划用 `segno` 画二维码，改用验证码后已从 `requirements.txt`
> 与打包 `hiddenimports` 中移除）。

> ## 🚀 V2.13.2 · 存量收口（2026-11-03 · 功能版）

> **V2.13.0 之后第一次出桌面版 exe** —— V2.13.1 只发了源码包，没出过安装包。本版把
> **test1~test11 十一个试用包**与**最后五批（a~e）只改源码的改动**一次性收成正式版。
>
> 从使用者角度只有三件事变了：
>
> 1. **元数据不再读错** —— 三种以前一条都读不出的 LoRA 存法现在都能读（WeiLinPromptUI 的
>    `lora_str` 槽位表、`LoadLoraModel` 的点号摊平、内联 `<wlr:…>` 标签），且同一张图不会再
>    把同一条 LoRA 显示两遍（实测 5 条曾被显示成 9 条）。更要紧的是**多段流的采样参数**：
>    以前只显示第 1 段的采样器 / 步数 / CFG / 种子，第 2 段的参数一项都不出现 —— 照着界面
>    复现，出不了同一张图。
> 2. **多段流看得全** —— 每一段真正用到的模型都列出来；每段的采样器 / 步数 / CFG / 种子
>    （尺寸不一致时还有尺寸）排成一张采样链路表，靠列对齐对照，6 段也只占 6 行。
> 3. **提示词字数统计** —— 「正向提示词」标题旁多一行小字（`1,650 字`），悬停补「含空格与换行」
>    的完整口径。
>
> | 试用包 | 收进本版的内容 |
> |---|---|
> | test1 ~ test3 | 首屏未就绪时打字崩溃、LoRA 标签识别与去重、五批 UI 降噪（卡片 / 工具条 / 时间轴 / 亮色压图）、设置面板「缩略图」组控件化、列表模式 NSFW 眼睛被拉长、大图顶栏说明与主色归位 |
> | test4 ~ test6 | 长列表离屏跳过渲染（3,000 张滚动一帧 **50.5 → 15.4 ms**）、大图顶栏极限态「删除」不再被裁、开图不再闪一帧 |
> | test7 ~ test11 | A1111/Forge 与 AnimaArtistPack 的元数据补读、`<wlr:…>` 内联 LoRA、只有 API prompt 的图也能推画布、推送画布 `e is not iterable` 修掉、WeiLin `lora_str` 与点号摊平 LoRA、多段模型列表 |
>
> **验证（2026-11-03 实发）**
>
> | 层 | 门禁 | 结果 |
> |---|---|---|
> | 后端解析 | `meta_compat_20261103_check` / `..._b` / `meta_models_20261103_check` / `meta_stages_20261103_check` | **21 / 15 / 20 / 24** 全绿 |
> | 前端排版 | `models_ui_20261103_check`（5 视口 × 2 字号）/ `prompt_count_20261103_check` | **38/38** · **22/22** |
> | 回归 | `copy_prompt_check` / `prompt_fix_check` / `lbtop_overflow_check` / `gates_manifest` | 26 · 10 · 58 · 10 全绿（**失败门禁 0 / 10**） |
> | 打包期 | 运行期锚点（新 sidecar 起服务、6 张真图走 `/api/meta`） | **84/84** |
> | 桌面产物 | `tests/v2132_desktop_check.py`（四格反证 + 时间线 + 运行期 + 收敛） | **136/136** |
> | 说明书 | `tests/v2132_docx_verify.py` | **17/17** |
> | 介绍页 | 375 / 640 / 720p / 900p / 1080p / 2K / 4K + DPI 1.5 / 2 | **9/9** 无横向溢出 |
>
> 子批次各自的细项数字见下方对应段落（e / d / c / b / 最早那批）。
> ⚠️ `PARSER_VER` 已到 **18**，首次打开会全库重解析一次（之后恢复正常速度）。
>
> **发版**：`dist-desktop\ComfyMediaViewer Desktop V2.13.2.exe`（**53,405,696 B · md5 `9dfd8f4464bb25709578cd3e7666c320`**）
> ＋ `dist\ComfyMediaViewer V2.13.2使用说明.docx`（82,288 B）。
> 差异窗口四格反证 **PASS**（首个差异 @264，512 B 窗口；新窗口@新壳 5,979,887 / 旧窗口@新壳 −1），
> 基线取 test11 的壳与 sidecar（`backup\desktop-v2132-pre-20261103\`）。
> `dist-desktop\` 已**收敛到一个 exe**，12 个历史包（V2.13.0 + test1~test11）归档到
> `backup\desktop-converge-20261103\`；`dist\` 只留本版说明书，旧 docx 与 V2.13.0 介绍页同批归档。
> 按 2026-09-27 起的发版口径，**单文件网页版 exe 不再随发**（PyInstaller 链路保留，需要时单独出）。

> **📦 V2.13.2 源码包（2026-11-07 单独出 · 源码快照分发 —— 代码版本号 2.13.2，桌面正式包仍以 11-03 那份为准）**
>
> 产物 `ComfyMediaViewer V2.13.2 源码.zip`（工程根；**96 项 / 其中桌面端 14 项**，约 **10.5 MB**；精确字节与逐文件 md5 见校验报告）。
> 内容 = 上一个源码包（V2.13.1）之后至今的**全部源码**：11-04 三块（新图浮窗 / 外部图片拖拽打开 / 关大图不回顶）
> + 11-05 五批（MOSS 布局工作流提示词 `PARSER_VER 19→20`、P2 审计 26 处、§5 四条实测与修复 等）
> + 11-07 局域网完整链路（**6 位数字配对验证码**取代二维码；本机环回豁免 `_local_direct()` 修「双击即验证页」）。
> 因此拿到源码按 `start_dev.bat` 直接跑就已是当前最新版本（`PARSER_VER` **20**）。
>
> 体积比上一包（6.36 MB）大约 4.1 MB，原因是 `doc\` 里随 V2.13.2 发版生成了说明书 PDF / 手机版 PDF / HTML 三件，
> 一并收进源码包（`doc\` 按惯例全量收录）。不需要这三件可自行删掉，不影响源码运行。

> **📦 测试包 V2.13.2-test11 已产出（2026-11-06 · 测试构建，非正式发版）**
>
> 把 V2.13.2 正式版之后**只改源码未打包**的全部改动一次性打进桌面壳 —— 正式版 exe 仍是 11-03 那份，
> 这个包只是给用户试用的。版本号**不动**（仍 2.13.2）。
>
> 内容 = 11-04 三块（新图浮窗 / 外部图片拖拽打开 / 关大图不回顶）+ 11-05 五批（MOSS 布局工作流
> 提示词 `PARSER_VER 19→20`、P2 审计 26 处、§5 四条实测与修复、4.2-17 方案③ + `do_HEAD` 写副作用
> + 换根迁移合并 NSFW + 低危 P2 13 处、三条常红门禁清理）。
>
> ⚠️ `PARSER_VER` 已到 **20**，首次打开会全库重解析一次（之后恢复正常速度）。
>
> **交付前取证**（`dev/pack_v2132_test11_desktop.py`，rc=0）：
> ① 四格反证 PASS（差异 @264；新窗口@新壳 5,980,316 / 旧窗口@新壳 −1；旧窗口@旧壳 5,980,316 / 新窗口@旧壳 −1）；
> ② 运行期锚点 **8/8**（`Server: MediaViewer/2.13.2` · `/api/bridge/status` 含 `windows` · settings
> `reindexPendingAt` · nav `st.windows` 优先 · newfeed `NF.defer` · tags `_normTagInput` · filters `_searchCtl`）；
> ③ 时间线自检：无源文件晚于新壳 mtime。
>
> 产物 `dist-desktop\ComfyMediaViewer Desktop V2.13.2-test11.exe`
> （**53,788,160 B · md5 `ad968e06ce3984ec5a6c7f3514971514`**）。
> 反证基线（覆盖前 binaries 里 test10 那一份的壳与 sidecar）：`backup\desktop-v2132-test11-pre-20261106\`。

> **📦 测试包 V2.13.2-test13 已产出（2026-11-07 · 测试构建，非正式发版）· 修「双击即验证页」**
>
> test12 首版有一个**双击即中**的回归：开过局域网之后，桌面壳打开来就是一整页 6 位验证码，
> 程序把自己关在了门外（实拍 `QQ20261107-102104.png`）。
>
> **根因**：`do_GET` 只问 `_auth_ok(qs)`，没放行环回；而桌面壳的 WebView 打开的是
> `http://127.0.0.1:<port>/`（`main.rs` 里的 iframe），它永远拿不到令牌 ⇒ 只要 `lan_on` 曾落盘，
> 本机请求就被自己的网关拦成 401。test11 之前没有局域网功能，所以这条路径一直没被走过。
>
> **修法**：新增 `_local_direct()` —— **环回来源 + 环回 Host 两条同时成立**才免令牌。
> 只看对端地址不够（本机探针/代理都从 127.0.0.1 发），只看 Host 更不够（请求头可伪造）；
> 两者同时成立才等价于「浏览器地址栏写的是 127.0.0.1」。`do_GET` / `do_POST` 两处同时接入；
> 局域网设备两条都不满足，仍然拦在验证页 / 401 —— 放行只针对本机本人。
>
> **验证**：新增 `dev/_probe_lan_local_gate_20261107.py` **12/12**（真开真关：本机进应用 · 远程仍 401 ·
> 远程读不到验证码 · 关闭后回归）；负控 `dev/_negctl_lan_local_gate_20261107.py` **7 条翻红**并字节还原；
> `tests/lan_mode_20261107_check.py` **50/50**（+3 条钉住豁免与双判据）、`lan_pair` **39/39**、
> `lan_origin` **29/29**、端到端 `_probe_lan_pair` **19/19**。
>
> **交付前取证**（`dev/pack_v2132_test13_desktop.py`，rc=0）：相对 test12 那一份做四格反证 PASS（@264）；
> 运行期锚点 **11/11** —— 其中新增 **A11：真开一次局域网开关后，本机 `GET /` 仍是应用本体**（不是验证页），
> 这条就是本次热修的包内回归；时间线自检无源文件晚于新壳。
>
> 产物 `dist-desktop\ComfyMediaViewer Desktop V2.13.2-test13.exe`
> （**53,800,960 B · md5 `7a8658d1f68ebe3d2b771cf2600c1fce`**）。
> 反证基线（覆盖前 binaries 里 test12 那一份）：`backup\desktop-v2132-test13-pre-20261107\`；
> 作废的 test12 exe 移入 `backup\desktop-v2132-test12-broken-20261107\`。
>
> ~~**📦 测试包 V2.13.2-test12 已产出（2026-11-07）**~~ ⚠️ **已作废**：首版有「双击即验证页」的启动 bug，见上一段 test13。原文保留如下。
>
> 把 test11 之后只改源码未打包的改动打进桌面壳，重点是**局域网访问**：二维码整套删除，
> 改成 **6 位数字配对验证码**。版本号不动（仍 2.13.2）。
>
> **为什么改**：用户「另一台电脑没摄像头，扫不了二维码」。二维码只覆盖手机这一种场景；
> 6 位数字是手机与电脑都顺手的形态，代价是熵从 ~72 bit 掉到 ~20 bit（10⁶），
> 所以安全性不再靠长度，而是三层约束：**5 分钟过期且用一次立刻换新** / 同来源 60 秒错 5 次锁 120 秒
> （锁定期内连正确码也不收）/ 同一码累计错 10 次（跨来源）作废。验证码只在本机面板可见（远程 401/403），
> 关开关即作废；配对换到的仍是「远端只读」令牌，猜中了也删不了东西。
>
> **顺手修掉两个实测才暴露的真 bug**：① 验证页配对成功后 `location.replace('/')` 没带令牌 ⇒ 又被打回
> 验证页（现象是「输对码还是转圈」）；② `/api/lan/rotate` 与新增 `/api/lan/code` 是裸 POST（无 body ⇒
> 浏览器不带 Content-Type）却没进豁免清单 ⇒ 必吃 403，「重新生成令牌」按钮**此前本就是坏的**。
> 依赖 `segno` 已从 `requirements.txt` 与 spec `hiddenimports` 移除。
>
> **交付前取证**（`dev/pack_v2132_test12_desktop.py`，rc=0）：
> ① 四格反证 PASS（差异 @264；新窗口@新壳 5,980,316 / 旧窗口@新壳 −1；旧窗口@旧壳 5,980,316 / 新窗口@旧壳 −1）；
> ② 运行期锚点 **10/10**（`Server: MediaViewer/2.13.2` · `/api/bridge/status` 含 `windows` · `/api/lan` 带 `code_url`
> 且已无 `qr` · `settings.js` 走 `/api/lan/code` · `index.html` 有 `#lanCode` 无 `#lanQr` · `.lan-code-n` 已进包 ·
> `POST /api/lan/pair` 回 400「手机访问未开启」/ `POST /api/lan/qr.svg` 回 404，两条互为对照）；
> ③ 时间线自检：无源文件晚于新壳 mtime。
>
> 产物 `dist-desktop\ComfyMediaViewer Desktop V2.13.2-test12.exe`
> （**53,801,984 B · md5 `377af27d9cdf795497cadf7db453c756`**）。
> 反证基线（覆盖前 binaries 里 test11 那一份的壳与 sidecar）：`backup\desktop-v2132-test12-pre-20261107\`。
>
> ⚠️ 打包脚本留意：PyInstaller 的 PYZ 是 zlib 压缩的，**源码字符串在 sidecar 里 grep 不到**
> （实测新旧两个 exe 对 `/api/lan/pair` 都是 0 次命中）。「某端点是否进包」只能用运行期请求取证，
> 二进制 grep 会退化成恒真的假绿。

> **🧪 三条常红门禁清掉了：红的是断言，不是功能（2026-11-05 · 只动测试代码 · 已随 V2.13.3 发版）**
>
> 这三条长期翻红，**会掩盖新红** —— 上一批就差点把新回归误判成「既有问题」而放过。
> 共同病根都是**把当时的数字/前提钉死在断言里**，源码按设计往前走之后没人回头改断言。
> 一条源码都没改，改的全是断言口径。
>
> | 门禁 | 原断言 | 为什么恒红 | 现在守什么 |
> |---|---|---|---|
> | `v4_batch1` | `.fcat` 的 top 写死 **30px** | A2 角标规格统一把 `--ovl-step` 22→**28**（22 时 `.fcat` 压住 `.wicon` 尺寸行 3px）⇒ 实测 **36px** | top 必须 = `--sp-2 + --ovl-step`（用同公式探针求值当期望，令牌再调不假红），加一条「`.fcat` 不压住 `.wicon`」 |
> | `v4_batch2` | 播放按钮图标 = `v.paused`（动态） | 夹具是**故意不可解码**的全零 mp4 ⇒ viewer 按 F6-P1-2 正确降级：摘掉 `<video>`、显示「视频加载失败」 | ① 降级表现（不黑屏、视频条与中央按钮一起收）；② `#vPlay` 图标 = `v.paused` 二选一（静态）；③ viewer 不用 `v.onplay=` 赋值（会覆盖 `bindVidBar` 的 sync） |
> | `v4_batch2` | 胶片栏视频格是 play 图标 | **V47（2026-10-08）早已改成真首帧 `<video>`**，`.fb` 占位类已不存在 | 视频格是 `<video preload="metadata" muted playsinline src="…#t=0.001">` 且格内不放图标 |
> | `pAfix_e7` A10 | `notifyOnce` 出现 **2 次** | 11-02 补了「API 图 / API 包装」两种形态 ⇒ 现在 4 处 | ≥2 处 + 新增 **A10b**「doLoad 里没有漏改的裸 `notify('error'/'warn')`」 |
>
> 结果：`v4_batch1` **88/0** · `v4_batch2` **86/0** · `pAfix_e7` **113/0**。
> 负控 `dev/_negctl_redgate_20261105.py` **4/4 全部咬住**（注入旧偏移 22px / 去掉 `muted` /
> 图标写死 play / 退回裸 notify），逐例 md5 字节级还原后三条门禁复绿（ALL CLEAN）。

> **🛰 开着 ComfyUI 却另开窗口的问题修了（4.2-17 方案③ · 2026-11-05 · 源码已修 · 已随 V2.13.3 发版）**
>
> **根因**：桥接脚本的心跳只在页面轮询里发，而浏览器会把后台标签页的定时器降到约
> 1 次/分钟。服务端此前只有一个 25 秒的判活口径，前端拿它判「有没有开着的 ComfyUI」
> —— 标签页一切到后台就被判成「页面已关闭」，回传时又开一个窗口，同一份画布变成两份。
>
> **改法**：把「取件新鲜度」与「窗口可用性」拆成两个口径。25 秒仍负责取件与 stale；
> 新增 `BRIDGE_WIN_TTL = 600s` 专管「要不要另开窗口」，`/api/bridge/status` 同时返回
> `pages` 与 `windows`，前端优先读 `windows`（老后端没有该字段时自动回落 `pages`）。
>
> **代价（已确认接受）**：页面真的关掉后，10 分钟内推送会先入队而不开新窗口，
> 件最多等 120 秒被放回队列 —— 用户看到「已发送，稍候」，而不是多出一个窗口。
>
> **验证**：`bridge_win_20261105_check` **17/17**；负控 3 组全部翻红、按原始字节还原后复绿。

> **🧯 低危 P2 收边 13 处（2026-11-05 · 源码已修 · 已随 V2.13.3 发版）**
>
> | 类 | 改了什么 | 用户能感觉到的 |
> |---|---|---|
> | 数据 | 收藏 / 标签 / 设置三处写盘补 `fsync`；回收站回滚遇到同名改落「name (恢复).ext」 | 掉电后不会读到半截 JSON；回滚不再覆盖你在失败窗口里刚新建的同名文件 |
> | 迁移 | 换根迁移先读新根已有 NSFW 缓存，合并时**新根实测值优先** | 迁完不用全库重扫，新根原先的判定原样保留 |
> | 桥接 | HEAD 不再执行 GET 的写副作用；载入期（`busy=1`）不被 120s stale 抢件；迟到 ack 回带 `stale` | 探测请求偷不走待取件；大工作流载入 3 分钟也不会进两遍画布 |
> | 进程 | 命名互斥量判单实例；重启关监听后给在途请求 1.2 秒宽限 | 双击两次不会产生两个实例互写数据；点重启不再腰斩正在写的请求 |
> | 其他 | 查重遍历按名字排序；日志轮转失败退化为「只留最后 1MB」；请求日志剥裸 `\r`；启动 bat 失败可见 | 查重结果可复现；日志不会涨满磁盘；双击 bat 失败不再一闪而过 |
>
> **验证**：`p2fix2_20261105_check` **37/37**；负控 5 组全红、字节还原复绿。
> 回归：recycle 63 · migrate 42 · datasafe 65 · datastore 31 · tagstat 41 · guards 47 ·
> styles 43 · bridge_ack 42 · bridge_beat 22 · bridge_fe 24 · silent_refresh 19 · newfeed 全绿。

> **🆕 新图浮窗：边翻老图边看新图（2026-11-04 · 源码已修 · 已随 V2.13.3 发版）**
>
> 深处（滚动 > 240px）收到新图不再插进主网格、不再把你拽回顶部 —— 只进左下角浮窗
> （最多 3 张，可收起成带计数的徽标）；滚回顶部才自动并入。删除 / 改名 / 替换仍走刷新，
> 但会按锚点卡恢复位置（实测深处 y 9576 → 0 的问题不再出现）。
>
> **验证**：`newfeed_20261104_check` 19 项全过；负控拆掉接管 / 关掉锚点补偿各 10 条与
> 5226px 偏移翻红；`silent_refresh_scroll_check` 19/19。

> **📥 外部图片拖进窗口直接打开（2026-11-04 · 源码已修 · 已随 V2.13.3 发版）**
>
> 从资源管理器拖 1 张 → 进单图模式（配方 / 下载 / 送 ComfyUI 照旧，库内一格不动）；
> 拖多张 → 全部收下，← / → 可翻（上限 20，超出会明说）；非图片 / 视频 / 目录 → 拒绝并说明。
> 桌面壳同步改 `dragDropEnabled: false`（否则 wry 会自己截走文件拖放）。
>
> **验证**：`dropfile_20261104_check` **38/38**；负控去掉 `dragover.preventDefault`
> 与多张只取首张均翻红。

> **🖱 关大图不再被拽回列表顶部（2026-11-04 · 源码已修 · 已随 V2.13.3 发版）**
>
> 从浮窗点开的新图在列表最前面，关大图时 `scrollIntoView` 会把整页拉回头部
> （实测 y 9576 → 0）。现在按「打开前记下的锚点卡 + 视口偏移」精确归位；
> 从网格点开视野内的旧图也不再平白推动 494px（露出过半就不滚）。

> **🛡 P2 审计收尾：五批共 26 处（2026-11-05 · 源码已修 · 已随 V2.13.3 发版）**
>
> 11-04 全代码审计的 P2 57 条，逐条回读源码核查后有 **45 成立 / 9 半成立 / 2 不成立**。
> 本批按「用户可感知 × 改动风险」分五组修完，**其中 5 条后果比原报告写的更重**。
>
> | 批次 | 修了什么 | 用户能感觉到的变化 |
> |---|---|---|
> | **A · 一处改对** | A1111 参数块按引号切分；mp4 box 判空不再物化生成器；iTXt 解压失败整条丢弃；删掉 `/api/pull/status` 死名单；`/api/root` 拒空路径 | 带两个以上 LoRA 的 A1111 图，**LoRA 列表不再只出现第一个**；`Lora hashes` 值不再被切出一个垃圾键 |
> | **B · 静默丢数据** | `prune_tags` 写盘失败不再报「已清理 N 条」；`force_reindex` 缓存删不掉就报错；`trash_list` 坏条目跳过；批量选择期间不回顶并入 | 点「重建提示词索引」**不会再一秒「完成」却零重解析**（缓存被别的实例占用时会明说）；回收站里一条脏索引不再让整个界面永久打不开；批量勾了 200 张、滚回顶部收新图**不再清空勾选** |
> | **C · 用户看得见** | 回收站保留天数改用 `Number()`；换目录失败清掉 `#grid` 内联总高；下载失败降级浏览器下载；对比层文件名改压图前景色；唤起已有实例失败要有提示 | 填 **1000 天**不会变成「1 天」（原来会按 1 天在启动时永久删）；失败态下面不再挂一大片可滚空白；U 盘拔出时下载仍能落盘；**亮色主题下并排对比的文件名终于看得见** |
> | **D · 判据一致** | `stored` 只认纯文件名；`/api/fav` 分类名走同一套校验；clean 下载写失败后结束；NSFW 扫描加代际号；`meta_batch` 空对象不算就绪 | 索引被手改时回收站不会读到库外文件；5000 字 / 带换行的分类名不再写进 `favs.json`；换根瞬间的 NSFW 结果不会串到新根；`model:` 筛选不会因一次空响应永久失效 |
> | **E · 观感规范** | `z-index` 与投影全部收进刻度；窄屏浮动开关恢复 12px 内边距；窗口变高自动补渲染；对比层断连元素即时清理；标签弹窗重开不再空白；标签统计共用令牌 | 窗口从 720p 拉到 4K **底部不再留白等滚动**；标签改名 / 删除后弹窗**不会空白**（原来要手动关掉再开） |
>
> **验证**
>
> | 层 | 门禁 | 结果 |
> |---|---|---|
> | 本批 | `p2fix_20261105_check` | **44/44** 全绿 |
> | 负控 | `_negctl_p2fix_20261105`（A1/A3/B1/B2/B3/D1/D4 七组字节注入） | **7/7 翻红**，md5 还原一致、复绿 |
> | NSFW | `nsfw_check` / `nsfw_toggle_scroll_check` / `nsfw_durable_check` | 全绿 · **19/19** · 全绿 |
> | 数据与安全 | `security` / `retention` / `degrade` / `fourth_batch` / `fifth_batch` | 全绿 · 10/10 · 9/9 · 24/24 · 21/21 |
> | 解析 | `prompt_purity` / `moss_layout_prompt` / `filter_chain` | 全绿 |
> | 样式与布局 | `p1fix_styles`（43 条，含 CDP 实测）/ `p1fix_guards`（47 条，含 CDP 实测）/ `contrast_wcag` / `lbtop_overflow` | 全绿 |
> | 其他回归 | `root_fix` 86/86 · `b12` 193/193 · `download` · `dropfile` · `justified` · `p1fix_datastore` 31/31 · `p1fix_datasafe` 65/65 · `p1fix_httpsec` 52/52 · `p1fix_tagstat` 41/41 | 全绿 |
>
> **复核补修（4.2-3 · 底栏卡住）**：用 4 条专用探针把 §5「静态判不了」的项实测了一遍。
> 「点重建索引后底栏一直显示『正在重建提示词索引…』」在 **1 张图的小库**上稳定复现（12s 不动）——
> `statsBuildAt` 只在「见过一次 building=true」时才置位，小库在第一次 `/api/stats` 返回前就建完，
> 复位分支一次都不执行。加 `reindexPendingAt` 兜住这一种时序后 **0.36s 回落**；
> 20 张图仍能看到 `16/20` 的进度（过程态没被削掉）。门禁 +3 条（**44/44**）。
> 另三条：NSFW 代际（含「循环结束→写回」的收尾窗口）、盘掉线时的四层清理安全阀都守住；
> 桥接隐藏期心跳在无头环境**不降频**（隐藏 360s 仍 30 次/分、最大间隔 2.01s），
> 该条留待带窗口复测，本批不改代码。
>
> 顺带修了 3 条**过时门禁**（不是源码缺陷）：`p1fix_guards` 的 A24~A26 还按
> `applyFilter(){` / `promptSearch(q){` 旧签名切片（NSFW 保位时已加 `opts` 参数）；
> `p1fix_styles` 的 A08 仍要求 `background:var(--cap-veil)`（10-30 已改成渐变）、
> A13c 钉着 `--tx`（本批改成 `--ovl-tx` 才在亮色主题下可读）。
>
> 版本仍 **2.13.2**；`PARSER_VER` 未变（本批不动解析口径）。

> **🧩 MOSS 布局工作流的提示词能读了：整体描述 + 元素描述（2026-11-05 · 源码已修 · 已随 V2.13.3 发版）**
>
> 用户报「这张图的提示词读取好像有点不太对」（附一张琵琶少女图，1184×1760）。
>
> **根因**：MOSS-Image 的**布局**工作流（`MOSS_JSON_Importer` / 布局编辑器一类节点）不把正文写成
> 字符串 —— 它把整段提示词写成一份 JSON：`summary.caption` 是整体画面，`items[]` 逐条写元素描述 /
> 要渲染的文字 / 边界框；采样前由节点编译成一行紧凑 JSON 送进 `CLIPTextEncode`。所以链路是
> `CLIPTextEncode.text → PreviewAny → PreviewAny → 导入节点「完整提示词」`，**一个字符串字段都没有**。
> 旧解析只认 `text / prompt / string…`，一路回溯全部落空 ⇒ 正向读成空，面板上连「正向提示词」
> 这一块都不出现；参数（模型 / 4 条 LoRA / 8 步 / CFG 1 / 种子）正常，所以只像是「提示词不太对」。
>
> **改法**（`server.py`）
> - 新增 `_moss_layout_text()`：JSON 字符串 → 可读正文。判据收紧到「顶层对象 + `summary.caption`
>   非空字符串 + `items` 是数组且至少一条带 `caption`/`text`」，**任意别的 JSON 不认**
>   （LoRA 槽位表、工作流快照、畸形 JSON 全部返回空串，不抛异常）；
> - 新增 `_moss_layout_prompt()`：只在**正向侧可达**的节点里找（没接线的旧布局节点不参与，
>   免得把废图的描述贴到当前图上）；位置排在「字面量正文」与 `base_prompt` 兜底之后，
>   已经读到正文的图**一个字符都不改**；
> - 输出形态：整体描述原样保留换行，空一行后用 `· ` 起头逐条列元素；文字类元素写成
>   `· "EXPLORE"（bold blue title）`；完全重复的元素行按原顺序去重（左右手 / 两扇窗帘常各一个框）。
>
> **验证**
>
> | 层 | 门禁 / 方法 | 结果 |
> |---|---|---|
> | 真实样本 | 琵琶图（`layout_json` 1,890 字 / 11 个元素） | 正向 **0 → 303 字**（11 → 10 行，重复的「膝盖」去掉）；负向仍为空（`ConditioningZeroOut`，CFG=1），`_empty` 只剩 `negative` |
> | 真实样本 2 | `ComfyUI_temp_ogpdm_00030_.png`（15 个元素，含「新对象」占位与重复窗帘） | 正向 **0 → 365 字**，去重后 15 → 13 行 |
> | 门禁 | `tests/moss_layout_prompt_check.py`（拓扑 / 孤立节点 / 不误判非布局 JSON / 字面量优先 / 双侧 / 真实样本） | **22/22** 全绿 |
> | 负控 | 4 组（不认布局 JSON / 元素不去重 / 丢掉 items / 直接吐原始 JSON） | **4/4 翻红**，`finally` 按原始字节还原后 md5 一致、复绿 |
> | 回归 | 全库 **11,681 张**逐张新解 vs 索引（`pos / neg / model` 三列） | **差异 0 / 异常 0**（库里没有布局工作流的图，零误伤） |
> | 回归 | `prompt_purity_20261105_check` / `filter_chain_check` | 全绿（真实样本仍 2,265 字、无模板） |
>
> `PARSER_VER` **19 → 20**（旧索引里这类图存的是空 `pos`，不升版搜不到）；版本号不动。

> **🖱 三档切换不再弹回顶部：滚到哪就在哪切（2026-11-05 · 源码已修 · 已随 V2.13.3 发版）**
>
> 用户报「在瀑布流下拉看旧图时切『敏感内容』的显示 / 模糊，会被直接弹回首页」。
>
> **根因**：`setNsfwMode` 一律走 `applyFilter()`，而 `NSFW_MODE` 同时写在 `_sig` 与 `_posSig`
> 里 ⇒ `posChanged` 为真 ⇒ `grid.innerHTML=""` + `scrollTop=0`。可三档里只有「隐藏」会改变
> 结果集（`nsfwFilter` 只在 hide 模式剔除条目），「显示 ⇄ 模糊」条目一模一样，重建纯属白做。
>
> **改法（纯前端，`filters.js` / `gallery.js`）**
> - 签名里改放派生值 `_nsfwSig = NSFW_MODE==="hide" ? "hide" : "soft"` ⇒ 显示⇄模糊对签名透明，
>   不再触发 PAGE 复位与滚动归零；
> - `gallery.js` 把遮罩拼接抽成 `nsfwDecorateCard()` / `nsfwUndecorateCard()`（结构与图标一像素未变），
>   `filters.js` 新增 `nsfwRepaintAll()`：**只给已渲染的卡片换遮罩**，不重建网格；
> - 涉「隐藏」的切换仍要重排（条目会增减），但 `applyFilter({keepAnchor:true})` 会先记下
>   「视口首卡的路径 + 相对位移」，重排后补渲染到该卡再回填 `scrollTop` —— 位置守住，不甩回顶部。
>
> **验证**：`tests/nsfw_toggle_scroll_check.py`（自建 200 张夹具 + 50 张人工标注 NSFW，headless）
> **19/19 PASS**：A 模糊→显示（top 3000→3000、首卡位移 −230→−230、遮罩 25→0）；
> B 显示→模糊（遮罩 0→25，位置不动）；C 模糊→隐藏（200→150 条，top 仍 3000）；
> D 隐藏→模糊（150→200 条，位置守住）。**负控 E/F 均翻红**（把 `nsfwRepaintAll` 换回
> `applyFilter` ⇒ top 3000→0；把 `keepAnchor` 剥掉 ⇒ 同样归零），证明门禁真的能咬住。
> 既有门禁 `nsfw_eye_shape_check` 49/49、`nsfw_slim_check` 146/146 未受影响。
> 版本号不动（修复批次口径），`PARSER_VER` 与后端无涉。

> **🧹 提示词读干净了：反推模板不再混进正向、同一段正文不再重复（2026-11-05 · 源码已修 · 已随 V2.13.3 发版）**
>
> 用户报「提示词的读取比较混乱，把反推模板之类的都读入了正向提示词」，附样图
> `8ACF94FC2653C1E39BF2FCC813729E56.png`（QwenTE 反推 + Krea2 双段放大）。
>
> **实测**：正向 **7,489 字**，实际正文只有 **2,265 字**。脏在两处 ——
>
> 1. **模板混入**：`CLIPTextEncode.text → TextInput_ → ShowText|pysssss → NaibaTextbox →
>    Textbox → StrConcat`，而 StrConcat 的另一路接 `ZML_MemoryCleaner.任意数据 →
>    QwenTE_ImageInfer`。旧逻辑对**任意**连线都回溯，于是穿过反推节点的 `系统提示词` 摸到
>    `CR Prompt Text`，把 2,947 字的「你是专注于图像反推提示词生成的专业AI助手…【最高指令】…」
>    整段当成正文拼在后面。
> 2. **重复一份**：ShowText / NaibaTextbox / Textbox 三个节点都把同一段成稿缓存了一份
>    （`text_0` / `text`），旧逻辑只跳过类名含 show/display 的第一个，后两个照收 ⇒ 正文 ×2。
>
> **改法（`server.py`）**
> - 新增 `_is_non_prompt_key()`：`系统提示词 / system_prompt / negative_prompt / 负面提示词 /
>   反向提示词 / 模板 / 反推…` 这类**指令旁路**字段不再向下回溯（`text / prompt / 提示词 /
>   string / value / s1` 等正文字段照旧）；
> - 新增 `_is_gen_node()`：反推 / 打标 / 图像理解节点（`*ImageInfer / caption / tagger / wd14 /
>   florence…`）**整体剪枝** —— 它的输入是「怎么生成」，产出由下游文本框缓存；
> - 新增 `_dedupe_texts()`：完全相同的段只留一份，被更长段完整包含的段（StrConcat 拼的前缀）
>   丢弃；拼接顺序按原 DFS 序不变。
>
> **验证**：新门禁 `tests/prompt_purity_20261105_check.py` **全绿**（模板/重复/键名判定/去重语义/
> 两种不误伤场景/真实样本）；负控三组（关掉键名拦截、关掉去重、关掉剪枝）**全部翻红**，还原后
> md5 一致且复绿；全库 **11,666 张**新旧解析逐张对比，**仅 1 张有差异**（`pos 11,952 → 6,196`，
> 正好是同一段正文被读两遍）；真实 HTTP `/api/meta` 端到端 positive **2,265 字**、无模板、参数完整。
> `PARSER_VER` **18 → 19**（索引里存的 `e["pos"]` 是旧脏文本，不升版老图仍会被「最高指令」这类
> 模板词命中）；版本号不动（审计/修复批次口径）。

> **🛡 审计复核第一批修复：3 个外部可达口子 + 3 个判据写错 + 3 个「一次失败永久降级」
> （2026-11-05 · 源码已修 · 已随 V2.13.3 发版）**
>
> 11-04 全代码审计的 **18 条 P1** 已逐条回读源码复核（结论存档
> `_artifacts/reports/audit_full_20261104/核查结论_20261105.md`），本次按性价比分三批
> 修掉 **9 条**。全部只改源码，**未重打产物、版本号不动**。
>
> **第一批 · 外部可达**
>
> | 编号 | 问题 | 改法 |
> |---|---|---|
> | A01 | `/api/list`（`ensure_index()` 起索引线程 + 落盘）、`/api/dirinfo`（递归扫盘 + 冲掉指纹缓存）漏在「写副作用 GET」白名单外 —— 任意外站一张 `<img>` 就能反复触发 | 两条并入 `WRITE_GET_PATHS`，跨站一律 403；环回 Origin / 无头脚本不受影响 |
> | A02 | `/api/export_save` 的 `dest` 是**任意路径直写**（实测可覆盖任意文件） | 新增 `_export_dest_allowed()`：绝对路径 + 只收 `.json` + 必须落在图库根 / 数据目录 / 临时目录内。用户走「另存为」框（不传 dest）完全不受影响 |
> | A03 | `/api/dims` 不校验 root：传根外绝对路径就能读出宽高，等于「根外文件存在性」探针 | 逐条 `inside_root()` 过滤并记日志；批量接口仍 200，不因一条脏路径废掉整批 |
>
> **第二批 · 判据写错 / 失败被吞**
>
> | 编号 | 问题 | 改法 |
> |---|---|---|
> | A04 | `PRUNE_SMALL_ABS=8` 的注释写「小样本一次最多清 8 条」，但它只出现在比例分支的 `max()` 里，而那个分支以 `len(mine) >= 20` 为前提 ⇒ 小样本时**恒不生效**（19 条全悬空也照清） | 抽出独立分支：样本 < 20 条时悬空 > 8 条即不清 |
> | A09 | `_rb_records` 对读不进去的 SID 目录静默跳过；全部读不到时返回 `{}`（而非 `None`）⇒ 调用方把「查不动」当成「确实没记录」 | 记下被拒目录；**一条 `$I` 都没读到且有目录被拒 ⇒ 返回 `None`**（硬信号）。部分被拒时保持原语义（我们删的文件只记在本用户 SID 下），不误伤 |
> | A10 | `trash_purge` 的 `save_trash` 失败只写日志、仍返回 `ok:True` ⇒ 重启后条目复活而文件已没，无法自愈 | 落盘失败回传 `index_saved:false` + `warning`；文件确实删了，`ok` 仍为 true（不做反向谎报） |
>
> **第三批 · 一次失败永久降级**
>
> | 编号 | 问题 | 改法 |
> |---|---|---|
> | A14 | `ensureMetaFor` 的 `.catch(()=>({}))` 把请求失败变成「成功的空映射」⇒ `S.metaMap={}` 是 truthy ⇒ `metaReady` 恒真、重试条件永不成立，`model:/sampler:` 筛选永久静默失效 | 失败直接 return、不覆盖 `metaMap`，交给既有 10s 冷却重试 |
> | A15 | `load()` 自己吞异常 ⇒ `await` 不抛；新图浮窗一律 toast「已并入」，而待并入队列已清空 ⇒ 加载失败的那批新图**永久丢失** | `load()` 显式返回 true/false，`silentReload` 透传；`join()` 判返回值，失败把批次放回队列并提示「稍后自动重试」 |
> | A17 | 数据目录迁移轮询单次请求失败就 `break` ⇒ 后台还在搬，界面已判「切换失败」 | 抽成 `ddPollStatus()`，容忍连续 3 次（≈1.5s），仍失败才如实报错 |
>
> **验证**（三批各自带门禁 + 负控，自建夹具 / 独立 `LOCALAPPDATA` / headless Edge）
>
> | 门禁 | 项数 | 负控 |
> |---|---|---|
> | `tests/security_20261105_check.py`（A01/A02/A03） | **13/13** | 三组注入（`/api/list` 移出白名单 / `dest` 白名单恒放行 / `/api/dims` 不校验 root）**全部翻红** |
> | `tests/retention_20261105_check.py`（A04/A09/A10） | **10/10** | 三组（小样本阀失效 / 读不到不判查不动 / 落盘失败静默）**全部翻红** |
> | `tests/degrade_20261105_check.py`（A14/A15/A17） | **9/9** | 三组（失败写空映射 / `load` 不回 false / 单次失败放弃）**全部翻红** |
>
> 三份负控都在 `finally` 里按**原始字节**还原，md5 逐文件一致后复绿。
> 回归：`filter_chain_check` **47/47**（顺带修了它把 `applyFilter()` / `promptSearch(q)`
> 参数列表钉死成空的窄判据 —— 上一批给这两个函数加 `opts` 后，静态段被误判成「函数体不可解析」，
> 而运行时 B 段全绿）、`newfeed_20261104_check` **全部通过**、`v2129_expsave_check` **E1~E11 全绿**、
> `f26_check` **66/66**。
>
> 余下 9 条 P1（A05 / A06 / A07 / A08 / A11 / A12 / A13 / A16 / A18）见下一条。

> **🛡 审计复核续：余下 9 条 P1 全部修完，增量复读又揪出 3 处
> （2026-11-05 · 源码已修 · 已随 V2.13.3 发版）**
>
> 按「外部可达 → 判据写错 → 一次失败永久降级 → 数据安全 → 进程与信号」五批推进，
> 前 9 条见上一条。这一条记后 9 条，外加对**审计之后自己改的三批代码**做的交叉复读。
>
> **第四批 · 数据安全（用户看不见但已经在丢）**
>
> | 编号 | 问题 | 改法 |
> |---|---|---|
> | A08 | `_rb_verify_first_success` 先查 `_RB_SAMPLED` 缓存、后查 `lexists`。缓存只回答「本卷回收站会不会收文件」，与「这一次文件到底删没删掉」无关 ⇒ 命中缓存的后续删除直接回报成功，文件被占用/只读/杀软拦住还在原地，而调用方不退回应用内回收站（界面「已删除」、文件还在） | `lexists` 提到缓存**之前**，每次删除都做（一次 stat） |
> | A07 | 迁移在后台线程跑，`DATA_DIR` 运行期不变 ⇒ 期间改的收藏/标签/标注全写进**旧目录**，迁移线程早扫过了；迁完写标记、用户重启、`DATA_DIR` 指向新目录 ⇒ 这段改动整体消失 | 收尾写标记**之前**再跑一次增量同步（`_migrate_data` 幂等），并把补同步条数带回前端（`resynced`）；补同步不生成 `.cmv-conflict-*` 垃圾（目标端那份是本轮自己刚拷的） |
> | A11 | `set_nsfw_manual` 在锁外读、锁外改、锁外整文件覆盖 ⇒ 两个并发标注基于同一份旧快照，后写的把先写的静默吃掉 | 新增 `_NSFW_MANUAL_WLOCK`，整段「读→改→写盘→回填」串行；`nsfw_manual_clear` 同一把锁 |
> | A16 | `tag_rename` 只精确匹配父标签，子标签不动 ⇒ 把「风格」改成「画风」后「风格/汉服」原地不动，父级已不存在，标签树出现孤儿节点 | 与 `tag_delete` 对称，按前缀连带改名，合并后去重；相似前缀（「风格化」）不误伤 |
>
> **第五批 · 进程与信号（出错时没信号 / 生命周期失控）**
>
> | 编号 | 问题 | 改法 |
> |---|---|---|
> | A05 | 清扫判据 ⑤ 只挡「本次启动之后才建」的目录，挡不住**先启动仍在运行**的另一个实例；而 `rmtree` 撞到被映射的 dll 是**边删边抛**，会把别人的资源挖掉一块（旧注释把「dll 独占锁」当保险，它只保证不报错、不保证不损坏） | 加第 ⑥ 条前置判据：先 `os.rename` 做**原子占用探测**，成功才删；失败整目录原样保留，不存在部分删除 |
> | A06 | `Popen` 成功 ≠ 新进程能接管。新进程几百毫秒内因端口/单实例/缺依赖退出时，旧进程仍照常关监听 + `os._exit(0)` ⇒ 旧退了、新也死了，程序彻底消失 | 起新进程后观察 1.5s：还活着才关监听；立即退出则**不关监听、不退出自己**，状态与日志如实回传 |
> | A12 | `search_index` 建库失败只置 `IDX["stale"]`，响应里不带 ⇒ 前端只看到 `building:false` + 一份旧索引，看不出「这是过期数据」 | 响应补 `stale` / `stale_reason`（与 `/api/stats` 同口径） |
> | A13 | `_ensure_edge` 复用分支把 `proc` 置 None，`_close_comfy_browser` 见 None 直接 return ⇒ 复用来的调试 Edge 永不回收（常驻、占端口、调试口对本机任意进程开放） | 没句柄时走 CDP `Browser.close` 关整个浏览器实例；顺带在无句柄分支也清 singleton 锁 |
> | A18 | Rust `report_splash_error` 的注入脚本每条 `if` 都能落空、末尾照样 `return 'OK'`，而 `eval().is_ok()` 只表示脚本被接受执行 ⇒ 首次即 break，用户屏幕上什么都没有 | 找不到 `#bootErr` 就**自己建一个挂上去**（不依赖壳页 DOM 结构），返回值区分 `NO-TARGET` |
>
> **增量复读 · 审计之后自己改的代码（三处）**
>
> | 位置 | 问题 | 改法 |
> |---|---|---|
> | 提示词解析 | `_prune_node` 只挡「继续向上回溯」，而 `_walk_nodes` 是**先 visit 再 prune** ⇒ 反推/打标节点自身的 `prompt` / `text` 字段仍被当正文收下。真实样图恰好用中文键名「系统提示词」才躲过去，换成 `prompt` 就漏 | `visit` 开头对 `_is_gen_node` 直接 return（产出由下游文本框缓存，不丢正文） |
> | 回收站清空 | `n == 0`（key 全不在 / 文件全缺失）时索引落盘失败，仍报「文件已删除，但索引没保存」 | 按 `n` 分两种文案，没删文件就如实说没删 |
> | 重启加载 | `load()` 在「被更新的加载顶掉」分支 `return;`（undefined），而 `silentReload` 判据是 `ok !== false` ⇒ 被当成成功 | 改成 `return false`，与同函数另一条路径一致 |
>
> **门禁与负控**
>
> | 门禁 | 结果 | 负控 |
> |---|---|---|
> | `tests/fourth_batch_20261105_check.py`（A08/A07/A11/A16） | **24/24** | 四组全翻红（`rmtree` 直删 / 不补同步 / 读移回锁外 / 只精确匹配） |
> | `tests/fifth_batch_20261105_check.py`（A05/A06/A12/A13/A18） | **21/21** | 五组全翻红（直删 / 关掉存活检查 / 去掉 stale / 没句柄直接 return / 无条件 OK） |
> | `tests/prompt_purity_20261105_check.py` | 新增 2b 组 **4 项**，全绿 | — |
>
> 负控全部在 `finally` 里按原始字节还原，`server.py` 与 `main.rs` 的 md5 逐文件一致后复绿。
> 回归：`p1fix_migrate` **42/42**、`p1bfix_recycle` **63/63**、`nsfw_durable` **7/7**、
> `p1fix_tagstat` **41/41**、`pAfix_mei_sweep` **21/21**、`idx_building` **9/9**、
> `filter_chain` 全绿、`h7_count_denom` 全绿；全库 11,681 张提示词新旧对比**仍只有 1 张变化**
> （与复读前一致 ⇒ `visit` 早退没有扩大影响面）；`cargo check` 0 warning。
>
> 顺带修了两处**门禁自身过窄**（不是产品缺陷）：`pAfix_mei_sweep` 把清扫调用钉成「无参独立调用」
> 且窗口写死 2200 字符，清扫挪到后台线程后就够不到了 —— 改成认 `Thread(target=_bg_guard, …)`
> 形态并按函数边界取窗口；`filter_chain` 的 `fn_body` 已在上一条修过。
>
> 版本号不动（审计/修复批次口径）。

> **🧩 多段流：每段的采样器 / 尺寸各归各段（2026-11-03 · e · 已随 V2.13.2 发版）**
>
> 用户两问：「如果两个模型使用的采样器不一样，怎么办」「一采和二采分辨率不一致的情况你怎么做」，
> 随后拍板「按情况切换」。
>
> **这是「读错」，不是「不好看」**：旧版 `sampler / scheduler / steps / cfg / seed` 只从**主采样器
> 那一个节点**取一份存在顶层，尺寸也只有一份 `size`。两段用不同采样器时，界面上显示的
> `er_sde / simple · 25 步 · CFG 2.5` 是**第 1 段的**，第 2 段真实的 `er_sde / beta · 8 步 · CFG 1`
> 一项都不出现 —— 照着界面复现，必然出不了同一张图。实测样图 `Krea2-2ST-….png` 正是这种流。
>
> | 数据 | 旧 | 新 |
> |---|---|---|
> | `models[i]` | `{name, stage}` | 追加该段自己的 `sampler / scheduler / steps / cfg / seed`，**取不到的键不写**（前端显示 `—`，绝不拿第 1 段的值顶） |
> | 每段尺寸 | 无 | `w / h`（该段采样时的 latent 尺寸，int） |
> | 顶层 `sampler/steps/cfg/seed/size/size_out` | 主采样器 / 成品 | **语义不变** —— 筛选、统计、导出、写回工作流都依赖它 |
> | `PARSER_VER` | 17 | **18**（不升版的话已索引的老图永远是「一个采样器打天下」） |
>
> **每段尺寸怎么算**：新增 `_latent_stage_sizes()` —— 从潜变量源头沿**下游**走（放大节点挂在采样器
> 输出侧，往上永远看不到），路过每个采样器时记一笔。所以「先放大 2× 再缩到 600×400」的三段流
> 每段各自正确，不存在「假设等比」。读不到源头就整条不写，不猜。
>
> **界面（按用户在实物对比里选定的表格形式）**
> - 模型升格为独立区块：段号方块 + 全名一行一段（不再缩在字段表 216px 的值列里当灰小字注解）；
> - 采样链路表：`序号 / 采样器 / [尺寸] / 步 / CFG / 种子`，靠**列对齐**读，6 段仍只占 6 行；
> - **按情况切换**：各段尺寸一致 ⇒ 5 列（常态，宽松）；真的不一致（`1024×1024 → 1536×1536`）才加
>   「尺寸」列。6 列是实测出来的极限：15 位种子要 86px，采样器列 ~116px（`dpmpp_2m/karras` 刚好）；
> - **参数五项完全一致 ⇒ 不出表**，沿用字段表那四行（单模型图与「多段同参图」外观一个像素都不变）；
> - 出表时字段表里的采样器/步数/CFG/Seed 四行**移除**，避免同屏两套互相矛盾的值；
> - 缺失显示 `—`；只要有一段读不到就出表 —— 否则会被读成「和第一段一样」。
>
> **验证**：`tests/meta_stages_20261103_check.py` **24/24**（逐段参数 / 15 位种子不被 float 化 /
> 每段尺寸 / 三段「放大再缩」/ 缺项不写键 / 无源头不写 w-h / 单模型不产字段 / 同模型去重 /
> 选择器不算一段 / LoRA 中转不断链 / SamplerCustomAdvanced 的 noise_seed + guider）＋
> B 段真实样图端到端（`Krea2-2ST`：第 1 段 `er_sde/simple 25/2.5`、第 2 段 `er_sde/beta 8/1`）。
> 负控 `dev/_negctl_meta_stages_1103.py` **7/7**：N1 不写每段参数 / N2 不补每段尺寸 /
> N3 缺项时拿主采样器兜底（正是当初「读错」的写法），三条各自咬红对应判据，守卫项保持绿。
> UI：`tests/models_ui_20261103_check.py` 重写后 **38/38**（CDP headless，PIL 自建 6 张夹具，
> 5 视口 × 2 字号共 20 组无溢出），含「同参不出表 / 参数不同 5 列 / 尺寸不同 6 列 / 六段 6 行 /
> 缺项显示 —」。
> 回归：`gates_manifest` 10/10（GATES 181 / ALWAYS_QUICK 106 / RETIRED 33）。
> ⚠️ 本批**已随 V2.13.2 发版**；`PARSER_VER` 16→18，首次打开会全库重解析一次。

> **✨ 提示词字数统计（2026-11-03 · d · 已随 V2.13.2 发版）**
>
> 用户要求：「提示词加入字数统计功能，在『正向提示词』后小字展示」。
>
> 面板里「正向提示词」标题右侧现在多一个小字：`正向提示词  1,650 字`。
>
> | 项 | 口径 |
> |---|---|
> | 主数字 | **去掉全部空白后的字符数** —— 中文 1 字 = 1 字符；英文按字符算。ComfyUI 提示词里的换行 / 缩进 / 多余空格不是内容，算进去只会虚高 |
> | 悬停 | 补完整口径：`去空白 N 字 · 含空格与换行 M 字符 · 有内容的行 K` |
> | 只给正向 | 负向**不显示**（用户只要正向；要一起显示就改一处调用） |
> | 千分位 | 手写插逗号，**不用 `toLocaleString`** —— 后者随浏览器语言环境变（德语是 `1.650`），同一张图在不同机器上显示不同字符 |
>
> **不报「词数」**：中英混排时按空白切词毫无意义（一长串中文会被算成 1 个词），
> 与其给个会被误读的数，不如不给。
>
> **改动**
> - `frontend/js/viewer.js`：`metaFmtNum()` / `metaCount()` / `metaCountChip()`；`metaFold(title, txt, showCount)`
>   新增第三参，只让正向传 1。计数是 `.mfhd` 里紧跟标题的第 2 个子元素，**不做绝对定位** ——
>   `.mfbtn` 已经用 `margin-left:auto` 钉右边，两者天然互不争位。气泡只写 `data-tip`
>   （由 app.js 的 attachTips 事件委托统一出，不再双写 title）。
> - `frontend/css/viewer.css`：`#meta .mfhd>.mfcnt`（`--fs-micro` 字号 + 等宽数字 + `nowrap`）。
>   `--fs-micro` 在 tokens.css 里的注释本来就是「分区小标题 / 计数」，口径直接对上。
> - 后端**零改动**，`PARSER_VER` 不动（不触发重解析）。
>
> **验证**：`tests/prompt_count_20261103_check.py` **22/22**（CDP headless，PIL 自建 4 张夹具，
> **不碰真实图库**）：位置 / 数字 / 千分位（1600 字夹具）/ 悬停口径 / 负向无计数 / 小字且与标题同行 /
> 与「展开」按钮不重叠 / 换图后跟着变 / **5 视口 × 2 字号共 10 组无溢出无折行**
> （计数宽 33px→51px，字号 10→15px，面板 339→509px）。
> 负控 `dev/_negctl_prompt_count.py` **9/9**：N1 摘掉注入 ⇒ C1-a 红；N2 口径退化成含空白 ⇒
> C2 20→24 字 / C2-b 709→824 字 / C2c-c 1,650→1,889 字；N3 千分位退化 ⇒ **只有** C2c-c 红
> （短图两条仍绿，证明不是顺带咬的）。跑完自动复跑门禁确认源码复原且 **22/22** 全绿。
> 回归：`copy_prompt_check` 26、`prompt_fix_check` 10、`lbtop_overflow_check` 58、`gates_manifest` 10/10
> （GATES 180 / ALWAYS_QUICK 105 / RETIRED 33）。
> ⚠️ 本批**已随 V2.13.2 发版**（纯前端展示，不触发重解析）。

> **🧩 多段采样流只显示第一段模型（2026-11-03 · c · 已随 V2.13.2 发版）**
>
> 用户要求：「以后多种模型切换的双采多采流要把用到的模型都显示出来」，并选**方案 B**（主行 + 副行）。
>
> 起因是上一批的 `Krea2-2ST-….png`：第一段 `mossImageSftBf16.jHOK` 出图、第二段换
> `krea2\krea2_turbo_fp8_scaled` 再精修并加 2 条 LoRA。旧解析器只从**主采样器**那一条
> `model` 链收 `CheckpointLoader` / `UNETLoader` ⇒ 界面只显示第一段，与 LoRA 的实际来源割裂。
>
> | 项 | 口径 |
> |---|---|
> | `model` 字段 | **语义不变**，仍是第一段 —— 筛选下拉 / 出图统计 / 搜索索引 / 导出都依赖它，改了会让全库口径漂移 |
> | 新增 `models` | `[{name, stage}]`，stage 从 1 起；**主采样器那一段强制排第一**，其余按节点出现顺序 |
> | 写入门槛 | **只在 ≥2 条不同模型时才写** —— 单模型图（全库绝大多数）一个字节都不多，界面也一个像素不变 |
> | 去重键 | 文件名（保留扩展名、大小写不敏感、丢目录前缀）：`krea2\turbo.safetensors` 与 `turbo.safetensors` 是同一个 |
>
> **界面（方案 B）**
> - 主行 = 全名 + 点击复制，**与旧版完全一致**（它同时是筛选下拉的值，不能换成短名）。
> - 第 2 段起在同一 `dd` 里追加副行 `2› 短名`：11px 灰字、去目录去扩展名、rtl 省略保住尾部区分度，
>   hover 出全名、点击复制全名。
> - 副行最多 3 行，多出的折成 `+N`（点开补全 / 再点收起）。
> - 不占用新的字段名、不与 LoRA 区块同构（`#meta .mstage` 而非 `.lora-row`），两块不会撞脸。
>
> **改动**
> - `server.py`：`_sampler_model()`（沿该段 model 链取**最近**的 loader —— 那才是这段真正吃的权重）、
>   `_is_sampler_node()`（排除 `*Select*` / `*Selector*` / `*Warmup*` / `*Cache*` / `*Preview*`；
>   `SamplerCustomAdvanced` 有 `guider` 即算，只有 `model` 的必须带 steps/cfg 等采样证据）。
> - `frontend/js/viewer.js`：`modelShort()` + 模型行的副行渲染 + `+N` 展开；`rows` 元素新增第三位
>   （HTML），其余行仍走 `esc` 纯文本分支。
> - `frontend/css/viewer.css`：`.mstages` / `.mstage` / `.mmore`（尺寸一律带 `--fsx`）。
> - `PARSER_VER` **16 → 17**：不升版的话老图永远只显示一个模型。
>
> **验证**
> - `tests/meta_models_20261103_check.py` **20/20**（合成：单模型不产字段 / 两段顺序 / dict 顺序
>   不影响自洽 / 同模型去重 / 选择器与预热节点不算一段 / CheckpointLoader / SamplerCustom+guider；
>   真图：Krea2-2ST 两段、LSTR 与 WLR 单模型不产字段）。
> - 负控 `dev/_negctl_meta_models_1103.py` **6/6**（摘遍历 ⇒ 只剩一段；摘去重 ⇒ 同模型占两段；
>   放宽 ≥2 门槛 ⇒ 单模型也产字段；守卫全绿）。**它还咬出我自己的冗余**：主采样器模型被
>   `s["model"]` 和 `_sampler_model(ks)` 各加了一次，去掉去重就暴露成「同一模型占两段」—— 已删。
> - `tests/models_ui_20261103_check.py` **18/18**（CDP headless，自建 PIL 夹具，**不碰真实图库**）：
>   单模型 DOM 与旧版一致 / 短名副行 / title 与 data-cp 全是全名 / `2›` 段号 / 六段折叠 `+2` /
>   **5 视口（720p~4K）× 2 字号共 10 组无横向溢出**（模型行高：单模型 19px，两段 38px；fsx=1.5 时 57px）。
> - 回归：`meta_compat_20261103b` 15、`meta_compat_20261103` 21、`meta_compat_20261102` 27、
>   `prompt_visual_lora` 32、`prompt_stringfield` 31、`output_size` 30、`gates_manifest` 10/10
>   （GATES 179 / ALWAYS_QUICK 105）。
> - **产物**：`dist-desktop\ComfyMediaViewer Desktop V2.13.1-test11.exe`
>   （**53,400,064 B · md5 `4fcae010708bc41bf800b3ffe9a4d9a4`**）；四格反证 **PASS**（差异窗口 512 B，首个差异 @264）+ 
>   打包期运行期锚点 **74/74**（含 ★K 15 条）+ 桌面门禁 **126/126**。
> - ⚠️ `solo_ui_check` 有一条 **既有失败**（`1 保留可用：复制 prompt`，65/66）：把本批的模型行改动
>   **还原成旧代码重跑，同一条仍红** ⇒ 与本次无关（`#btnCopy` 的显隐由 `mvLbSyncCopy` 按
>   「面板收起」判定，属另一笔账）。

> **🧩 LoRA 槽位被摊平成「点号输入」：一条都读不出（2026-11-03 · b · 已随 V2.13.2 发版）**
>
> 用户报 `Krea2-2ST-20261103220151_00001_.png`「又没成功读出 lora」。实测 `parsed.loras` 为**空**，
> 而图里其实是 2 条。这是**第四种** LoRA 存法 —— 既不是 `<wlr:…>` 内联标签、不是 `lora_str`
> 那张 JSON 槽位表、也不是模型链上的 `LoraLoader` 节点：
>
> | 现象 | 实测 | 根因 |
> |---|---|---|
> | LoRA 区块整块消失 | `LoadLoraModel` 的 API 输入是**摊平的点号键**：`loras.0.lora_name` / `loras.0.strength` / `loras.0.enabled`，共 2 个槽位 | 常规三条分支（`loras` 数组 / rgthree `lora_N` / `lora_name`）全落空；`_lora_entries_from_json` 也解不出（值是纯文件名，不是 JSON） |
> | 连「只修格式」都不够 | 该节点挂的是**第二段** `KSamplerAdvanced` 的模型链（`285 → 269`），而 `ks` 选中的是第一段 `KSampler`（链上只有 `30 → 28`） | `visit_m` 沿主链上游走，**到不了**这个节点 ⇒ 只加格式分支仍然 0 条 |
> | 底模 / 正文正常 | `mossImageSftBf16.jHOK.safetensors`；正文 14,532 字 | 又是「只漏 LoRA 这一路」 |
>
> **改动**
> - 新增 `_node_dotted_lora_entries(n)` / `_dotted_lora_slots(obj)`：识别 `loras.<i>.<字段>` 的
>   摊平槽位（字段名兼容 `lora_name` / `name`、`strength` / `strength_model`、`enabled` / `on` / `active`），
>   按槽位序号排序，**`enabled:false` 与空槽位（点了「加一条」没选文件）都不进结果**。
> - 接入方式与 `_weilin_lora_slots` 一致：**全图扫**，不依赖主采样链可达性 —— 本图正是被
>   「第二段链」这条卡住的。合并时按 `_lora_dup_key` 去重，槽位顺序在前。
> - `PARSER_VER` **15 → 16**：不升版的话这张图仍吃索引里的旧结果（`loras` 为空）。
>
> **验证**：`tests/meta_compat_20261103b_check.py` **15/15**（A 段 10 条合成夹具：读出 / 顺序 /
> `enabled:false` 过滤 / 空槽位 / **只挂第二段链** / 与链上 `LoraLoader` 合并去重 / 别名 /
> 普通图不产伪条目 + B 段 4 条真图端到端）；负控 `dev/_negctl_meta_compat_1103b.py` **9/9**
> （摘接入 ⇒ A1/A7/A8 红；摘 enabled 过滤 ⇒ A5 红；摘 `name` 别名 ⇒ A9 红；四条守卫仍绿）。
> 回归：`meta_compat_20261103` 21、`meta_compat_20261102` 27、`prompt_visual_lora` 32、
> `prompt_stringfield` 31、`output_size` 30，`gates_manifest` 10/10（GATES 177 / ALWAYS_QUICK 104）。

> **🧩 WeiLinPromptUI 的 `lora_str` 存法：10 条 LoRA 一条都读不出（2026-11-03 · 已随 V2.13.2 发版）**
>
> 用户报 `F1317CF407B978FFC8E50104174EE8C1.png`「无法读取 lora」。实测 `parsed.loras` 为**空**，
> 而图里明明有 10 条。这张图是 WeiLinPromptUI 的**另一种存法** —— 既不是 test8 修过的
> `<wlr:…>` 内联标签，也不是模型链上的 LoraLoader 节点：
>
> | 现象 | 实测 | 根因 |
> |---|---|---|
> | LoRA 区块整块消失 | PNG 的 `prompt` 里 `WeiLinPromptUI.lora_str` = 一整张槽位表 JSON：`[{"name":"wlop_c1-st4000","weight":0.4,"lora":"….safetensors","hidden":false}, …]`，共 **10 条** | 旧实现只沿 sampler 的 `model` 连线 `_walk_nodes` 收 LoRA。这个节点是**独立节点**（`opt_model` 只是引用 UNETLoader），压根不在连线上 ⇒ 一条都收不到 |
> | 底模正常、正文正常 | `Krea2-krea2Anime_v15_int8_convrot.safetensors`；正文 `NijiReol, Ani2rel, zy_cinematic…` | 说明只漏了 LoRA 这一路，不是整张图的解析崩了 |
>
> **另一字段 `temp_lora_str` 是编辑器里的完整堆**：12 条，比生效列表多 2 条 `hidden:true`
> （`krea2filterbypass3`、`nnegret_krea2_linanime_v3`）—— 那是「堆里有、但没启用」，
> **不能**算进结果。口径：`lora_str` 非空即以它为准；为空才退回 `temp_lora_str` 的非 hidden 条目。
>
> **顺带修掉的重复**：`ComfyUI_temp_xekeh_00020_.png`（test8 的样图）**同时**有 `lora_str` 和
> `<wlr:…>` 标签 —— 槽位表给全名 `moss\油画….safetensors`、标签给裸名 `moss\油画…`，
> 纯字符串比会各留一条，实测 **5 条变 9 条**。去重键改为「去权重 + 去扩展名 + 路径后缀」，
> 不同目录的同名 LoRA 仍算两个文件（`moss\a` ≠ `other\a`）。
>
> **改动**
> - 新增 `_weilin_lora_slots(obj)`：全图扫 `lora_str` / `temp_lora_str`，复用既有的
>   `_lora_entries_from_json`（本来是为 VisualLoRALoader 的字符串槽位表写的）与
>   `_entry_strength`（权重字段 `weight` 已在候选里）。
> - 接入放在 **`model_ref` 块之外** —— 模型读不到不该连带把 LoRA 一起丢掉。
> - 名称取 `lora`（带 `.safetensors`，与前端 `metaLoras` 的「名字.扩展名 (权重)」口径一致），
>   没有才回退 `name`；与模型链上已收的条目、正文标签的条目**合并去重**（`_lora_add`）。
> - `PARSER_VER` **14 → 15**：不升版的话这张图仍吃索引里的旧结果（`loras` 为空）。
>
> **验证**：`tests/meta_compat_20261103_check.py` **21/21**（A 段 15 条合成夹具 + B 段 5 条真图端到端）；
> 负控 `dev/_negctl_meta_compat_1103.py` **9/9** —— N1 摘掉接入 ⇒ 门禁 A1/A6/A7 全红（旧实现只剩模型链上那条），
> N2 摘掉 `hidden` 过滤 ⇒ A2 红（未启用槽位混进结果），N3 把 `_lora_same` 退化成纯相等 ⇒ A12b 红
> （同一 LoRA 留两份）；`meta_compat_20261102_check` 仍 **27/27**，
> `gates_manifest` 10/10（GATES 176 / ALWAYS_QUICK 103 / RETIRED 32）。
> 桌面门禁 `tests/v2131_test10_desktop_check.py` **110/110**；产物
> `dist-desktop\ComfyMediaViewer Desktop V2.13.1-test10.exe`（**53,395,968 B · md5 `5cc41db5…`**），
> 四格反证 PASS + 打包期运行期锚点 **59/59**（含 L1~L6）。

> **🧩 推送画布：API 工作流被喂错加载函数（2026-11-02 夜；已随 V2.13.1-test9 试用包发出）**
>
> 用户点「推送画布」后 ComfyUI 弹：
> 「由于重新加载工作流数据出错，加载被中止 / **TypeError: e is not iterable**」，
> 而弹窗底下列出的可疑脚本是 `/extensions/ComfyUI-Manager/components-manager.js` —— **极具误导性**。
>
> | 层次 | 实测（无头 Edge，`dev/_probe_apiwf_load.py`） | 结论 |
> |---|---|---|
> | 形状 | `loadGraphData({"prompt": {…}})` ⇒ 画布节点 **10 → 0**，弹窗命中 `not iterable` | ComfyUI 的 `isApiJson()` 只认「**顶层**就是节点表」，多包一层 `prompt` 会被判成 UI 图，随后按 `nodes` 遍历就炸；Manager 只是恰好钩在遍历路径上 |
> | 参数 | `loadApiJson(prompt)` ⇒ `Cannot read properties of undefined (reading 'path')` | 第二参是**文件名**。内部 `afterLoadNewGraph → activateLoadedWorkflow` 对非字符串实参走 `openWorkflow(undefined)` |
> | 正解 | `loadApiJson(prompt, "…_API工作流.json")` ⇒ **13 个节点全建出来** | `PreviewImage / UNETLoader / CLIPLoader / KSampler / VAELoader / EmptyFlux2LatentImage…` |
>
> **改动**
> - 桥接 `doLoad` 与窗口模式注入表达式都先归一三种形态：**UI**（有 `nodes` 数组）→
>   `loadGraphData`；**纯 API**（顶层节点表）→ `loadApiJson`；**`{"prompt":{…}}` 包装** →
>   `loadApiJson(wf.prompt, 文件名)`。
> - **认不出的数据明确拒载**（返回中文原因），绝不再交给 `loadGraphData` —— 此前正是
>   「先喂进去、再在扩展里炸」，错误信息与真正原因完全脱节。
> - 桥接传 `it.name`；窗口模式传 `"<stem>_API工作流.json"`。
>
> ⚠️ **桥接脚本是外部文件**（`custom_nodes/ComfyMediaViewer-Bridge/web/`），不随 exe 更新：
> 改完必须重装（CMV 会通过 `bridge_stale()` 提示）并**刷新 ComfyUI 页面**才重新加载 JS。
> 本次已直接覆盖现场文件（备份在 `_artifacts/backup_bridge_20261102/`）。
>
> 门禁 `tests/v2131_test9_desktop_check.py` **103/103**；负控 `dev/_negctl_t9_apiwf.py`
> （`CMV_SIDE_NEW` 指向 test8 旧 sidecar）⇒ 本批 **3 条缺陷判据全红**，5 条守卫判据 +
> 上一批 14 条 ★META + 16 条 ★PH 仍绿；产物
> `dist-desktop\ComfyMediaViewer Desktop V2.13.1-test9.exe`（**53,392,896 B · md5 `3ec5e1a1…`**），
> 四格反证 PASS（首个差异 @264）+ 打包期锚点 **53/53** + `cargo build --release` 77s / 0 warning。

> **🧩 WeiLinPromptUI 的内联 LoRA + 只有 API prompt 的图推画布（2026-11-02 晚；已随 V2.13.1-test8 试用包发出）**
>
> 用户报 `ComfyUI_temp_xekeh_00020_.png`：**LoRA 读不出完整的**，而且「推送画布」说**无工作流**，
> 但「我把图片拉到画布是有工作流的」。实测两个独立的缺陷：
>
> | 现象 | 实测 | 根因 |
> |---|---|---|
> | LoRA 只显示 1 条 | 实际 **5 条** | `LoraLoaderModelOnly` 给 1 条（MOSS 加速 0.7）；另 4 条内联在 `WeiLinPromptUI.positive` **正文开头**：`<wlr:名字:模型强度:文本编码强度:触发词强度>`（0.9 / 0.7 / 0.4 / 0.4）。旧实现只认 `<lora:…>`，且只沿 model 连线收 LoRA 节点 |
> | 推送画布说无工作流 | PNG 里**只有 tEXt `prompt`**（13 个节点），**没有 `workflow`** | 这是 ComfyUI 的 API/临时保存形态。ComfyUI 前端拖图时读 `json.prompt` 调 `app.loadApiJson` 重建画布，所以能载入；CMV 的 `export_workflow` 只认 `workflow`，直接报错 |
>
> **改动一：`<wlr:…>` 标签也算 LoRA**
> - `_LORA_TAG_RE` 加 `wlr:` 分支；`_lora_tag_entry` **不用改** —— 它取 `parts[1]`，对
>   `<lora:a:0.8>` 是模型强度、对 `<wlr:a:0.9:0.8:1>` 正好也是模型强度（第 3 段是 CLIP 强度 0.8，
>   取错就会把 0.9 显示成 0.8）。
> - **快照分支**（`_prompt_snapshot` 取 `positive_full` / `positive`）此前原样落进 `s["positive"]`，
>   没有走 `_split_lora_tags` ⇒ 整排标签留在提示词开头。现在同样剥离并合并进 `tag_loras`。
> - 剥离后把「连续逗号 + 空白」压掉：4 个标签被替换成空格会留下 `",  ,  ,  , 正文"`，
>   实测正向正文就以 5 个逗号开头。压完正文变成 `<|style|> polished digital anime illustration…`。
> - `PARSER_VER` **13 → 14**（索引里存着 `pos`，不升版老图的搜索正文永远带着标签）。
>
> **改动二：没有 UI workflow 时用 API prompt 兜底**
> - `export_workflow`：`workflow` 缺失但 `prompt` 是「每个值都带 `class_type` 的字典」时，
>   包成 ComfyUI **「导出 (API)」的标准形状 `{"prompt": {…}}`**，返回 `source="api"`。
> - 消费方两条路都补：
>   - 桥接脚本 `comfy-cmv-bridge.js` 的 `doLoad`：`wf.prompt && !wf.nodes` ⇒ 调
>     `window.app.loadApiJson(wf.prompt)`（与用户拖 PNG 进画布同一条路），否则照旧 `loadGraphData`；
>   - `open_comfy_page` 的注入表达式：同样分流，返回 `LOADED_API`；前端没有 `loadApiJson`
>     时给明确错误（而不是画一张空图）。
> - 三处文件名分支补 `_API工作流` 后缀（`bridge_push` / `/api/export` / `/api/export_save`）。
>   ⚠️ 不补的话 `tpl` 是 `None`，`tpl.endswith(".json")` 直接 **AttributeError** —— 这是引入
>   `source="api"` 后必然踩到的崩溃点。文件名顺手 `rstrip("_")`，避免 `…00020__API工作流.json`。
>
> **验证**
> - 新门禁 `tests/v2131_test8_desktop_check.py` **101 PASS / 0 FAIL**（本批 ★WLR 8 条 + ★API 6 条，
>   其余为 test3~test7 存量回归）
> - 负控 `dev/_negctl_t8_wlr_api.py`：把门禁指向 **test7 的旧 sidecar** ⇒ **10 条缺陷判据全红**；
>   4 条守卫判据（`200` / MOSS 在列表 / 无空逗号残段 / 底模）与 **14 条上一批 ★META 仍绿**
> - 回归：`meta_compat_20261102` **27/0/0** · `pAfix_e10` **53/0** · `p1fix_parsetpl` **66/0** ·
>   `prompt_visual_lora` **32/0** · `prompt_stringfield` **31/0** · `output_size` **30/0** ·
>   `static_check` **6/6** · `gates_manifest` **10/10**
> - 端到端：`/api/meta` 5 条 LoRA、正文 2025 字无标签残留；`/api/export` `ok=True source=api
>   name=…_API工作流.json`、13 节点、顶层只有 `prompt`
>
> ⚠️ 负控这次咬出两条「判据自身」的问题，都已修：
> ① 前置 `if ok:` 包住的子判据在失败时**不产生记录**（负控只数到 6 条，误报「少了 4 条」）⇒ 失败分支逐条显式 `chk(..., False)`；
> ② 差点又写出一条恒真判据（「viewer.js 里含 `m.prompt`」—— 那段逻辑在 server.py 里，前端根本取不到），已删。
>
> 💡 另外用户的样图目录会挪动（两张旧图已进 `已做/`）：`meta_compat` / 打包脚本 / 两个版本门禁
> 全部改成「候选目录自动查找」，写死一处的门禁第二天就全红。

> **🔎 元数据解析兼容：A1111 的 LoRA、ANIMA 的纯文本正文（2026-11-02；已随 V2.13.1-test7 试用包发出）**
>
> 用户报两张图「底模和 LoRA 读取失败」。实测复现（`/api/meta`，隔离 `LOCALAPPDATA` + 文件临时副本，不碰真实图库）：
>
> | 图 | 元数据形态 | 实测现象 | 根因 |
> |---|---|---|---|
> | `AnimaArtistMixer_01146_.png` | ComfyUI `prompt` JSON | 底模 `anima_baseV10.safetensors` 与 16 条 LoraLoader **都读到了**；但**正向提示词为空**，还带 `_empty:["positive"]`（等于告诉前端「这张图没有正向」） | 正向正文只存在于 `AnimaArtistPack.base_prompt`（普通字符串字段）。解析器只沿 conditioning 连线收 `CLIPTextEncode.text`，而这条链上的 `CLIPTextEncode` 接的是**负向** |
> | `13-36-13-521026449234022_通用放大_00001_.png` | A1111/Forge `parameters` 纯文本 | 底模 `waiNSFWIllustrious_v140` 读到了，**LoRA 0 条** | LoRA 写在正文里（`<lora:toto-000068:1.0>`），参数块里还有 `Lora hashes: "toto-000068: 74807bbb39"` —— 两处旧实现都没读 |
>
> **改动一（`parse_a1111_parameters`）**：新增 `_fill_loras()` —— 正文里的 `<lora:名字:强度>` 剥出来（复用 `_split_lora_tags` / `_lora_tag_entry`，与 ComfyUI 侧同口径 `"名字 (强度)"`），`Lora hashes` 只补「正文里没出现」的名字（不虚构权重）。
> ⚠️ `Lora hashes` 键**只读不删** —— 既有门禁 B3a 断言它的值完整。
> ⚠️ 哈希值在 A1111 里是**带引号**的（`"a: 0c3b, b: 1a2f"`），不去引号首个名字会变成 `'"a'`，与正文解析出的 `a` 对不上 ⇒ 列表里重复一条（实测踩到）。
>
> **改动二（`parse_comfy_prompt`）**：新增 `_plain_prompt_value()` + 白名单 `_PLAIN_PROMPT_KEYS = ("base_prompt",)`，在**正侧可达节点**里取最长的一段纯文本正文，只在正向仍为空时补位（不覆盖连线收到的更准正文），单字段上限 64 KB（防畸形 PNG 拖死解析）。补上后同步从 `_empty` 里摘掉 `positive`。
> 为什么只认正侧：负侧节点的 `base_prompt` 语义上是负向正文，混进来就是**猜侧别**。
> 为什么用白名单而不是「任意字符串」：任意字符串会把模型名、路径一并读进提示词。
>
> **改动三**：`PARSER_VER` **12 → 13**。不升版的话老图仍走索引里的旧解析结果，等于没修（代价是首次打开会重建索引）。
>
> **验证**
> - 新门禁 `tests/meta_compat_20261102_check.py` **27 PASS / 0 FAIL**（A 段 A1111 11 条 · B 段纯文本正文 8 条 · C 段真实样图端到端 8 条）；
> - 负控 `dev/_negctl_meta_compat.py`：把两处新增逻辑从源码副本里删掉再跑 ⇒ **7 条本批判据全部翻红**，守卫项（侧别 / 普通工作流 / 版本号）仍绿；
> - 回归：`pAfix_e10` **53/0** · `p1fix_parsetpl` **66/0** · `prompt_visual_lora` **32/0** · `prompt_stringfield` **31/0** · `prompt_textn` **11/0** · `prompt_xbsampler` **46/0** · `output_size` **30/0** · `p1fix_b4` 全通过 · `p1fix_index` **21/21** · `static_check` **6/6**；
> - 端到端 `/api/meta`：图1 正向 **562 字**（`HDR, 8K, masterpiece…`）、`_empty` 消失、模型与 16 条 LoRA 不变；图2 **LoRA 1 条 `toto-000068 (1)`**、模型 `waiNSFWIllustrious_v140` / 哈希 `bdb59bac77`。
> - `tests/v2131_src_verify.py` 里 `PARSER_VER == 12` 的快照断言改为 `>= 12`（解析器随修复升版属正常，快照门禁不该绑死具体数字）；`dev/srcpack_v2131_negctl.py` 的注入锚点同步 13 → 12。
>
> **试用包（桌面版，2026-11-02 13:07 · test7）**：`dist-desktop\ComfyMediaViewer Desktop V2.13.1-test7.exe`
> —— **53,390,336 B · md5 `8a361782a3ea11e9aab4492aa4df6e4c`**。走完整链路（PyInstaller 重打 sidecar
> `3653e6ef…` → `8e0ee6bd…`，28s → 覆盖 binaries → `cargo clean -p` + `cargo build --release` 111s，0 warning），
> 四格反证 PASS（首个差异 @264：新窗口@新壳 5,979,887 / 旧窗口@新壳 −1 / 旧窗口@旧壳 5,979,887 / 新窗口@旧壳 −1）。
> 打包脚本 `dev/pack_v2131_test7_desktop.py` 的运行期锚点 **37/37**（前端 22 条回归 + 真图 15 条，含本批 ★META 12 条）。
> 独立门禁 `tests/v2131_test7_desktop_check.py` **86/86**（在 test6 的 70 条基础上补本批 ★META 14 条 + 尺寸守卫 2 条）。
> 负控 `dev/_negctl_t7_meta.py`：用环境变量把门禁指向 **test6 的旧 sidecar** ⇒
> **7 条缺陷判据全部翻红**（A1111 正文 LoRA / 哈希去重 / 标签剥离 / base_prompt 补位 / 内容正确 / `_empty` 摘除），
> 而 **7 条守卫判据与 16 条 ★PH 仍绿**（旧版本就对的项，红了反而是判据写坏）。
> dist-desktop 现有 **8 个 exe**（V2.13.0 正式 + test1~test7），旧包一个没挤掉。
>
> ⚠️ `PARSER_VER` 12 → 13 会让**全库重新解析一次**（首次打开有索引重建过程，之后恢复）。
> ⚠️ 本包不含 2026-11-02 晚的 `<wlr:…>` LoRA 与 API 工作流兜底，**最新请用 test8**。
>
> **试用包（桌面版，2026-11-02 18:11 · test8 = 最新）**：`dist-desktop\ComfyMediaViewer Desktop V2.13.1-test8.exe`
> —— **53,390,848 B · md5 `eeeb2032f32343ec64bb63393da2d962`**。走完整链路（PyInstaller 27s 重打 sidecar
> `8e0ee6bd…` → `be4ebb6b…` → 覆盖 binaries → `cargo clean -p` + `cargo build --release` 104s，0 warning），
> 四格反证 PASS（首个差异 @264：新窗口@新壳 5,979,887 / 旧窗口@新壳 −1 / 旧窗口@旧壳 5,979,887 / 新窗口@旧壳 −1）。
> 打包脚本 `dev/pack_v2131_test8_desktop.py` 运行期锚点 **51/51**（前端 22 条 + 真图 29 条，含本批 ★WLR 8 + ★API 6）。
> 独立门禁 `tests/v2131_test8_desktop_check.py` **101/101**；负控 `dev/_negctl_t8_wlr_api.py`
> 拿 test7 旧 sidecar 跑同一批 ⇒ **10 条缺陷判据全红**，4 条守卫与 14 条上一批 ★META 仍绿。
> dist-desktop 现有 **9 个 exe**（V2.13.0 正式 + test1~test8），旧包一个没挤掉。
> ⚠️ `PARSER_VER` 升到 14，**全库再重建一次索引**（与 test7 的 13 是同一天，会连着重建两回；
> 装 test8 后只需等这一次）。

> **⚡ 大图开图：卡顿与闪烁（2026-10-31，两轮；第一轮 test5、第二轮 test6 均已打包）**
>
> **现象一**：窗口最小化放置一段时间，回来打开第一张大图会「卡一下」；之后连开几张又很流畅。
> **现象二**（第一轮修复引入的回归）：改成「先缩略图后原图」后，每次开图会**闪一下**。
>
> ### 第一轮：卡顿
>
> **根因（实测，非推测）**：页面 `hidden` 期间 Chromium 回收**已解码位图**，恢复后第一张必须重新解码。
> `dev/_probe_minimize_stall3.py` 的 A/B/B2 三段对照（1280×1920 / ~5MB PNG，最小化 300s）：
>
> | 场景 | 首帧可见 | 主线程长任务 |
> |---|---|---|
> | A 平时（缓存热） | 56 / 51 / 59 ms | 0 个 |
> | B 恢复后第一遍（**改前**） | **87 / 80 / 115 ms** | **每张一个 50 / 52 / 58 ms** |
> | B2 紧接着再开一遍 | 80 / 75 / 80 ms | 0 个 |
>
> B 组长任务的时间戳**精确等于各自 `src` 赋值时刻** ⇒ 阻塞就在「解码 + 布局」这一步。
> **次因**：最小化后进程被调度降档（B2 组即使缓存回暖仍比 A 慢 ≈20ms）；`mvLbFit` 逐项收「⋯」时每收一项读一次
> `scrollWidth`，每次强制同步布局，把这几十毫秒又放大了一截。
> **已排除**：sidecar 慢（`/api/file` TTFB 1~5ms、`/api/meta` 3~17ms）、网络/磁盘冷、JS 逻辑重、
> 窗口恢复动画（恢复后立刻开 vs 等 1.3s 开，数据一致）、Tauri 壳特有逻辑（`main.rs` 只有单实例 show/unminimize）。
>
> **改动一**：`openLb` 图片分支先显示**卡片正在显示的那张缩略图**，原图就位后再显示原图
> （第一版是「同一个 `<img>` 换 `src`」，见第二轮为何要改）；缩略图 URL 直接取 `S.cardEl` 里 `<img>` 的
> `currentSrc`（浏览器此刻已经画出来的那一份 ⇒ 缓存命中，取回≈0ms），**不挂 `srcset`**。
> 另加 `mvLbFit` 输入签名去重：同一次开图它会被调两次（`openLb` 一次、`renderMeta` 一次），
> 输入没变就整轮跳过，省掉最多 5 次 `scrollWidth` 强制同步布局。
>
> ⚠️ **踩坑**：第一版用 `srcset="thumb1x 1x, thumb2x 2x"` 做占位，换回原图后浏览器**记住 2 倍密度**，
> `naturalWidth` 变成原图的一半（1280→640）——「100%」徽标全错。**占位不要用 srcset。**
>
> ### 第二轮：闪烁（第一轮引入的回归，已改双层）
>
> **现象**：开图时画面「啪」地抖一下。**不是**「糊→清」本身的问题，而是中间空了。
>
> **取证（像素级，`dev/_probe_lbflash_frames.py`，Page.startScreencast 抓真实合成帧）**
>
> | 夹具 | 空白帧 | 舞台区亮度 | 拉普拉斯锐度 |
> |---|---|---|---|
> | 1280×1920 | **有** | 28.2 → **9.1** → 28.2 | 1735.7 → **1.1** → 3172.5 |
> | 1600×900 | **有** | 24.3 → **9.2** → 46.3 | 916.7 → **1.1** → 7636.1 |
> | 1024×1024 | **有** | 24.3 → **9.1** → 40.9 | 916.7 → **1.1** → 4723.2 |
> | 640×640 / 480×320 | 无 | 正常 | 正常 |
>
> 亮度 9.1 **正好等于 `--lb-bg` 的灰度**（`rgba(8,9,12,.985)`≈9）、锐度 1.1 等于「整块纯色」⇒ 那一帧**没有任何内容**。
> 帧级 DOM 采样同向印证：`t=6ms` 那帧 `complete=false / naturalWidth=0 / drawImage 全 0`，`t=20ms` 才恢复。
>
> **根因**：在**同一个 `<img>`** 上换 `src`、且元素带 `decoding="async"` 时，Chromium 会先 `SetImage(null)`
> 丢掉旧帧，新图解码完成前**不绘制** ⇒ 恰好空一帧底色。小图（640/480）解码快、同帧内完成，所以不闪；
> 大图必闪。改前之所以不闪，是因为当时**新建元素**直接上原图，元素本来就无内容——「无→有」符合预期；
> 换 src 后变成「有→无→有」，而人眼对**内容消失**远比「不够清晰」敏感。
>
> **改动二（`frontend/js/viewer.js` + `frontend/css/viewer.css`）**：改成**两个元素，不共用资源槽**
> - **占位层** `img.lb-ph`：绝对定位、`object-fit:contain`、`pointer-events:none`、`box-shadow:none`、
>   `z-index:0`，**全程不换 src** ⇒ 永远不会空。能拿到 `S.metaMap[path].w/h` 时按原图宽高**预排**到最终绘制区
>   （否则小图会在原图 onload 那帧从「撑满舞台」缩回自然尺寸，实测 480×320 出现一帧亮度 32→63 的抽动）。
> - **最终层**：`opacity:0` 但**照常参与布局**，`position:relative; z-index:1` 压住占位层；原图 `onload` 后
>   把占位层对齐到同一个 rect，再 140ms 交叉淡化并移除占位层。
> - ⚠️ **占位层不能跟着淡出**：两层同时半透明不是交叉淡化——alpha 是 source-over，下面还有不透明底色参与，
>   t 时刻亮度 = 占位×(1-t) + 原图×t² + 底色×t(1-t)，t=0.5 时**暗掉 25%**。实测踩过：28.6→23.4（-18%），
>   看起来就是"淡入过程中闪一下暗"。正确做法是占位层按住不动、只让**上层**淡入，亮度守恒。
> - 换成双层后 `--stage-glow` 的投影也随 opacity 一起淡入，不再「凭空亮起」。
>
> **验证（同一套像素探针，改前 → 改后）**
>
> | 夹具 | 改前亮度 | 改后亮度 | 改前锐度 | 改后锐度 |
> |---|---|---|---|---|
> | 1280×1920 | 28.2 → **9.1** → 28.2 | **28.0~28.3 全程平稳** | 1735 → **1.1** → 3172 | 1759 → 3172 **单调上升** |
> | 1600×900 | 24.3 → **9.2** → 46.3 | 46.1~46.6 | 917 → **1.1** → 7636 | 2085 → 7636 单调 |
> | 1024×1024 | 24.3 → **9.1** → 40.9 | 40.8~41.0 | 917 → **1.1** → 4723 | 2985 → 4723 单调 |
> | 480×320（小图） | 32 → **63.6** → 32 | 32.0~32.3 | 4044 → **1442** → 4086 | 3962 → 4847 单调 |
>
> 门禁 `tests/lb_thumbfirst_check.py` 从 20 条扩到 **29/29**（新增：舞台必须**两层**、占位层带 `.lb-ph` 且
> `pointer-events:none`、占位层保持不透明、层序 `relative`、淡入后占位层自灭、**翻页箭头命中测试**）。
> 负控 `dev/_negctl_thumbfirst.py` **3/3 咬住**（占位不生效→O1、最终层不设层序→O12、不重绑缩放→Z1），源码逐字节还原。
> 回归：`static_check` 6/6、`lbtop_overflow_check` 58/58。
> 第一轮的最小化实测同时有效：恢复后首帧 **17 / 22 / 19 ms**、长任务 **0 个**。
>
>
> **测试纪律（同日整改）**：上面那个诊断探针原来会**在前台弹出可见 Edge 窗口**且根目录指向真实图库，
> 而它用的是隔离 `LOCALAPPDATA`（没有 NSFW 标记）⇒ 真实的 NSFW 图片会未经模糊直接显示。
> 现已：所有验证脚本走 `--headless=new` + 自建夹具库；必须可见窗口的探针**默认拒绝运行**（要 `CMV_ALLOW_VISIBLE=1`）。
>
> **试用包（桌面版，2026-10-31 15:21 · test6 = 双层占位，开图不空帧）**：`dist-desktop\ComfyMediaViewer Desktop V2.13.1-test6.exe`
> —— **53,386,752 B · md5 `0ad9f4b6e5504b2d0d3fe4ecf2201ce3`**。走完整链路（PyInstaller 重打 sidecar
> `3653e6ef…`（旧 `d1007163…`）→ 覆盖 binaries → `cargo clean -p` + `cargo build --release` 95s，0 warning），
> 四格反证 PASS（首个差异 @264：新窗口@新壳 5,979,887 / 旧窗口@新壳 −1 / 旧窗口@旧壳 5,979,887 / 新窗口@旧壳 −1）。
> 独立门禁 `tests/v2131_test6_desktop_check.py` **70/70**（在 test5 的 66 条基础上补本批 ★PH 16 条、并把已退场的
> `setPh/clearPh`、`objectFit` 撑满、`removeAttribute("srcset")` 三条换成「旧实现退场」的反向断言）。
> 负控 `dev/_negctl_t6_ph.py` 拿 **test5 的旧 sidecar** 跑同一批判据：新 **16/16 绿**、旧 **13 红**
> （只剩 3 条 test5 就有的传承判据仍绿）。
> ⚠️ 负控当场咬出一条**恒真判据**：「占位层全程不透明」原本只写 `"_ph.style.opacity" not in vwjs`，
> 而 test5 里根本没有 `_ph` 这个变量 ⇒ 旧版也绿、等于没判。已改成「占位层存在 **且** 无 opacity 赋值」。
> dist-desktop 现有 **7 个 exe**（V2.13.0 正式 + test1~test6），旧包一个没挤掉。
> ⚠️ 本包不含 2026-11-02 的元数据兼容修复，**最新请用 test7**。
>
> **试用包（桌面版，2026-10-31 13:56 · test5 = 第一轮，会闪）**：`V2.13.1-test5.exe`
> —— 53,385,216 B · md5 `01497f54c76fc5cd943a431cc42fd24b`。已由 test6 取代，仅留档对比。

> **📋 台账口径统一 + A11 判据修复（2026-10-31；只动文档与测试脚本，产品代码零改动）**
>
> 起因：盘点「还没干的活」时发现有五处**账已了、但文档还写着没做**。照旧口径读会让下次判断直接走错方向，
> 所以一次性订正。**不改任何产品代码、不升版本号、不重打桌面包。**
>
> | # | 位置 | 原口径 | 现口径 |
> |---|---|---|---|
> | 1 | `doc/UI美化构想-20261030.md` B4 段末 | 「收进 ⋯ **保持待办**」 | ✅ **已由 V2.13.1-test4 的顶栏溢出收纳覆盖**。且不是原稿的「固定收两项」——720 档那样仍溢 68px，最终做的是**按实测剩余宽度动态收纳**（存工作流→下载→定位→NSFW归类）+ `.lb-tail` 整组 sticky |
> | 2 | 同上 B1 / B3 | 待做 | ⏸ **冻结**（用户 2026-10-31：「美化项目暂时都不做」）。方案与实测依据全部保留，随时可捡 |
> | 3 | `doc/未完成清单-20261006.md` C1-2 与 D 类 P7 | ❌ **建议不做**（`content-visibility`） | ✅ **已落地（方案 A）—— 原判被实测推翻**。原判两条依据都不成立：收益并非与 C-P1 重叠（离屏渲染被跳过，3,000 张 50.5→15.4ms）；「打穿读几何」没发生（内容盒占位 + 三个校准函数，总高 drift 0.00%、居中偏差 0px）。**F23 真虚拟化仍未做**（方案 C） |
> | 4 | `doc/未完成清单-20261006.md` B5 | GATES **101** / QUICK **48** | **173 / 100**。并写明最后一次整轮是 **2026-10-28 的 quick 136 门**，之后新增的 6 类门禁**从未进过整轮** |
> | 5 | `doc/UI优化与美化构想.md` §零 · `doc/待做清单-体验线V.md` | 只有「未做」清单 | 加**冻结**说明（条目与判定一律保留，不删不降级，只是暂不排期） |
>
> **A11 · 17 个版本快照门禁的判据靠注释侥幸为真（已修）**
>
> 这 17 个文件（`tests/v2105~v2131` 的 `*_src_verify.py` 10 个 + `*_e2e_check.py` 7 个）都写着：
> `'#8A93A3' in tkc and '#767E8E' in tkc`。而 **V19（2026-09-18）已把亮色 `--tx3` 由 `#767E8E` 压深到 `#646C7A`**
> ⇒ `#767E8E` 在 `tokens.css` 里**只剩第 466 行注释里的一次出现**，判据只因注释而恒真。
> 后果不是「误报」，是**失效**：真把亮色值改坏，这 17 条一条都不会红。
>
> 修法（取 A11 原选项 ②+① 的合并）：判据**锚定「声明名:值」**，不再裸比色值 ——
> `'--tx3:#8A93A3' in tkc and '--tx3:#646C7A' in tkc`。
> 这一步同时解决两件事：① 期望值同步到 V19 后的真值；② 注释里写裸色值不再能喂饱判据
> （`--s-tx3:#8A93A3` 也不会误命中，因为需要 `--tx3:` 前缀）。
>
> **判据自检**（构造最坏情况）：把亮色声明改成 `#111111`、只留注释里的旧值 ——
> 旧判据仍 **True**（就是它侥幸为真的证据），新判据 **False**（咬住了）。
>
> **验证**：`v2131_src_verify` **128/128 全绿**；`v2129/v2127_src_verify` 的 tx3 条 OK
> （它们的另外 2 条 MISS 是「历史包与当前磁盘差异」，与本批无关）。
> ⚠️ **另记一笔**：这 17 个里 **8 个 `*_src_verify.py` 一启动就 `FileNotFoundError`** ——
> 它们钉的 `V2.10.5~V2.12.5 源码.zip` 早已移出工程；7 个 `*_e2e_check.py` 需要 `V2.10.x` 的 exe，现优雅 SKIP（rc=2）。
> 其中只有 `v2107_e2e_check` 在 `GATES` 里，且它 SKIP 后不计红。**这批快照门禁是否该整体退役（A11 原选项 ③）仍待定夺**，
> 本次只把判据修对，不擅自退役。
>
> 受影响文件已备份到 `_artifacts/backup_a11_20261031/`（17 个，逐字节可回滚）。

> **🧪 V2.13.1-test4（2026-10-31；试用包 —— 收 test3 之后两批源码改动；只出桌面测试包，未正式发版）**
>
> 产物 `dist-desktop\ComfyMediaViewer Desktop V2.13.1-test4.exe`
> （**53,382,144 B · md5 `ecd3f3415be5256dacccb60202f9ac32`**）。
> 与 `V2.13.1-test1` / `test2` / `test3` **并存**；V2.13.0 正式包保留。
> 基线留档 `backup/desktop-v2131-test4-pre-20261031/`（test3 壳 + test3 sidecar）。
>
> **本版 = test3 之后累计的两批改动一次性收口**（此前都只改源码、未打包）：
>
> | 批次 | 一句话 | 体感 | 详见下方段落 |
> |---|---|---|---|
> | ① 离屏卡片跳过渲染 | `content-visibility:auto` + `contain-intrinsic-size:auto`，三个校准函数兜住总高/居中/密度切换 | 3,000 张滚动一帧 **50.5 → 15.4ms**；全量 11,457 张 86.5 → 51.1ms | 「长列表滚动：离屏卡片跳过渲染」 |
> | ② 大图顶栏极限态 | `.lb-tail`（「⋯」+「删除」）整组 sticky；溢出按 存工作流→下载→定位→NSFW归类 收进「⋯」；分类下拉宽度跟随选中项；顶栏「复制提示词」只在面板收起时出现 | 窄窗口下删除按钮**任何宽度都不再被裁**（720/864/960 右越界 351/207/111 → 0）；「默认」下拉 91 → 58px | 「大图顶栏极限态：删除被裁 / 分类下拉空白」 |
>
> **打包纪律复核**：前端是 `--add-data frontend` 打进 sidecar 的，所以走的是完整链路
> （PyInstaller 重打 sidecar → 覆盖 `src-tauri/binaries` → `cargo clean -p` + `cargo build --release`），
> **不是只重编壳**。判据用「差异窗口四格反证」：首个差异偏移 **@264**，新窗口@新壳 = 5,979,887、
> 旧窗口@新壳 = −1；旧壳反之（自检）。时间线：20 个源文件全部早于产物。
>
> **门禁**：`tests/v2131_test4_desktop_check.py` **56/56**（产物在位 11 / 四格反证 4 / 时间线 2 /
> 运行期 39，其中本批专属 17 条：★CV 8 + ★TOP 9）。负控 `dev/_negctl_t4_oldside.py`
> 把被检对象换成 test3 的旧 sidecar ⇒ **本批 17 条全红**、其余（test3 已发内容）仍绿，证明锚点咬得住。
>
> ⚠️ 与 test3 的差别只在上面两批；test3 已含的五批（A 组降噪 / B2 / NSFW 眼睛 / 顶栏说明书 / 主色换人）全部在内。

> **🧷 大图顶栏极限态：删除被裁 / 分类下拉空白（2026-10-31；已随 V2.13.1-test4 试用包发出）**
>
> **① 「删除」不是被压扁，是被裁掉了。**
> 实测极限态（NSFW 归类按钮在场 · `in-shell` 让出窗口按钮 138px · @fsx 1.00）：
> `.acts` 自然宽 **779px**，10 个控件的 `flex-shrink` 全是 1 但宽度**一个都没缩**（压扁 0%）。
> 真正发生的是 `#lb-top` 这个横向滚动容器（2026-09-27 为「绝不压到窗口按钮」而设）
> 把溢出内容**裁在让位边界之外**，而滚动条是隐藏的 ⇒ 用户既看不见、也不知道能滚。
>
> | 视口 CSS 宽 | 溢出 | 删除右越界 | 文件名实得 |
> |---|---|---|---|
> | 1920 | 0 | 0 | 879 |
> | 1080 | 0 | 0 | 69 |
> | 960 | 111 | **111** | 60 |
> | 864（1080 物理宽 @125%） | 207 | **207** | 60 |
> | 720 | 351 | **351** | 60 |
>
> **② 「默认」后面那片空白是 `<select>` 的固有宽度。**
> 原生 select 的宽度取**最长 option**（这里永远是「新建分类…」）：框宽 91px，
> 而选中「默认」时文字只占 24px —— **67px 是空白**，与内边距无关。
>
> **修法三条 + 一条顺带**
>
> | 项 | 内容 |
> |---|---|
> | 尾部钉住 | `.lb-tail`（**「⋯」+「删除」一组**，不是只有删除）`position:sticky;right:0` + 同色不透明底 + 左侧渐变淡出。只钉删除时，720 宽下「⋯」仍被挤出可视区 ⇒ 收进菜单的项再也点不到（实测截图：推送画布被压掉半截）。改后 720/810/864/960 的「删除右越界」351/261/207/111 → **全 0** |
> | 溢出收纳 | 放不下时按 **存工作流 → 下载 → 定位 → NSFW 归类** 顺序收进「⋯」（`popupMenu`），收几项按实测剩余宽度现算、**不做记忆** —— 窗口一放宽就全部还回顶栏。NSFW 归类排最后：720 档三项全收完仍溢 68px，不收它就只能让主行动「推送画布」被压掉半截 |
> | 下拉宽度 | `mvFitCatSelect()` 按选中项文字现算 `文字 + 16px 箭头 + 18px×fsx 内边距`，夹在 56~140px。选中「默认」91 → **58px**；换成长分类名「人物/少女/穿搭风格」→ 139px，不裁字。⚠️ 开销里**必须含固定的 16px 箭头**：第一版只按内边距估 24px，实测「默认」被裁成「默」（截图抓到的） |
> | 顺带 | 顶栏「复制提示词」改为**只在右侧详情面板收起时**出现 —— 面板展开时那一栏已有「复制正向提示词」，而这 108px 是窄窗口下压倒顶栏的最大单块 |
>
> ⚠️ 放得下的时候（≥1080）顶栏与改动前**逐像素一致**：「⋯」不出现、不做任何收纳。
> 实测三档观感（headless Edge 1440×760 @2x 截图留档 `_artifacts/lbtop_*.png`）：
> 1080 全显示、无「⋯」；864 收 2 项（存工作流 / 下载）；720 收 4 项，**零溢出、无半截按钮**；640 收纳已无可收（仍溢 60px），删除靠尾部组兜底**右越界仍为 0**。
> ⚠️ 无提示词的图不会冒出空「⋯」—— 收纳只收「本来该看得见」的项（读 `style.display`，不写）。
>
> **门禁**：`tests/lbtop_overflow_check.py` **58 条 · ≈160s**（静态 19 / 运行期 31 /
> 反证 3 / 几何 5），自带 5 张夹具（4 带 prompt + 1 无 prompt）。
> 负控 `dev/_negctl_lbtop_ovf.py` **6/6 咬住**（删 `.nested` / 删 sticky / 收纳顺序颠倒 /
> 复制不看面板 / 下拉写死 91px / sticky 去底色），还原后三份源文件逐字节一致并复跑 58/58。
> ⚠️ 负控 N3 抓出过一处**假绿**：R8 原来读的是 DOM 里 `.nested` 的顺序（恒等于 HTML 书写顺序），
> 顺序写反了照样通过 —— 改为读真实收纳序列 `_lbNested` 才咬住。同类坑记一笔：
> 「顺序/状态」类断言必须读**状态变量**，不能读 DOM 的呈现顺序。
>
> **连带调整**：`tests/copy_prompt_check.py` 在打开大图后先收起详情面板再测顶栏那颗按钮
> （它现在按设计就是随面板收起才出现）。

> **⚡ 长列表滚动：离屏卡片跳过渲染（2026-10-31；已随 V2.13.1-test4 试用包发出）**
>
> **问题不是"首屏慢"**：真库 11,457 项实测，首屏 100 张 0.48s、满帧；慢的是**没有任何回收机制** ——
> 每张卡 29 个元素节点线性堆叠，滚到 3,000 张已 9 万节点，滚动帧间隔 p50 掉到 50.5ms（≈20fps），
> 全量 34 万节点时 86.5ms（≈12fps）。
>
> **修法 = 一条 CSS + 三处 JS 校准**
>
> | 项 | 内容 |
> |---|---|
> | 规则 | `#grid > .card:not(.dir):not(.tl-head):not(.tl-more){content-visibility:auto; contain-intrinsic-size:auto var(--cv-h,203px)}` |
> | 排除项 | `.tl-head` / `.tl-more`（整行卡，且组头是 sticky 吸顶）、`.dir`（另一套高度）、列表视图整条关掉 |
> | 占位值 | `mvCvMeasure()` 实测**内容盒**高度写入 `--cv-h`。不能拿 `--card-min` 算（auto-fill 的 1fr 会拉伸列宽），也不能取 `getBoundingClientRect`（含 2px 边框，2000 张累计差 632px） |
> | 记忆刷新 | 换密度 / 改窗口宽 / 折叠侧栏后，`mvCvRelayout()` 挂 `#grid.cv-off` 逼所有卡片真实排一遍刷掉 `auto` 旧记忆，下一帧再摘。110px 档不刷会偏 **+77%** |
>
> **实测**（真库 11,457 项 · 1600×900 · 60px/帧 ≈ 3600px/s）
>
> | 已渲染 | DOM 节点 | 基线 p50 | 加 CV 后 |
> |---|---|---|---|
> | 500 | 1.5 万 | 16.5ms | — |
> | 2,000 | 6.0 万 | 34.9ms | **16.6ms** |
> | 3,000 | 9.0 万 | 50.5ms | **15.4ms** |
> | 11,457（全量） | 34.4 万 | 86.5ms | **51.1ms** |
>
> 反直觉的一点：加 CV 后 2000~3000 张比 500 张**还快**（15.4–16.6ms）——参与布局的只剩视口那几十张。
>
> **副作用逐条验过（都有门禁）**：滚动条总高 CV 开/关**完全一致**（109,517 vs 109,517 · 0.00%）；
> `scrollIntoView` 到离屏卡中心偏差 **0px**；键盘聚焦离屏卡自动唤醒并获得焦点；吸顶组头 `top=0`；
> 全库 **0 处**依赖卡片 `innerText`（离屏时它为空）。
>
> **门禁**：`tests/card_cv_check.py` **36 条 · 22s**（静态 12 / 运行期 13 / 性能 4 / 几何 7）。
> 负控 `dev/_negctl_card_cv.py` **5/5 咬住**（删规则 / 占位写死 100px / 漏排 `.tl-head` /
> 不刷记忆 / 占位用 rect 高），还原后三份源文件逐字节一致并复跑 36/36。
>
> **顺带修掉一处门禁脆弱性**：`ui_polish_20261023_check` 的 `blk()` 原来用 `css.find(".card{")`
> 取基础规则 —— 新加的 `#grid.cv-off > .card{…}` 里含这个串，A3/A4 于是拿覆盖规则去判
> 描边与圆角，直接假红。改为**行首锚定**后 21/21。同类坑本项目已出现多次
> （`.nv-eye{` 命中 `.card.nsfw .nv-eye{`）。

> **🧪 V2.13.1-test3（2026-10-31；试用包 —— 收近两日五批源码改动；只出桌面测试包，未正式发版）**
>
> 与 `V2.13.1-test1` / `test2` **并存**，另存为 `dist-desktop\ComfyMediaViewer Desktop V2.13.1-test3.exe`
> （53,373,440 B · md5 `70f9a7ed7469ea9cee4096dea3cce8dc`）。V2.13.0 正式包与两个更早的测试包都保留。
>
> **本版 = test2 之后累计的五批改动一次性收口**（此前全部只改源码、未打包）：
> 1. **A 组降噪 5 条**：卡片文件名改底部渐变暗角（不再实心贴底条）、卡片角标规格统一、
>    工具条降权、亮色主题压图元素复核、时间轴索引栏加月份分隔（并修掉 A5 引出的
>    「旧高亮永不摘」真 bug —— 索引定位由尺寸比对改为 O(1) 锚点探针）。
> 2. **B2 设置面板「缩略图」组控件化**：三个文字按钮改成分段控件（适应 / 裁切）与开关行，
>    id 保留、状态走 `aria-checked`，删掉 `#fit` 的死高度。
> 3. **列表模式 NSFW 眼睛被拉成竖椭圆**：根因是全局 `button{min-height:var(--h-ctl)}` 压过
>    `height:19px`（圆度恒 0.679）；改为 24×24 居中、图标 14px，圆度回到 1.000。
> 4. **大图顶栏说明书 + 主色归属**：新增 `refreshLbTips()` 单一出口，落点随设置走
>    （下载目录 / 删除去向 / 收藏态）；主色从「复制 prompt」换给「推送画布」；
>    标签改 `推送画布 / 存工作流 / 复制提示词`，图标同步纠正。
> 5. **顶栏三条说明去啰嗦**：推送画布 / 存工作流 / 收藏只留主句，删掉补充解释
>    （`Queue`、`另存为…`、`再点一次取消`）。门禁改成**反向断言**，加回来即红。
>
> **⚠️ 这一版最容易犯的错仍是「只重编壳、不重打 sidecar」**：前端被 PyInstaller 打进
> server exe（`--add-data frontend`），只换壳 ⇒ 壳是本版、行为还是旧版。本版因此
> 重打了 sidecar（45,409,454 B · md5 `b137614e4791e974e45fd3ecb79149e9`）并覆盖
> `tauri-app\src-tauri\binaries\`，再 `cargo clean -p` + `cargo build --release`。
>
> 取证结果：差异窗口四格反证 **PASS**（首个差异 @264，新窗口@新壳 5979887 / 旧窗口@新壳 −1 /
> 旧窗口@旧壳 5979887 / 新窗口@旧壳 −1）；独立门禁 `tests/v2131_test3_desktop_check.py`
> **45/45**（含本批 11 条功能锚点：`refreshLbTips` / 三句文案 / primary 落在 `#btnOpen` /
> `.set-tgl` / `role=switch` / `--lc-thumb-w` / `_tlIdxAnchor` / 删除复位走统一出口）；
> 运行期从产物 HTTP 读前端 **+ 真图 LoRA 六条与 `1536 x 864 → 2304 x 1296`** 全通过；
> 时间线干净（15 个源文件均早于产物）；cargo warning 0。
> 基线留档 `backup/desktop-v2131-test3-pre-20261031/`（test2 壳 + test2 sidecar）。
>
> 测试包**不出** docx / 介绍页 / 源码 zip —— 那些随正式发版。

> **🎛 大图顶栏：说明书写清「落点」+ 主色换给「推送画布」（2026-10-30；已随 V2.13.1-test3 试用包发出）**
>
> 用户截图反馈三件事：① 顶栏的悬停说明说不清点完会发生什么（「下载」到底存到哪、
> 「在 ComfyUI 打开」含糊）；② 「复制 prompt」被标成蓝色主按钮，而它和大图右侧详情面板的
> 「复制正向提示词」是同一件事；③ 真正的主行动「一键推送回 ComfyUI 画布」才该高亮。
>
> **先把事实量清楚（不是猜）**：`/api/info` 实测 `download_dir=''` ⇒ 下载走 `<a download>`，
> 落点是系统「下载」；佐证是 `<系统下载目录>` 里躺着 4 个 `ComfyUI_*__clean.png`
> （最近 10-29），就是这个入口下的。同一接口 `delete_mode='system'` ⇒ 删除进 **Windows 回收站**，
> 而顶栏此前只笼统写「移入回收站」—— 用户在应用内回收站里永远找不到刚删的图。
>
> · **主色换人**：`#btnCopy` 去掉 `.primary`，`#btnOpen` 拿到它（顶栏 `.primary` 有且只有
>   这一颗）。复制成功仍短暂变绿（`#lb-top #btnCopy.copied`），反馈不受影响。
> · **标签与动作对齐**：`ComfyUI` → **推送画布**、`工作流` → **存工作流**、`复制 prompt` →
>   **复制提示词**。图标同批纠正 —— `#btnOpen` 的 `refresh`（读作"重载/打开"）换成 `flow`，
>   `#btnDlWF` 的 `download` 换成 `file`（此前"导出工作流"顶着下载箭头，真正的「下载」却没有图标）。
> · **说明书收成一个出口**：新增 `refreshLbTips()`（viewer.js），在打开/翻页、收藏态变化、
>   改「下载保存位置」或「删除去向」时重刷。落点按设置分叉；**只有「下载」「删除」带第二行
>   落点**，其余控件一律一条主句（补丁批：用户嫌「存工作流 / 推送画布 / 收藏」的补充解释啰嗦，
>   已全部删除 —— 气泡回答的是「这是什么」，操作手册不塞进气泡）：
>
>   | 控件 | 旧说明 | 新说明 |
>   |---|---|---|
>   | 推送画布 | 在 ComfyUI 打开（优先送进已打开的页面） | 推送进 ComfyUI 画布（会新开一张，不动你正在编辑的） |
>   | 下载 | 下载（支持的格式会自动抹去元数据…） | 下载到系统「下载」文件夹 ⏎（PNG/JPG/WebP 会自动抹掉内嵌提示词；改目录见 设置→行为）／设了目录则写「下载到：<你的目录>」 |
>   | 存工作流 | 导出工作流 JSON | 导出工作流 JSON |
>   | 复制提示词 | 复制提示词 | 复制正向提示词到剪贴板（不含负向提示词与采样参数） |
>   | 收藏 | 收藏 | 收藏这张图（已收藏时为「取消收藏」） |
>   | 收藏分类 ⌄ | 收藏分类 | 收藏分类（已收藏时写「切换即改（可选「＋新建分类」）」） |
>   | 删除 | 移入回收站 | 移入 Windows 回收站 ⏎（在资源管理器的回收站里还原）／应用内模式则写应用内回收站 |
>   | 定位文件 | 在资源管理器中显示 | 在资源管理器中定位这张图（会选中该文件） |
>
>   ⚠️ 补丁批删掉「先点「收藏」才能选分类」后，未收藏时那颗下拉仍是**无声失败**
>   （`nav.js` 的 `if(it.fav)` 守卫还在）。属已知取舍，要改得先改行为（选了自动收藏）。
>
>
>   `#lbCat` / `#lbMark` 是 `<select>`，自绘气泡对表单控件不走（`TIP_FORM`）⇒ 必须写原生 `title`，
>   只写 `data-tip` 等于没有提示（本批已同时写两处）。
> · **提示气泡支持两行**：`.mv-tip` 加 `white-space:pre-line`（全局一行 CSS，单行提示零变化）。
>   不加的话 `textContent` 里的 `\n` 会被折叠，两行文案会挤成一坨。
> · **不再各写各的**：`nav.js` 的删除复位、`settings.js` 的删除去向切换与下载目录保存，全部改为
>   调 `refreshLbTips()`；`settings.js` 不再直接写 `#btnDel` 的 tip（避免两处口径分叉）。
>
> **宽度实测（改名后）**：`.acts` 总宽 685 → **691** @1280/1.0、999 → **1008** @1280/1.5
> （+6 / +9px），顶栏 `over=0` 不溢出，代价落在文件名上（485 → 479、117 → 108）。
> 4 视口（1280/1440/1920/2560）× 3 字号档 12 组全部不溢出；1280+1.5 档本来就只剩百来像素，
> 是顶栏固有极限，不是本批引入。
>
> **验证**：常驻门禁 **`tests/lbtop_tips_check.py`（48 条 · 12s）** —— 静态 12 / 文案 17
> （含下载 ×2、删除 ×2、收藏 ×2 三组对照，防止又退回"写死一句话"；推送/存工作流/收藏三条
> 已改成**反向断言**：说明里再出现「Queue」「另存为」「再点一次取消」即红）/ 主色与气泡 12 /
> 几何 12 组 3 条。负控 **`dev/_negctl_lbtop_tips.py` 6/6 咬住**（主色打回复制 / 下载说明写死 /
> 去掉 pre-line / 删除复位写死 / 工作流说明退回两行版 / 收藏说明退回啰嗦版），
> 还原后四份源文件逐字节一致并复跑 48/48。
> 同步改的老门禁：`accent_theme_check`（主色判定从 `#btnCopy` 改判 `#btnOpen`，并新增
> 「复制按钮已让出主色」一条）、`lb_fastdel_check`（S6 不再匹配旧字面量「移入回收站」）。
> `dev/auditfix_regress.py` GATES 170 → **171**，AFFECT_RULES 挂到 index.html / viewer.js /
> nav.js / settings.js / gallery.js / css 通配 六个面。
>
> **🐞 列表模式 NSFW 眼睛按钮被拉成竖椭圆（2026-10-30 修复；已随 V2.13.1-test3 试用包发出）**
>
> 用户截图反馈「列表模式下这个 NSFW 屏蔽图标被拉长了」。
>
> **根因不是图标被缩放，而是按钮高度被全局规则顶开**：`base.css` 有一条
> `button{min-height:var(--h-ctl)}`（28px × `--fsx`），CSS 里 `min-height` 优先级高于 `height`，
> 所以 `.nv-eye` 写的 `19×19` 实际渲染成 **19×28**，配 `border-radius:50%` 就是竖椭圆。
> 实测圆度（宽/高）在 `--fsx` 1.0 / 1.25 / 1.5 下**恒为 0.679 = 19/28** —— 高度被钉死，不是渲染意外。
> 网格模式同样中招（27 被顶成 28，圆度 0.964），只差 1px 所以一直没人发现，列表把它放大了。
> 同库 `#toTop`（40×40）、`#lbPlay`（84×84）两处圆形按钮早就写了 `min-height:0`，**这里是漏网的一处**。
>
> · **修**：`.nv-eye` 补 `min-height:0`（网格顺带回到 27×27 正圆）。
> · **同时定尺寸与位置**：列表模式从「19px 贴左」改为 **24×24 居中于缩略图**。
>   原因有二 —— ① 只修 `min-height` 会让可点区从 19×**28** 缩到 19×19，**反而更难点击**；
>   ② 24×24 正是 WCAG 2.5.8 的最小目标尺寸。图标 12→14（24px 圆里 12 只占 50%，偏空）。
> · **居中用 `--lc-thumb-w` 算**，用户把缩略图列拖宽也永远居中；遮罩宽高同步改读
>   `--lc-thumb-w/-h`（原硬编码 62/38，拖宽列后会比缩略图窄）。
>
> **验证**：常驻门禁 **`tests/nsfw_eye_shape_check.py`（49 条 · 24.7s）** ——
> 静态 5 / 网格 4 / 列表 8 / 字号 2 档 6 / 拖宽列 4 / 揭开态 2 / 5 视口 × 暗亮 20，自带夹具。
> 负控 **`dev/_negctl_nsfw_eye.py` 4/4 咬住**（删 `min-height:0` / 尺寸退回 19 / 位置退回贴左 /
> 遮罩退回硬编码），还原后源文件逐字节一致并复跑 49/49。
> 受影响 8 门全绿（`nsfw_check` 71 / `nsfw_slim_check` 146 / `nsfw_durable_check` /
> `nsfw_zero_result_check` 22 / `batchBD_check` 62 / `ui_polish_20261023` / `fsx_layout` / 本门）。
> `batchBD_check` 的 D2 判据随之更新：旧写法 `--sp-2 + --nv-eye-x` 已不存在，
> 令牌仍在网格模式当左上角偏置用（4px + 2px = 6px），判据改为锁「作为加数出现在 nsfw.css」。
>
> **🎛 UI 美化 B 组 · B2 落地（2026-10-30；已随 V2.13.1-test3 试用包发出）**
>
> 设置面板「缩略图 / 卡片信息」三件控件化。此前都是 `button.sm.set-wide` 的「标签：值」文字按钮
> （`缩略图：适应` / `常显文件名：关` / `滚动时显示：开`）—— 长得像「执行一个动作」，
> 实际是表达状态，必须读文字再推后果；而同页早有 `.seg` 分段控件与滑块，一页两套语言。
>
> · **缩略图 → `.seg seg-wide` 分段「适应 | 裁切」**。与 toggle 的语义差别是实的：
>   点**已选中**的那一档必须不变（toggle 会来回翻），门禁 F4 专钉这条。
> · **两个开关 → 开关行**（标签在左、轨道在右），状态由 `aria-checked` 承载，
>   不再往 `textContent` 里写「：开/：关」。常显开启时「滚动时显示」**只置灰、不清存储值**。
> · **id 一个都没改名**：`#fit` / `#cardInfo` / `#cardInfoScr` 被多处打包锚点与门禁做**字符串匹配**
>   （`ui_polish_20261023_check` A11、`pAfix_e11_check` A8、各 e2e 的 `getElementById('fit')`），
>   改名会让一批历史门禁静默失配。这里只换元素形态与 class。顺带删掉 `layout.css` 里
>   `#fit{height:var(--h-ctl-sm)}` 这条旧规则 —— `#fit` 已是 `.seg` 容器，留着会用 24px 死高度
>   把 26px 的分段按钮压出容器。
>
> **高度实测（不是推算）**：缩略图组 48 → **54**、卡片信息组 80 → **113**，合计 **+39px**。
> 原方案估 +18px，差在「说明从组头 inline 挪到组下方独立一行」（18 + gap 8）。换来的是一眼可见的
> 当前值，不是省空间 —— 这条本来就该如实说。
>
> **对比度（WCAG 1.4.11 非文本）**：开关靠滑块表达状态 ⇒ 滑块对轨道 **4.23:1（亮）/ 4.57:1（暗）**、
> 选中态 **5.72:1 / 4.81:1**，全过 3:1 线。轨道对底板只有 ~1.2:1 是**刻意**的（装饰性边界，
> 与 iOS/macOS 关闭态同理）；门禁注释里写死了这个口径，免得以后有人拿 1.2 去「修」它。
> 亮色下 `--panel3` 轨道压白底几乎不可见，是靠**滑块**（`--tx3`，4.23:1）把状态读出来的。
>
> **验证**：常驻门禁 **`tests/ui_b2_tgl_check.py`（96 条 · 15.0s）** —— 结构 7 / 分段交互 5 /
> 持久化 2 / 三方一致 7 / 反向 3 / 几何 40（4 断言 × 5 视口 × 暗亮）/ 颜色与对比度 32，
> 5 档视口含 **390×844 窄窗**（面板转全宽、行宽 407→358），自带空库服务 + headless Edge。
> 受影响 6 门全绿（`ui_polish_20261023` / `pAfix_e11` / `fsx_layout` / `contrast_wcag` / `accent_theme` / 本门）。
> 负控 **`dev/_negctl_b2.py` 4/4 咬住**（toggle 语义 / `textContent` 拼状态 / 轨道不贴右端 /
> `aria-checked` 写反），还原后三份源文件逐字节一致并复跑全绿。
>
> **🎨 UI 美化 A 组（降噪）落地（2026-10-30；已随 V2.13.1-test3 试用包发出）**
>
> 用户拍板「A 降噪 · 5 条全做」。方案正本见 `doc/UI美化构想-20261030.md`，落地后按实测回填了数字。
>
> **A1 文件名条：实心黑条 → 底部渐变暗角**。`gallery.css` 的 `.cap` 由 `--cap-veil` 实心矩形
> 改为 `linear-gradient(to top, --cap-veil-deep 0%, --cap-veil 62%, transparent 100%)` + `--ovl-tx-sh`
> 描影。实测锚点从原计划的 46% 挪到 **62%**：46% 处白字压纯白图只有 **3.94:1**（AA 要 4.5）。
>
> **A2 角标规格统一**。`wicon` / `badge` / `fcat` / `mkb` 统一到 `--ovl-tag-fs|-h|-pad|-r`
> （实测四者均 **16px 高 / 4px 圆角 / 10px 字号**），`--ovl-step` 22→**28**（22 时 `fcat`
> 会压住 `wicon` 的尺寸行 3px）。**顺手抓到一个真缺陷**：`.mkb` 原本定位在左上 `4px/5px`，
> 与 `.wicon` 几乎完全重合（A2 之前没人量过）⇒ 挪到右上第二行。
>
> **A3 工具条降权**。`#gridBar .gbtn` 默认色 `--tx2`→`--tx3`、`.glbl` 加 `opacity:.85`、
> `#gridBar .seg` 改**透明 + 1px 描边**。刻意只缩"视觉"不缩"命中区"：可点高度仍 **24px**
> （设置面板的 `.seg` 明确不动 —— 门禁里有反向断言）。
>
> **A4 亮色主题压图元素复核**。原计划「亮色 `--cap-veil` .62 → .52」，实测 .52 下白字压纯白图
> 只剩 **3.54:1**，比深色更差 ⇒ 最终定为 **.66**（仍比深色 .72 轻，但守住 AA）。
> 这条说明「靠推算调不透明度」不可靠，必须取真实渲染像素。
>
> **A5 时间轴索引栏加月份分隔**：日/时/周/批粒度下按月插 `.ti-m` 标题（月/年粒度不加 —— 月上加月是重复）。
> **这条改动暴露了一个既有真 bug**：`tlSetIndexActive` 的「映射表过期」兜底判据是
> `_tlIdxMap.size !== box.children.length`，插了月份节点后该式**恒成立** ⇒ 每帧重建映射表、
> 每帧把 `_tlIdxOn` 置空 ⇒ **旧高亮永远摘不掉**，`.ti.on` 越滚越多（表现是"滚动高亮不跟随"）。
> 改为 O(1) 的「首个 `.ti` 是否仍挂在同一个 box 上」。
>
> **验证**（全部实测，不用截图当布局依据）：
> · 对比度：纯白 / 浅灰 / 纯黑三种底图 × 暗亮两主题，取文字带像素中位数按 WCAG 算，
>   真库最低 **7.11:1**、门禁夹具最低 **7.22:1**，全过 AA(4.5)。
> · 几何：1280×720 / 1920×1080 / 2560×1440 / 3840×2160 × 暗亮两主题，文件名条不溢出卡片、
>   角标两两不重叠、网格无横向溢出、工具条不异常变高、索引栏月份标题不撑破。
> · 新常驻门禁 **`tests/ui_a_polish_check.py`（59 条 · 33.0s）**：A1/A2/A3/A5 + 对比度 + 多视口，
>   自带夹具（15 张，含 3 张极端底图），已登记进 `GATES`（168）与三条 `AFFECT_RULES`。
> · 负控 **`dev/_negctl_ui_a_gate.py` 4/4 咬住**（改回旧判据 / 降 `--cap-veil` / 挪回 `.mkb` / 改回实心底），
>   还原复绿且四份源文件逐字节一致；另 **`dev/_negctl_a5_rail.py` 3/3 咬住**（旧判据 / 不出月份 / 月上加月）。
> · `timeline_check` 由 136 → **140 条**（新增"只有一行高亮""月份标题数""首节点是月份标题""月粒度不加"），
>   当前 **140/140**；受影响五门（timeline / accent_theme / mark_badge / tl_jump / batchac_ui_perf）**0 红**。

> **🧪 V2.13.1-test2（2026-10-30；试用包 —— 只补大图删除单飞锁；只出桌面测试包，未正式发版）**
>
> 与 `V2.13.1-test1` **并存**，另存为 `dist-desktop\ComfyMediaViewer Desktop V2.13.1-test2.exe`
> （53,365,760 B · md5 `99eca1247f9fd72a3a29ecb2c0c6e33c`）。V2.13.0 正式包与 test1 包都保留。
>
> **本版唯一的改动**：`frontend/js/nav.js` 的 `#btnDel` 加 **`_delBusy` 单飞锁** —— 删除在途期间
> 按钮 `disabled`、提示改「正在删除…」、重复点击直接忽略，复位在 `finally`。修的是
> 「删除在途时连按会对着同一张重复发请求」（后两次必然「文件不存在」，用户会以为删了三张，
> 实际只删一张）。**特意不做排队重放**：排队会让一次连按在几秒后突然连删好几张，比忽略更像删错。
>
> test1 已含的三批（首屏未就绪打字崩溃 / LoRA 的 JSON 槽位表 / 详情面板出图尺寸）**全部包含在内**。
>
> **⚠️ 这一版最容易犯的错是「只重编壳、不重打 sidecar」**：前端是被 PyInstaller 打进 server exe 的
> （`--add-data frontend`），只换壳的话壳是本版、行为还是旧版。因此打包脚本新增
> **A11 锚点**（从产物 HTTP 读 `/js/nav.js` 验 `_delBusy` 三段），并另做**整份文件 md5 逐字节比对**：
> `nav.js` / `state.js` / `viewer.js` / `index.html` 四份包内与磁盘**完全一致**。
>
> 取证结果：差异窗口四格反证 **PASS**（首个差异 @264，新窗口@新壳 5979887 / 旧窗口@新壳 −1 /
> 旧窗口@旧壳 5979887 / 新窗口@旧壳 −1）；运行期锚点 **11/11**（含真图 LoRA 六条
> 0.8/0.6/0.4/0.6/0.6/0.3、`1536 x 864 → 2304 x 1296`）；独立门禁 `v2131_test2_desktop_check`
> **33/33**；时间线干净（源码无一晚于产物）；cargo warning 0。基线留档
> `backup/desktop-v2131-test2-pre-20261030/`（test1 壳 + test1 sidecar）。
>
> 测试包**不出** docx / 介绍页 / 源码 zip。源码包同日晚已并入同一份 `nav.js` 修复。

> **🐞 大图快速删除「删错」（2026-10-30 修复；已并入 V2.13.1 源码包）**
>
> **现象**（用户报）：大图模式里连续快速删除，删掉的张数与按下的次数对不上，有时感觉「删错了」。
>
> **核查结论（先说没查到的）**：**不存在「看到 A、却删了 B」** —— 15ms 采样 355 条，
> 舞台里实际显示的文件与 `S.view[S.idx]` 错位 **0 次**。真正的问题在**删除在途**这一段：
> 删除是 `await` 的异步动作（应用内回收站几十毫秒，**系统回收站可达数百毫秒到数秒**），
> 在途期间 `S.items` 还没 splice、大图还停在原图，于是连续按键会对着**同一张**重复发删除，
> 后两次必然「文件不存在」——用户看到「按了三下只删掉一张」，而接替发生时手还在按，
> 又容易多删一张没来得及看的。这才是主观「删错」的来源。
>
> **修法**：`#btnDel` 加**单飞锁** `_delBusy` —— 在途期间按钮 `disabled`、提示改「正在删除…」，
> 重复点击直接忽略（连按只提示一次，不刷屏）；**复位放 `finally`**（异常/早退都不能让按钮
> 永久禁用）。删除完成后接替照旧，按钮恢复 ⇒ 再按就是明确针对新那张。
> ⚠️ 特意**不做「排队重放」**：排队会让一次连按在几秒后突然连删好几张，比忽略更像删错。
>
> **门禁** `lb_fastdel_check` **24/24**（7 条静态锚点 + 17 条真起服务/无头 Edge 的竞态：
> 慢速基线 / 连按被挡 / 完成后可继续删 / 真实按键链路 / 355 条状态一致性采样），
> 负控 **7/7**（逐条破坏锚点必须翻红）。同批复跑 `c49_lb_delete_successor_check` **52/52**、
> `delete_bulk_trash_check` **37/37**，无抖动；清单自检 10/10（GATES 167）。

> **📦 V2.13.1 源码包（2026-10-30 首次出包 · 2026-10-31 随 test4 重打；源码快照分发 —— 代码版本号 2.13.1，桌面正式包仍以 V2.13.0 为准）**
>
> 产物 `ComfyMediaViewer V2.13.1 源码.zip`（工程根；**87 项 / 其中桌面端 14 项**，约 **6.36 MB**；精确字节与逐文件 md5 见校验报告）。
> 内容 = 上一个源码包（V2.12.9）之后至今的**全部源码**，含 test1 三批修复（首屏未就绪 / LoRA JSON
> 槽位表 / 出图尺寸）+ test3 五批（A 组降噪 / B2 开关行 / NSFW 眼睛 / 顶栏说明书 / 主色换人）
> + test4 两批（**离屏卡片跳过渲染** / **大图顶栏溢出收纳**），因此拿到源码按 `start_dev.bat` 直接跑就已是当前最新版本。
>
> **10-31 重打说明**：10-30 那一版（86 项 / 6,323,988 B）不含 test3/test4 的七批改动；本次按纪律在
> `cargo build --release` **之后**重打（先构建再打包，否则 `Cargo.lock` 被刷新会让包内 md5 与磁盘不一致）。
> 条目增量 = **+1**：`doc/UI美化构想-20261030.md`（10-30 23:41 新建的第七份 UI 构想，自动进 doc 白名单）。
> 旧包已移出工程根（`%TEMP%` 里的 `.bak`，确认无误后可删）。
>
> **为什么版本号是 2.13.1 而不是 2.13.0**：`server.py` 的 `APP_VERSION` 从 test1 起已升到 `2.13.1`（六处
> 版本标识同步：`server.py` / `frontend/index.html`×3 / `Cargo.toml` / `tauri.conf.json` / `Cargo.lock`）。
> 源码包名必须与源码自报版本一致，否则就是最难查的错版 —— 故打包脚本新增**版本守卫**：包名版本、
> `APP_VERSION`、`index.html` 的 `tb-ver`、`Cargo.toml` / `tauri.conf.json` 五处不一致直接中止。
>
> **本包不含**：exe（网页版 / 桌面版）、说明书 docx、介绍页 —— 那些是「正式发版」的产物，本次只补源码。
> `dist-desktop\ComfyMediaViewer Desktop V2.13.1-test4.exe`（53,382,144 B）是同一份代码的试用包，与本源码包配套。
>
> 校验：`tests/v2131_src_verify.py` **128 项全 OK**（完整性 / 逐文件 md5 与磁盘一致 0 差异 / 白名单无漏收 /
> 禁止项 / 文档锚点 / 源码锚点）。10-31 补了本批 **8 条源码锚点**（CV ×3 + TOP ×5）；负控拿 10-30 的旧包
> 跑同一脚本（`CMV_SRC_ZIP` 指向旧包）⇒ 这 8 条**全 MISS**，另加「md5 差异 16 个」「漏收 1 个」共 10 MISS ⇒ 锚点咬得住。
> 另附条目清单 `_artifacts/reports/_srcpack_v2131_out.txt`。

> **🧪 V2.13.1-test1（2026-10-29；试用包 —— 首屏未就绪打字崩溃 + LoRA 的 JSON 槽位表 + 出图尺寸；只出桌面测试包，未正式发版）**
>
> 给用户「装上就能试」的桌面包，内容 = V2.13.0 之后落下的三批源码改动（此前一直只落源码、未打包）。
> 产物 `dist-desktop\ComfyMediaViewer Desktop V2.13.1-test1.exe`（53,363,200 B / md5 `a3200e96…`），
> 与 V2.13.0 正式包**并存**、不挤掉正式版；说明书 / 介绍页 / 源码 zip 本包不出。
>
> **① 首屏还没加载完就在搜索框打字 → 整页 TypeError**
> 启动那一刻 `S.items` / `S.dirs` 还是 `undefined`，`applyFilter()` 里 `S.items.filter(...)` 直接抛
> `Cannot read properties of undefined (reading 'filter')`，搜索框从此不响应。
> 修法：`state.js` 的 S 字面量里**预置空数组**（`items: []` / `dirs: []`），「还没加载」与「加载后为空」
> 不再靠 `undefined` 区分。门禁 `preload_interaction_check` **17/17**（4 条静态 + 13 条实机：真造
> 5 秒未就绪窗口，断言 `applyFilter` 真被调用且不抛异常），负控 **7/7**。
> ⚠️ 这条门禁首版假绿过两次：默认搜索范围是「提示词」时走 `promptSearch()`，在碰 `S.items` 前就 return；
> headless CDP 下 `window.onerror` 不回调 ⇒ 最终改成「包裹 `applyFilter` 计数 + try/catch」。
>
> **② LoRA 参数读不出来（槽位表被 JSON 塞进字符串）**
> 有些加载器（本例 `VisualLoRALoader`）把整张槽位表 `json.dumps` 进 STRING 输入 `lora_data` ——
> API prompt 里拿到的是**字符串**而不是数组，原有三条分支（`loras` / `lora_N` / `lora_name`）全落空，
> LoRA 一条都读不出来。新增第四条分支：键名含 `lora` 的字符串先试 `json.loads`，顶层必须是数组、
> 且至少一条带字符串 `name`，否则按普通文本丢掉（提示词里的 `16:9` 那段不会被误当槽位表）。
> `PARSER_VER` **11 → 12**（`loras` 是索引四键之一，不升版老图永远拿旧结果）。
> 实测这张图：**6 条全出**（0.8 / 0.6 / 0.4 / 0.6 / 0.6 / 0.3），7 条 disabled 未混入。
> 门禁 `prompt_visual_lora_check` **32/32**，负控 **6/6**。
>
> **③ 详情面板新增「出图尺寸」**
> 两类工作流读不出来：① 宽高塞进 STRING widget（`resolution = "1536x864 ( 16:9 )"`，旧逻辑只认
> `empty*latent*` 的 width/height）；② 潜变量链上再挂放大节点（`LatentUpscaleBy ×1.5`）—— 读到的只是
> 放大前尺寸，而 PNG 实际像素是放大后的。
> 现在拆两个键：`size` 仍是**基础尺寸**（「应用到工作流」要写回 `EmptyLatentImage` 的 width/height，
> 写成成品会让出图再放大一倍），`size_out` 只在真经过缩放时出现 ⇒ 面板显示 `1536 x 864 → 2304 x 1296`。
> 倍率沿潜变量链**下游**累计，白名单精确匹配类名（`ImageScaleToTotalPixels` 按总像素反推、公式不同，不混入）。
> 解析开销 **0.162 ms/次**（缩放链 0.014 ms，3000 张 ≈ +0.04 s）。
> 门禁 `output_size_check` **30/30**，负控 **8/8**。
>
> **打包验证**（`dev/pack_v2131_desktop.py`，PyInstaller → 覆盖 sidecar → `cargo build --release`）：
> **DONE** —— 差异窗口四格反证 PASS（新窗口@新壳 5,979,887 / 旧窗口@新壳 −1 / 旧窗口@旧壳 5,974,687 /
> 新窗口@旧壳 −1）；运行期锚点 **10/10**（含真图 `/api/meta` 的 6 条 LoRA 与两组尺寸）；时间线
> 源码无一晚于产物；cargo warning 0。独立门禁 `v2131_desktop_check` **29/29**。
>
> **上游三批各自的整轮回归**（均在本版打包前跑过）：首屏 17/17 + 负控 7/7；LoRA 32/32 + 负控 6/6；
> 尺寸 30/30 + 负控 8/8；整轮 quick 三遍均为**失败 0**（142 / 140 / 140 门，26~31 分钟）。

> **🟢 V2.13.0（2026-10-27；存量收口 · 功能版 —— 启动提速 + 左栏手感 + 观感改版批 1 + 测试体系门禁清理；已打包发版：桌面版 + 说明书）**
>
> **为什么是 2.13 而不是 2.12.10**：本版是 **V2.12.7（09-25）之后第一个桌面正式包** ——
> 10-20 起累积了 5 批产品改动，按「审计修复不升版号」的旧纪律一直挂在 V2.12.9 名下、**只落源码**。
> 这次把「10-09 源码包之后的所有改动 + 10-20~10-26 的新批次」一次性发出，按功能版计 **V2.13.0**。
>
> **① 启动不再要「两分钟」（10-20，两处根因叠加）** ——
> **日志自我复读**：无控制台打包版里 stdout 兜底类把 `log()` 接了回来，单行 **1415 个时间戳**、
> CPU 68%、**每秒 296 KB 写盘**；三处叠加掐断（兜底类直写文件 · `log()` 重入闸 · 无控制台不排队）。
> **端口探测阻塞**：壳对 49 个端口裸 `connect`（**无超时**，安全软件丢 SYN 时每个约 2s ⇒ **100 秒**）
> ＋后端 11 × 0.4s 探测；改为**先本地 bind 试探**（微秒级、不发包），只对被占端口问身份，
> `connect_timeout(150ms)` 兜底。**实测双击 → 后端就绪 111s → 5.6s**。
> 门禁 `logecho_20261020_check` 10/10 · `startup_probe_20261020_check` 12/12，负控 4/4 + 4/4。
>
> **② 左栏收放：从「顿挫」到「丝滑」（10-20 / 10-21 两轮）** ——
> 一轮（10-20）：`margin-left` 是布局属性，280ms 拆 17 帧、每帧重分配 flex ⇒ 列数中途 5→6 硬切、
> 100 张卡整屏重排（布局 50.5ms / p95 18.7ms）。改为**动画期只走 `transform`** + **结束同帧换成
> `margin-left`**（视觉不动、网格只排一次）⇒ **50.5 → 9.7ms（收起）/ 2.7ms（展开）**，p95 18.7 → 6.4ms，
> fps 128 → 159。
> 二轮（10-21，用户反馈「太生硬」）：上一轮把主区宽度留到**动画结束那一帧**提交 —— 实测单帧跳 **260px**
> （1138→1398），侧栏滑完画面才「啪」地变宽。改为**布局当帧到位 + 侧栏/把手 WAAPI 视觉补偿 +
> 卡片 FLIP**（先读完新位置再统一建动画，反序会变成 85 次布局 / 27.8ms）⇒ 布局 **12.7ms**、帧 max 12.6ms、
> p95 6.4ms、**158fps**、longtask 0；中途反向、滚动、窄屏都会 `cancel()` 收掉补间。
> 门禁 `sidebar_fold_20261020_check` **22/22**（C3 = 动画中途第 6 张卡在两端之间，这是「生硬 vs 丝滑」
> 的唯一行为分界），负控 **9/9**。
>
> **③ 观感改版批 1（10-23）：卡片层 / 文件名动时显形 / 位置刻度** ——
> 卡片圆角改专用 `--card-r = 10px×--fsx`、描边 `1px solid var(--card-line)`（深色对比度 1.154），
> **静止投影 `--sh-1` 第三次被否**并用反向断言钉住；文件名默认隐藏、**滚动中 / 悬停 / 键盘聚焦 /
> 设置常显**四个条件显形（出现瞬时、消失 140ms 淡出）；右下角 `#posHud` 显示「第 N / 共 M ·
> 百分比」，1.2s 不动收成只剩百分比，时间轴视图只数真媒体；外观页新增「常显文件名」「滚动时显示」
> 两个独立开关（`mv.cardinfo` / `mv.cardinfoscroll`）。
> ⚠️ 判据不能用「位移 > N px」——实测第一个 `scroll` 事件只用来取基准，首滚不显形；改用**时间窗**
> （程序化滚动前 `mvScrollProg(hold)` 开静默窗口）。
>
> **④ 测试体系：门禁黑户清理（10-26，不影响产品功能）** ——
> `tests/` 下 173 个 `*_check.py`，`GATES` 只登记 126 个 ⇒ **49 个从未在任何档位跑过**；
> 逐个串行实跑后 **28 个补登记 + 21 个退役**，新增闸 `gates_manifest_20261026_check` 强制
> 「每个 `*_check.py` 必须有归属」。回暖量 **126 → 155 门**，`ALWAYS_QUICK` **63 → 92**。
> 顺带修掉 11 处「保险没出勤」（node 路径写死导致静默 SKIP 3 条 · `bad()` 签名不符长期崩在 C0 段 ·
> `pAfix_e6` 拿 JS 注释规则扫 Python 源码导致 9 条假红 / 1 条假绿 …）。
> **整轮 quick（131 门）干净实测：失败 0 / 131、26.6 分钟、4 门 rc=2 环境缺料。**
>
> **发版产物（2026-10-27）**
> - `dist-desktop\ComfyMediaViewer Desktop V2.13.0.exe`（桌面版，主交付物）
> - `dist\ComfyMediaViewer V2.13.0使用说明.docx`
> - 网页版单文件 exe / 源码 zip：本次**不出**（转储备，明确要求才出）；旧桌面包全部移 `backup\`
>
> **V2.13.0 发版验证（2026-10-27）**
>
> | 环节 | 脚本 | 结果 |
> |---|---|---|
> | 打包三段取证 | `dev/pack_v2130_desktop.py` | **DONE**：四格反证 PASS（首个差异 @264；新窗口@新壳 5,974,687 / 旧窗口@新壳 −1 / 旧窗口@旧壳 5,974,719 / 新窗口@旧壳 −1）· 运行期锚点 **12/12** · 时间线自检「无源文件晚于产物」 |
> | 已发布文件复核 | `tests/v2130_desktop_check.py` | **24/24**（面向上架的那个 exe 而非构建目录：四格反证 + 版本四连 + `#posHud` / `--card-r` / 两个开关 / `dist` 无运行残留） |
> | 说明书 docx | `tests/v2130_docx_verify.py` | **14/14**（结构 30 条标题全中 · 表格 14=14 · 本版关键词 5 条 · 历史摘要不断档 · 旧版标题零残留） |
> | 介绍页多视口 | `tests/intro_multi_viewport.py` | **9/9**（375 / 640 / 720p / 900p / 1080p / 2K / 4K + 1.5x/2x，无横向溢出、栅格 1→2 列） |
> | 注册表体检 | `tests/gates_manifest_20261026_check.py` | **10/10**（GATES 155 · ALWAYS_QUICK 92 · RETIRED 22 · 文件 175） |
> | 发布版全量回归 | `dev/auditfix_regress.py --tier quick` | **失败 0 / 125 · 19.7 分钟**（另有 7 项 rc=2 环境缺料，按原口径不计数） |
>
> 发布前首轮回归出过 2 红，**同日内全部闭环**（都不是产品缺陷，改的全是门禁自身）：
>
> | 红 | 根因 | 修法 → 复跑 |
> |---|---|---|
> | `p1fix_tauri_20261018_check` B7 | **真因不是锁，是 junction 路径**：报错里带着 `tests::process_image_matches_self` 的 failures 段（`os error 5` 只是 cargo 删不掉残留 lock 的 warning，把真失败盖住了）。C 盘那本是到 D 盘的目录联接 ⇒ `current_exe()` 给解析后的真实路径、`QueryFullProcessImageNameW` 给未解析的启动路径，同一文件两个字符串。驱动用 C 盘路径调门禁时才复现，单跑（D 盘真实路径）永远绿 | ① `ROOT` 改 `os.path.realpath`（与 `pAfix_e10_check` 同一根因、同一修法）；② 重试判据加**反面条件** `failures:` / `test result: FAILED` / `error[E…]` —— 有真实失败特征就不重试，别把红洗成「撞锁」；③ 重试前清扫**无主**的 0 字节 lock（`PermissionError` 跳过 = 正被占用）。**C 盘路径复跑 41/41** |
> | `sidebar_fold_20261020_check` C3 | 隔离目录是**空目录**（脚本自述「空数据目录即可验几何契约」），C3 却要「第 6 张卡停在两端之间」⇒ `#grid.children[5]` 不存在，`c5x` 恒 `-1`。历史日志同样是 `-1→-1` ⇒ **这条判据自加入起从未真正生效** | C 段现场造 8 张 32×24 PNG 作最小媒体库 + `--root` + 等卡片数 ≥6 → **22/22**，C3 实测 `卡数=8 · anims=2 · c5x 276→1194（中途 799）` |
>
> 同批还补了 A12 的最后一处：`tests/static_check.py` 原先**只有 `print`、永不退非零**，
> 红了也没人知道；现改为 6 条真判据（`S1` py_compile / `S2` 重复 id / `S3` 悬空 id 引用 /
> `S4` 自检 / `S5` 重名顶层函数 / `S6` 规模锁）+ `EXPECT_N=6`，缺陷模式扫描降为「观察段」不参与判据。
> `S3` 把 JS 动态创建的 DOM（`.id="x"` / 模板串 / `setAttribute("id","x")`）算进「已定义」——
> 否则那 7 处（`catMenu` / `catInputMask` / `rootMenu` / `tagInput` / `tagSugRow`）会全是假红。
> 负控：注入假 id → rc=1 且指名报出 → 还原字节一致 → 复验 6/6。
> **并且把它加进 `ALWAYS_QUICK`（92 → 93）** —— 它原先只在 `GATES` 里、**quick 档根本跑不到**，
> 这才是「只打印」两年没人发现的另一半原因。全静态 <3s，进必跑集合很划算。
>
> 另外修掉两处会**长期吞掉门禁预算**的工程问题（不动产物）：
> · `tests/pAfix_e10_check.py` 的 `ROOT` 加 `os.path.realpath` —— C 盘是到 D 盘的 junction，
>   `cargo test` 的 `process_image_matches_self` 拿「未解析的启动路径」比「`current_exe()` 解析后的真实路径」⇒ 同一文件两个字符串 ⇒ 假红；
> · 同文件的 `cargo test` 改为**首选 `--offline`**（原先 `--config` 换 rsproxy 源会改依赖 source id、让 target fingerprint 全部失效 ⇒ 每次全量重编，>900s 直接顶穿单门禁预算）。改后 **900s+ → 46.7s，53/53 PASS**。
> · 顺带说明：`cmv-data` 落在 `<程序目录>` 是**便携模式的设计**（`server.py:166`，`f28v17_check` 正面验它），不是泄漏；发布目录的干净度由 `v2130_desktop_check` 第 0/4 组守着。
>
> 产物：`dist-desktop\ComfyMediaViewer Desktop V2.13.0.exe` **53,336,064 B**，md5 `91904d6378646ae1c078aa62a9627749`；
> 内嵌 sidecar md5 `ac7428ac094517b441fe72c8ad61b4b2`（上一版 `8598f37b936bc8db482714fa9fb49f36`）。
> `dist\ComfyMediaViewer V2.13.0使用说明.docx` 79,147 B。旧产物（14 个桌面包 + 1 个 docx + 1 个旧介绍页）
> 已整体移入 `backup\`，两个发布目录各只剩本品一项。
>
> ⚠️ 本版**不出**网页版单文件 exe 与源码 zip（转储备）；发版后 `dist-desktop` 里只有这一个 exe，
> 意味着**上一版 exe 已不在发布目录** —— 需要回滚时从 `backup\dist-prev-20261027\` 取。

> **🧹 V2.13.0 源码优化批 1（2026-10-27 晚；不改版本号、未重打产物）** ——
> 依据 `_review/V2.13.0-代码梳理报告.md`（20 路并行审查 + 逐条回源码复核），本批只做
> 「高收益低风险、零 API/视觉契约变更」的 13 条。**按日常修复纪律不升版号、不重打包**：
> 已发布的 V2.13.0 exe 仍是发版当时那份（md5 `91904d63…` 未变），本批改动随下一个包生效。
>
> **写放大（后端，最值钱）**
> · `server.py` 索引检查点：`changed` 一旦置真就再不复位 ⇒ 一次全量建库或「只多一张新图」的增量校验，
>   之后**每个 300 张边界都重写整份索引**。拆成 `changed`（收尾保底）+ `dirty`（检查点）两个标志。
>   实测 1000 张：增量校验落盘 **4 次 → 2 次**，且每次写的都是**全表**（`{**old, **newmap}`），
>   顺带修掉「检查点把磁盘缓存写成半张表」的隐患（原实现直接写半张 `newmap`）。
> · NSFW 缓存：每 60 s 的自动补测**零变更也整份重写**；改为 `if newmap != old` 才落盘。
>   未变条目本来就直接复用旧对象，整表相等 ⇔ 本轮无产出。
>
> **请求层**
> · `_json` 加 `separators=(",", ":")`（列表接口体积约 −10%，对 `JSON.parse` 等价）；
> · `/api/thumb` 前端本就带 `v=<mtime>-<size>` ⇒ 带 `v` 时回 `max-age=31536000, immutable`，
>   不带 `v` 的（老书签 / 外部调用）仍 `no-cache`；原图 `/api/file` **保持** `no-cache`（同名重建覆盖场景）；
> · `/api/marks_view`：标记表只读一次、`_alive_counts` 只扫一遍，`mark_stats` 复用同一份计数
>   （原先同一响应里三条路径各自 `isfile` 一遍 —— 与 B7-P1-4 修过的分叉源同型）；
> · `_pack_media`：`is_file()` + `stat()` 两次系统调用合成一次 `stat()` + `S_ISREG`；
>   三个视图循环共用一份 `nsfw_ctx()` 快照；
> · `stats_view()`：按「`IDX_GEN` + `built_at` + 条目数 + building」身份 + **30 s TTL** 缓存全表聚合
>   （10 万条约 132 ms/次）。**每次返回新 dict** —— `/api/stats` 会往返回对象上补 `nav`/`mig`，
>   直接交出缓存对象会被上一次请求的附加值污染（已用判据钉住）。
>
> **启动路径**
> · `_detect_comfyui_output`：`Path.iterdir()+is_dir()`（每条目一次额外 stat、先把整层目录收进列表）
>   改成 `os.scandir()` **边扫边判名**；语义不变（仍只看两级、命中 `ComfyUI*` 才下钻）；
> · `prune_favs` 从**主线程**挪到后台线程（外接盘休眠时逐条 `os.stat` 能卡数秒，原先就挡在 bind 之后）。
>
> **UI 语义（不是「好不好看」，是「按钮说的和做的是不是一回事」）**
> · `confirmDialog` 支持 `{okText, okClass}`：默认仍是红色「删除」（8 处删除类调用一字未改），
>   但「重建提示词索引 / 清除缩略图缓存 / 清除单图暂存 / 全部还原」这 4 处改为主色 + 动词
>   （前两处文案本来就写着「不动原图」）；
> · 危险实心按钮的 hover **从来没生效过**：`#catInputBox .cbtns .ok.danger-solid`（1,3,0）压过
>   `button.danger-solid:hover`（0,2,1）。⚠️ **不能按报告里「直接删掉这条」的做法** —— 删了之后
>   `#catInputBox .cbtns .ok`（1,2,0）会把按钮变回主色蓝。正解是**补一条 hover 规则**（已实测：
>   `rgb(248,113,113) → rgb(255,139,126)`）；
> · 死规则清理：900 断点里 `#top>#btnUp` / `#qmode` / `#gridwrap`（与 responsive.css 逐字重复）+
>   4 条 `#top .brand` 幽灵规则（HTML 里只有 `.tb-brand` 与 `#sideBrand`）+ `#perPage` 被 `#bot select`
>   全覆盖的 4 个属性 + `tokens.css` 第一块被第二块字面量吃掉的 8 个令牌。
>   ⚠️ **`#pager{position:static}` 是活的**（responsive.css 没有对应 900 声明），报告里「4 条全重复」
>   有误，实测删了窄屏分页会退回绝对定位 —— 已用 1000px/820px 两侧断言钉住。
>
> **取证**：`_review/probe_batch1_20261027.py` **24/24**（索引落盘次数、磁盘全表、紧凑 JSON、
> 缩略图三档缓存头、标记视图同源计数、stats 缓存不污染、启动清理、两级目录探测）；
> `_review/probe_batch1_ui.py` **6/6**（默认红删除 / opts 主色 / hover 真变色 / 设置里真实弹窗 /
> `#pager` 断点两侧 / 620 断点列宽仍跟随 `--card-min`）。
>
> **顺带修了一条门禁的锚点**：`p1fix_styles_20261018_check` 的 A21 靠
> `#top .brand{min-width:auto}` 锚定 900 断点块 —— B11 把这条幽灵规则删掉后锚点落空、判据假红。
> 改成「取出**所有** 900 块，任一藏 `#crumbs` 就红」，并做了负控（注入 `#crumbs{display:none}`
> → rc=1 且 A21 指名报出 → 还原字节一致 → 复跑 43/43）。负控脚本 `_review/negctl_a21_20261027.py`。
>
> **另两处门禁连带（同一类问题：判据钉在了「本批要改的那行代码」上）**：
> · `pAfix_batch_e_check` A5 死令牌检测：B11 删掉 `#cmp/#vidBar` 亮色块里那条
>   `--panel3:var(--s-panel2)` 冗余映射后，`--s-panel2` 失去**全部引用**（它本身取值就是
>   `#262B38`，与 `--panel3` 完全等值，属纯别名）。按 `--ovl-face` / `--card-sh` 同口径**删除定义
>   + 亮色映射**，并在原地留注释说明去向（不塞白名单 —— 白名单只给「真预留」）。
> · `pAfix_batch_e3b_check` A35/A36：锚点写死 `function confirmDialog(title, msg, cb)`，
>   本批给该函数加了第 4 个参数 `opts` ⇒ `chase()` 取不到函数体、两条判据假红。
>   锚点收回到 `function confirmDialog(`（**语义没变弱**：`chase` 仍从 `(` 后第一个 `{` 配平取
>   **定义体**，`mask._dismiss=` 依旧只能来自定义而非调用处）。
>
> ⚠️ **这两处的共性教训**：判据一旦把「当前实现的字面量」当锚点（某个产品声明、某个参数列表），
> 任何合法重构都会把它翻红；翻红时先判断「是被测代码变了，还是判据自己脆」，别急着改产品代码。
>
> **回归结论**：整轮 `--tier quick` **失败 0 / 131 · 22.4 分钟**；7 项 rc=2 全部是环境缺料
> （`v29_e2e` / `v2107_e2e` 缺打包 exe，`bridge_ui` / `bridge_e2e` / `bridge_live` 未挂 ComfyUI，
> `copy_prompt` / `prompt_fix` 缺外接图库），与改动无关。
> （中途先在修复前的代码上跑了一轮 69/131 拿到两红，就是上面那两条；确认是判据脆后重跑整轮取干净记录。）


> **🧹 V2.13.0 源码优化批 2：手感与布局（2026-10-28；不改版本号、未重打产物）** ——
> 依据同一份报告（`_review/V2.13.0-代码梳理报告.md` 第 6 节），本批做 8 条
> 「一帧内的开销」与「窄屏布局硬约束」。**按日常修复纪律不升版号、不重打包**：
> 已发布的 V2.13.0 exe 仍是发版当时那份（md5 `91904d63…` 未变）。
>
> **每帧开销（前端主线程）**
> · **O9 分帧补齐改成时间预算**：时间轴跨大步跳转（`tlFillAsync`）与「关掉大图后找回当前那张」
>   （`mvScrollToCurrentCard`）原来是「每帧固定 120 / 240 张」—— 按项目自测 0.28ms/张 折算
>   **34ms / 67ms 一帧**（原注释自己都写着「略超一帧」），必然掉帧。改成统一的时间预算
>   `fillByBudget()`：每帧最多 10ms，12 张一批、批与批之间看表。实测 2400 张里一次调用只渲染
>   **65 张 / 11.1ms**（旧写法固定 120 张），一帧不再超 16.7ms。
>   `TL_STEP` / `MV_REVEAL_STEP` 降级为「每帧张数上限」保留（门禁钉着 `let MV_REVEAL_STEP` 这个字面量，
>   且「调成 1 走满多帧」的用例继续成立）。
> · **O10 大图滚轮的布局读从 5 次降到 1 次**：`apply()` 里原本 `refit()`（读 `offsetWidth`）+
>   `clampT()`（读 `clientWidth/clientHeight/offsetWidth/offsetHeight`）+ `zoomBy()` 的 rect，
>   而且上一事件刚写过 `#zoomBadge` 的 `textContent` ⇒ **下一次读 offsetWidth 必然先强制一次同步布局**
>   （连续滚轮 = 连续重排）。现在布局尺寸只在 bind 与 ResizeObserver 里量（transform 不影响布局），
>   徽标节点缓存且「文本没变就不赋值」，`apply()` 不再调 `refit()`。
>   ⚠️ **刻意没改成 rAF 合帧**：`zoom.s` 与 transform 目前是**同步可见**的，指针拖拽的
>   「按过没按过」判定（`drag.moved` → 吞 click）就靠这个时序；改成异步会推翻既有行为契约。
> · **O12 `tagListCache` 真正被读**：`renderTagNav()` 每次（点筛选 / 展开标签组 / 切视图）
>   都重拉 `/api/tags_list`，而这些都是纯 UI 状态变化、服务端计数没变（7484 张规模要扫全索引）。
>   改成缓存优先，身份 = 「`SUGGEST_TAGS` 引用未变 + 根目录未变 + 30s TTL」：
>   任何拿到新统计的路径都会换掉 `SUGGEST_TAGS` 的引用（`refreshTagStats` / 改名 / 删除）
>   ⇒ 引用一变**自动失效**，不需要手工登记失效点。
>   ⚠️ **空列表不当有效缓存** —— 新根目录第一次拉回的就是 `[]`，若照常标记有效，
>   30s 内左栏都是空的（本批实测撞过：门禁建好标签后左栏仍 0 行）。
>
> **窄屏布局**
> · **B4（报告判断有误，已改正）**：报告说「481~620px 绕过密度滑块与字号」，但那条
>   `minmax(150px,1fr)` 写在 `layout.css`，而 `#grid` 在 `gallery.css:12` 还有同权重声明、
>   **gallery.css 后加载** ⇒ 这条规则**从来没生效过**（批 1 的 U6 在 600px 下改 `--card-min`
>   列宽跟着变，就是反证）。所以真问题不是「绕过密度」而是**规则是死的**。
>   已把它挪到 `responsive.css` 的 620 断点（最后加载、能压过 gallery.css）并改读 `--card-min`
>   —— 作者本意（窄屏给卡片 150px 下限）这才真正落地。
>   ⚠️ 故意**不乘 `--fsx`**：基础规则与 480 断点都不乘，只在这一档乘会让「窗口越窄格子越大」，
>   且 620/621 两侧突变。字号要不要连带放大卡片是产品决策（列进待拍板项）。
> · **B5 `#tagPanel` 补滚动容器**：`#side` 是 flex 列，而面板 `flex:none` 只增不减 ⇒
>   约 30 个标签（150% 字号下约 15 个）就把 `#meta` 压到 0 并**溢出 `#side`**（压在预览栏与底栏上）。
>   改成 `flex:0 1 auto + max-height:38% + overflow-y:auto`，并给 `#meta` 补 `min-height:0`
>   （flex 项默认 `min-height:auto` 会拒绝收缩，只写 `flex:1` 是不够的）、`.hd` 补 `flex:none`。
>   实测 40 个标签：面板高占 38.0%、可滚（scroll 578 / client 289）、`#meta` 仍有 432px。
> · **B6 ≤620 触摸目标补齐**：原来那批只覆盖 5 组（顶栏 / 大图条 / 批量条 / 筛选条），
>   工具条图标按钮（28px）、标签胶囊（22px，**摘除键只有 16px**）、时间轴索引行（≈22px）都够不到。
>   补成 ≥40px；胶囊里的摘除键给 32px（再大就不像标签了）。
>   ⚠️ `.tagchip` 是**定高**，只写 `min-height` 无效，必须一并 `height:auto`。
> · **B7 `#catInputBox` 补宽度上限**：四个浮层里唯一没有 `max-width` 的那个 ——
>   `320px*var(--fsx)` 在 150% 字号 = 480px，360~420px 的窄窗里左右被切、按钮跟着出界。
>   改成与 `.bigBox` 同款 `width:min(calc(320px * var(--fsx)),92vw)`。实测 360px + 150%：宽 331、右缘 346 < 360。
>
> **O11（评估后不改机制，只做不改契约的那半）** ——
> 「切一次列要遍历数万节点」属实：**实测 6000 行 / 42000 个单元格 = 33.3ms**（折算 7484 行约 45ms）。
> 「上容器类 `#grid.cc-off-*` 一次性隐藏」能把这次点击降到 ~1ms，但数据行就**不再带 `.lch-off`**
> ⇒ 与 `v4_batchD3` B8 的「表头与数据行都认 `.lch-off`」契约正面冲突，必须连门禁一起改写。
> 收益只落在「一次右键菜单点击」，风险却压在核心列表功能上 ⇒ **本批不动机制**，只给缩略图那条
> 全卡遍历加了 `_lastThumbOff` 守卫（切「模型」列不再白扫 7484 张卡），33.3ms → **22ms**。
> 机制替换列入「需要拍板」。
> **定案（2026-10-28）· 不采纳**：40ms 只落在「人手动打开右键菜单点一次」这个动作上，
> 不在滚动热路径；换来的代价是推翻 `.lch-off` 这套「表头与数据行同认」的契约、给 8 个列
> 各写一条容器类规则，还要连带改写 `v4_batchD3` B8 的判据。批 2 的 `_lastThumbOff` 守卫
> 已把 33.3ms → 22ms，够用了 —— **收益与风险不成比例，不再施工**。
>
> **收口阶段：整轮回归抓出 1 处自身回归 + 2 组过期判据（同批修掉）**
> · **O10 的真回归（`p1fix_nav_p2` B4a 抓出）**：`refit()` 从 `apply()` 里移走后，ResizeObserver 那条
>   `if(zoom.s>1.001) apply(); else refit();` 就只剩「**未放大时**才重算 zoomFit」——放大状态下缩窗口，
>   `zoomFit` 停在旧值、徽标百分比不动（实测两次采样都是 `149%|3.6|2.419`）。改成 `refit();` 无条件先跑、
>   再按需 `apply()`。这条正好是「少读布局」与「尺寸变了必须重算」的交界：**滚轮路径不许读，尺寸变化路径必须读**。
> · `p1fix_nav_p2` A11 / A12 钉的是实现细节（`vw` 这个变量名、`apply` 里 `refit(); clampT();` 的连写），
>   O10 一动就假红。A11 放宽成「内容尺寸 − 视口 ÷ 2」的语义形状（允许 `_vw`）；A12 拆成
>   **A12**（apply 必过 clampT）+ **A12b**（apply **零布局读**，连 `refit`/`measureBox` 都不许调；
>   尺寸变化时 refit 必须先于 apply），EXPECT 39 → 40。
>   ⚠️ A12b 第一版只扫 `offsetWidth|clientWidth|…` 字面量，负控「把 `refit()` 塞回 apply」**咬不住** ——
>   布局读藏在 refit 的函数体里，apply 里只有调用名。补上 `\brefit\(|\bmeasureBox\(` 后 2/2 咬住。
> · `v4_batchD3` A12/B1/B2 **五条过期假红**：判据还在找 `const rootHint` 与字面量「根目录 · N 项」，
>   而 A 方案（2026-10-07）早把「根名 + 总数」收到 `#rootBtn`（`.rs-name` / `.rs-hint`）——
>   顶层 `#sideNav` 不再画根行，探针读的 `.litem.root .hint` 恒为空串。改钉 `.rs-hint` 的「N 项」，
>   并补一条「顶层时 `#sideNav` 不画根行」。负控：注入空串 ⇒ 3 条同时翻红，还原后复绿。
> · 负控脚本留档：`dev/_o10_a12b_negctl.py`（2/2）、`dev/_v4bd3_a12b1_negctl.py`（3 条同时红）。
>   ⚠️ 后者第一版只靠 `finally` 还原，进程被 SIGTERM 杀掉后 `finally` **不执行** ⇒ 注入态滞留源码。
>   已改成「.bak 备份 + 信号处理器 + 启动时崩溃恢复 + finally」四重保险。
>
> **整轮 quick（最终代码）**：**失败 0 / 133 · 26.1 分钟 · 2 项 rc=2 环境缺料**（缺 `dist` 打包 exe 的
> 两个 e2e，与改动无关）**· 2 项抖动**（`pAfix_batch_e` 首轮 55/12 → 隔离复跑 67/0；`p1fix_f2` 27/1 →
> 28/0，均一次即绿，与第一轮同码表现一致；整轮前手工跑过 6 次 Edge 门禁，判为 profile/端口残留所致）。
> 第一轮（含 O10 那个 bug）是 **失败 1 / 133 · 25.4 分钟**，那条红就是本段修掉的 B4a。


> **🔧 V2.13.0 缺陷修复：读不出生成参数与提示词（2026-10-28；用户报样 `%_00055_.png`；不改版本号、未重打产物）**
>
> **症状**：桌面那张 ANIMA12 原图，打开后「生成参数 / 提示词」全空，而 PNG 里其实什么都有
> （`prompt` 8.7 KB、`workflow` 33 KB、`anima_v4_prompt` 1 KB）。定位到后端：`parse_meta()`
> **直接返回 `None`**（不是「读不到」，是「解不出」）。三条独立根因，缺任一条都还是空：
>
> **① 采样器节点没被认出来（最致命）**：`XB_ROCmKSampler` 把采样器名字放在 `inputs.sampler`、
> 潜变量放在 `inputs.latent`（标准写法是 `sampler_name` / `latent_image`）。三轮招募
> （KSampler 系 → SamplerCustom 系 → 「带 sampler_name 的兜底」）**全部落空** ⇒ 函数一进来就 `return {}`，
> 连步数 / 种子 / 模型都没有。补**兜底②**：认 `sampler` 键，但**必须带「真在采样」的证据**
> （`steps` / `cfg` / `denoise` 至少一个）—— 否则只挂一个 sampler 名字的选择器类节点会被选中，
> 重演注释里记过的「只剩采样器一行」事故。
>
> **② 参数提取写死字段名**：`("sampler_name", "sampler", None)` 只认前者 ⇒ 采样器与紧随的
> `scheduler` 一起静默丢失（`v is None → continue`）。改成按实际字段名取。同一处顺带修了尺寸：
> 宽高经 `XB_ImageParamsMaster`（800×1424）连线传给 `EmptyLatentImage`，而 `visit_l` 只认 `int` 字面量
> ⇒ 尺寸也空。现在沿连线取值。
>
> **③ 提示词正文是「运行时生成」的**：这一族工作流由 `AnimaV4RandomPrompt` 按权重抽角色 / 服装 / 构图，
> API prompt 里**本来就没有正文**；质量前缀又被拆在 `StringConcatenate.string_a` 的字面量里
> （候选字段只有 `text` / `prompt` / `value` / `string` / `text_N`，没有 `string_a`）⇒ 连线回溯只能凑出
> 触发词那半截，**静默给错**（比空更糟，用户会以为这就是真提示词）。两处补法：
> · `string_a` / `string_b` 的**字面量**纳入收集（是连线的那侧照旧交给回溯，不重复收）；
> · 新增「提示词快照」：这类节点在保存时会把成稿写回自己的 inputs（键名 `<插件>_prompt`，
>   JSON 带 `positive` / `positive_full` / `negative`），**这是唯一可靠来源**。
>
> **快照的三道闸（不设就会误伤别的工作流）**：
> · 键名必须匹配 `*_prompt`（裸 `prompt` 不算）；
> · 值必须是 JSON 对象，且必须有非空字符串 `positive`（或 `positive_full`）；
> · 节点必须**在采样器的条件链路上**（`reachable` 白名单）—— 工作流里留着没接线的旧 Anima 节点
>   是常态，不设这道闸就会把废图的提示词贴到当前图上。
> 同一张图可能同时带 v3 / v4 两份 ⇒ 取 `positive` 最长的那份。快照只覆盖「插件自己产出的那一段」，
> 下游再拼上去的触发词（本例 `@4x0style`，挂在 TriggerWord Toggle 上）**不在** `positive_full` 里
> ⇒ 连线收到、又没被快照包含的文本按原样保留在前面（触发词的惯例位置就是正文之前）。
>
> **取证（归档样图 `_artifacts/prompt_parse/anima12_xb/ANIMA12-20261028152800_00055_.png`）**：
> `er_sde` / `beta` / 8 步 / CFG 1 / seed `883140041209817` / 模型 `Anima\miaomiaoHarem_anima12.safetensors` /
> LoRA 3 条（0.3 / 0.7 / 1.1）/ 800 x 1424 / t2i；正向 = `@4x0style` + 快照 `positive_full`（**327 字逐字相等**，
> 含角色标签 `jinhsi`），负向 324 字逐字等于快照 `negative`。端到端另走了一次真实 `/api/meta`（隔离 root + 真服务）。
>
> **门禁**：新增 `prompt_xbsampler_check`（**46 条**：静态锚点 / 自定义采样器构造用例 / 提示词三种反例 /
> 归档样图逐字对齐 / 标准 KSampler 不误伤 / 带配方样图提取率），已登记进 `GATES` + `ALWAYS_QUICK`
> （纯进程内 ~3s）。负控 `dev/xbsampler_negctl.py`：关兜底② / 关 `string_a` / 关快照 ⇒ **三次都翻红**，
> 还原复绿；负控**只写副本**（`CMV_SERVER_PATH`），工程 `server.py` 字节未动
> （上一轮 SIGTERM 让 `finally` 不执行、注入态滞留源码的教训）。
>
> **顺带发现（已处理）**：`l2_qwen21_dual_check` 的样图语料 `_artifacts/regress/l2_qwen21/` 在 10-27 的
> C 盘清理里被整目录删掉，B1 从此恒红（rc=1）。按既有口径改成**缺料 rc=2**（内存构造的 B5/B6 照常跑），
> 不再冒充回归失败。⚠️ 该门的「双输出节点负向不抄正向」这条**目前只有内存构造覆盖在跑，真实语料已无**，
> 要恢复全量验证需重新归档一张 QW21 样图。
>
> **整轮 quick**：**失败 0 / 134 · 23.3 分钟 · 7 项 rc=2 环境缺料**（`v29_e2e` / `v2107_e2e` 缺打包 exe；
> `bridge_ui` / `bridge_e2e` / `bridge_live` 未挂 ComfyUI；`copy_prompt` / `prompt_fix` 缺外接图库 G:），
> 无抖动、无超时。门禁总数 133 → 134（新增 `prompt_xbsampler_check`）。


> **🔧 V2.13.0 缺陷修复 X2：NSFW 扫描「零结果」不再覆盖已有评分（2026-10-28；不改版本号、未重打产物）**
>
> **症状**：外接盘休眠 / 权限丢了 / 根目录失效时跑一次 NSFW 扫描，界面显示「扫描完成 0 张」，
> 而**磁盘上那份全库评分已经被一张空表顶掉** —— 保护静默失效，用户下次打开每张图都是「未检测」，
> 却没有任何错误可看。反查发现这不是一个 bug，是**同一条收尾代码的三个出口**：
>
> | 出口 | 触发 | 此前行为 |
> |---|---|---|
> | ① 一张都没扫到 | 盘未挂载 / 无权限 / 根失效 ⇒ `imgs` 为空、`skipped` 恒 0 | `last_error` 留**空串**，空表照常落盘 |
> | ② 全部推理失败 | 模型半死 / 全部坏图 ⇒ `skipped=N` | 有 last_error，但缓存仍被空表覆盖 |
> | ③ 模型加载失败 | 会话建不起来 | **内存表被置 `{}`**（磁盘没动 ⇒ 两边从此不一致） |
>
> **修法**（与 `_index_builder` 的「新表空 & 旧表非空 ⇒ 拒绝覆盖」同一口径）：
> · 零结果且旧表非空 ⇒ **磁盘不写、内存回填 `dict(old)`**，`last_error` 写清原因
>   （「一张图都没扫到（盘未挂载 / 无权限 / 根目录失效）」或「全部 N 张推理失败」），`building` 复位；
>   守住「**内存 == 磁盘**」这条不变量 —— 否则磁盘完好、内存空，界面照样全 unknown。
> · 模型加载失败分支 `"map": {}` → `"map": dict(old)`：失败出口不许把已有结果打空。
> · **不拦「部分结果」**：用户真删了一半图是合法操作，少掉的 key 本来就该消失。
>
> **门禁**：新增 `tests/nsfw_zero_result_check.py`（**22 条**，进 `GATES` + `ALWAYS_QUICK`，2s）——
> 静态 8 条（守卫存在 / 复位 building / 写 last_error / 回填旧表 / **位于收尾落盘之前**）+ 运行期 14 条
> （假引擎直驱 `_nsfw_builder`，比对缓存**文件字节**与 `NSFW{}` 状态，覆盖三个失败面 + 正向对照 + 首次空目录不误报）。
> 负控 `dev/x2_negctl.py` **4/4 咬住 + 复绿**（守卫失效 / 模型分支回退 / 不写归因 / 落盘门槛前移），
> **只写 `_artifacts/tmp` 副本、工程 `server.py` 一字节未动**。
> ⚠️ 负控第一版撞了锚点歧义：`if not newmap and old:` 在 `_index_builder` 里也有一模一样的一句，
> `replace(..., 1)` 改到了索引侧 ⇒ 两条负控假过。**凡注入锚点在别处可能有同款写法，必须带上下文。**
>
> **定向回归**：`nsfw_check` **71/0/0**（完整 e2e，含增量复用 / 多根目录 / 换根迁移 J 段）·
> `nsfw_slim_check` 146/0 · `gates_manifest` 10/10（GATES 157 · ALWAYS_QUICK 95）· `static_check` 6/6。
> **整轮 quick**：**失败 0 / 135 · 23.6 分钟 · 7 项 rc=2 环境缺料**（缺打包 exe 两个 / 未挂 ComfyUI 三个 /
> 缺外接图库 G: 两个）**· 1 项抖动** `pAfix_batch_e`（首轮 55/12 → 隔离复跑 **67/0 一次即绿**，
> 与上一轮整轮同形态，判为 Edge profile 残留）。


> **🔧 V2.13.0 缺陷修复 X3：切数据目录的守卫，Esc / ✕ / 点遮罩关掉后不再永久锁死（2026-10-28；不改版本号、未重打产物）**
>
> **症状**：设置 → 数据 → 点另一个目录位置，弹出「要不要把现有数据复制过去？」，
> 此时按 **Esc**（或点标题栏 ✕、点遮罩空白处）把弹窗关掉 —— 此后**每一次**再点分段按钮
> 都只弹「上一次数据目录操作还在进行中，请稍候」，**只有刷新页面才能恢复**。
>
> **病根**：`ddBusy` 这个 in-flight 守卫（挡的是两个 `/api/datadir` 并发写同一份
> `favorites.json` / `tags.json`，后写的那份会**截断**前一份）复位点只有两处：
> `#ddCancel` 按钮、`ddGo` 的 finally。而弹窗还有**三条什么也没决定就关掉**的旁路，
> 它们只调 `bigDialog` 的 `close`，谁也没通知业务侧 ⇒ 守卫永远停在 true。
> （2026-10-20 那批修过主路径，旁路漏了。）
>
> **修法**：不给三条旁路各打一个补丁（还有第四条：被新弹窗顶掉时 `old._close()`），
> 而是让通用弹窗提供**唯一**的关闭出口：
> · `bigDialog(title, opts)` 新增 `opts.onClose`，Esc / ✕ / 点遮罩 / 被新弹窗顶掉**四条路径都必经它**，
>   且只跑一次（`mask._closed` 幂等），回调抛错只记账、不打断关闭流程。
> · 数据目录侧接上：**没作出决定**就当成「取消」，当场释放；**已作出决定**仍归 `ddGo` 的 finally
>   （迁移可能跑 30 分钟，中途放开守卫等于把并发窗口重新打开）。
> 新增 `ddDecided` 记录「守卫是否已移交」，`ddRelease` 一并复位 —— 两个状态不许各自为政。
>
> **门禁**：新增 `tests/datadir_guard_close_check.py`（**32 条**，进 `GATES`，~35s）——
> 静态 18 条（单一关闭出口 / onClose 在摘框之后 / 幂等 / try-catch / 三条旁路仍只调 close /
> `ddDecided` 四个生命周期点 / **反证**主路径未被削弱）+ 运行期 14 条（自起隔离服务 + CDP headless Edge：
> 三条旁路各走一遍「关掉 → 再点必须能弹出」，外加「弹窗未关时再点必须被拦住」的正向对照，
> 否则把守卫整个删掉也能过测）。
> 负控 `dev/x3_negctl.py` **8/8 组咬住**：6 组静态注入**只换内存文本**、
> 1 组运行期在页面里把 `bigDialog` 包一层剥掉 `onClose`（精确还原旧语义，B1/B2 保持绿、
> B3/B4/B5 翻红）—— **工程文件全程只读，md5 复核一致**。
> 这也是对前两次「SIGTERM 掐掉进程 ⇒ finally 不执行 ⇒ 注入态滞留源码」那个坑的正面解法：
> 能不改文件就不改文件。
>
> **定向回归**：`p1fix_guards` 47/0（A20/A21 原契约未动）· `p1bfix_dialog_a11y` **75/0**（弹窗语义层）·
> `f28v17` **149/149**（数据目录三选一）· `gates_manifest` 10/10（GATES **158**）· `static_check` 6/6。
> **整轮 quick**：**失败 0 / 134 · 22.8 分钟 · 6 项 rc=2 环境缺料**（`v29_e2e` / `v2107_e2e` 缺打包 exe；
> `copy_prompt` / `prompt_fix` 缺外接图库 G:；`bridge_e2e` / `bridge_live` 未挂 ComfyUI），
> **无抖动、无超时**。本轮改的是两个前端文件 ⇒ 影响面拉入 38 条慢门，其中新门禁跑 **10.0s / 32 条全过**。


> **🔧 V2.13.0 缺陷修复 X4+X5：筛选条件「删了又复活」＋ 确认框「在取消键上按回车＝删图」（2026-10-28；不改版本号、未重打产物）**
>
> **X4 症状**：搜索框里写 `tag:猫,狗`（逗号分隔的标签是支持的写法，状态条会拆成
> 「标签：猫」「标签：狗」两枚 chip）。点「猫」那枚的 ✕ —— 猫没了；可**下一次重算筛选**
> （刷新、改排序、随便动个下拉）它又回来了。狗毫发无损。
>
> **X4 病根**：`parseQuery` 把一个 token 拆成多条 `part` 之后，统一给这一批 part 写上**原始 token**：
> `q.parts[i].raw = _rawTok`。对单条是对的（10-20 那批 F5-P2-7 要的就是「删别的条件时，
> 这条的引号写法原样保留」），但 `tag:猫,狗` 拆出的两条**都顶着整串** ⇒ `removeCond("tag","猫")`
> 只滤掉「猫」，剩下的「狗」按自己的 `raw` 把 `tag:猫,狗` 原样拼回去 —— 猫原地复活。
>
> **X4 修法**：一个 token 拆出**多条**时，逐条重建自己的 token（`_condTok`：值含空格 / 引号才补引号）；
> **单条仍用原始 token**，F5-P2-7 的行为一个字节没动。
>
> **X5 症状**：删除图片的二次确认框打开后，**默认焦点就停在「取消」上**（这是 10-19 无障碍批次
> 特意做的「安全默认」，`dlgPick` 取同权按钮里的第一个非标题栏按钮）。此时按一下回车 ——
> **图被删了**。焦点明明在「取消」上。
>
> **X5 病根**：`confirmDialog` 的 Enter 是一条**与焦点无关**的全局分支
> （`mask.onkeydown` 里 `if(e.key==="Enter" && …) ok()`）。回车原生激活还没来得及把「取消」送出去，
> keydown 已经先跑了删除回调。⇒ 两条各自正确的设计（安全默认焦点 / 回车即确认）**合起来**是事故：
> 用户以为在「取消」上按回车是取消。
>
> **X5 修法**：Enter 遇到「焦点在 `.cbtns` 按钮上」时**让位**给浏览器原生激活 ——
> 取消键回车就是取消，删除键回车就是删除；焦点不在按钮上（例如落在遮罩自身）仍走原来的 `ok()`，
> 300ms 保护窗保留。没有削弱任何一边。
>
> **门禁**：新增 `tests/filterchip_enter_guard_check.py`（**30 条**，进 `GATES`，~20s）——
> 静态 16 条（重建分支在场 / 用 `_condTok` / 顺序在原串赋值之后 / **反证**单条仍用原串；
> 让位判据按事件目标上溯且在 `ok()` 之前 / **反证** `ok()` 与 300ms 窗口都还在）+
> 运行期 14 条（自起隔离服务 + CDP headless Edge：`tag:猫,狗` 删「猫」⇒ 搜索框必须是 `tag:狗`、
> 再解析只剩一条；**真按键派发**：默认焦点在「取消」时回车**不许**调回调、焦点在「删除」时回车
> **必须**调、焦点在遮罩时回车照旧提交、点取消仍只关窗）。
> 负控 `dev/x4x5_negctl.py` **9/9 组咬住**：6 组静态注入只换内存文本，2 组运行期在页面里改行为
> （还原「逗号标签的 raw 顶整串」⇒ B1/B2/B3 红而 B5 绿；让 `closest('.cbtns button')` 恒为 null
> ⇒ B6 红而 B7/B8/B9 绿）—— **工程文件全程只读，md5 复核一致**。
>
> **定向回归**：`p1fix_front3` 16/16（A07「条件记住原始 token」与 B02「removeCond 只删指定条件」
> 原契约未动）· `p1bfix_dialog_a11y` **75/0**（B4 仍然锁着「默认焦点在取消」）·
> `pAfix_batch_e3b` **67/0**（`_dismiss` 语义）· `h2_ghostctl` **116 PASS / 0 FAIL** · `static_check` 6/6。
> **整轮 quick**：**失败 0 / 136 · 23.7 分钟 · 6 项 rc=2 环境缺料**（`v29_e2e` / `v2107_e2e` 缺打包 exe；`copy_prompt` / `prompt_fix` 缺外接图库 G:；`bridge_e2e` / `bridge_live` 未挂 ComfyUI），**0 超时**；1 项抖动 `pAfix_batch_e`（首轮 55/12 → 隔离 67/0，是这台机器的老毛病：整轮前手工跑过多轮 Edge 门禁就会诱发，与本批改动无关）。新门禁在整轮里 **11.1s / 30 条全过**。
>
> ⚠️ 首轮整轮曾把本门禁判成抖动（红 B1~B4）：真因是门禁的「页面就绪」只等到「函数存在」、没等 `S.items` 落下 ⇒ `applyFilter` 抛 `TypeError`（filters.js:601）。补齐就绪条件后连跑 3 次 + 整轮全绿；顺带记下产品侧同款入口（`#q.oninput` 在首屏 `load()` 未回来时打字也会抛，影响小，未修，见报告 §11 待办第 3 条）。


> **🔧 V2.13.0 缺陷修复 X1+X6：桥接心跳不再「吃掉」工作流 ＋ 壳换版不再因路径写法漏杀后端（2026-10-28；不改版本号、未重打产物）**
>
> **X1 症状**：CMV 提示「工作流已送达 ComfyUI」，画布却一动不动；过一两分钟才自己动起来。
> 日志里只有一串 **5s 间隔的空取件请求**，没有任何错误。
>
> **X1 病根**：桥接脚本在「等 ComfyUI 页面就绪」期间每 5s 发一次心跳，而心跳打的是**取件 URL 本身**
> （`/api/pull?port=…&tab=…`）—— 服务端照常 `bridge_take` 把队首件 pop 出来、挂进 `PULL_INFLIGHT`；
> 而心跳只有 `.catch`、从不读响应里的 `seq` ⇒ **没人回执** ⇒ 件只能等 `BRIDGE_ACK_TTL(120s)`
> 超时被放回。窗口很窄但恰好最危险：心跳只在 `waitApp`（页面未就绪，最长 30s）里发，
> 正是「刚推完工作流、队列里真的有件」的那一刻。
>
> 另：审计报告里「改用 `/api/bridge/status` 当心跳」的建议**不成立** —— 该分支只读、不调
> `bridge_touch`，用它当心跳会让 CMV 反过来判「没有活着的桥接页面」。只有 `beat=1` 这条路可行。
>
> **X1 修法**：`beat()` 的 URL 追加 `&beat=1`；`/api/pull` 读到 `beat=1` 时**先 `bridge_touch`、
> 再直接回 `{"seq":0}`**，一件都不碰。顺序不能反（先短路再 touch = 心跳不续命）。纯新增参数，
> 老脚本不带 ⇒ 行为一字不变；已装用户由 `bridge_stale()` 的内容比对提示重装。
>
> **X6 症状**（低概率、高代价）：换新版桌面壳时偶发「部署后端失败」，或双击没反应 / 端口被占 ——
> 上一次的后端进程还活着，占着 `backend\ComfyMediaViewer.exe`。
>
> **X6 病根**：`kill_backend_tree` 杀进程前要用 `same_path` 确认「这个 pid 跑的是我们的后端」，
> 而它只做 `eq_ignore_ascii_case`。`want` 是 `%LOCALAPPDATA%` 拼出来的、`got` 是
> `QueryFullProcessImageNameW` 返回的最终路径 —— junction / 8.3 短名 / `\\?\` 前缀 / `..` 段
> 任一出现，比较就是假 ⇒ 跳过 taskkill ⇒ 孤儿后端锁死 exe。
>
> **X6 修法**：`norm_path_text()` 做词法折叠（分隔符、`\\?\` 与 `\\?\UNC\`、`.`/`..`、尾分隔符、
> 仅 ASCII 小写）；`same_path()` 先 `canonicalize`（按文件句柄取最终路径，能解开 junction / 短名），
> **两侧都成功才采信**，任一失败退回词法 —— 绝不因为「查不到」就把同一文件判成不同（那会漏杀）。
>
> **门禁**：
> · `tests/bridge_beat_check.py`（**22 条**，进 `GATES` + `ALWAYS_QUICK`，**1.7s**）——
>   静态 12 条（beat 带参 / `url()` 不带参 / 短路在 touch **之后**、`bridge_take` **之前** /
>   主链路 `reclaim=not busy` 未动）+ 运行时 10 条（真 HTTP：beat 不动队列、不进 in-flight、
>   真的续命（端口账 + tab 账）、不打扰在途件、无 port 与 busy=1 组合、老脚本仍能取件）。
> · `tests/tauri_same_path_check.py`（**19 条**，进 `GATES`，~7s；无 cargo 则 rc=2）——
>   静态 12 条 + **真跑 `cargo test`**（0 failed、15 条用例、4 条路径用例逐个点名跑到）。
> 负控：`dev/x1_negctl.py` **4/4**（临时副本注入「心跳去掉 beat=1 / 服务端删短路 /
> 短路挪到 touch 之前」+ 正向对照）；`dev/x6_negctl.py` **5/5**（副本注入 3 种退化 + 正向对照 +
> 「0 测试必须判红」的灵敏度检查）。**两个负控全程只读工程文件，md5 复核一致**。
>
> **定向回归**：`bridge_claim` 58/58 · `pAfix_batch_g` 48 PASS / 0 FAIL · `bridge_fe` 24/24 ·
> `bridge_direct` 23/0 · `gates_manifest` 10/10（GATES **161** · ALWAYS_QUICK **96**）。
> **整轮 quick**：**失败 0 / 140 · 24.7 分钟 · 6 项 rc=2 环境缺料**（`v29_e2e` / `v2107_e2e` 缺打包 exe；`copy_prompt` / `prompt_fix` 缺外接图库 G:；`bridge_e2e` / `bridge_live` 未挂 ComfyUI）**· 0 抖动 · 0 超时**。新门禁在整轮里分别 **1.7s / 22 条**、**5.4s / 19 条**全过。

> **🔧 V2.13.0 缺陷修复 O3：批量删除不再「一文件一次整份回收站索引」＋ O13 实测不成立（2026-10-28；不改版本号、未重打产物）**
>
> **O3 症状**：列表视图「全选当前视图」删几百张时，界面转圈十几秒；回收站里条目越多越慢
> （不是线性的慢，是**越删越慢**）。
>
> **O3 病根**：`/api/delete` 对每个路径调一次 `trash_move()`，而它里面是
> `_store_lock(TRASH_LOCK)` + `load_trash()`（整份 `index.json` 解析）+ `save_trash()`
> （整份序列化 + `tmp.replace`）⇒ 删 N 个文件就是 N 次「读全表 + 写全表」，O(N²)，
> 而且全程反复争同一把锁。实测单次 load+save：500 条 1.75ms / 2000 条 3.87ms /
> 10000 条 15.36ms ⇒ 回收站已有 1 万条时删 500 个约 **7.5s**。
>
> **O3 修法**：新增 `trash_move_many(paths)` —— 先把文件逐个搬进回收站目录（不持锁），
> 再**取一次锁**、`load_trash()` 一次、按 `TRASH_BATCH_CHUNK`（默认 200，可用
> `CMV_TEST_TRASH_CHUNK` 压小）分块 `save_trash()`。**按块而不是「全部成功再落一次盘」**：
> 某块写失败只回滚**这一块**的文件并计入 failed，前面的块照常算已删 —— 整批回滚会让
> 「磁盘满」把几百个已经搬走的文件全退回去（用户白删），完全不回滚又会留下
> 「文件在回收站、索引里没有」的永久孤儿（`trash_gc` 只遍历索引）。单条 `trash_move`
> 与它的前置校验、回滚文案一字未动；`deleted/failed/dropped` 的响应语义也没变。
>
> **O3 门禁**：`tests/delete_bulk_trash_check.py`（**37 条**，进 `GATES` + `ALWAYS_QUICK`，
> **3.1s**）—— A 段静态 18（路由改用批量、整批只取一次锁、分块循环、失败块才回滚、
> 单条路径未被削、超限语义未变）+ B 段真 HTTP 10（60 个删除结果/索引/孤儿/重复删/
> 单删兼容/部分失败）+ C 段进程内 9（450 文件 ⇒ `load 1 次 / save 3 次`；chunk=2 时
> 注入第 2 块落盘失败 ⇒ 失败块退回原处、成功块没被误退、索引与目录一一对应）。
> 负控 `dev/o3_negctl.py` **6/6**（副本注入：逐条 trash_move / 一次性落盘 /
> 失败块不回滚 / 整批回滚 + 正向对照），工程文件全程只读。
>
> **O13 结论：报告里那条「静默刷新把用户弹回顶部」实测不成立。** 报告推断
> `applyFilter()` 把 `S.shown` 归零、只重画首批 ⇒ scrollHeight 缩小 ⇒ `gw.scrollTop=sy`
> 被浏览器钳到上限。实测（1500 张、scrollTop=59900；360 张、scrollTop=12290，
> 修复前后各跑一遍）**偏移都是 0px**。机制：「清空 → renderMore 画首批 → 回赋 scrollTop」
> 全在**同一个任务**里，浏览器直到任务结束才布局，不存在「高度已变小」的中间态；
> 随后 `renderMore()` 尾巴的 `requestAnimationFrame(renderMore)` 几帧内把批次续满
> （深滚动时哨兵的 `r.top` 是负值，恒满足阈值），高度自己就回来了。
> ⇒ **不修**（不引入分帧补齐那套新状态），改为**看护门禁**
> `tests/silent_refresh_scroll_check.py`（**19 条**，进 `GATES`，约 9s）：A 段钉
> 「sy 在 applyFilter 之前取」「清空与重画之间不许有 await/setTimeout/then」「renderMore
> 仍靠 rAF 续载」，B 段实机验「深滚动刷新后 0px 偏移、S.shown 恢复、换目录回顶部」。
> 负控 `dev/o13_negctl.py` **7/7**：3 例静态内存变异 + 1 例「sy 改成 0 时静态不该红
> （故意如此，只能靠 B2 抓）」+ 运行期把 applyFilter 拆成「先清空、120ms 后再画」
> ⇒ B2 必须红（这是证明 B2 不是「本来就成立」的唯一手段）。
>
> **本轮定向**：`gates_manifest` 10/10（GATES **163** · ALWAYS_QUICK **97**）·
> `static_check` 6/6。**整轮 quick**：**失败 0 / 141 · 23.9 分钟 · 6 项 rc=2 环境缺料**（`v29_e2e` / `v2107_e2e` 缺打包 exe；`copy_prompt` / `prompt_fix` 缺外接图库 G:；`bridge_e2e` / `bridge_live` 未挂 ComfyUI）**· 0 抖动 · 0 超时**。两条新门禁在整轮里分别 **3.8s / 37 条**、**9.9s / 19 条**全过。

> **🔧 V2.13.0 缺陷修复 · 补遗：首屏没就绪时打字会把这次重算整段丢掉（2026-10-28 夜；不改版本号、未重打产物）**
>
> 报告 §11 待办第 3 条，**批 3 收口后唯一还挂着的「已定位未修」**。
>
> **病根不是「一行没防住」，是状态契约缺了一半**：`state.js` 的 `let S = {...}` 里**没有**
> `items` / `dirs` —— 它们要等 `load()` 的 `/api/list` 回来才第一次赋值。于是首屏那段窗口
> （冷启动 + 大盘点目录，实测百余毫秒到数秒）里：`#q.oninput` 防抖 220ms → `applyFilter()`
> → `const src = … : S.items` → `src.filter(...)` ⇒
> `TypeError: Cannot read properties of undefined (reading 'filter') @ filters.js:601`。
> 收藏 / 最近 / 已标记视图更早一步（`S.items.filter(...)`）。
> **后果不是「搜索不好使」那么轻**：这一次重算整段丢掉（`#count` 停旧值、网格不动、控制台一条红字），
> 用户再敲第二个字才恢复；`load()` 的渲染失败回滚也吃同一个亏 —— `snap.items` 是 `undefined`，
> 所谓「已恢复上一个目录」实际恢复成「什么都没有」。
>
> **修法**：S 字面量预置 `items: []` / `dirs: []`（一处，覆盖面最大）。全库核对过**没有一处**
> 靠 `S.items === undefined` 判「尚未加载」（`gallery.js` 是 `S.items && S.items.length`、
> `extras.js` 是 `(S.items||[]).length`、唯一一处三元也按数组语义取 0）⇒ 预置 `[]` 是补契约、
> 不改变任何分支走向。
>
> 门禁 **`tests/preload_interaction_check.py` 17 条 / 5s / 进 `ALWAYS_QUICK`**：
> 导航**前**注入脚本把 `/api/list` 延迟 5s（制造真实未就绪窗口）→ 未就绪时把搜索范围切到
> 「文件名」并真敲一次（走 `nav.js` 的真实入口）→ **包裹 `applyFilter` 数调用次数 + 捕获异常**
> → 关掉延迟自己再发一次 `load('')` 验「慢只是慢」（360 张就位、搜索词仍生效、清空后恢复）。
> 负控 `dev/preload_negctl.py` **7/7**：删 `items: []` ⇒ **只**红 A1 / 删 `dirs: []` ⇒ 只红 A1b /
> S 不再是对象字面量 ⇒ 红 A2 / 运行期 `CMV_PRELOAD_BREAK=1`（`delete S.items`，**= 修复前的真实状态**）
> ⇒ B3e 必须红且报的必须是 `reading 'filter'` / 正向对照 rc=0 / md5 只读。
>
> **这一轮踩到两个新的假绿陷阱**（都已写进记忆）：
> ① 搜索框默认范围是「提示词」，那条路 `if(qmode==="prompt" && q.text){ promptSearch(); return; }`
> 在碰 `S.items` **之前**就 return —— 拿它当复现路径，**修复前也是绿的**；
> ② headless + CDP 下 `window.onerror` / `error` 事件**不一定回调**：靠 `__errs` 判「有没有抛异常」
> 同样假绿，必须改成包裹被测函数、并把「压根没被调用」做成独立判据（B3d）。
>
> 顺手修掉一处**假红**：`h2_ghostctl_check` 用托管 Python 3.13（无 Pillow）跑会 `items=0` 判 FAIL
> （它自己生成 8 张 png 当夹具，`if Image:` 静默跳过 ⇒ 根目录是空的）。改为 `SkipAll` ⇒ **rc=2 环境缺料**
> 并打印「换 `envs/default` 的 python」；用 venv 复跑**全绿 rc=0**。
>
> **本轮定向**：`gates_manifest` 10/10（GATES **164** · ALWAYS_QUICK **98** · RETIRED 22 · 文件 184）·
> `static_check` 6/6 · `p1fix_guards` 47/47 · `filter_chain` 全绿 · `h2_ghostctl` 全绿（venv）。
> **整轮 quick**：**失败 0 / 142 · 24.4 分钟 · 6 项 rc=2 环境缺料 · 0 超时**；1 项抖动
> `p1fix_f2_check`（隔离复跑 rc=0，本机老毛病：整轮前手工跑过多轮 Edge 门禁即诱发）。
> 新门禁在整轮里 **17 条全过（~5s）**。

> **🔧 BUG 修复 · 「这张图的 LoRA 一个都读不出来」（2026-10-29，不改版本号）**
>
> 用户报：桌面那张 Krea2 / ZImage 的图（`2EA72C68….png`）参数、提示词、模型全对，
> **只有 LoRA 一条都没有**（不是「显示为空」，是整块不出现）。
>
> **病根：槽位表被 `JSON.stringify` 进了字符串。** `server.py` 的 `visit_m()` 认三种加载器形态 ——
> ① LoraManager 的 `loras`（list / `{"__value__": […]}`）② rgthree 的 `lora_1..N`（dict）
> ③ 常规 `lora_name` + `strength_model`。这张图用的是 **`VisualLoRALoader`**：它把整张槽位表
> 序列化成一个 STRING widget（`lora_data`，本图 **6767 字符 / 39 个槽位**），API prompt 里拿到的是
> **字符串**、不是数组 ⇒ 三条分支全落空 ⇒ `s["loras"]` 根本不落键。
>
> **修法**（`server.py`，三处小改）：新增 `_lora_entries_from_json()`（认字符串 / 真数组；**必须**顶层
> 是数组且含 `{name:str}` 才算槽位表，解析失败一律 `None`）+ `_entry_strength()`（`strength` /
> `strength_model` / `strengthModel` / `weight` 取第一个有值的）+ `visit_m` 里第四条分支
> （键名须含 `lora`，沿用 `_entry_active` 跳过划掉的槽位）。**输出格式一字未改**（仍是
> `"名字 (强度)"` 的 `list[str]`）⇒ 索引 / 搜索 / 导出 / 前端 `metaLoras` 全部零改动。
>
> 本图实测：**6 条启用**（0.8 / 0.6 / 0.4 / 0.6 / 0.6 / 0.3），**7 条划掉的槽位一条没混进来**。
> 真起服务验 `/api/meta`（不是只调函数）：返回 6 条，与解析层一致。
>
> **`PARSER_VER` 11 → 12**：解析逻辑变了就必须升版，否则已索引过的老图按 `pver` 命中旧缓存，
> **永远**是空 `loras`（只有手动「重建索引」才能纠正）。代价是升级后首次启动重建一次提示词索引
> （后台线程，约 3000 张 / 10 秒），属既有约定行为。
>
> 门禁 **`tests/prompt_visual_lora_check.py` 32 条 / 0.9s / 进 `ALWAYS_QUICK`**：
> A 静态 6（多一条：**`PARSER_VER >= 12`**，防「改了解析却不升版」）· B 构造 12（字符串表 / 真数组 / 强度是字符串 / 缺强度 / 全禁用 / 与 `<lora:…>` 标签合并
> ＋ **四种旧形态不误伤**）· C 归档样图 7（逐条名字与权重、禁用槽位不混入、其余字段不受影响）·
> D 反例 7（坏 JSON / 顶层非数组 / 数组无 `name` / **没接线** / **非 LoRA 节点上的 JSON 文本**）。
> 负控 **`dev/visual_lora_negctl.py` 6/6**：N1 去掉新分支 ⇒ 9 条红 · N2 不判 enabled ⇒ 5 条红 ·
> N3 强度改取 CLIP ⇒ 7 条红 · N4 缺强度补 0 ⇒ B4 红 · N0 正向对照 rc=0 · N9 工程文件 md5 不变。
>
> ⚠️ **负控第一次踩的坑**：`if not _entry_active(e)` + 同一句注释在 LoraManager 分支里**一模一样地
> 出现过**，按那一行做单次替换命中了**前一处**（等于去改旧形态）—— 红的成了 B8，新分支毫发无损。
> 锚点必须带上下一行 `st = _entry_strength(e)`。
>
> ⚠️ **C 段样图缺料不再判 FAIL**：`_artifacts/` 在 `.gitignore` 里，克隆出来没有这张图，清理时也可能被删
> —— 那正是 `prompt_textn_check` 变成「永不通过」的原因。改为打印「未执行的判据」并 **rc=2（环境缺料）**，
> 与 `h2_ghostctl_check` 同一口径。
>
> ⚠️ **顺手堵掉一条「永不通过」的门禁**：`prompt_textn_check` 的两张样图
> （`_artifacts/reports/prompt_missing_20260917/samples`）在 10 月的清理里被删掉了，全盘已无副本，
> 它那条 `chk("样图存在")` 于是**恒红**。按 `h2_ghostctl` 的先例改成 **rc=2 环境缺料**，并把
> 「未执行：块序 / 负向不被污染 / loras 不重复不丢 / 与 prompt_gallery 比对」逐条打印出来 ——
> 常红的门禁最后只会训练人忽略红色；静默跳过的门禁更糟 —— 「说清楚跳了什么」比「假装通过」重要。
>
> **整轮 quick（升 `PARSER_VER` 之前那一版 server.py）**：**失败 0 / 140 · 30.5 分钟**
> · 3 项抖动（`fsx_layout_check` / `h7_count_denom_check` / `bridge_direct_check`，隔离复跑均 rc=0）
> · 2 项 rc=2（缺打包 exe）· 0 超时。唯一 rc=1 的 `pAfix_batch_e`（55/12）隔离复跑 **67/0**，
> 是本机老毛病。新门禁在整轮里 **31 条全过（1.1s）**。升版后又定向复跑 `p1fix_b4` · `p1fix_index` ·
> `idx_building` · `p1fix_parsetpl` · `prompt_xbsampler` · `static_check` · `gates_manifest`：全绿。

> **🔧 BUG 修复 · 同一张图的「出图尺寸」也是空的（2026-10-29，不改版本号）**
>
> LoRA 修完之后对着同一张图复看，**「出图尺寸」一行同样是空白**。两个独立原因叠在一起：
>
> ① **宽高不在 `width`/`height`，而是塞进一个 STRING widget**。这张图用的是
>    `ZImageLatent`，尺寸写成 `resolution` = `"1536x864 ( 16:9 )"`。旧逻辑只认
>    `empty*latent*` 节点上的 width/height ⇒ 一个数都读不到。
> ② **潜变量链上挂了放大节点**。拓扑是 `ZImageLatent → KSamplerAdvanced →
>    LatentUpscaleBy(×1.5) → KSamplerAdvanced → VAEDecode → …`。就算 ① 修好，
>    读到的也只是**放大前**的 1536×864，而 PNG 实际是 **2304×1296**。
>    只显示 1536×864 就是给用户一个错的数。
>
> **修法**（`server.py`）：新增 `_size_from_resolution()`（认 `数字 x 数字` 形状，
> 比例写法 `16:9` 用冒号不会误命中；上限 8192 挡垃圾值）+ `_latent_scale_size()`
> （从潜变量源头沿**下游**累计 `LatentUpscaleBy` / `LatentUpscale` / `ImageScaleBy` /
> `ImageScale`；白名单精确匹配类名，`ImageScaleToTotalPixels` 这类按总像素反推的公式不同，
> 不许混进来；倍率限 `0 < s <= 8`）。
>
> **输出拆两个键，这一点是关键**：
> - `size` = **基础尺寸**（`1536 x 864`）。「应用到工作流」要把它写回 `EmptyLatentImage`
>   的 width/height —— 写成成品尺寸会让出图**再放大一倍**（3456×1944）。
> - `size_out` = **成品尺寸**（`2304 x 1296`），只在真的经过缩放链时出现。
>
> 前端 `renderMeta` 把两者拼成 `出图尺寸  1536 x 864 → 2304 x 1296`（无缩放时与原来一字不差）。
>
> **一个必须往下游走的原因**：采样器的 `latent_image` 指向「喂给它的潜变量」，
> 放大节点在采样器**输出侧**，沿上游回溯永远看不到。而 `ks` 取的是链上第一个采样器 ——
> 这张图恰好是放大后的**第二阶段**（`1023:1016`），下一个工作流可能就是放大前那个，
> 不能靠节点顺序赌。
>
> **不升 `PARSER_VER`**：索引条目的四个键是 `pos / neg / model / loras`，`size` 根本不在
> 索引里（列表视图的「尺寸」列来自 PNG 的 IHDR `dim`）⇒ 没有旧缓存要失效。
>
> 门禁 **`tests/output_size_check.py` 30 条 / 1.0s / 进 `ALWAYS_QUICK`**：
> A 静态 7 · B 构造 12（分辨率四种写法 / ×1.5 / 两段累乘 / 固定宽高 / 像素层放大 /
> `scale_by` 是字符串 / **孤立节点不算** / 倍率 1.0 不出箭头 / 跨采样器也走得到）·
> C 归档样图 4（基础 1536×864、成品 2304×1296、**与 PNG 实际像素相等**、其余参数不受影响）·
> D 反例 7（`auto` / `16:9` / `0x0` / 越界 / 空串 / 非 latent 节点上的 resolution / 倍率 100）。
> 负控 **`dev/output_size_negctl.py` 8/8**：N1 去分辨率分支 ⇒ 6 条红 · N2 去缩放链 ⇒ 8 条红
> （基础尺寸那几条保持绿，证明两件事分得开）· N3 `size` 写成成品 ⇒ A5+C1 红 ·
> N4 白名单混进 ImageScaleToTotalPixels ⇒ A6 红 · N5 去掉倍率上限 ⇒ D7 红 ·
> N6 前端不显示成品 ⇒ A7 红 · N0 正向对照 · N9 md5 只读。
>
> ⚠️ **A7 第一次假绿**：门禁沿用的 `_code_only()` 是 **Python 版**（只剥 `#` 和三引号），
> 拿它剥 JS 等于没剥 —— 而 `viewer.js` 的**注释里**本来就写着 `size_out`，于是「前端没显示
> 成品尺寸」也判 PASS。补 `_js_code_only()`（状态机剥 `//` 与 `/* */`，跳过字符串/模板串）
> 才咬住。这是「注释冒充代码」的又一次复发。
>
> ⚠️ **负控 N3 的两次失败姿势**：第一次 `s["size"] = f"{_out[0]} x {_out[1]}"` —— `_out` 在
> 这行之后才定义，NameError 把整条门禁炸崩（rc=1 但**零条 FAIL**，完全看不出咬到了什么）；
> 第二次只改 `size` 那行，那时 `size_out` 尚未落键，`get` 拿到 None 又回退成基础尺寸，
> C1 照样绿。必须**同时在 `size_out` 落键后覆盖**才真的「写错」。
>
> **实测**：真起服务 `/api/meta` ⇒ `size = 1536 x 864`、`size_out = 2304 x 1296`，
> 与 `meta.IHDR = 2304 x 1296` 一致；LoRA 六条、模型、步数均不受影响。
> 解析开销：`parse_comfy_prompt` 0.162 ms/次（23 节点），其中缩放链 0.014 ms —— 索引
> 3000 张合计约 +0.04 秒，可忽略。
>
> **整轮 quick**：**失败 0 / 140 · 26.4 分钟**（3 项首轮红但隔离复跑全绿 —— 原因是全程我用脚本
> 改 `server.py` 时漏了 `newline="\n"`，Windows 下把整份文件写成了 **CRLF**（12770 处），
> 撞上「server.py 必须纯 LF」的 A0 判据；发现后立刻二进制 `replace(b"\r\n", b"\n")` 修回，
> 隔离复跑即 63/76/99 全绿）· 2 项 rc=2（缺打包 exe）· 0 超时。
> 新门禁整轮内 **30 条全过（0.9s）**。实机 CDP 验证：面板显示 `1536 x 864 → 2304 x 1296`，
> 总览「尺寸」= IHDR `2304 x 1296`，LoRA 六行。



> **🧪 测试体系 · 门禁黑户清理（2026-10-26，不改版本号、不影响功能）** ——
> 梳理剩余工作时发现：`tests/` 下 173 个 `*_check.py`，而回归注册表只登记了 126 个，
> **49 个门禁从未在任何档位跑过**。逐个串行实跑（8.4 分钟、端口泄漏 0）后二分处理：
>
> · **28 个补登记**（全部同时进 `ALWAYS_QUICK`，否则日常跑 quick 等于没跑）；
> · **21 个退役**（8 个旧版网页版 exe 端到端 + 10 个一次性壳差异反证 + 3 个判据绑死旧实现/一次性），
>   退役理由逐条写进 `RETIRED_GATES`，文件保留留档。
>
> 修掉的**真问题**（都不是功能 bug，而是「保险没出勤」）：
> ① `pAfix_batch_b` 把 node 路径写死成 `22.22.2-3`（本机已 `-6`）⇒ 3 条断言**静默 SKIP**，
>    改走统一的 `tests/_paths.node_exe()` 后 **84 → 99 条全跑、SKIP 归零**；
> ② `p0afix_20261016` 自己的 `bad()` 两参却被三参调用 ⇒ **长期崩在 C0 段**，C 段断言没人跑过；
> ③ `perf_budget` 数定时器时不剥注释，把注释里那句 `setInterval(...)` 当成第 8 个（假红）；
> ④ `batchac_ui_perf` 的 A-U1 正是「卡片不许加静止投影」的反向锁 —— 它在 `tokens.css` 注释里被引用，却从未执行。
>
> 另新增闸 `gates_manifest_20261026_check`（10 条）：每个 `*_check.py` 必须在 `GATES` 或
> `RETIRED_GATES` 里，退役理由不得敷衍，影响面规则不许引用退役名，并带规模锁与「判定函数空转」自检
> （负控 11 例全部恰好翻红 + 复绿）。回归实测量 126 → **155 门**，`ALWAYS_QUICK` 63 → **92**。
> 新增 29 门跑真实回归器 **失败 0 / 29**；收尾的整轮 quick（131 门）干净实测
> **失败 0 / 131、26.6 分钟、4 门 rc=2 环境缺料**（原「quick 约 33 分钟」是 63 门时代的估算）。
>
> 收尾的整轮 quick 回归又抓出一处**判据空转**（在已补登记的门禁里）：`pAfix_e6_check` 的
> A39~A52 拿 `has_code`/`has_str` 去扫**Python** 源码，而这两个函数内部是 `in_comment_js`
> （只认 `//` 与 `/* */`）。驱动器注释里那句 `tests/*_check.py` 带了个没有配对的 `/*`
> ⇒ 该字节之后的一切都被当成注释，**九条判据集体假红、一条反证假绿**。改成
> `strip_comments_py` + `has_code_py` 后 50 PASS + 9 FAIL → **59 PASS**；A44 顺带补上
> 「主循环片段取到了」的前件，空片段不再冒充通过。写负控时又发现 A47 只判「存在性」——
> 驱动器写 `regress_summary.txt` 那行的 `if rc == -9 else ""` 也能满足它，于是**真分支被删掉
> 它也绿**；改成「必须是分支头 + 分支体内含 `bad += 1`」。负控 5 例全部恰好翻红
> （`dev/e6_pycomment_20261026_negctl.py`），还原后 md5 一致、复绿 59/0。
> 同类的哑雷在 `pAfix_e5` / `pAfix_e7` 里仍在（扫 `server.py`，游离 `/*` 在 9852 行，
> 被判代码全在其前 ⇒ 当前零假绿风险），已记在盘点报告 §7.1。

> **🟢 V2.12.9 观感改版 · 批 1：卡片层 / 文件名动时显形 / 位置刻度（2026-10-23，**已随 V2.13.0 发版**）** ——
> 方案 `_artifacts/reports/UI改版方案-20261023.md` 的第一批施工，四件事：
>
> **1）卡片层**：圆角从共用 `--r-lg(12px)` 改为卡片专用的 `--card-r = 10px×--fsx`；
> 描边从 `transparent` 改为 `1px solid var(--card-line)`（深色 `#232733` 压 `--bg` 的对比度 **1.154**、
> 亮色 `#E6EAF2`），落在「看得出棱角、不成一个框」的区间；悬停仍是 `--sh-2` + 抬升 2px。
> **静止投影 `--sh-1` 第三次被否**（2026-10-06 一次、本轮一次）：卡片满屏时 100 个 8px 模糊的
> 阴影层要合成，收益只是一层几乎看不见的浮起感 —— `--sh-1` 注释里已把这条结论钉住，
> 门禁 A4 用**反向断言**（`.card` 必须仍是 `--sh-0`）防止它被谁「顺手加回来」。
>
> **2）文件名改成「动时显形」**：默认隐藏（`opacity:0`），四个条件显形 ——
> **滚动中 / 悬停 / 键盘聚焦 / 设置里开了「常显」**。这不是为了好看：拖滚动条翻页时指针在滚动条上，
> `:hover` 永远不触发，而落点那屏缩略图还没加载 ⇒ 文件名是唯一可读信息。
> 出现是**瞬时**的（`transition:none`），消失是 140ms 淡出 —— 反过来会让人「刚滚到就看着它慢慢浮出来」。
> 底色走 `--cap-veil`（`rgba(--ovl-rgb, .62)` + 上下渐变），高 `24px×--fsx`，
> 标签行（`.crdtags`）整体上移到文件名条之上，两者不再互压。
> ⚠️ 判据不能用「位移 > N px」：第一版按位移判，冒烟实测「滚动中 `capOp=0`」——
> 页面加载后第一个 `scroll` 事件只用来取基准、不算位移 ⇒ 本场第一次滚动不显形。
> 改成**时间窗**：程序化滚动（切目录回顶 / 翻页 / 时间轴跳转 / 回顶 / 找回当前）前先
> `mvScrollProg(hold)` 开一个静默窗口，窗口内一律不显形，窗口外一律显形，不需要任何位移门槛。
>
> **3）右下角位置刻度 `#posHud`**：滚动超过 8px 才出现，显示「第 N / 共 M」+ 百分比；
> 静止 1.2s 后收成只剩百分比（位置还得知道，但不必一直占一整行字宽）。
> 序号**不能用 `S.view` 的下标** —— 时间轴视图里有 `TL_SYNTH` 合成组头，会把「第 N 张」算错；
> 改为 `_mediaSeq()` 现算一张媒体序号表（跳过合成项）写进 `dataset.ix`，
> 找「首个可见卡」用二分（`offsetTop` 单调），不逐张读 `rect`、不用 `elementFromPoint`。
> 窄窗（实测 ≤560px）下底部居中的 toast 会横向压到刻度区 ⇒ 按**真实矩形**判断是否相交，
> 相交才用 `transform` 把刻度抬起（不写 `bottom` —— 布局属性过渡每帧重排）。
>
> **4）外观页两个独立开关**：「常显文件名」「滚动时显示」，各自存 `mv.cardinfo` / `mv.cardinfoscroll`；
> 常显打开时第二个按钮置灰（只置灰、不改存储值），关掉常显后回到原来的选择。
>
> 门禁 `ui_polish_20261023_check` **21/21**（A1~A12 静态 + B1~B7 实机 + C1/C2）；
> 其中 **C2 是「门禁在验哪份代码」的自检**：用 FNV-32 指纹比对「浏览器 `fetch` 到的字节」与
> 「磁盘上的字节」。首版这条报了同长不同指纹的假红 —— 真因是 JS 里 `h*0x01000193` 溢出 2⁵³ 丢精度，
> 换成按字节 + `Math.imul` 后才对。这条自检的价值在于：浏览器若静默拿了旧 CSS/JS，
> B 段会整片假绿，注入式负控就会「时好时坏」（本轮实际踩到）。
> 负控 **10/10 全咬住 + 复绿**（N10 = 只写 `--hud-lift` 却不让 CSS 消费它）。
> 多视口实测 **30/30**（1280×720 / 1440×900 / 1920×1080 / 2560×1440 / 3840×2160 × 字号 100/125/150% × 深/亮）：
> 圆角 10/12.5/15px、文件名条 24/30/36px、刻度高 24/30/36px 全部随字号线性；无横向溢出；
> 刻度不出视口、不与回顶按钮相撞。

> **🔵 V2.12.9 体验修复·三次优化：左侧栏收放「太生硬」（2026-10-21，**已随 V2.13.0 发版**）** ——
> 用户实测 test11 后反馈「动画太生硬了，丝滑一点」。上一版（🟡 段）为了消掉逐帧重排，
> 把主区宽度的提交留到了动画**结束**那一帧 —— 实测**主区宽度单帧跳 260px**（1138→1398），
> 侧栏滑完画面才「啪」地变宽，这就是生硬感的来源（帧率其实是 6.3ms p95 / 160fps，一点都不卡）。
>
> 先排除了「逐帧过渡 + 各种降本」这条路：对逐帧 `margin-left` 分别加
> 卡片 `contain:layout style paint`、容器 `contain`、`content-visibility:auto`、锁死列数，
> 四种组合的布局耗时仍是 **50~57ms**、帧 p95 **18.7ms**（`contain` / 锁列数完全无效，
> `cv-auto` 只把 p95 压到 12.5 还带来内容高度漂移）⇒ 逐帧布局无法既平滑又快。
>
> 最终修法 = **布局一次到位 + 卡片 FLIP**：
> 1. 点击当帧就提交 `collapsed`（一次重排），主区宽度立刻到位；
> 2. 侧栏/把手用 Web Animations 从「当前视觉位置」补偿滑到终态（起点取 `rect`，支持动画中途反向续接）；
> 3. 网格里的卡片同时做 FLIP（Web Animations）：先**读完所有新位置**，再统一建动画
>    —— 顺序反了会变成「一边 animate 一边读 rect」，每张卡都重新布局一次
>    （实测 85 次布局 / 27.8ms、CPU×4 下 **362ms 长帧**；两阶段后降到 12.7ms / 150ms）；
> 4. 只对可见区卡片补间，数量按「可见行列 + 一行缓冲」自适应（4K 下写死数字会让屏幕内的卡瞬移）；
> 5. 滚动、中途反向、缩到窄屏都会 `cancel()` 收掉补间，避免卡片被定格在旧位置。
>
> 实测（1440×900 · 10841 项 · 100 张卡）：布局 **12.7ms**、帧 max **12.6ms**（< 16.7ms 一帧预算）、
> p95 **6.4ms**、**158fps**、longtask 0；动画中途第 6 张卡 x = 276 → **843** → 1194（连续补间，不是瞬移）。
> CPU×4 节流下帧 max 150ms（点击那一帧建 24 个动画的一次性成本），之后仍是满帧。
> 门禁 `sidebar_fold_20261020_check` 改装为 **22/22**（新增 C3「中途有动画在跑 + 第 6 张卡在两端之间」
> —— 这是「生硬 vs 丝滑」的唯一行为分界；A3 反向判据钉住旧机制不得回潮），
> 负控 **9/9 全咬住**（N9 摘掉 `_navFlip` 时只有 C3 变红）；多视口 7/7 + 窄屏 4/4。

> **🟡 V2.12.9 体验修复：左侧栏收放的顿挫感（2026-10-20，**已随 V2.13.0 发版**）** ——
> 用户反馈「左侧栏的收放还是有点顿挫感」（09-17 已把 `width→0` 改成 `margin-left`，仍有残余）。
> 逐帧实测定位到根因：**`margin-left` 仍是布局属性**，280ms 的过渡被拆成 17 帧，每帧都要
> 重新分配 `#main` 的 flex 空间 ⇒ `#content` 每帧变宽 15px ⇒ `#grid` 的
> `repeat(auto-fill,minmax(min(var(--card-min),100%),1fr))` 每帧重解析 ⇒ **列数在动画中途 5→6 跳变**
> ⇒ 100 张卡片整屏重排，连带卡片里依赖宽度的 `calc/clamp/min()` 全量 recalc style。
> 实测（1440×900 · 真实库 10841 项 · 网格已渲染 100 张）：**17~18 次布局 / 50.5~54.0ms 累积 /
> 帧 p95 18.7ms / fps 128**。所以主观上是「顿挫」而不是「卡死」——帧率只是掉了三成，
> 真正的刺点是**列数中途硬切一次**，整屏卡片横向挪位。
> **修法：把一次过渡拆成「动画期」与「提交」两段。** 动画期只改 `transform`
> （合成层，主区宽度一个像素都不动 ⇒ 零布局），`transitionend`（按生效时长，减弱动效下自动缩短）
> 之后在同一帧把 `transform(-w)` 换成 `margin-left(-w)` —— 视觉位置完全不变，网格只重排这一次。
> 展开方向是镜像的：先提交布局（主区变窄一次），再用 transform 把视觉钉在屏外滑入。
> 稳态位移仍用 `margin-left`，**不复用 transform**：常态下 `#left` 一旦带 transform 就成为包含块，
> 内部 sticky 头部与任何 fixed 浮层的定位基准都会变，那类副作用只在 280ms 动画期内可接受。
> 顺带两处：① 折叠把手也从 `left` 过渡改成 `transform`（它是当时唯一残留的布局来源，
> 独占 46 次布局）；② 收起态的左边线从 `border-left` 换成 `inset` 阴影（border 会让按钮宽度 +1px，
> 收起那一帧按钮自身抖一下）。
> **实测（同机同次运行对照）**：布局 **50.5ms → 9.7ms**（收起）/ **2.7ms**（展开），
> 帧 p95 **18.7 → 6.4ms**，fps **128 → 159**，longtask **0**；终态（主区宽 1138→1398、列数 5→6、
> 内容高 4633→4023、卡片 100→100）与旧实现**逐项一致**，没有任何行为变化。
> 多视口实测 7/7（1280×720 / 1366×768 / 1920×1080 / 2560×1440 / 3840×2160 / 1024×768 / 901×800）
> ＋ 窄屏抽屉 4/4（900 / 860 / 768 / 480）。
> 门禁 `tests/sidebar_fold_20261020_check.py` **19/19**（CSS 静态 8 + JS 静态 5 + CDP 动态 5 + 防漂移 1），
> 其中 C2「动画中途 `#content` 宽度一点都不能变」是本次修复的核心契约 —— 它断的是**行为**，
> 因为把实现退回 margin-left 过渡时 CSS 结构可以长得一模一样。负控 `dev/sidebar_fold_20261020_negctl.py`
> **5/5 全咬住**（含 N3「动画一开始就写 collapsed」——CSS 一字未改，只有 C2 能抓）。
> 已登记 `GATES` / `ALWAYS_QUICK` / `AFFECT_RULES`（`frontend/js/settings.js` 与 `frontend/css/*.css` 两处）。

> **🔴 V2.12.9 用户报障修复·其二：双击后仍要两分钟（端口探测阻塞，2026-10-20，**已随 V2.13.0 发版**）** ——
> test9 装好再测，用户反馈「打开到显示图片还是两分钟」。这次不再猜，往壳里加了**分阶段启动计时**
> （`[boot] +Nms` 写入 `shell.log`），一次真实启动就把账算清了：
> ```
> [boot] +0ms      main 进入
> [boot] +1126ms   端口选定 8765
> [boot] +101195ms ensure_backend: 开始读已部署后端   ← 100 秒全卡在这中间
> [boot] +110380ms 后端就绪
> ```
> 那 100 秒花在**两个「按端口扫一遍」的探测**上：
> ① 壳 `find_other_cmv()` 对 8765 起 49 个端口逐个 `TcpStream::connect()`——**没有超时**。
>   本机安全软件（腾讯电脑管家实时防护）会丢弃未知端口的 SYN，每个空端口要等一个 SYN 重传周期
>   （实测约 2 秒）⇒ 49 × 2 ≈ **100 秒**；② 后端 `_probe_own_instance()` 对 11 个端口逐个
>   `create_connection(timeout=0.4)` ⇒ 再白等 **4.4 秒**。
> **修法**：先做**本地 bind 试探**（微秒级、不发任何包）判「这端口有没有人监听」，只有被占的
> 端口才值得连过去问身份；壳的 connect 一律换成 `connect_timeout(150ms)`，后端的 connect/读超时
> 收到 0.2s / 0.5s。行为不变（真有 CMV 时仍能认出，D3 有反证）。
> **实测：双击到后端就绪 111s → 5.6s**（首次换版多约 2.6s 用于重写 45MB 后端）。
> 门禁 `tests/startup_probe_20261020_check.py` **12/12**（静态 6 + 动态 5 + 反证 1）＋
> 负控 `dev/startup_probe_negctl.py` **4/4 全咬住**（含「恢复逐个 connect 空端口」⇒ D2 立刻超时翻红），
> 已登记 `GATES` / `ALWAYS_QUICK` / `AFFECT_RULES`（server.py 与 tauri-app/src-tauri/ 都带）。

> **🔴 V2.12.9 用户报障修复：桌面版启动特别缓慢（日志回声环，2026-10-20，**已随 V2.13.0 发版**）** ——
> 用户试用 test8 反馈「启动特别缓慢」。排查定位到**回声环**：无控制台的打包 exe 里 `sys.stdout` 是 `None`，
> `init_logging()` 会装一个 stdout 兜底类，而它把每一行写回 `log()`；`log()` 又把这行投进 stdout 队列，
> 泵线程 `print()` 再写回兜底类 ⇒ **每一条日志自我放大一次，永不停止**。
> 实测（修复前，3 秒）：**CPU 68%**、**写盘 888 KB / 296 KB每秒**、单行复读出 **1415 个时间戳**；
> 真实现场一次启动就写出 **2.1 MB** 轮转日志。它是 **test8 独有的回归** —— stdout 泵与兜底类来自
> 第 23 级 B8-P2-8（2026-10-18），晚于 test7（10-10）的构建，所以 test7 没有、test8 首发。
> **修法三处叠加**（任一处都能单独掐断，叠加是纵深）：① 兜底类**不再调 `log()`**，直接追加日志文件；
> ② `log()` 加**重入闸**（正在送往 stdout 的线程不再回流）；③ 无控制台时 `_log_stdout` **不再排队**
> （没有真控制台可打）。抽 `_append_log_file()` 作单一写入口，2MB 轮转逻辑随之搬家、行为不变。
> 修复后实测：一次 `log()` = **1 行 180 B**，静置无放大，第三方 `print` 原样落盘一份。
> 门禁 `tests/logecho_20261020_check.py` **10/10**（静态 5 + 动态 5，子进程隔离 `LOCALAPPDATA`）＋
> 负控 `dev/logecho_negctl.py` **4/4 全咬住**（含「完整回到修复前」⇒ D1/D2/D3 全红），已登记进
> `GATES` / `ALWAYS_QUICK`。已随 test9 打包；**与下一条「端口探测阻塞」合并修好后，以 test10 为准**。

---

> **⭐ V2.12.9 测试版桌面 exe「12 号」已产出**（2026-10-21，含左侧栏收放「丝滑化」）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test12.exe`（**53,330,944 B**，md5 `115e205aa404007a462a00656eaf3e25`）。**测试构建，非正式发版**——  
> 内容 = test11 全部改动 + **左侧栏收放三次优化**（上方 🔵 段：布局当帧到位 + 卡片 FLIP 补间）。  
> 本次仍只改 `frontend/` 静态资源 —— 前端在包里**有两份副本**（spec `datas` → sidecar 运行期提供；
> `tauri.conf.json` 的 `frontendDist` → 壳启动页编译期嵌入）⇒ sidecar 重打 + Rust 壳重编，两步都不能省。  
> 内嵌 sidecar 45,373,248 B / md5 `1209e4a167183f7f175cff6c3c397494`；桌面壳 53,330,944 B。  
> **交付前三段取证全绿**（`dev/pack_v2129_test12_desktop.py`，rc=0）：① 四格反证 PASS（差异 @264，新窗口只在新壳、旧窗口只在旧壳）；  
> ② 运行期锚点 **9/9** —— 起新 sidecar 后从 HTTP 拉 `/css/layout.css`、`/js/settings.js`、`/css/responsive.css` 逐条验：
> `side-anim` 只挂 `will-change`、**`side-shut` / `side-from` 已绝迹**（反向锚点，防旧机制回潮）、`margin-left` 过渡消失、
> `navFold` + `_navFlip` + `_navStop` 在位、`collapsed` 全文件唯一写点且**提交位置早于补间**、
> `_navFlip` 是两阶段（`moves.push` 早于 `.animate`）、窄屏 `#leftTgl` 仍 `transform:none`；  
> ③ 时间线 —— 晚于新壳的源文件：**无**。版本号六处维持 **2.12.9**。  
> ⚠️ **启动前先彻底退出旧版**（窗口与托盘都要退），否则壳部署会失败「拒绝访问」，跑的还是旧后端，看起来像没修好。  
> 备份（test11 的壳与 sidecar）：`backup\desktop-v2129-test12-pre-20261021\`。

---

> **⭐ V2.12.9 测试版桌面 exe「11 号」已产出**（2026-10-20，含左侧栏收放优化）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test11.exe`（**53,330,432 B**，md5 `5b9e9811efc24916c864d85e5082e103`）。**测试构建，非正式发版**——  
> 内容 = test10 全部改动 + **左侧栏收放二次优化**（上方 🟡 段）。本次改的是 `frontend/` 静态资源 ——
> 前端在包里**有两份副本**：PyInstaller spec 的 `datas` 打进 sidecar（运行期页面就是它通过 HTTP 提供的），
> `tauri.conf.json` 的 `frontendDist` 另有一份在编译期嵌进壳（只用于启动页）。所以 sidecar 必须重打，
> 而 sidecar 变了 ⇒ Rust 壳也必须跟着重编（编译期嵌入）。  
> 内嵌 sidecar 45,372,772 B / md5 `15faaaee6273dedbc3d6d4d399967e33`；桌面壳 53,330,432 B。  
> **交付前三段取证全绿**（`dev/pack_v2129_test11_desktop.py`）：① 四格反证 PASS（差异 @264，新窗口只在新壳、旧窗口只在旧壳）；  
> ② 运行期锚点 **8/8** —— 起新 sidecar 后直接从 HTTP 拉 `/css/layout.css` 与 `/js/settings.js` 验内容：
> `.side-anim` / `.side-anim.side-shut` 在包里、`margin-left` 过渡已消失、`navFold`+`_navCommit` 在位、
> `collapsed` 全文件只有 **1 个写入点**（= 只在提交函数里）、窄屏 `#leftTgl` 已 `transform:none`；  
> ③ 时间线 —— 晚于新壳的源文件：**无**。版本号六处维持 **2.12.9**。  
> ⚠️ **启动前先彻底退出旧版后端**，否则壳部署会失败「拒绝访问」（跑的还是旧后端，看起来像没修好）。  
> 备份（test10 的壳与 sidecar）：`backup\desktop-v2129-test11-pre-20261020\`。

---

> **⭐ V2.12.9 测试版桌面 exe「10 号」已产出**（2026-10-20，启动两项修复合并）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test10.exe`（**53,327,872 B**，md5 `120f4976c4dfb50ca5d44b894e615fe4`）。**测试构建，非正式发版**——  
> 内容 = test9 全部改动 + **端口探测阻塞修复**（上方 🔴 其二段）。**这是用户可直接实测「两分钟是否消失」的包**：  
> 实测同一台机器同一份数据：`[boot]` 双击 → 后端就绪 **111 秒 → 5.6 秒**（首次换版约 8 秒，多出的是重写 45MB 后端）。  
> 内嵌 sidecar 45,369,865 B / md5 `8d782cf284e31717f8b09de911d44e66`；桌面壳 53,327,872 B（`cargo build --release` 2m28s）。  
> **交付前三段取证全绿**（`dev/pack_v2129_test10_verify.py`）：① 新 sidecar 完整嵌入新壳、旧壳不含（内嵌一致性 PASS）；  
> ② 运行期锚点 **8/8**（版本 2.12.9 · 冷启 4.5s · 跨站 403/同源 200 · NSFW 字段 · cache_clear `failed` · tags `paths`）；③ 时间线 —— 晚于新壳的源文件：**无**。  
> 版本号六处维持 **2.12.9**。⚠️ **启动前先彻底退出旧版后端**，否则壳部署会失败「拒绝访问」（`shell.log` 有记录）。  
> 备份（test9 之前的壳与 sidecar）：`backup\desktop-v2129-test9-pre-20261020\`；本轮探针 exe 移 `backup\probe_exes_20261020\`。

---

> **⭐ V2.12.9 测试版桌面 exe「9 号」已产出**（2026-10-20，用户确认重打）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test9.exe`（**53,319,168 B**，md5 `28d948dc632ca3d12fe1ebb2c9f3ff2f`）。**测试构建，非正式发版**——  
> 内容 = **test8 全部改动 + 日志回声环修复**（上方 🔴 段），即用户可实测「启动特别缓慢」是否消失的首个包。  
> 内嵌 sidecar 45,368,917 → **45,366,627 B**（-2,290），md5 `609b3591d189…` → **`50ba224cbeb543444ccf56c02562e386`**；  
> 桌面壳 53,321,728 → 53,319,168 B；`cargo clean -p` + `cargo build --release`（2m24s）。  
> **交付前三步取证全绿**（`dev/pack_v2129_test9_verify.py`）：① 四格反证 PASS（差异 @264，新窗口@新壳命中 / 旧窗口零命中，双向）；  
> ② 运行期锚点 **7/7**（同 test8 五项）；③ 时间线自检 —— 晚于新壳的源文件：无。  
> 版本号六处维持 **2.12.9**。⚠️ **启动前先彻底退出旧版后端**（否则壳部署失败「拒绝访问」）；旧 test8 产物已备份  
> `backup\desktop-v2129-test9-pre-20261020\`。

---

> **⭐ V2.12.9 测试版桌面 exe「8 号」已产出**（2026-10-20，用户令「**打包 test8 我先试试**」）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test8.exe`（**53,321,728 B**，md5 `72a1ac254857cea94dbd8c5ebc220fa5`）。**测试构建，非正式发版**——  
> 距上一个试用包 **test7（10-10 07:55）** 已过 10 天，期间落地&#x7684;**第 8~28 级共 21 批审计修复**（P0 **18/18** · P1 **70/70** ·  
> P2 **129/129**，raw 逐条编号）全部只改了源码、一直没进包。**test8 = 这 21 批的第一次合入**：  
> 跨进程数据锁（收藏/标签并发不再丢更新，拿不到锁明确 409）· 索引判重改纳秒戳（同秒同尺寸覆盖不再留旧提示词）·  
> 回收站清理的「缺时间戳=永不过期」与坏条目守卫 · 前端全站 `unhandledrejection` 出口 + `savePref()` 统一 localStorage 写入口 ·  
> 骨架兜底改每卡计时 · 批量操作单飞（导出/贴标签/清除缓存不再连点重复发请求）· 窄屏批量条折行 ·  
> toast 栈高度上限 · 换目录失败渲染失败态而非留旧内容。  
> 壳内 sidecar 45,266,478 → **45,368,917 B**（+102,439）；桌面壳 53,422,080 → **53,321,728 B**（-100,352；Rust 侧未改，  
> 差异来自嵌入侧载与对齐）；`cargo clean -p` + `cargo build --release` **0 warning**（1m16s）。  
> **交付前三步取证全绿**（`dev/pack_v2129_test8_verify.py`）：  
> ① 四格反证 PASS —— 首个差异偏移 @264，新窗口@新壳 `5970287` / 旧窗口@新壳 `-1` / 旧窗口@旧壳 `6136585` / 新窗口@旧壳 `-1`；  
> ② 运行期锚点 **7/7** —— `/api/info` 版本 2.12.9 · 跨站 `GET /api/browse` **403** 而同源 **200**（既有守卫未回退）·  
>    `/api/nsfw/status` 带 `requested_model`/`model_fallback`（第 25 级）· `/api/cache_clear` 带 `failed`（第 27 级）·  
>    `POST /api/tags op=add_many` 回真实成功路径 `paths`（第 28 级）；  
> ③ 时间线自检 —— 晚于新壳的源文件：**无**。  
> 版本号六处维持 **2.12.9**（测试构建不升版号）。本包**不是正式发版** ——
>
> **文档同步（2026-10-20，随 test8 一并做）**：`dist\ComfyMediaViewer V2.12.9使用说明.docx` 由
> `build_manual.py` 从 `doc/使用说明.md` **整体重生成**（旧 V2.12.7 docx 移 `backup\`）；`doc/README.md`
> 版本表 V2.12.9 行补第 24~28 级收口；`doc/使用说明.md` 本版亮点追加 ⑮~㉑（用户可感知部分）、历史摘要、
> `PARSER_VER` 11；`ComfyMediaViewer V2.12.9 介绍.html` hero 段补 10-20 收口与 test8；审计报告新增 §37.7。
> **仍未做**：源码 zip 过期，正式发版时重打并复跑 `tests/v2109_src_verify.py` 逐项 md5。
> ⚠️ **test8 本身带着上面那条「日志回声环」缺陷**（修复在 test8 之后，只进了源码）；
> 另注意：**启动新试用包前必须先彻底退出旧版后端**，否则壳会因「无法替换旧版后端（拒绝访问）」部署失败。

> **⭐ V2.12.8 测试版桌面 exe 已产出**（2026-09-28，用户令「做个 2.10.8 的测试版桌面 exe」→ 经确认版本号顺延为 **V2.12.8**）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.8-test.exe`（**53,345,792 B**，L1-2 补刀后重打）。**测试构建，非正式发版**——  
> 含下方 L1 / L2 / L3 / 启动动画优化四批源码改动，桌面门禁 `tests/v2128_desktop_check.py` **46/46**  
> （四格反证 + 版本 + L1/G3 锚点 + L2 千问样图 HTTP 全链路 + solo 415 反证）。正式发版时再做全套文档同步与存量收口。

> **⭐ V2.12.9 测试版桌面 exe（1 号 · 未分发）**（2026-10-06，用户令「打包 2.12.9 测试版桌面端」）：  
> 壳**已编译成功**（`53,360,640 B`，md5 `19b862901e5fad1d1119b3ef72d1812f`），但打包脚本第 5 步  
> （复制到 `dist-desktop\`）**从未执行** ⇒ `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test.exe`  
> **实际并不存在**，该版**从未分发**（2026-10-07 复核时发现，本段口径据此订正）。产物留档：  
> `backup\desktop-v2129-test2-pre-20261007\shell-v2129-test1-notshipped.exe` ＋ 同目录 `sidecar-v2129-test1.exe`。  
> **测试构建，非正式发版**——  
> 在 V2.12.8-test 基础上，新增下方**三批**源码改动：① **正向提示词读成「别的图」修复**（KJNodes `string` 字段候选 + LoRA 触发词）、  
> ② **批次 E-P5 静态资源条件请求**（`/css/ /js/ /assets/ /bridge/` 由 `no-store` 改 `no-cache` + ETag，实测静态资源传输 **714,485 → 7,723 B，降 98.9%**）、  
> ③ **体验批次 B+D**（图标收官 + 维护债清账）。  
> 桌面门禁 `tests/v2129_desktop_check.py` **68/68**（四格反证 + 版本 + 历代锚点 + **本版新区分点：P5 静态资源 ETag/304 全链路 + Krea2 两张样图提示词 HTTP 全链路** + solo 415 反证）；  
> 壳内 sidecar 45,195,923 → **45,207,938 B**（+12,015），`cargo build --release` 0 warning。  
> 版本号六处同步为 **2.12.9**（`server.py APP_VERSION` + 头部注释 / `frontend/index.html`×3 / `Cargo.toml` / `tauri.conf.json`，另 `Cargo.lock`）。  
> 正式发版时再做全套文档同步与存量收口。

> **⭐ V2.12.9 测试版桌面 exe「2 号」已产出**（2026-10-07，用户令「先出一个 2.12.9 的 2 号测试版」；  
> 「2 号」即相对上方 1 号而言 —— 1 号只编未落盘）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test2.exe`（**53,368,320 B**，md5 `162745b3c6b4b0897f56b2ecab16bdb4`）。**测试构建，非正式发版**——  
> 把 1 号编译之后才落地的**批次 H 的 H1 + H2** 打进包：① **H1**「工作流类型」→**「生成参数」**＋四个 `.subh` 子标题；  
> ② **H2 幽灵控件清零** —— 删除 `#filter` / `#favcat` 两个纯幽灵 select，筛选状态迁入 `S.filters` 状态对象，  
> 新增 `syncFiltersUI()` ＋ 4 个 setter 作唯一写入入口（`#wfClass` / `#markState` 保留为只读视图）。  
> 壳内 sidecar 45,207,938 → **45,215,685 B**（+7,747）；`cargo build --release` **0 warning**；  
> 差异窗口四格反证 PASS（首个差异偏移 @264，新窗口@新壳 `6134217` / 旧窗口@新壳 `-1`）。  
> 桌面门禁 `tests/v2129_desktop_check.py` **71/71**（原 **68** ＋ **新增 3 条「壳内前端含 H1/H2」锚点**：  
> `filters.js` 含 `syncFiltersUI` / `S.filters`，`index.html` 剥注释后只剩「生成参数」而无旧名）；  
> 新锚点已做**判据自检** —— 拿 V2.12.8 旧后端跑同样 HTTP 读取，3 条**全落空** ⇒ 有区分力、非恒真  
> （`dev/_h2_in_shell_selfcheck.py`）。  
> 版本号六处维持 **2.12.9**（测试构建不升版号）。正式发版时再做全套文档同步与存量收口。

> **⭐ V2.12.9 测试版桌面 exe「3 号」已产出**（2026-10-07，用户令「**打包 2.12.9 测试 3**」）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test3.exe`（**53,368,832 B**，md5 `11b5b64c905e818661eea0dc3d07a1e3`）。**测试构建，非正式发版**——  
> 把 2 号之后落地&#x7684;**「设置页文案清理」**（见下方同名段落：说明段 11 条 798 字 → 8 条 364 字，开发口径关键词命中 12 → 1）  
> 打进包。2 号已含批次 H 的 **H1 + H2**，故 3 号 = **H1 + H2 + 设置页文案清理** 三批齐备。  
> 壳内 sidecar 45,215,685 → **45,216,173 B**（+488）；桌面壳 53,368,320 → **53,368,832 B**（+512）；  
> `cargo build --release` **0 warning**（2m41s）；差异窗口四格反证 PASS（首个差异偏移 @264，  
> 新窗口@新壳 `6134217` / 旧窗口@新壳 `-1` / 旧窗口@旧壳 `6134217` / 新窗口@旧壳 `-1`）。  
> 桌面门禁 `tests/v2129_desktop_check.py` **75/75** = 原 **71**（含 2 号新增的 3 条 H1/H2 锚点）  
> ＋ **本次新增 4 条「壳内前端含文案清理」锚点**：`settings.js` 已无 `setScanSig`/`setScanCache`、  
> 数据目录说明已收敛为一行状态、`index.html` 剥注释后已无「扫描缓存」块与内部实现名 `Pillow`、关于页已改「图片处理引擎」。  
> 新锚点已做**判据自检** —— 拿 **2 号的 sidecar**（含 H1/H2、未含文案清理）跑同样 HTTP 读取，  
> 4 条**全落空**且 H1/H2 对照锚点仍命中 ⇒ 有区分力、非恒真（`dev/_c3_in_shell_selfcheck.py`）。  
> 版本号六处维持 **2.12.9**（测试构建不升版号）。正式发版时再做全套文档同步与存量收口。

> **⭐ V2.12.9 测试版桌面 exe「4 号」已产出**（2026-10-07，用户令「**打包 2.12.9 测试版4**」）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test4.exe`（**53,371,904 B**，md5 `de70b01188fda7241c91ce712732207b`）。**测试构建，非正式发版**——  
> 把 3 号之后落地&#x7684;**「左栏位置区去重（A 方案）+ 搜索默认改『提示词』」**（见下方同名段落）打进包，  
> 并顺带修掉 `nav.js` 里切搜索范围会抛 `ReferenceError: pTok is not defined` 的既有缺陷。  
> 3 号已含 **H1 + H2 + 设置页文案清理**，故 4 号 = **H1 + H2 + 文案清理 + 位置区去重 + 搜索默认** 五批齐备；  
> 此前只改源码的**底部浮层避让 + F5 缓存失效补接**（B6）亦随本次打包一并进包  
> （mtime 取证：相关源文件最后改动均早于 sidecar 编译时刻）。  
> 壳内 sidecar 45,216,173 → **45,219,270 B**（+3,097）；桌面壳 53,368,832 → **53,371,904 B**（+3,072）；  
> `cargo build --release` **0 warning**（182s / Finished 3m01s）；差异窗口四格反证 PASS（首个差异偏移 @264，  
> 新窗口@新壳 `6134217` / 旧窗口@新壳 `-1` / 旧窗口@旧壳 `6134217` / 新窗口@旧壳 `-1`）。  
> 桌面门禁 `tests/v2129_desktop_check.py` **84/84** = 原 **75** ＋ **本次新增 9 条「壳内前端含本轮改动」锚点**：  
> **3-D1~D4 位置区去重**（`.subh`「根目录」块已无 / `#rootBtn` 内已加 `.rs-hint` 落点 /  
> `buildSideNav` 顶层清空 `#sideNav` / `layout.css` 已补 `#left .rs-hint`）·  
> **3-E1~E3 搜索默认**（`#qmode` 的 prompt 带 `selected` 且排在 name 之前 / placeholder 与 prompt 分支对齐）·  
> **3-F1~F2 `pTok` 修复**（`nav.js` 剥注释后已无 `pTok`、已改用 `viewGen++`）。  
> 新锚点已做**判据自检** —— 拿 **3 号的 sidecar**（含 H1/H2 + 文案清理、未含本轮改动）跑同样 HTTP 读取，  
> 9 条**全落空**，而对照锚点（3-C1 文案清理 / H1 / H2）仍命中 ⇒ 有区分力、非恒真  
> （`dev/_c4_in_shell_selfcheck.py`）。  
> 版本号六处维持 **2.12.9**（测试构建不升版号）。正式发版时再做全套文档同步与存量收口。

> **⭐ V2.12.9 测试版桌面 exe「6 号」已产出**（2026-10-08，用户令「**现在发真 test6 吧**」）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test6.exe`（**53,384,704 B**，md5 `3f96813d2ca020ea14547b4721efc41a`）。**测试构建，非正式发版**——  
> 把 5 号之后落地的 **V47（视频缩略图首帧 + LoRA 结构化）+ M1（视频手动开始）** 打进包。  
> 5 号已含 H1 + H2 + 文案清理 + 位置区去重 + 搜索默认 + 视频参数提取，  
> 故 6 号 = 上述六批 **+ V47 + M1** 齐备。
>
> ★ **本号是纯前端改动**（`server.py` 一个字节没动）—— 但前端整目录是**编译期嵌进两处**的  
> （sidecar 的 CArchive + tauri-build 嵌进壳页），所以**仍必须 cargo clean + build --release**，  
> 只换 sidecar 是无效的（换文件不改壳）。
>
> 壳内 sidecar 45,226,937 → **45,231,993 B**（+5,056）；桌面壳 53,379,584 → **53,384,704 B**（+5,120）；  
> `cargo build --release` **0 warning**（90s）；差异窗口四格反证 PASS（首个差异偏移 @264，  
> 新窗口@新壳 `6134217` / 旧窗口@新壳 `-1` / 旧窗口@旧壳 `6134217` / 新窗口@旧壳 `-1`）；  
> 时间线自检「晚于新壳的源文件：无 ✓」（本版改动的 7 个前端文件 mtime 均为 19:16~19:59，早于新壳 20:11）。  
> 版本号六处维持 **2.12.9**（测试构建不升版号）。
>
> **桌面门禁 `tests/v2129_test6_desktop_check.py`（clone 自 5 号门禁）— 114/114**  
> = 原 **109**（old 基准由 4 号换成 **5 号**）+ **本版重写的 N 段 5 条**。  
> ⚠️ **N 段被重写的原因**：5 号门禁的 N 段是「拿 4 号 sidecar 跑视频样片，必须读出空」——  
> 用来证「视频参数提取」锚点有分辨力。但 6 号的 old 基准是 **5 号，而 5 号本身就含视频提取**，  
> 于是那 4 条**必然读出内容 → 全红**（实测 109/4）。这不是产品问题，是**判据与基准版本错配**：  
> 拿上一版的存量功能去当「本版新增」的分辨力自检。改为验本次真正的新增物 ——  
> **V47/M1 的前端标志串**（`metaLoras` / `lorabox` / `lbPlay` / `#t=0.001` / `#lbFilm .f video`）。
>
> **独立取证 `dev/test6_embedded_frontend_check.py` — 28/28**：  
> 6 号是纯前端改动，「壳里嵌的前端到底是不是本次源码」必须单独证。核心手段是  
> **用 PyInstaller 的 `CArchiveReader` 解压**内嵌条目再比对 ——  
> ⚠️ **不能明文搜字节流**：前端在 CArchive 里是 **zlib 压缩**的（实测该 sidecar 含 1253 个 zlib 流），  
> `metaLoras` / `#t=0.001` 这类明文在二进制里**一个都搜不到**，第一次就这么搜、结果全 0，  
> 差点误判成「没嵌进去」。解压后结果：**7 个前端文件全部逐字节 == 磁盘当前源码**，  
> 且旧包（5 号）解出的同名文件**标志串全 0 次、内容 != 磁盘源码**（判据有分辨力，非恒真）。
>
> ⚠️ 本号留档教训：**改了前端也必须重编 Rust**，且「前端有没有进包」要用**解压**取证而非明文搜。

> **⭐ V2.12.9 测试版桌面 exe「5 号」已产出**（2026-10-08）：  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.9-test5.exe`（**53,379,584 B**，md5 `ecb022366d96b1630b0a82489b12ed39`）。**测试构建，非正式发版**——  
> 把 4 号之后落地&#x7684;**「视频生成参数提取」**（从第三方 V2.14.0 只合入视频参数那一部分，见下方同名段落）打进包。  
> 4 号已含 **H1 + H2 + 文案清理 + 位置区去重 + 搜索默认**，故 5 号 = 上述五批 **+ 视频参数提取** 齐备。
>
> ⚠️ **命名更正（2026-10-08 用户指出）**：本条最初被记为「**6 号 / test6**」，实际产出的是  
> **5 号 / test5** —— 当时的用户原话「先把之前合入的发个 2.12.9test6」是口误，产物文件名一直是  
> `test5.exe`（大小与 md5 与本条一致，**文件本身从未写错**）。错的是本轮的文字记载与配套命名：  
> 门禁 `tests/v2129_test6_desktop_check.py` → 已更名为 **`tests/v2129_test5_desktop_check.py`**、  
> 打包脚本 `dev/pack_v2129_test6_desktop.py` → **`dev/pack_v2129_test5_desktop.py`**、  
> 留档目录 `backup/desktop-v2129-test6-pre-20261008/` → **`backup/desktop-v2129-test5-pre-20261008/`**。  
> 留档教训：**产物的文件名与实际内容对不上时，先信文件名 + 大小/md5 实测，不要信当时的对话口径。**
>
> 壳内 sidecar 45,219,270 → **45,226,937 B**（+7,667）；桌面壳 53,371,904 → **53,379,584 B**（+7,680）；  
> `cargo build --release` **0 warning**（92s）；差异窗口四格反证 PASS（首个差异偏移 @264，  
> 新窗口@新壳 `6134217` / 旧窗口@新壳 `-1` / 旧窗口@旧壳 `6134217` / 新窗口@旧壳 `-1`）；  
> 时间线自检「晚于新壳的源文件：无 ✓」（本次唯一改动 `server.py` 18:41 早于新壳）。  
> 桌面门禁 `tests/v2129_test5_desktop_check.py`（clone 自 `tests/v2129_desktop_check.py`）**113/113**  
> = 原 **84**（old 基准已由 3 号换成 **4 号**）+ **本次新增 23 条**：  
> **7 视频提取**（5 个合成样片 —— mp4 moov 头/尾 · ISO / QuickTime 两种 meta 风格 · webm Tags 前/尾 ——  
> 走 `/api/meta` 全链路读出正文且 `meta` 含 `prompt`+`workflow` 两键）；  
> **3 条反证**（剥掉 prompt 的视频读不出 · 伪装成 `.mp4` 的裸文本读不出 · 普通 PNG 未被误伤）；  
> **5 条 `server.py` 源码级锚点**（`VIDEO_PROBE_BYTES` / `_TAGS_ID` / `_VIDEO_META_KIND` / `def video_meta` /  
> `elif suffix in VIDEO_EXTS`）。  
> 新锚点已做**判据自检**（写进同一门禁的 **N 段**）：拿 **4 号的 sidecar**（同版本号、未含视频提取）  
> 跑同样 4 个样片，读出**全落空**（`meta=[]`）⇒ 有区分力、非恒真。  
> ⚠️ 两点实测结论值得留档：① 视频**不能走 `/api/solo`** —— `solo_sniff` 只认图片魔数，视频字节一律 **415**  
> （本版只扩了「读」、没扩「收」），故样片直接落库根内再读；② 合成 mp4 时 `moov` 下**必须**保留  
> **`udta`** 一层（解析器在 `server.py:2082` 显式要求 `moov→udta→meta`），漏掉则 5 条全红。  
> 版本号六处维持 **2.12.9**（测试构建不升版号）。正式发版时再做全套文档同步与存量收口。

> ⚠️ **本轮踩坑留档（与产物本身无关，但会坑下一次）**：把「桌面门禁」与「判据自检」**并行**跑时，  
> 先起的那个服务的**静态资源全返回 500**（`/` `/css/*` `/js/*` 皆然），而 **API 全正常** ——  
> 极易误判成「打错包 / 前端没嵌进去」（本轮首跑就报 34 passed / 50 failed）。  
> 真因：`server.py` 启动时的 **`mei-sweep` 会删除 `%TEMP%` 下其他 `_MEI*` 解包目录**，  
> 两个 onefile sidecar 并发时互相抽掉对方的解包目录，静态文件随之消失（API 代码已在内存故仍工作）。  
> **纪律：onefile sidecar 门禁一律串行跑**（判据：`%TEMP%` 下同时只应有一个 `_MEI*`）。  
> 同源风险：用户**开着桌面版**时跑任何 onefile 门禁，会把桌面版正在使用的 `_MEI` 删掉。


## V2.12.9（2026-10-09；**全代码审计 18 条 P0 全部闭环（第 1~7 级 + 补漏）**；**源码包分发 2026-10-09**）

> 源码当前版本 **V2.12.9**（APP_VERSION 自 2026-09-28 起，六处版本标识同步）。本版把上方 test1~~test5 累积的源码改动**正式随源码包发出**，并叠加**全代码审计 18 条 P0 的全部修复**（详见 `_artifacts/reports/审计报告-全代码-20261008.md` 的 §10~§17）：
>
> **第 1~4 级**（索引闸 / 回收站 / NSFW 边界 / 响应撕裂 / srcset 回退 / 筛选静默失效 / 提示词搜索过滤链 / 桥接 claim）：
>
> - **P0-1 索引冗余覆盖闸**：`_index_builder` 失败计数 + 阈值闸 + 旧索引有效则拒绝覆盖 + 过期标记经 `/api/stats.nav` 上报
> - **P0-2 回收站「全部清除」真能清掉标签筛选**（此前只清数组、网格仍显示标签结果集）
> - **P0-3 NSFW 标签边界**：`/api/nsfw/label` 补 `inside_root` + `isfile`
> - **P0-4 响应撕裂修复**：`_send_file` 的 `open()` 提到发头之前，外接盘掉线 / 文件占用不再吐两份错乱报文导致后续请求错位
> - **P0-6 缩略图 srcset 回退修复**：回退先清 `srcset` 再赋 `src`，高清屏回退不再永久红底
> - **P0-7 筛选静默失效（clearAllFilters）**：复位标签筛选三件套，界面说清空实际不清的谎
> - **P0-8 提示词搜索下标记/工作流筛选不生效**：抽 `_applyCommonFilters` 公共过滤链为唯一实现，两链都调用
> - **P0-9 / P0-10 桥接投递代次（claim）**：拉取模式不再因迟到回执丢件 / 抢走正在载入的件
>
> **第 5 级（P0-11 桌面壳后端孤儿进程）**
>
> - `/api/info` 如实自报 pid（`os.getpid()`，且是**真正监听端口**的那个进程 —— onefile 引导  
>   进程与 venv 的 python.exe 都会再起一代子进程干活）；壳退出路径（`RunEvent::Exit` 与 panic  
>   hook **两处**）按端口反查真实 pid 再收；取不到只记日志、**绝不猜 pid** ⇒ 下次换版不再出现  
>   「部署后端失败」
>
> **第 6 级（seed 精度 / 启动崩溃 / 统计口径 / 撤销假成功 / 掉盘误删收藏）**
>
> - **P0-14** `_num` 整数目标**先走 `int()`**、不再经 `float()` 中转（>2^53 的 seed 不再被静默  
>   改写；实测 `2^64-1` 曾被改成 `…616`，ComfyUI / A1111 两条来源都中招 ⇒ 合成工作流永久无法复现）
> - **P0-15** `load_last_root` 补 `isinstance(str)` 守卫（`settings.json` 被写坏不再**启动即崩**）
> - **P0-16** `media_census` 根不可读时带 `error` 字段且**不写缓存**（不再把「根读不到」冒充成「0 张」）
> - **P0-17** `batch.js undoDelete` 统计失败数并给「全部失败」独立文案（不再把失败伪装成「已撤销」）
> - **P0-18** 判悬空前**先取证「所在卷根是否在线」**，卷不在线一律保守保留（外接盘拔出不再永久删收藏）
>
> **第 7 级（工具脚本）**
>
> - **P0-12** `tools/check-design.js` 的崩点 `#btnMore`（控件已删）改为当前入口 + 整段 `try/finally`
>   - 退出码三态 + 删掉写死的**他人用户目录**（此前必然崩在最外层 catch ⇒ 全部断言结果被丢弃）
> - **P0-13** `tauri-app/src-tauri/tcheck.py` 改 `EnumWindows + GetWindowThreadProcessId` 只认本脚本  
>   的 pid（此前按窗口标题匹配 ⇒ 会关掉用户自己正在用的实例）
>
> **补漏（此前从未排期的那一条）**
>
> - **P0-5 收藏令牌「全局单值」**：收藏 / 改分类的异步令牌改按 `path` 分桶（`Map`）——  
>   并发收藏**不同**图片时不再只保留最后一个结果（旧实现：服务端 3 张全写成功、界面只认最后 1 张  
>   ⇒ 用户再点一次其实是「取消收藏」，把成功那次推翻）；顶栏收藏按钮的同步加「仅当前大图项」守卫
> - 门禁：`filter_chain_check` 44/44 · `response_intact_check` 18/18 · `bridge_claim_check` 58/58 ·  
>   `p0fix_20261008_check` 16/16 · `p0fix_shell_20261009_check` 18/18 · `p0fix_20261009_check` 26/26 ·  
>   `p0fix_tools_20261009_check` 19/19 · `p0fix_favtok_20261009_check` 20/20；  
>   负控全数「咬住 + 复绿 + 字节还原」；指定门集回归 **0 失败**  
>   **第 8 级（P1「静默失效」三条线 · 2026-10-09 续修，仍属 V2.12.9）**
>
> 判据按「用户看不见的那个错最贵」优先，从审计 P1 70 条里先取第三条线：
>
> - **B4-P1-1 线程「登记」与 `start()` 不在同一临界区**：`ensure_index` / `ensure_nsfw` /  
>   `nsfw_start` 的 `t.start()` 移进 `with ...LOCK:` 块内 —— `Thread.is_alive()` 对「已登记但  
>   还没 start」的线程返回 **False**，并发下会各起一条 builder、代际闸形同虚设（9700 张解析  
>   两遍、I/O 翻倍、进度互踩；NSFW 侧更贵 —— 9700×2 次 onnx 前向，且晚收工者整体覆盖  
>   `NSFW["map"]`、进度条回跳）
> - **B4-P1-2 NSFW 推理静默全失败**：`nsfw.py` 新增 `_LOAD_ERR` 记账 + `last_load_error()`；  
>   `_nsfw_builder` 模型加载失败时**中止并上报**（`NSFW["last_error"]`），predict 返回 None  
>   改为计数 + 限流日志；收工时「全部失败 / 部分失败」分别落 `last_error`，`nsfw_status()`  
>   一并带出 ⇒ 前端不再把「检测跑完、进度 100%、一张都没判」当真
> - **B4-P1-3 索引缓存装载口不做类型过滤**：新增 `_idx_entry_ok()`（dict + pos/neg/model/loras  
>   均 str + mtime/size 均 int），装 old 时逐条过滤 ⇒ 一条坏条目不再被「吸收 → 复用 → 写回  
>   磁盘」**永久留档**（旧实现下 `/api/search` 抛 KeyError 500，前端**每秒轮询**的 `/api/stats`  
>   持续 500）
> - **F5-P1-1 批量贴标签的计数被覆盖成布尔**：`tags_add_many` 拆出独立 `pairs` 计数（`ok` 从此  
>   只当成功标志）⇒ 底栏不再写「共 true 处新增」、toast 不再恒追加「部分图本来已有该标签」
> - **F5-P1-2 写盘失败被静默吞掉**：前端 `failedN` 改按**条数**判（落盘失败记录的 `path` 是  
>   空串，旧判据 `filter(x=>x.path)` 把真失败全滤掉 ⇒ 界面把「磁盘写不进去」说成「早就贴过  
>   了」），并把原始异常摆进 toast 详情
> - **F5-P1-3 标签筛选失败不回滚**：`setTagFilter` 进入时快照三件套、`catch` 里回滚并重渲染  
>   （仅「仍是最新一代」时）⇒ chip 与结果不再长期不符
> - **F5-P1-4 提示词搜索不同步左栏**：抽 `syncSideNavs()`，`applyFilter` 与 `promptSearch` **都**  
>   调 ⇒ favMode 下搜完不再仍亮「收藏夹」，库 / 格式 / 工作流高亮态跟随
> - **F5-P1-5 换表不重算 `S.idx`**：`promptSearch` 先记下当前图 path，整片换完 `S.view` 后  
>   `keepIdxByPath` 回找 ⇒ 不再「屏幕上看着 A、删掉的却是 B」
> - **F5-P1-6 收藏夹视图缺 `tags`**：`fav_view` 的 item 补 `"tags": sorted(...)`（与  
>   recent_view / marks_view 同口径）⇒ 收藏夹里 `tag:xxx` 不再恒筛空、大图标签面板不再显示 0
> - **F5-P1-7 删父标签前端不连带删子标签**：`applyTagRenameLocal` 的前缀规则不再要求  
>   `to!==null`（改名走替换、删除走 `splice`）⇒ 不再「左栏已无『风格/汉服』，卡片 hover 行与  
>   大图 chip 仍写着它」
> - **F2-P1-1 删除去向先改本地、后发请求**：`setupDelMode` 拆 `applyLocal`（只改本地）与  
>   `saveDelMode`（请求成功才落本地、失败回滚 + warn/toast）；`DEL_MODE_READY` 不再在结果未知  
>   时置位 ⇒ 确认文案不再与实际去向相反
> - **F2-P1-2 统计失败永久断轮询链**：`loadStats` 的 `catch` 不再裸 `return` —— 索引进度期按  
>   `STATS_RETRY_MAX=3` / 120s 窗口自动重试，期间底栏走 warn 且**不 busy** ⇒ 不再永久挂着  
>   「建立提示词索引 1234/9700」（失败也不再完全静默）
> - 门禁：`p1fix_b4_check`（51 项）/ `p1fix_f5_check`（42 项）/ `p1fix_f2_check`（28 项）全绿；  
>   负控 `_p1fix_b4_negctl.py`(4) / `_p1fix_f5_negctl.py`(7) / `_p1fix_f2_negctl.py`(3)  
>   全数「咬住 + 复绿 + 字节还原」
> - 顺手修一条**门禁腐化**：`p1fix_f5_check` 的 A4a 由**硬匹配旧字面量**改为**结构判据**  
>   （取 `failedN` 赋值右侧断言无 `filter(`）—— 负控 N3 换受体名后原先整条抓不到
> - **未随本版发**：桌面 exe / 网页 exe / 使用说明 docx / 介绍页（保持「源码包分发」口径）
> - 下一批 = 审计 **P1 剩余 58 条** · **P2 96 条**（第 8 级已收 12 条 = B4 3 + F5 7 + F2 2）  
>   **用户反馈修复（2026-10-09，仍属 V2.12.9）：两图对比 · 滑块模式缩放后「滑块与画面分割线错位」**
>
> 用户反馈：滑块模式下对图片做缩放之后，滑块和实际图片的分割线出现错位。
>
> - **根因**：`#wipeB` 同时挂着 `transform: translate(...) scale(s)` 和  
>   `clip-path: inset(0 0 0 X%)`。浏览器是**按元素本地坐标裁切、裁完的结果再整体过 transform**  
>   ⇒ 那条裁切边（= 用户眼里的分割线）在屏幕上被一并平移放大：  
>   `屏幕位置 = W/2 + (X%·W − W/2)·s + tx`，而滑块的 `left:X%` 恒为 `X%·W`。  
>   两者只在 `s=1`、`tx=0`、`X=50%` 时相等 ⇒ 现象正是「不缩放时看着对、一缩放就错位」，  
>   错位量 `= (X%−50%)·(s−1)·W`（X=25%、s=2、W=1552 时是 388px）。
> - **修法**：把裁切下移到一层**不参与 transform** 的 `#wipeBClip`（`position:absolute;
>   inset:0`），`#wipeB` 仍 `inset:0` 填满整层 ⇒ 裁切窗与滑块同处屏幕坐标系、共用同一个  
>   百分比基宽（stage 宽），任意缩放下都重合。`img` 的布局盒与 `transform-origin` 与改前  
>   逐字相同 ⇒ A/B 仍严格同步缩放、观感不变；裁切层关掉命中测试、`#wipeB` 单独开回来，  
>   放大后的「拖拽平移」不受影响。
> - **实测取证（CDP headless Edge + 截图取色）**：取证图 A 纯红、B 纯蓝 ⇒「红→蓝的换色列」  
>   就是用户看到的分割线（不用截图目测，逐像素定位到 ±1px）。修复前：s=1 时偏差 **+1px**  
>   （本来就对，说明判据不是恒红）；s≈2.07、X=25% 时偏差 **−389px**（分割线跑到画面左边界  
>   之外、整屏只剩 B）；X=75% 时分割线被推到画面右侧之外（整屏只剩 A）。修复后两个缩放档  
>   的偏差都回到 **+1px**。
> - 门禁 `tests/wipe_align_check.py` **18/18**（A1~~A9 静态 + B0~~B5 实测，已登记进 GATES）；  
>   负控 `dev/wipe_align_negctl.py` **4/4** 咬住 + 复绿 + 字节还原。
> - 改动面：`frontend/index.html` · `frontend/css/viewer.css` · `frontend/js/viewer.js`  
>   （后端与 Tauri 壳**零改动**）  
>   ⚠️ `frontend/` 是**打进 exe** 的（`ComfyMediaViewer.spec` 的 `datas`）⇒ 桌面版**必须重编  
>   才生效**；按既有口径等用户发话，不擅自重编。
> - **未随本版发**：桌面 exe / 网页 exe / 使用说明 docx / 介绍页（保持「源码包分发」口径，正式发版时再做全套文档同步与存量收口）  
>   ⚠️ 本批改了 `src-tauri/src/main.rs` ⇒ **桌面 exe 必须重编才生效**（`cargo clean -p comfy-media-viewer`
>   - `cargo build --release`）
>
> 源码包：`ComfyMediaViewer V2.12.9 源码.zip`（工程根；含网页版 + 桌面端 Tauri 壳 12 源文件，不含内嵌后端 exe 与构建产物）  
> ⚠️ 该包在本次 P0-5 落地后**已过期**（`gallery.js` / `server.py` / `main.rs` / `check-design.js` /  
> `tcheck.py` / CHANGELOG 都动过）⇒ 需重打并重跑逐项 md5 校验。
>
> **索引 building 旗标竞态（2026-10-09，同批回归抓出来的真回归，仍属 V2.12.9）**
>
> 来历：滑块 bug 修完登记门禁后跑了一轮 quick 回归（57 门），`nsfw_check` 翻红。逐层定性  
> （单跑绿 → 驱动自己的隔离复跑也红 → **连跑 5 次 3 次红**，失败项恒为 F 段「提示词搜索命中  
> 测试图 0 条」）⇒ 判定**不是负载抖动，是真回归**，且与本批改动同源。
>
> - **根因**：`IDX["building"] = True` 原先只写在 `_index_builder`（**新线程**）里，而  
>   `ensure_index()` 在调用方线程返回的那一刻它还是上一轮的 `False`。`/api/search` 恰好是  
>   「`ensure_index()` 一调完就 `search_index()`」⇒ **冷启动后第一次搜索返回「没在建索引 + 0 条  
>   结果」**&#x8FD9;种自相矛盾的回答。两处用户可感知影响：前端把「正在建」显示成「没搜到」；  
>   出图后（增量刷新窗口内）第一次搜索同样不诚实。
> - **取证（进程内确定性复现，不靠负载碰运气）**：`dev/_idx_building_probe.py` —— 纯  
>   `import server` 直调、每轮干净沙箱，**改前 20/20 轮复现，改后 0/20**。
> - **修法**：旗标改由**调用方线程在同一临界区内、`t.start()` 之前**同步置起  
>   （`IDX.update({"done": 0, "total": 0, "building": True})`，取值与 `_index_builder` 起手那句  
>   一致），收口仍留在 `_index_builder`。选中它而不是「让 `/api/search` 阻塞等索引建完」——  
>   后者会把「冷启动搜索要等全库解析完」变成用户可感知语义，且与 `ensure_index` 的增量节流  
>   设计冲突。
> - **门禁** `tests/idx_building_check.py` **9/9**（A1~~A5 静态剥注释 + B1~~B3 进程内直调 5 轮 +  
>   B4/B5 起隔离服务打真实 `/api/search`），已登记 `GATES`（现 99 门）；  
>   **负控** `dev/idx_building_negctl.py` N1（删置旗标行）/ N2（挪到 `t.start()` 之后）  
>   咬住 + 复绿 + 字节还原。
> - **连带**：`nsfw_check` F 段那两条（「提示词搜索命中测试图」/「搜索结果带 n」）随修复消失  
>   （连跑 6 次 5 次全绿，第 1 次红的是另一条，见下）。
> - 改动面：仅 `server.py` 一个函数 —— 前端与 Tauri 壳零改动。
>
> **NSFW 派生缓存：「宣告完成」必须晚于「落盘」（2026-10-09，仍属 V2.12.9）**
>
> 同一条 quick 回归里 `nsfw_check` H 段翻红过一次（「两个根目录的缓存文件并存」，现场  
> `fB=None` 而目录里随后又有 B 的文件）。单跑极难复现（8 轮 1 红、12 轮 0 红），逐层查下来是  
> **两个真缺陷叠在一起**：
>
> - ① **顺序**：`_nsfw_builder` 收尾先置 `NSFW["building"] = False`、之后才 `_save_nsfw_cache`。  
>   于是「`/api/nsfw/status` 报完成」**不蕴含**「派生缓存已可用」。
> - ② **Windows 换名冲突**：`os.replace` = `MoveFileEx(REPLACE_EXISTING)`，只要还有别的句柄开在  
>   目标文件上就会失败（**WinError 5 拒绝访问**）—— 而 `/api/nsfw/status` 是前端每秒轮询的，  
>   它的 `nsfw_prime → _load_nsfw_cache` 读的正是这个文件。实测在一次运行里撞到**两次**  
>   `[warn] NSFW 缓存写入失败: [WinError 5] ...64be007ba60a0c27.tmp -> ...64be007ba60a0c27.json`  
>   ⇒ **整批扫描结果一条都没落盘**，只留一行日志；用户感知是「昨天扫的今天又白扫了」。
> - **取证（进程内确定性，不靠时序碰运气）**：`dev/_nsfw_flag_order_probe.py`  
>   Part 1 = 把 `_save_nsfw_cache` 卡住不动 ⇒ 修复前那一刻 `building` **已经是 False**（修复后仍为  
>   True，同一实验从「实锤」翻成「未复现」）；Part 5 = 完成窗口里 0.5 ms 采样 30 ms × 40 轮 ⇒  
>   修复前读者侧 1 次 `PermissionError` + 日志 2 次 WinError 5，修复后 0 次。
> - **修法**：① 收尾与「换根清场」两条出口都改成**先落盘、再置 `building=False`**  
>   （`NSFW["map"]` 同步后移，让「结果可见」与「已完成」同一时点）；  
>   ② `_save_nsfw_cache` 的换名加 **3 次递增退避重试**，等读者先松手。
> - **门禁** `tests/nsfw_durable_check.py` **7/7**（A0 定位 + A1~A3 静态 + B1/B2 确定性实测 +  
>   C1「目标被占着时重试仍要落盘」）已登记 `GATES`（现 **100** 门）与 `ALWAYS_QUICK`（0.9s ⇒ 快门）；  
>   **负控** `dev/nsfw_durable_negctl.py` N1（收尾顺序反转）/ N2（中止分支反转）/ N3（去掉重试）  
>   **3/3 咬住 + 复绿 + 字节还原**。  
>   ⚠️ 顺带一条工程教训：N1 首跑时 A1 **假绿** —— A1 的定位用 `rfind` 比到了函数末尾 `except`  
>   分支里的 `building = False`（异常收口那处），于是「先宣告后落盘」也判绿。已把比较范围收紧到  
>   **try 主体**。**负控的价值就在于它能反过来证明判据本身有效**。
> - 改动面：仅 `server.py`（`_nsfw_builder` 两处出口 + `_save_nsfw_cache`）。

> **视频中央播放按钮（B1b，2026-10-09，仍属 V2.12.9）：播放 / 暂停时画面中心都挂着一个大按钮，不会消失**
>
> 用户反馈：「播放和暂停，画面中心都有个大按钮不会消失」。
>
> **两轮报障都落在同一个按钮上，取舍一次记全**（免得再来回翻）：
>
> - *第一轮（2026-10-08）*「视频播放界面的暂停按钮失效」。当时 M1 把中央按钮做成「播放中整个  
>   收掉」，同时 `#vPlay` / 空格也被收窄成「只负责开始」⇒ **三条路径都没有暂停入口**。
> - *第二轮的修法（B1）* 把三条入口都改成**对称切换**（正确，保留），**但顺手把中央按钮改成了常驻**  
>   —— `sync()` 里无条件 `btn.hidden=false`，于是播放、暂停两态都挂着它。这正是本轮的报障。  
>   （教训：为了「点得到」牺牲画面 = 用一个报障换另一个报障。）
> - **正解**：切换入口归 `#vPlay` / 空格 / **点画面**，中央按钮只在**暂停态**露面 ⇒  
>   播放中画面干净，暂停时仍有可见的开始入口，三条路径都能暂停。
>
> **改动面 3 处（纯前端）**：  
> ① `frontend/js/viewer.js` `lbPlayFor`：`btn.hidden=!v.paused`（播放中收起）；并把  
> `v.onplay=` 改成 `addEventListener` —— 赋值式会**覆盖** `extras.js` 里 `bindVidBar` 设的  
> 同名 `onplay/onpause`（只有一个赢家），导致 `#vPlay` 的图标从此**不再翻转**（顺带修掉的隐性问题）。  
> ② `frontend/js/nav.js` 灯箱点击：视频**播放中**点画面（`#stage` 整块，用 `contains` 把 `<video>`  
> 自身一起算进来）⇒ 暂停且**不关大图**。旧写法只判 `target===stage`，点平铺的视频接不住  
> ⇒ 就是「点画面没反应」的来源。暂停态点空白仍是既有的「关大图」，老行为不动。  
> ③ `frontend/index.html` `#lbPlay` 旁注释同步（原写「只做开始播放这一件事」已过期）。
>
> **门禁** `tests/vidpause_check.py` **15/15**：A1~A6 三条入口双向 + A7 中央按钮双向 +  
> **A8 播放中必须收起** + A8b/A8b2 暂停中重现且图标为 play + A9/A9b 播放中点画面 ⇒ 暂停且不关图 +  
> A10 暂停态点空白仍关大图。⚠️ **A8 相对上一版是「反转」**：旧判据要求「播放中保持可见」，  
> 那正是本轮报障的成因。另做两处加固：断言条数对账 `EXPECT_N=15`（防中途 return 却报全绿）；  
> play/pause 打桩改为 `dispatchEvent` —— 被测代码改用 `addEventListener` 后，手调 `v.onplay`  
> **接不住**那一路，会造成假红。  
> **负控** `dev/_vidpause_negctl.py` **5/5 咬住 + 复绿 + 字节还原**：N1 `#vPlay` 退回单向 ⇒ A1/A6；  
> N2 空格退回单向 ⇒ A4；**N3 反转**（`#lbPlay` 退回**常驻** ⇒ A8，注入方向与上一版正好相反）；  
> N4 `#lbPlay` 点击退回只播不暂 ⇒ A7；N5 去掉「点画面暂停」⇒ A9。
>
> ⚠️ `frontend/` 打进 exe ⇒ **桌面版要重编才生效**（按口径等用户发话）。

> **第 9 级（P1「数据安全」B1 + B6 · 2026-10-09 续修，仍属 V2.12.9）**
>
> 选题标准换成**危害等级**而不是模块大小：从审计 P1 70 条里取**全部「不可逆数据丢失」**的那一类
> （与刚闭环的 P0-14 ~ P0-18 同源）。raw 明细 8 条候选里 **B1-P1-1 与已闭环的 P0-18 是同一处**
> （同机理、同代码位置）⇒ 实修 **7 条**，不重复覆盖。
>
> - **B1-P1-2 并发批量贴标签静默丢写**：`tags_add_many` 的落盘原先写在 `with TAGS_LOCK:` **之外**
>   （函数 docstring 却自称「在一把锁里读一次、写一次盘」）—— 两个并发请求各自锁内取快照、
>   锁外整表写回，**后落盘者覆盖前者**，两边都报成功，先完成的那批标签消失。修法：落盘整体
>   移进锁内（与 `tags_set` / `tags_add` / `tags_remove` 同口径）
> - **B1-P1-3 数据目录写不进去却全报成功**：`save_favs` / `save_tags` / `save_settings` 的失败
>   一律被吞 ⇒ 换根「记忆成功」重启后回原样、`/api/prefs` 把写盘失败报成「值非法」。
>   修法：新增数据写盘状态上报（`probe_data_dir` 启动自检 + `_note_write_ok/fail` +
>   `/api/info`·`/api/sysinfo` 带出 `data_write`）+ `add_root` 返回真实结果 +
>   `/api/prefs` **先校验（400）再写盘（500）**；设置页数据区新增红字告警
>   「数据目录写不进去：设置 / 收藏 / 标签的改动会在重启后丢失」
> - **B6-P1-1 回收站孤儿**：跨卷移动「半成功」时失败分支不清已写进回收站的那份，且没有任何
>   机制能看到「不在索引里的文件」⇒ 三不管残留（UI 不显示、不自动清、purge 也够不到），
>   用户看到的占用数字与列表永远对不上。修法：失败分支清残留 + `trash_orphans()` 扫描并在
>   启动日志里点名叫出（与自动清理开关**无关**）+ `sysinfo` 带 `orphans=N`
> - **B6-P1-2 永久删除被回报成「已移入回收站」**：卷被设成「不将文件移入回收站」
>   （`NukeOnDelete`）时 Windows **静默永久删除且照样返回 0**，而旧实现只认返回码。
>   修法：前置读注册表判定该卷是否接收文件 + 每卷首次成功删做一次 `$I` 记录取证
>   （原路径必须消失 + 本卷回收站必须有条点名该路径的**新**记录），两条取证缺一不可
> - **B6-P1-3 无扩展名条目「还原即摘索引」**：索引只记 key，落盘名靠 `glob(key + ".*")` 反查
>   ⇒ `README` / `a.` 这类落盘名不含点的文件永远匹配不到，还原时报「文件已丢失」**并删掉索引
>   条目** ⇒ 文件其实还在 `trash\` 里，但从此在界面上永久消失。修法：索引记 `stored` 落盘名
>   + `_trash_stored_path` 反查（前缀兜底）+ 找不到时**保留条目**、如实报出期望文件名
>   （可重试、可手工处理）
> - **B6-P1-4 目录签名漏检「原地覆盖同名文件」**：签名只含目录 mtime + 媒体文件数，外部程序
>   同名覆盖（ComfyUI 计数回退后覆盖导出、同名重生成）时两者都不变 ⇒ 签名不变 ⇒ 界面一直
>   显示旧图，刷新才好。修法：签名加「文件总字节 + 最新 mtime（纳秒）」三量齐进
>   （顺带把 `int(mtime)` 秒级精度换成 `st_mtime_ns`，与 B6-P2-1 同源）
> - **B6-P1-5 查重组内距离可达 `2*near`**：分组合并只跟**组代表**比距离，链式传递让组内两两
>   真实距离翻倍 ⇒ 差异明显的图并进同一「重复组」，再叠加「一键删全部组」就是**误删**。
>   修法：组内**全对**判据 + 输出 `exact` / `maxdist` 供前端分层；查重弹窗体把组头分成
>   「完全重复 / 相似」，**「一键删全部组」只对完全重复组生效**（近似组必须逐组确认）
> - 门禁 `tests/p1fix_datasafe_20261009_check.py` **65/65**（A 段 31 静态 + B 段 34 实测，
>   含 `EXPECT_N` 条数对账）；负控 `dev/p1fix_datasafe_negctl.py` **17/17** 咬住 + 复绿 +
>   字节级还原。关键实测：B2「两次落盘在时间上**不重叠**」（证明落盘真在锁内串行）、
>   B3「目录 mtime 未变而签名从 `1:100:…` 变 `1:250:…`」（证明原地覆盖能被检出）
> - 顺手收口一条**门禁腐化**（第 15 例 · 新类型「子串判据型」）：本门禁 A11 初版是
>   `".set-gh.data-warn" in css`，负控 N7 把类名改成 `.set-gh.data-warnX` **门禁仍全绿**
>   ⇒ 已改为「解析 CSS 规则块 + 要求块内含 `var(--err-` 令牌」（并先剥注释）
> - **未随本版发**：桌面 exe / 网页 exe / 使用说明 docx / 介绍页（保持「源码包分发」口径）
> - **回归**（`dev/auditfix_regress.py --tier quick`，快门 48 + 影响面 23 = **71 门**，19.4 分钟）
>   ⇒ **失败 1 / 71**，另 4 门 rc=2 环境缺料 SKIP。唯一那条是 `p1bfix_dialog_a11y_check`
>   （**既有腐化**，A5 写死 `MutationObserver` 数量 2 实际 3 + B2 靠已删 `#btnMore`，本批未动
>   `app.js`；驱动自己的隔离复跑仍红 ⇒ 非抖动）⇒ 留「门禁腐化普查」批次。
>   本批直接靶面全绿：`pAfix_batch_e4_check` 51/51（本批**主动改过**它的 A12 判据）·
>   `p1bfix_recycle_check` 61/61 · `pAfix_e12_check` ALL PASS（`find_dupes`）。
> - 下一批 = 审计 **P1 剩余 51 条** · **P2 96 条**（P1 已达 12 + 7 = 19/70）  
>   ⚠️ 本批改了 `server.py` 与 `frontend/`（index.html / settings.css / settings.js / extras.js）
>   ⇒ **桌面版必须重编才生效**（`cargo clean -p comfy-media-viewer` + `cargo build --release`）；
>   既有的 `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期，需重打并重跑逐项 md5 校验。
>
> **第 10 级（P1「后端安全」B8 + B9 · 2026-10-10 续修，仍属 V2.12.9）**
>
> 选题标准：接在「不可逆数据丢失」之后，取**危害次高的一类 —— 本机服务被网页越权使用**。
> raw 明细 5 条候选里 **B9-P1-1 与已闭环的 P0-3 是同一处**（`/api/nsfw/label` 缺
> `inside_root`，同一端点、同一句注释）⇒ 实修 **4 条**，不重复覆盖。
>
> - **B8-P1-1 目录选择器可被任意网页当文件系统枚举器**：`/api/browse` 是全域里**唯一**
>   一道来源校验都没有的 GET（注释里甚至写明「不视为浏览 root，任意合法目录均可」），
>   响应还附带 ComfyUI 安装的绝对路径。今天跨源读不到响应体（本端不给它回 ACAO），
>   但整条防线全靠 CORS 撑着 —— CORS 一放宽或 Host 白名单被绕开（DNS-rebinding），
>   它就是现成的全盘枚举。修法：新增 `SENSITIVE_GET_PATHS` 名单（**与写副作用名单分开**，
>   不靠合并偷懒）+ `do_GET` 第二道闸，同款拒跨站
> - **B8-P1-2 带写副作用的 GET 漏在名单外**：`/api/stats`（起索引 / NSFW 补测 / 换根迁移
>   线程）、`/api/migrate_report`（**取走即清**）、`/api/search`、`/api/thumb`（写缩略图缓存）、
>   `/api/trash_thumb`、`/api/dupes`（全目录 Pillow 解码）全是 GET 且都写盘，却只有
>   `/api/pull*` 在 `WRITE_GET_PATHS` 里 ⇒ 跨站 `<img>` 就能驱动后端写盘，还能把
>   **用户唯一一次「换根迁移完成」提示取走并清空**（界面看起来什么都没发生）。修法：六条全部并入名单
> - **B8-P1-3 跨站判定 fail-open**：`Sec-Fetch-Site` / `Origin` / `Referer` **三个头全缺**时
>   一律放行 ⇒ `<img referrerpolicy="no-referrer">`（本就不带 Referer）+ 旧浏览器（不发
>   Sec-Fetch-Site）可合法地把队列里一件工作流取走并冻结（正常取件页 120 秒内拿不到）。
>   修法：**有头就按头判**（Sec-Fetch-Site 改 fail-closed 形态），三个都没有才回退浏览器
>   指纹 `_browser_fetch()` —— 浏览器一律拒、本机脚本（门禁 / CLI / 用户自己的工具）放行
>   （它们本来就能直读文件系统，对它们做 CSRF 判定只会把本地工具链打成一片 403）
> - **B9-P1-2 `/api/prefs` 逐项「先写盘、后校验」**：实测
>   `{"delete_mode":"system","trash_keep_days":99999}` ⇒ 返回 **400** 说「保留天数只能是
>   0-3650 的整数」，可 `delete_mode` **已经落盘成 system** —— 用户以为这次什么都没改，
>   之后所有删除却都改走系统回收站，不再进应用内回收站（撤销还原那条路整个不走了）。
>   修法：改成**两趟**（先把 6 个字段全部校验进 `patch`，任一非法即 400 且一个字段都不落盘；
>   全绿才逐个落盘），写盘失败统一 500 + `data_write_error`（并补上原先漏检的
>   `nsfw_threshold` / `nsfw_model` / `nsfw_enabled` / `download_dir` 四个口）
> - 门禁 `tests/p1fix_httpsec_20261010_check.py` **52/52**（A 段 30 静态 + B 段 22 实测，
>   含 `EXPECT_N` 条数对账）；负控 `dev/p1fix_httpsec_negctl.py` **15/15** 咬住 + 复绿 +
>   字节级还原。关键实测：B12「浏览器 + 三头全缺 → 403」（原为 200，那个洞的核心）、
>   B18「混合非法 → 400 且 delete_mode 一点没变」、B13「same-site（ComfyUI 页 8188→8765）
>   → 200」（桥接不误伤）
> - ⚠️ **首跑既有门禁当场暴露一条设计错误**：最初把「非浏览器豁免」放在判定最前面，
>   结果把 `pAfix_batch_a_check` 的 B2-2 / B2-3（带 `Origin: evil` / `Referer: evil`
>   但无浏览器指纹）**放行了**（3 项转红）⇒ 判据层次改为「有证据就判、只对三头全缺回退
>   指纹」；该门禁 B2-6 的文案同步订正为「本机脚本不受 CSRF 判定影响」（断言未变）
> - **未随本版发**：桌面 exe / 网页 exe / 使用说明 docx / 介绍页（保持「源码包分发」口径）
> - **回归**：`dev/auditfix_regress.py --tier quick --changed server.py` ⇒ 快门 49 + 影响面
>   10 = **59 门**（12 分 53 秒）⇒ **失败 1 / 59**，另 4 门 rc=2 环境缺料 SKIP。
>   唯一那条是 `p1bfix_dialog_a11y_check`（**既有腐化**，A5 写死 `MutationObserver` 数量 +
>   B2 靠已删 `#btnMore`，本批未动 `app.js`；驱动自己的隔离复跑仍红 ⇒ 非抖动），留「门禁腐化
>   普查」批次。本批直接靶面全绿：`p1fix_httpsec_20261010_check` 52/52 ·
>   `pAfix_batch_a_check` **76/76**（改前 73+3 红）· `pAfix_e7_check` 112/112 ·
>   `pAfix_e14_check` 18/18 · `p1fix_datasafe_20261009_check` 65/65 ·
>   `bridge_ack/fe/direct` 42/42 · 24/24 · 23/0 · `p1bfix_recycle_check` 61/0。
> - 下一批 = 审计 **P1 剩余 36 条** · **P2 剩余 85 条**（P1 已达 12 + 7 + 4 + 4 + 4 + 3 = 34/70；
>   P2 已达 11/96 —— §19 的 P2-1、§20 的 P2-2~P2-5、§21 的 F7 四条、§22 的 F6 三条、§23 的 F6-P2 六条）
>   ⚠️ 本批改了 `server.py` + `frontend/js/{gallery,batch}.js` ⇒ 桌面版仍需重编才生效；
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期。

---

> **第 11 级（P1「元数据剥离」B5 · 2026-10-17 续修，仍属 V2.12.9）**
>
> 选题：接在「不可逆数据丢失」「后端越权」之后，取**危害第三高的一类 —— 谎报已脱敏**。
> 这一类的坏处不在功能失效，而在**用户据此做决定**：界面说「元数据已抹除」，用户就把带
> 提示词 / 作者 / GPS 的成品发出去。raw 明细 4 条 P1 逐条回读源码后**全部仍在**，
> 且与已闭环的 P0-3 / P0-5 / 第 9 / 10 级均无重叠 ⇒ 实修 **4 条**；顺带收了同根因的
> **P2-1**（PNG 单块异常整图放弃剥离）。
>
> - **B5-P1-1 JPEG 遇 SOS 就整段吐回**：`strip_jpg_meta` 一见 `FFDA` 就 `out += data[i:]; return`
>   —— 但 JPEG 语法允许**扫描数据之后、EOI 之前**再出现标记段（部分转码器 / 拼接工具就
>   这么写）。那些段里的 EXIF / XMP / COM 原封不动留在「已抹除」的产物里。修法：改成
>   **沿熵编码数据继续找标记**（`FF00` 字节填充原样保留、`RSTn` 按无长度标记跳过、
>   FF 填充字节跳过），遇到标记段照常判
> - **B5-P1-2 尾随第二张图被静默截断**：一见 `FFD9`（EOI）就 return ⇒ MPO / 相机双图
>   JPEG 的第二张被**整段丢掉**（丢用户数据），第二张自带的 EXIF 也残留。修法：EOI 之后
>   继续找后继 `FFD8`，找到就**递归走同一套剥离逻辑再拼接**；找不到的尾部字节**原样保留**
>   （宁可留着，也不替用户丢字节）
> - **B5-P1-3 MP4 一个 `size=0` 就吞掉整个 moov**：`_mp4_boxes` 的 `size=0` 按规范「延伸到
>   文件尾」，可流式写入中断留下的 `skip/free` 也是 0 ⇒ 它后面的 `moov/udta` 再也扫不到，
>   元数据一条不落全留着，接口照样报成功。修法：异常不再静默 `return`，改为写进 warn 通道；
>   **扫完没见到 moov 容器也算一条 warn**（合法 mp4 必有 moov）；顺带覆盖
>   `moov/trak/udta`（有些相机 / 剪辑软件把 udta 挂在 trak 下，只清第一层会漏）
> - **B5-P1-4 GIF 的 XMP 按写死的 11 字节取标识**：`data[i+3:i+14] == b"XMP DataXMP"` ——
>   规范里「应用标识 + 认证码」的长度是可变的，块长不是 11 时取到错位字节，永远判不中。
>   修法：按**真实块长**取（`data[i+2]`），判前缀 `XMP`
> - **P2-1 PNG 任一块长度异常就整图放弃**：连前面**已经扫到**的 `tEXt` 也一起放弃，且静默。
>   修法：改为「剥离已扫到的部分 + 剩余字节原样追加」并写 warn
>
> **核心不是「再多删一点」，而是让「到底抹干净没有」可判定**：
> ① 五个 `strip_*` 全部加 `warn` 通道（默认 `None` ⇒ 对既有 8 处只读调用零行为变化）；
> ② 新增 `_meta_residue()` **独立残留结构扫描**（第二道防线，按格式真走 chunk / box，
> **不做子串硬匹配** —— 压缩流里凑出 4 字节巧合的概率不为零）；
> ③ `strip_meta_checked()` 两票通过才 `ok`；
> ④ 三个调用点如实回执：`_send_file` 的 `X-Clean-Applied` 由**硬编码 1** 改为 `1/0`
> （`0` 附 `X-Clean-Warn`）、`/api/save_download` 的 `cleaned` 改为真实结果 + `clean_error`、
> `batch_export` 新增 `unclean` 列表；三条路的 `_clean` 后缀**只给确认抹干净的那份**；
> ⑤ 前端改三态文案（已抹除 / 试过但没抹干净（带原因）/ 该格式不支持）。
> 原先「不是 1 就笼统说该格式不支持」—— 那会变成**新的谎报**
>
> - 门禁 `tests/p1fix_stripmeta_20261017_check.py` **65/65**（A 段 23 静态 + B 段 42 进程内
>   实测，`EXPECT_N` 条数对账，0.9s ⇒ 快门）· 负控 `dev/p1fix_stripmeta_negctl.py`
>   **16/16 注入全部咬住期望断言** + ALL CLEAN + 复绿
> - 关键实测：真造「SOS 后插 COM」→ 输出搜不到；双图 JPEG → 两个 `FFD8` 都在且第二张
>   EXIF 已清；`size=0` 吞 moov → 判**不 ok**（旧版在这里报成功）；GIF 块长 14 且前 11 字节
>   不是标准标识 → 仍被删（这条夹具是关键：用 `XMP DataXMPab` 做 14 字节时旧写法**照样
>   命中**，等于没查 —— 首轮负控 N7 抓出来的）
> - ⚠️ **负控抓出门禁自身两条松散判据**：N10（只把 `elif ext == ".png":` 改成别的分支）
>   与 N16（只把守卫改成 `else if(false)`）**门禁没红** —— 因为我只断言「文本里有没有这个
>   词」。已收紧为「断到**分支选择器 / 守卫表达式 / 越界分支本身**」，改后 16/16 全咬住
> - ⚠️ **负控还原时撞上 `WinError 5`**：`os.replace` 目标被占用（Windows 换名不是无条件
>   成功），`server.py` **一度滞留在注入态**，靠开工前的独立备份救回 ⇒ 写回改为「重试退避
>   → 就地截断写 → 内存快照兜底」，且每轮还原后**立刻 md5 复核**（该事故与修法已写进报告 §19.6）
> - **有意不修**：① 审计建议顺手丢掉 `E2/EB/EF` 段 —— **否决**，`APP2` 是 ICC 色彩配置，
>   丢了会改色；② MPO 的 `MPF` 绝对偏移在剥离后可能失配 —— 权衡后选「不丢数据 + 不残留
>   元数据」；③ P2-2~P2-5（迁移父子目录 / 覆盖 / `.mig-bak` / `_unique_path` 竞态）留下一批
> - **用户可见口径（发版说明必须写）**：导出 / 下载现在偶尔会提示「**未能抹除干净**」并给出
>   原因。这不是新 bug，是把以前「一律报成功」改成如实报告 —— 遇到提示时该文件的元数据仍
>   在，别直接外发
> - **回归**：`dev/auditfix_regress.py --tier quick --changed server.py,frontend/js/gallery.js,frontend/js/batch.js`
>   ⇒ 快门 50 + 影响面 19 = **69 门**（16.1 分钟）⇒ **失败 1 / 69**，另 4 门 rc=2 环境缺料。
>   唯一那条仍是 `p1bfix_dialog_a11y_check`（既有腐化，本批未动 `app.js`，隔离复跑仍红 ⇒
>   非抖动）。本批直接靶面全绿：`p1fix_stripmeta_20261017_check` 65/65 ·
>   **`download_check` 22/22**（这条件禁一直没登记，本批补进 GATES —— 它的 D/F 段正好是
>   `X-Clean-Applied` 头与 `/api/save_download` 落盘）· `pAfix_e11_check` 45/45 ·
>   `pAfix_e14_check` 18/18 · `p1fix_datasafe_20261009_check` 65/65 ·
>   `p1fix_httpsec_20261010_check` 52/52。登记体检 **GATES 104 · ALWAYS_QUICK 50**。

---

> **第 11 级第二批（P2「迁移与导出不撒谎」B5 · 2026-10-17 再续，仍属 V2.12.9）**
>
> 上一批把「谎报已脱敏」收口后，顺手把同族的 4 条 P2 一起收了 —— 它们不是同一段代码，
> 但共享一个形状：**办成了，但办坏了**。报告里全是「成功 N 条」，而用户资产已经在错的位置
> 或被无声覆盖。raw 明细 P2-2~P2-5 逐条回读源码后**全部仍在**，与第 9 级 B6 / 第 10 级 B8/B9
> **无重叠** ⇒ 实修 **4 条**。
>
> - **P2-2 新旧目录是父子关系时，收藏被再迁一层**：`_migrate_run` 只拦「完全相同」，不拦
>   包含。旧根填 `D:/lib`、当前根 `D:/lib/2026` 时，`旧根 + 后缀` 也会匹配到**新根自身**的
>   条目，把它们再拼一层前缀 ⇒ 整批指向不存在的路径，界面表现是「收藏全空了」。
>   修法：双向判包含（旧根是新根的父、或反过来）**直接拒绝**并说明原因 —— 这种迁移不存在
>   正确输出，不能「警告一下继续做」
> - **P2-3 目标键已存在时静默覆盖**：`out[nk] = v` 直接盖掉同名的现存键，谁赢取决于 dict
>   遍历顺序 ⇒ 新根下的现值可能无声消失。修法：**两个方向都判**（迁移值撞现值 / 现值后到撞
>   迁移值），一律「保留现值 + 计一次冲突」，经 `(out, n, conflicts)` 回到 `report["conflicts"]`
> - **P2-4 `.mig-bak` 每次迁移都重写**：手动迁移可无限次触发 ⇒ 第二次备份的是「已经迁过一次」
>   的表，**迁移前的原始状态再也找不回来**，恰好废掉了它作为「最后保险」的唯一价值；
>   写备份失败还被 `except OSError: pass` 吞掉。修法：**只在 bak 不存在时写**（保住原始状态
>   这一个语义）+ 失败写 `[warn]` 日志并带回 `report["bak_failed"]`
> - **P2-5 `_unique_path` 先查后写**：`exists()` 与 `write_bytes` 之间没有原子性，两次并发
>   导出（连点 / 双窗 / 桥接脚本 + 界面）算出同一个目标 ⇒ 后到的先截断再写，先完成的文件被
>   覆盖，两边都报成功；`/api/download_to` 的 `.part + os.replace` 同样会覆盖（rename 覆盖）。
>   修法：新增 `_open_exclusive()`，**O_EXCL 一次完成「判重 + 占位」**，抢输的一方顺延
>   `_1/_2`；三处调用（批量导出 / 另存为 / 导出 JSON 自动落盘）统一改用它
>
> **配套**：前缀比较抽成 `_dir_cmp()`（先 `rstrip` 再补分隔符 —— `D:\lib` 不再命中
> `D:\library`，盘根也不会拼成 `D:\\`），四处统一口径；前端 `mvToastMigrate` 新增两类提示
> （冲突条数 / 备份没写成），并去掉「没找到条目就提前 return」—— 否则只有冲突信息时一声不响。
>
> - 门禁 `tests/p1fix_migrate_20261017_check.py` **42/42**（A 段 20 静态 + B 段 22 进程内实测，
>   `EXPECT_N` 条数对账，~2s ⇒ 快门）· 负控 `dev/p1fix_migrate_negctl.py`
>   **20/20 注入全部咬住期望断言** + ALL CLEAN + 复绿
> - 关键实测：`_migrate_run` 端到端（真造旧根/新根 + `favorites.json`，验迁移结果、冲突计数、
>   `.mig-bak` 内容）· 两种遍历顺序分别验「保留现值 + 计数 1」· `mock` 造备份写失败 →
>   `bak_failed` 有值 · `_open_exclusive` 连续两次拿到 `a_1` / `a_2` · `batch_export` 连续两次
>   同名导出得到两份，且目标目录里预置的同名文件**逐字节不变**
> - ⚠️ **负控抓出门禁自身一条空转判据**：N15（删掉「失败清残」）首轮没咬住 B19 —— 因为 mock
>   返回了一个**根本不存在的路径**，`not exists()` 恒真。修法是让 mock 真的在盘上建文件。
>   教训：判据里凡是「某文件不存在」，都要先确认测试真的造出过那个文件
> - **有意取舍**：① `_migrate_recent_prefix` 不做二次去重（recent 是易失记录，反向遍历多一条
>   只多一次画面）；② `batch_export` 不用 `.part + rename`（rename 会覆盖，等于把问题挪个位置）；
>   ③ 回收站还原仍用 `_unique_path`（`shutil.move` 无法独占创建，且是用户单点操作）
> - **用户可见口径（发版说明必须写）**：迁移后可能多一条提示「N 条记录在新旧目录下都存在，
>   已保留当前目录的版本」，或「迁移前的备份没写成」。前者是**以前会静默丢数据**的位置，
>   后者意味着这次没有退路
> - **回归**：`--tier quick --changed server.py,frontend/js/app.js` 计划 **67 门**。驱动跑到
>   `p0fix_shell_20261009_check` 时整套挂死（该门会 `/api/restart` 起常驻后端，新进程继承了
>   驱动的 `capture_output` 管道 ⇒ 驱动等不到 EOF、无汇总退出；特征是日志停在它前一门 +
>   该门输出文件 0 字节）。该门**单跑 3 次全绿（18/18）**，剩余 **14 门改单跑，全部通过**；
>   两轮结果一致，唯一红仍是 `p1bfix_dialog_a11y_check`（既有腐化）。本批直接靶面全绿：
>   `p1fix_stripmeta_20261017_check` 65/65 · `p1fix_datasafe_20261009_check` 65/65 ·
>   `p1fix_httpsec_20261010_check` 52/52 · **`download_check` 22/22**（含「重名自动 `_1`
>   后缀」一条，正好验了独占创建没把顺延逻辑改坏）；登记体检 **GATES 105 · ALWAYS_QUICK 51**

---

> **第 12 级（F7 前端「批量 / 浮层」P1 ×4 · 2026-10-17 再续，仍属 V2.12.9）**
>
> 前三批都在 `server.py`，这批换模块收 F7。4 条 P1 的共同形状不是「崩了」，是
> **用户动作发出去了、界面没跟上，而且失败时一声不响**。
>
> - **P1-1 标签筛选下删完，卡片还在网格里**：`applyFilter()` 的源是
>   `tagFilterActive && S.tagView ? S.tagView : S.items`，而批量删除只清了 `S.items`。
>   于是提示「已删除 N 个」，卡片照样渲染；点开是一张已不在磁盘的图，再勾选再删必然全失败。
>   同文件的 `purgePaths`（查重删除走的那条路）本来就把 `S.items / S.tagView / S.metaMap /
>   batchSel` 一起清并 `++viewGen` —— **两条删除路径两套口径**。
>   修法：统一走 `purgePaths([...dead])`
> - **P1-2 删除执行期可重入**：`updateBatchBar()` 只看选中数，所以整个过程 `#bDel` 一直可点，
>   第二次确认把**同一批路径**再提交一遍，最后同屏两条互相矛盾的 toast，其中「已删除 0 个」
>   那条带的撤销点了必然失败。修法：`BATCH_DEL_BUSY` **并进 disabled 判据**（不是 onclick
>   里手写一次 `disabled=true` —— 会被下一次 `updateBatchBar` 直接解掉）+ 回调守卫 +
>   `finally` 复位；`#bExp` / `#bTag` 同步锁
> - **P1-3 批量选择期间点刷新 = 勾选全没**：`mvForceRefresh` 防了连点与单图模式，唯独没防
>   `batchOn`，一路走到 `load()` 里的 `if(batchOn) setBatch(false)` —— 几十上百个勾选消失，
>   **全程没有任何提示**。同文件 `pollDir` 早就写了 `if(... || batchOn ...) return;`。
>   修法：同口径拦截 + 一句能读懂的提示（静默不动会被当成「刷新按钮坏了」）
> - **P1-4 连点「开始扫描」发起多次全库扫描**：按钮点完不 disabled、也没有令牌。9700 张量级
>   每次几十秒，连点 3 次＝3 个感知哈希扫描并发；且 `groups` 由**最后返回**的响应决定，
>   慢的旧响应后到会盖掉新结果（界面与 `#dStat` 对不上）。
>   修法：`dupTok`（同弹窗新旧顺序）+ `gv=viewGen` 快照（期间切过目录）**两道令牌各管一件事**，
>   成功与 catch 分支都守卫，`finally` 里只在 `tok===dupTok` 时恢复按钮
> - **顺带**：一个都没删掉时不再挂「撤销」按钮（点了必然报「回收站里找不到」，同 P0-17 纪律）；
>   失败/被截断的条目**保留勾选**，用户可以直接重试
>
> - 门禁 `tests/p1fix_reentry_20261017_check.py` **33/33**（A 段 20 静态 + B 段 13 CDP 实测；
>   自起隔离服务 + headless Edge 真点按钮，~40s ⇒ 慢门，只登记进 GATES）
>   · 负控 `dev/p1fix_reentry_negctl.py` **16/16 注入全部咬住期望断言** + ALL CLEAN + 复绿
> - 关键实测：标签筛选下批量删 2 张 → `{inTag:0, inView:0, inItems:0, cards:0}`；
>   执行期 `{busy:true, del:true, exp:true, tag:true}` 且再点不弹确认框；整段 `/api/delete`
>   只 **1** 次；批量选择中点刷新 → `{on:true, sel:3}` + 「批量选择中：请先退出批量（Esc）再刷新」；
>   连点 3 次「开始扫描」→ 只 **1** 个 `/api/dupes`，状态栏落在「扫描 7 张，发现 1 组相似」
> - ⚠️ **有意保留**：`#bTag` 只在执行期 disabled，空闲时维持「没勾选也能点进去看提示」的原行为
> - **用户可见口径（发版说明必须写）**：批量选择期间点刷新/按 R 会提示「请先退出批量」而不再
>   刷新（以前是静默把勾选全清掉）；批量删除期间「删除 / 导出 / 标签」三个按钮会变灰，
>   等这一批完成再恢复
> - **回归**：`dev/auditfix_regress.py --tier quick --changed frontend/js/batch.js,frontend/js/extras.js`
>   ⇒ 快门 51 + 影响面 10 = **61 门**（12.6 分钟）⇒ **失败 1 / 61**，另 3 门 rc=2 环境缺料。
>   唯一那条仍是 `p1bfix_dialog_a11y_check`（PASS 69 · FAIL 2，既有腐化，本批未动 `app.js`，
>   隔离复跑仍红 ⇒ 非抖动）。本批新增门禁在回归里自跑 **33/33（19.6s）**；
>   相关既有靶面全绿：`delmode` 42/42 · `delmode_ui` 21/21 · `p1bfix_recycle` 63/63 ·
>   `vidpause` 15/15 · `p1fix_datasafe` 65/65 · `pAfix_e6` 112/112 ·
>   `toast_avoid` / `h5_toolmenu` / `p0fix_20261009` 全通过。登记体检
>   **GATES 106 · ALWAYS_QUICK 51**

> **第 13 级（F6 前端「导航 / 大图查看器」P1 ×3 · 2026-10-17 再续，仍属 V2.12.9）**
>
> 上一批收 F7 的批量/浮层，这批收 F6 的大图舞台。3 条 P1 的共同形状不是「三件事」，
> 是**一条纪律只落了一半** —— `#stage` 既装 `<img>` 又装 `<video>`，而两次修补都只修了
> 当时报案的那一种媒介。
>
> - **P1-1 已翻走的大图请求没有任何取消动作**：视频早有 ε-2 的显式释放
>   （`pause → 断 src → load`），图片这条路**什么都没有** —— `stage.innerHTML=""` 只是把节点
>   摘出 DOM，已起手的资源获取不保证停。审计实测：同一 JS 回合连开 4 张 705 KB 的 PNG，
>   其中一张被**完整下完**（`transferSize ≈ 文件全长`），另两张只收到响应头；
>   是否中止完全取决于浏览器内部调度。HTTP/1.1 同域并发上限 6 ⇒ 已翻走的图占住坑位，
>   用户真正要看的那张排在后面；外接盘还会被反复唤醒。
>   修法：新增 `_stageImg` / `_abortImg()` / `releaseStageImg()`，`openLb` 切条目与 `closeLb`
>   关大图**共用同一份**；`clearPrefetch()` 从「只把数组置空」改成**逐个中止**
> - **P1-2 视频加载/解码失败时舞台全黑，一声不响**：图片分支早有 `img.onerror` 渲染
>   `.lb-fail` 卡片，视频分支没有 `error` 处理器 ⇒ 文件被移走 / 外接盘离线 / 格式浏览器解不了 /
>   文件损坏时，用户看到「黑屏 + 一套点了没反应的控件」（`#vidBar` 照常亮着），只能以为程序卡死。
>   修法：补 `v.onerror`（**挂在 `v.src=` 之前**），失败时先摘处理器防递归 → 按 `error.code`
>   给中文原因 → 收 `#vidBar` 的 `on` 类 → 收中央播放按钮 → 渲染 `.lb-fail`
> - **P1-3 `onloadedmetadata` 覆盖了 `bindVidBar` 刚挂上的 `syncT`**：`onXX` 是**单值属性**，
>   后赋值的赢。于是 `#vTime` / `#vSeek` 在拿到元信息那一刻不再刷新，只能等播放中的
>   `timeupdate` 才补 ⇒ 自动播放被浏览器策略拦下、或元数据比首帧晚到时，时长与进度条
>   一直停在 `0:00 / 0:00`。
>   修法：改成 `v.addEventListener("loadedmetadata", …)`，与 `bindVidBar` 的属性赋值**并存**
>   （修覆盖 ≠ 删掉其中一方）
>
> - ⚠️ **中止用 `removeAttribute("src")`，不是 `im.src=""`** —— 后者按 HTML 规范会解析成
>   文档 URL，反而对页面自身再发一次请求（Chrome 上真会）。审计建议里写的是 `src=""`，按规范改了
> - ⚠️ **有意保留**：不采用「`AbortController` + `fetch → createObjectURL`」那条更彻底的路 ——
>   它会改掉 `/api/file` 整条缓存口径（`v=` 版本号、Range、视频不走这条路），
>   收益只是「能确认取消」。本批取「显式中止」这一档，与视频那条纪律同构
> - 门禁 `tests/p1fix_navview_20261017_check.py` **35/35**（A 段 20 静态 + B 段 15 CDP 实测；
>   自起隔离服务 + headless Edge，~35s ⇒ 慢门，只登记进 GATES）
>   · 负控 `dev/p1fix_navview_negctl.py` **17/17 注入全部咬住期望断言** + ALL CLEAN + 复绿
> - 关键实测：翻页后旧 `img` 的 `src` 属性为 `null`、`isConnected=false`，而当前这张 `src` 仍在；
>   清预取时队列里两个 `Image` 的 `src` 双双变 `null`；打开 4 KB 随机字节的 `bad.mp4` 后 3 秒
>   读到 `{fail:true, txt:'视频加载失败「bad.mp4」格式不受支持或文件已损坏', bar:false, playHidden:true}`；
>   合成 `loadedmetadata` 后 `#vTime = "0:03 / 0:12"` 且 `String(v.onloadedmetadata)` 仍是 `syncT`
> - **用户可见口径（发版说明必须写）**：大图里快速翻页不再让已翻过的图继续占带宽（翻页更跟手）；
>   视频打不开时会显示「视频加载失败」并说明可能原因（以前是黑屏 + 一排点了没反应的按钮）；
>   视频打开后时间/进度条会立刻显示真实时长（以前要等播放一下才从 `0:00 / 0:00` 跳出来）
> - **回归**：`dev/auditfix_regress.py --tier quick --changed frontend/js/viewer.js,frontend/js/nav.js`
>   ⇒ 快门 51 + 影响面 9 = **60 门**（12.9 分钟）⇒ **失败 1 / 60**，另 3 门 rc=2 环境缺料。
>   唯一那条仍是 `p1bfix_dialog_a11y_check`（PASS 69 · FAIL 2，既有腐化，本批未动 `app.js`，
>   隔离复跑仍红 ⇒ 非抖动）。本批新增门禁在回归里自跑 **35/35（14.2s）**；
>   相关既有靶面全绿：`pAfix_batch_e2` 92/92 · `vidpause` 15/15 ·
>   `toast_avoid` 全通过 · `wipe_align` 18/18 · `solo_ui` 66/66 · `pAfix_e5` 120/120 ·
>   `mv_rootsel` PASS。登记体检 **GATES 107 · ALWAYS_QUICK 51**
> - ⚠️ 本批改了 `frontend/js/{viewer,nav}.js` ⇒ 桌面版仍需重编才生效；
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期

> **第 14 级（F6 前端「导航 / 大图查看器」P2 ×6 · 2026-10-17 再续，仍属 V2.12.9）**
>
> 上一批收 F6 的 P1（舞台释放纪律与失败反馈），这批收同文件的六条 P2。它们的共同形状是
> **「边界上没人管」** —— 去抖、手势、尺寸、列表两端、空值，平时都不出事，一碰边界就变成
> 「界面不对」或「点了没反应」。
>
> - **P2-1 切目录没有去抖**：连点 5 次「返回上级」就真发 5 个 `/api/list`（真实库一条是 MB 级），
>   外加 5 次「加载中…」。`load()` 的世代令牌只保证**正确性**（旧响应不覆盖新视图），不减少请求。
>   另有一处口径不一致：`/api/root` 是后端侧立即生效的，而切换入口 await 回来既不查令牌也不查
>   当前根 ⇒ 两次切换乱序时「提示说切到 A、界面其实是 B」。
>   修法：新增 `loadCoalesced()`（220ms 合并，**窗口期内只换目标**，到点发一次），四个触发点
>   （根切换 / 目录选择器「选择此目录」/ 返回上级 / 含子目录）全部改道；新增 `switchRoot()` 令牌，
>   两个根切换入口共用
> - **P2-2 放大后拖拽平移，松手落到舞台空白，大图被关掉**：`click` 的目标取「按下与抬起的最近共同
>   祖先」—— 按下在图上、抬起到图外，目标就是 `#stage`，正好命中「点空白关大图」。
>   修法：捕获阶段加一层「拖拽尾巴」豁免 —— 位移 > 3px 才吞掉紧随的一次 click；对照组
>   （不拖、直接点同一位置）照常关闭
> - **P2-3 触屏上放大后既不能平移也不能缩放**：CSS 早已 `touch-action:none`（把浏览器兜底手势关了），
>   代码里却一个 touch/pointer 监听都没有 ⇒ 比不禁还差。
>   修法：鼠标仍走原路径（零改动），新增 `pointerdown/pointermove/pointerup` 支持**单指平移**与
>   **双指捏合**（按两指距离比算倍率、以中点为锚；松开一指后按剩余那指重设起点，不跳变）
> - **P2-4 `zoomFit` 只算一次、平移没有边界**：拖窗口 / 按 P 开合详情面板 / 旋转屏幕后，
>   徽标百分比、双击「100%」、放大上限全是旧值；图还能被拖出视口再也拖不回来。
>   修法：`apply()` 统一 `refit()`（用**布局**尺寸 `offsetWidth`，不是变换后的 rect）+ `clampT()`
>   （内容小于视口强制居中，大于视口最多拖到边缘贴齐），并用 `ResizeObserver` 跟随尺寸变化
> - **P2-5 翻到首张 / 末张静默不动**：`while` 不成立就直接返回，用户以为按键失灵；
>   `S.idx=-1`（视图刚重建）时按 ← 连循环都不进。
>   修法：越界给「已经是第一张 / 最后一张」（600ms 内不刷屏）；无定位时 ← 与 → 一样从第一个可开项开始
> - **P2-6「打开位置」是同组唯一没有空值保护的按钮**：条目已不在列表时 `it.path` 抛错，
>   且在 async 里 ⇒ 无人处理的 rejection，**零提示**。
>   修法：补守卫并给「当前条目已不在列表中」（同组统一口径：拦住必须给理由）
>
> - ⚠️ **过期标志用时间戳，不用 `setTimeout(0)`**：定时器在后台 / 无头环境会被节流几百毫秒，
>   标志活过头会把用户**下一次**真实点击也吞掉。本批首版就是这么错的，被 B 段对照组当场抓出
> - ⚠️ **没有把 `touch-action` 改成 `pinch-zoom`**：那会让浏览器缩放**整个页面**（工具栏一起放大），
>   不是「看图的局部」。手势既已自己接管，就不能把这个也放开
> - 门禁 `tests/p1fix_nav_p2_20261017_check.py` **39/39**（A 段 23 静态 + B 段 16 CDP 实测；
>   自起隔离服务 + headless Edge，~35s ⇒ 慢门，只登记进 GATES）
>   · 负控 `dev/p1fix_nav_p2_negctl.py` **22/22 注入全部咬住期望断言** + ALL CLEAN + 复绿
> - 关键实测：连调 5 次只发 **1** 次 load 且目标是最新参数；两次根切换并发时先发的返回 `null`；
>   放大后拖 420px 在 `#stage` 松手 ⇒ 大图**没关**（对照组单击同一位置 ⇒ 照常关）；
>   单指拖 (70,40) ⇒ translate 跟随、倍率不变，两指张开 2.5 倍 ⇒ 倍率 1.44 → 3.6；
>   视口 1068→700px 徽标 `149%`→`52%`、还原回 `149%`；拖 6000px 后位移恰被夹到边界；
>   末张/首张各给提示；`S.idx=-1` 按 ← 真的打开第一张；条目丢失时 `unhandledrejection=0` + 有提示
> - **用户可见口径（发版说明必须写）**：连续点「返回上级」/ 切换目录不再重复请求（外接盘上明显更跟手）；
>   放大后拖动图片、松手不会再莫名其妙退出大图；触屏设备上放大后可以单指拖动、双指缩放；
>   改窗口大小或开合详情面板后，右上角的缩放百分比仍然准；翻到头会提示「已经是第一张 / 最后一张」
> - **回归**：`dev/auditfix_regress.py --tier quick --changed frontend/js/viewer.js,frontend/js/nav.js,frontend/css/viewer.css`
>   ⇒ 快门 51 + 影响面 15 = **66 门**（14.8 分钟）⇒ **失败 1 / 66**，另 3 门 rc=2 环境缺料。
>   唯一那条仍是 `p1bfix_dialog_a11y_check`（PASS 69 · FAIL 2，既有腐化，本批未动 `app.js`，
>   隔离复跑仍红 ⇒ 非抖动）。本批新增门禁在回归里自跑 **39/39**；
>   相关既有靶面 **0 / 9 失败**：`solo_ui` · `vidpause` · `wipe_align` · `toast_avoid` ·
>   `mv_rootsel` · `pAfix_e5` · `pAfix_e7` · `h2_ghostctl` · `p1fix_navview`。
>   登记体检 **GATES 108 · ALWAYS_QUICK 51**
> - ⚠️ 本批改了 `frontend/js/{viewer,nav}.js` ⇒ 桌面版仍需重编才生效；
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期
> - **下一批 = 审计 P1 剩余 36 条 · P2 剩余 85 条**（P1 已达 34/70 · P2 已达 11/96）
>
> ---
>
> **第 15 级（B7 后端「统计口径 / 视图 / 批量导出」· 2026-10-17 再续，仍属 V2.12.9）**
>
> 这批的形状是**「同一件事有两份口径，而只有一份被人看见」**，外加一条「大文件整份进内存」。
>
> - **P1-1 统计的诚实没人听见**：`media_census` 早就带 `stale` / `unreadable` / `error` 三件套，
>   但 `nav_stats` 组装返回值时只取了三个数字 —— 于是在**索引构建期**（外接盘上万张图常达数分钟）
>   界面把一份旧值当此刻的真值；而 stale 分支不更新缓存时间戳 ⇒ 数字被**冻结**在构建开始前那一瞬。
>   根目录掉线时更糟：底层返回 `0 + error`，`error` 被丢掉，界面只剩一个干净的「0 张」——
>   用户看到的不是「盘没挂上」，而是「我的图全没了」。
>   修法：`nav_stats` 透传三件套；旧值复用加 **60 秒上限**（到点放行一次真扫）；
>   前端把两种状态分开说 —— 读不到显示 **「—」**（不给 0）并首次弹出原因，
>   旧值显示 **「≈」** 并在提示里写明「索引构建中，约每分钟更新一次」
> - **P1-2 大视频导出整份进内存**：`read_bytes()` + `bytearray()` + `bytes()` 三份 ⇒ 峰值约
>   3× 文件大小。触发的是 `MemoryError`，**不是 OSError**，`except OSError` 抓不到 ⇒ 500，
>   而 `failed[]` 随异常一起消失（已导出成功的文件连回执都没有）。`/api/save_download` 更彻底：
>   连「不剥离、原样复制」都先整份读进内存。
>   修法：mp4 的剥离本来就是**等长清零**（不能删字节，否则 `stco/co64` 偏移表全失效）⇒
>   改成「只读盒头算计划 → 就地/边发边写零」，内存与文件大小无关。三条大文件路径（导出 /
>   另存为 / 浏览器下载）全部改道；导出循环的兜底从 `except OSError` 扩到 `except Exception`
>   并把原因记进 `failed`
> - **P1-4 同一批路径数了两遍**：`_alive_counts` 刚做完 isfile，`mark_stats` 又对同一批再走一遍
>   （注释写着「三处收进缓存」，实际是四处）。修法：一遍扫出「三个计数 + 各状态计数 + 仍在集合」，
>   谁都不许再数第二遍
> - **P2-2 / P2-3 口径分叉**：`mark_map` 是全量口径而 `marked` / `marks` 是存在性口径 ⇒
>   「左栏 3、网格亮 5 个角标、点进去 3 条」；alive 计数只判 isfile 而视图还要求媒体扩展名 ⇒
>   计数比列表多。修法：统一到 `_is_media_alive()`（媒体扩展名 + isfile），`mark_map` 改从仍在集合构造
> - **P2-1 缓存失效只做了一半**：`census_invalidate` 只清目录普查，不清「收藏/最近/已标记」的
>   在盘计数 ⇒ 应用外删文件后「目录数已重算、收藏数还是旧的」最长 10 秒。顺带补上
>   「重扫 / 重建索引」也失效它（否则点了重扫，左栏总数最长 45 秒不动，表现为「点了没反应」）
> - **P2-6 / P2-7 导出与落盘的细节**：导出件不保留 mtime（拍摄/生成时间丢了）、同一路径导出两份、
>   目标目录填成应用数据/回收站目录时照写不误（会被「目录占用」统计进去、清缓存时一起删）；
>   `_save_json` 没有 flush/fsync（断电可能留半截 JSON），写失败还会把 `.tmp` 永久留在数据目录
> - **门禁** `tests/p1fix_b7stats_20261017_check.py` **57/57**（A 段 31 静态 + B 段 26 实测，
>   含自起隔离服务跑三条 HTTP 路径与 36MB 文件的峰值内存断言）·
>   负控 `dev/p1fix_b7stats_negctl.py` **26/26 注入全部咬住期望断言** + ALL CLEAN + 复绿
> - **关键实测**：36MB 的 mp4，剥离期内存峰值增量 **0.01MB**（旧实现约 3× 文件大小）；
>   文件版与内存版输出**逐字节相同**、长度不变、`mdat` 未动；用 **7 字节**的块喂流式改写
>   （故意跨块边界）结果与就地改写一致；下载 clean 的响应长度与原文件相等、`X-Clean-Applied: 1`、
>   文件名 `_clean`、残留扫描为空；另存为 clean 无 `.part` 残骸；收藏/标记里混入 `.txt` 时
>   左栏与列表终于对得上；构建期数字每分钟左右追上一次磁盘
> - **用户可见口径（发版说明必须写）**：盘符消失 / 权限不足时，左栏不再显示「0 张」而是「—」
>   并说明原因；索引构建期间数字会带「≈」并约每分钟刷新一次；导出大视频不再中途失败、
>   失败时也能看到哪些成功了；导出件保留原始修改时间；同一张图勾两次只导出一份
> - **回归**：`--tier quick --changed server.py,frontend/js/settings.js,frontend/js/batch.js`
>   ⇒ 快门 51 + 影响面 23 = **74 门**（17.2 分钟）⇒ **失败 1 / 73** + 4 门 rc=2 环境缺料；
>   唯一红灯仍是 `p1bfix_dialog_a11y_check`（PASS 69 · FAIL 2，既有腐化，隔离复跑仍红 ⇒ 非抖动）；
>   `p0fix_shell_20261009_check` 按既有纪律单跑（14.0s 全通过）；本批新门禁在回归里自跑 **57/57**；
>   相关既有靶面 **0 / 10 失败**
>   （`p0fix_20261009` · `pAfix_e11` 45/45 · `batchac_ui_perf` 58/58 · `p1fix_stripmeta` 65/65 ·
>   `p1fix_migrate` 42/42 · `download_check` 22/22 · `idx_building` · `h7_count_denom` ·
>   `p1fix_f2` · `dirusage_invalidate`）。登记 **GATES 109 · ALWAYS_QUICK 51**
> - ⚠️ 本批改了 `server.py` + `frontend/js/{settings,batch}.js` ⇒ 桌面版仍需重编才生效；
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期
> - **下一批 = 审计 P1 剩余 32 条 · P2 剩余 80 条**（P1 已达 38/70 · P2 已达 16/96）
>
> ---
>
> **第 17 级（B2 提示词解析 / 模板合成 · 2026-10-17 续，仍属 V2.12.9）**
>
> 这一批 11 条没有一条会崩、会报错、会留日志。它们的共同形状是**「部分成功」没有回执**：
> 接口照样回 `ok:True`，用户拿到的工作流是**一半本图参数 + 一半模板默认值**，而界面上无从分辨。
>
> - **导出的工作流里 seed 被悄悄改写**：`_num` 走 `float()` 中转（53 位有效位），
>   `2^64-1` 变成 `…616`。种子一改，导出的工作流就**永远复现不出原图**，而界面一切正常。
>   ComfyUI / A1111 两条来源都会中招。现在整数目标先走 `int()` 直转，实测 `2^64-1` 原样保留
> - **深链参数整段丢失**：采样器 / 步数 / seed 挂在连线链上时，超过 6 层就静默放弃
>   （rgthree「To String」这类中转节点串联很容易超）。上限提到 24 层，**超过时记进回执**
>   并告诉用户「部分参数经多层连线传递，未能读取：步数」
> - **A1111 提示词被自己的正文吞掉**：参数块按「第一个行首 `Steps:`」定位，
>   提示词里只要有一行 `Steps: 20 是我常用的设置`，后面的正文和 Negative prompt 全变成步数的值。
>   改为按**最后一个**参数块定位
> - **`NaN` 会让整个响应不是合法 JSON**：`CFG scale: nan` 或 prompt 里的 `NaN` 会被 `json.dumps`
>   写成裸 `NaN`，前端 `JSON.parse` 直接抛错、ComfyUI 也拒收，而服务端仍回 `ok:True`。
>   加了三道闸（转换层 / 导出层 / 响应层），出口一律严格序列化
> - **一个坏模板文件能让整个模板列表 500**：模板目录是用户可写的，里面放一个 `null`、
>   一个顶层数组、或 `"nodes": [1,2]`，旧代码就会抛 `AttributeError` ⇒ 「选模板合成」整体不可用。
>   现在三层类型守卫，坏文件只影响它自己那一条（`compatible:false`）
> - **模板名里带盘符能读到目录外的文件**：`C:secret.json` 不在旧正则的排除集内，
>   ComfyUI 装在非 C 盘时会按进程目录解析 ⇒ 把任意 `.json` 读出来套上参数回给前端。
>   现在只禁路径语法字符（冒号/斜杠/`..`/控制字符）+ 一次 resolve 归属校验。
>   ⚠️ 中文模板名（「我的放大流程.json」）**照常可用** —— 没有采用「只允许 ASCII」的收紧方式
> - **「哪些参数没写进去」现在会说**：`_num` 转不动（`20 步` / `7,5` / `N/A`）、模板缺对应节点、
>   尺寸非法（`0 x 0` / 十万级）、LoRA 槽位不够 —— 全部进回执，导出成功后弹一条
>   「有 N 项参数没写进模板：…」。**导出行为本身不变**（该写的照写），只是不再假装全写进去了
> - **负向提示词不再冒充**：本图负向确认为空（CFG=1 / Flux 常见）时，模板里作者写的负向会被
>   清成空串；只有「解析不到」才保留模板原值
> - **`<lora:...>` 标签不再人间蒸发**：提示词里的标签会被从正文剥离，旧逻辑只在「加载器没给
>   LoRA」时才回填 ⇒ 两者并存时这份 LoRA 正文里没有、列表里也没有。现在合并去重
> - **门禁** `tests/p1fix_parsetpl_20261017_check.py` **66/66**（A 段 33 静态 + B 段 33 实测，
>   含自起隔离服务跑 `/api/templates`、`/api/export_save`、`/api/export`）·
>   负控 `dev/p1fix_parsetpl_negctl.py` **31/31 注入全部咬住期望断言** + ALL CLEAN + 复绿
> - **用户可见口径（发版说明必须写）**：用模板合成工作流时，如果某些参数没能写进去
>   （模板节点不匹配 / 数值格式不认识 / 尺寸不合法），导出后会明确提示是哪几项；
>   在此之前这些情况是完全无声的 —— 你可能一直在用「一半是模板默认值」的工作流而不自知
> - **回归**：`--changed server.py,frontend/js/nav.js` ⇒ 快门 51 + 影响面 22 = **73 门**（`p0fix_shell_20261009_check` 按既有纪律单跑）· 16.1 分钟 · **失败 1 / 72**（`p1bfix_dialog_a11y` PASS 69 · FAIL 2，登记在册的既有腐化，隔离复跑仍 rc=1）+ 4 门 rc=2 环境缺料（v29_e2e / v2107_e2e / copy_prompt / prompt_fix）；单跑的 shell 门 **14.2s 全通过**；本批新门禁在回归里自跑 **66/66**
> - 相关既有靶面 **0 / 8 失败**（`v2129_expsave` · `p1fix_b7stats` 57/57 · `p1fix_tagstat` 41/41 · `pAfix_e7` · `pAfix_e5` · `p1fix_navview` · `pAfix_batch_a` · `h2_ghostctl`）。登记 **GATES 111 · ALWAYS_QUICK 51**
> - ⚠️ 本批改了 `server.py` + `frontend/js/nav.js` ⇒ 桌面版仍需重编才生效；
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期
> - **下一批 = 审计 P1 剩余 28 条 · P2 剩余 73 条**（P1 已达 42/70 · P2 已达 23/96；
>   按 raw 口径 P2 剩 102 条）。本批收的是 B2 整族，B2 至此**全部闭环**


> **第 28 级（「手快」的代价 · 2026-10-20，仍属 V2.12.9）——审计 P2 收官**
>
> 这一批的十四条全部发生在用户**手快**的那半秒里：连按回车、连点两个标签、
> 按 Esc 想取消、窄屏上够不到按钮、三条失败详情同时展开、一次还原几百条。
>
> **重复请求 / 乱序响应**
> - 大图打标签：连按两次回车，第二个请求在第一次响应回来前就发出去了（去重读的是
>   尚未回写的列表）⇒ 重复请求 + 两条一样的提示。加在途集合（同一张图同一个标签只放一发）
> - 标签统计：连点标签时 `/api/tags_list` 的响应可能乱序，慢的旧回调会把左栏整片
>   重写成旧数字。补世代令牌
> - 批量导出：`btn.disabled` 挡得住鼠标、挡不住 Enter —— 实测连按 3 次发出 3 个导出请求，
>   同一批文件被复制成 `_1/_2/_3`。加单飞闸 + 底栏「正在导出 N 个文件…」
>
> **标签名与去重口径**
> - 标签名规则此前只存在于后端：输错只能得到一句「无效的标签名」，分不清是字符非法、
>   太长、还是单层太长。现在前端给出**具体原因**（哪个字符 / 总长多少 / 哪一层超了 16 字）
> - 去重口径与后端对齐成**精确比对**（原来前端按小写比，`Cat` 存在时 `cat` 会被前端拦下、
>   后端却允许共存）
> - 批量贴标签后的内存同步改用**服务端回传的真实成功清单**：被删除/移出库的路径原来
>   也会在卡片上显示「已贴上」，磁盘上一个字都没有
>
> **Esc 与窗口**
> - 在确认框里按 Esc，原来会连带退出批量模式并清空全部勾选（事件冒泡到 document 的
>   批量分支）—— 现在框开着时 Esc 只关框
> - 回收站「全部还原」：N 条就是 N 次串行请求，期间没有任何进度；中途关掉弹窗也照样
>   在暗处跑完。现在底栏显示 `正在还原 x/N`，关窗即停
>
> **窄屏 / 矮屏**
> - 批量条 ≤900px 改折行：「删除所选」「退出批量」不再被挤出可视区
>   （原来靠横向滚动，实测 `elementFromPoint` 根本取不到它们）
> - 同屏 3 条展开的失败详情高 800+px，而提示栈向上生长且没有高度上限 ⇒ 顶部被切掉。
>   现在有 `max-height` 且可滚动
>
> **其它**
> - 收藏夹「分类」在筛选状态条上没有 chip（判据写的是 `type==="fav"`，而这个值早已没有
>   写入路径）⇒ 改判真实状态 `favMode`；两处死分支删除；左栏分类切换收归 setter
> - 搜索条件删一条时，原来用 `key:value` 重新拼串，含空格/引号的条件会被改写或吞引号。
>   现在记住原始 token、按原样拼回
> - 提示词搜索路径补 `syncFiltersUI()`（统一推值点的最后一个例外）
> - 查重删除的「已删集合」改成以服务端 `deleted` 数为界（与批量删除同口径）——
>   **同一文件里有两处**，审计只点了其中一处，都修了
>
> - **门禁**：`tests/p1fix_front3_20261020_check.py` **16/16**（14 静态 + 2 条 node 实测）
> - **负控**：`dev/p1fix_front3_negctl.py` **16/16 注入全部咬住** + 8 文件 md5 逐字节还原
> - **回归**：本轮 `--changed` **刻意不含 `server.py`**（它会把 `p0fix_shell` 拉进来，
>   那门自起新进程接管端口会让驱动挂住）⇒ 两段跑 + 单跑 shell：前端面 **84 门**
>   （首轮 1 红 = `audit_fav_idx` 判据过期，改走真实入口 `loadFavView()` 后 rc=0）·
>   server 面 **35 门 0 红** · `p0fix_shell` 单跑全通过。另有 4 门 rc=2 环境缺料
>   （要打包好的 exe 或外接图库在场）。登记 **GATES 122 / ALWAYS_QUICK 59**
> - 既有靶面全绿（`tagstat` · `e5` 120 · `e6` 112 · `filter_chain` · `guards` 47 ·
>   `e3a` 45 · `timerbudget` 8 · `toast_avoid` 56 · `h2` · `b4` · `f5` 42 · `f2` 28 ·
>   `recycle` 63 · `datastore` 31 · `index` 21 · `front` 14 · `front2` 12 · `bridge` 64 ·
>   `handler` 62 · `migrate` 42 · `stripmeta` 65 · `datasafe` 65 · `httpsec` 52 ·
>   `solo_api` 31 · `b7stats` 57 · `parsetpl` 66 · `batch_a`）
> - ⚠️ 本批改了前端 + `server.py` ⇒ 桌面版仍需重编；源码 zip 已过期
> - ✅ **审计 P2 到此清零**（P0 18/18 · P1 70/70 · P2 129/129 全部闭环）


> **第 27 级（定时器没有出口 · 2026-10-19，仍属 V2.12.9）**
>
> 这一批全是「长期行为」问题：它们不会立刻出错，而是让界面在几分钟/几小时后变形，
> 或者让用户正在拖的滑块每 0.8 秒弹回去一次。
>
> **轮询/计时器必须有「清 + 重建」的成对出口**
> - 内容检测的 800ms 轮询：失败到上限之后原来**不清定时器**，而每个 tick 又带 quiet
>   （不再提示）⇒ 扫描早结束了，界面还在每 0.8 秒发一次请求并重绘
> - 设置页的 `/api/sysinfo` 轮询：原来**一次失败就把链断掉**（续链的收尾在函数尾部，
>   catch 里直接 return），索引进度条永久定格在旧数字。现在失败续链 1.5s/次、上限 5 次，
>   首次失败底栏提示、耗尽后再明确报错
> - 左栏「位置」树的 350ms 定时器：只在 `pagehide` 里 clear、`pageshow` 不重建 ——
>   一旦文档进了 bfcache（跳到外链再后退回来），回来的是个「定时器已被杀」的页面：
>   位置树不再扩建、胶片条不跟大图、标签导航不重绘，只能强刷
>
> **不要再夺走用户正在操作的控件**
> - 内容检测扫描期间，配置面板每 800ms 重建一次档位下拉、并把阈值滑块写回服务端旧值
>   ⇒ 正在拖的滑块**每 0.8 秒弹回**，最后还提示「阈值 X 已生效」，而 X 是旧值。
>   现在：下拉只在内容真的变了时重建，焦点在控件上时一律不回写
>
> **骨架屏 / 方向键 / 失败态**
> - 图片骨架兜底原来是一个**全局单例** 6 秒计时器：第 2 批及以后续载的卡片沿用第一批的
>   截止点，慢盘上可能刚挂上骨架零点几秒就被摘掉，而图一张都没到。改成每张卡自己的计时器
> - 网格方向键每次按键都全量重建卡片数组（实测 600 张 0.7ms / 2500 张 3.3ms，线性增长）。
>   现在左右走兄弟节点、Home/End 走首尾扫描，**只有上下**才建一次数组
> - 目录打不开（不存在 / 无权限 / 盘离线 / 越权）原来只弹一条 3 秒就消失的 toast，
>   网格里**还是上一个目录的图** —— 用户以为点空了，甚至以为这些图属于该目录。
>   现在换目录失败会清屏并显示「无法打开这个目录：原因 + 重试」；
>   同目录静默刷新失败（浏览中偶发）仍保留内容只提示
>
> **其它**
> - 清除缩略图缓存 / 单图暂存：加防连点，并如实报「N 个已清除，M 个被占用未能删除」
>   （后端此前只回成功数，设置页占用数字不降反升却没有任何解释）
> - `extras.js` 里那句 `if(typeof syncSysinfo==="function") syncSysinfo();` 是**永远空转**
>   （函数在 IIFE 内部、不挂 window）—— 改为显式导出的 `window.mvSyncSysinfo`
>
> - **门禁**：`tests/p1fix_front2_20261019_check.py` **12/12**（10 静态 + 2 条 node 实测）
> - **负控**：`dev/p1fix_front2_negctl.py` **12/12 注入全部咬住** + 5 文件 md5 逐字节还原
> - **两个自己踩的坑**：① 又栽在「断存在不断条件」——`if(pollTimer)` 改成 `if(false)`
>   后语句还在、判据照样绿（第三次同类，已固化为纪律）；② 注入点打错位置 ——
>   `_gridStep` 的跳过逻辑在 `while` 里、不在 return 上，只改 return 行为完全不变
> - **判据过期 1 处**：`nsfw_slim_check` D3b 还在找 `localStorage.setItem`（第 26 级已收进
>   `savePref`），改成两种形态都认，复跑 **146/146**
> - **回归**：`--tier quick --changed <5 个文件>` ⇒ 快门 58 + 影响面 29 = **87 门**。
>   驱动中途被 `p0fix_shell` 挂住（已知问题：它自起新进程接管端口并继承 stdout），
>   按纪律**单跑它**（全通过）+ 其余 26 门 `--gates` 补跑。两处红处理完复绿：
>   `pAfix_batch_e3a` A5（判据还断言全局单例 `_ldTimer`，而本批正是拆掉它）⇒ 45/45 ·
>   `p1fix_guards` B3b（我在失败分支里写了底栏 err，覆盖了刚复原的「已就绪」）⇒ 47/47
> - ⚠️ **又发现一处被退出码掩盖的红灯**：`perf_timerbudget_check` 报 FAIL 1 却退 rc=2
>   （`return 0 if not FAIL else 2`）⇒ 驱动当「环境缺料」跳过。红的原因是真的 ——
>   我给 `pageshow` 新增了一处 `setInterval`，常驻定时器 8→9 超预算。
>   处置：合并成同一个 `_startLightTick()` 调用点（回到 8）+ 退出码改 rc=1 ⇒ 8/8
> - 既有靶面全绿（`nsfw` 71 · `nsfw_slim` 146 · `nsfw_durable` · `e5` 120 · `e6` 112 ·
>   `b4` · `f5` 42 · `b7stats` 57 · `handler` 62 · `datastore` 31 · `index` 21 ·
>   `front` 14 · `front2` 12 · `bridge` 64 · `tauri` 41 · `migrate` 42 · `tagstat` 41 ·
>   `parsetpl` 66 · `stripmeta` 65 · `datasafe` 65 · `httpsec` 52 · `solo_api` 31）。
>   登记 **GATES 121 / ALWAYS_QUICK 58**
> - ⚠️ 本批改了前端 + `server.py` ⇒ 桌面版仍需重编；源码 zip 已过期
> - **下一批 = P2 剩余 14 条（最后一批）**：F5 筛选/标签 + F7 批量


> **第 26 级（界面「看起来正常」但其实没说真话 · 2026-10-19，仍属 V2.12.9）**
>
> 这一批全是前端的状态与错误处理。没有一条会崩，但每一条都会让用户得出错误结论：
> 「这软件记不住我的设置」「点了目录没反应」「我明明选了 A，界面自己变回 B」。
>
> **错误不再被吞掉**
> - 新增全站 `unhandledrejection` 出口：任何漏挂 `.catch` 的异步调用都会弹一次提示
>   并写进底栏（10 秒节流）。此前整个前端**没有任何**全局错误处理器 ——
>   左栏数字停更、根目录列表不刷新，界面一句提示都没有
> - `loadStats()` / `refreshRoots()` 自己挂上 `.catch`（它们的 try 只包住了
>   `await api()`，后面渲染时抛错就是无人处理的 rejection）
> - `boot.js` 里 `try{ nsfwLoadStatus(true) }catch{}` 是**死代码**（async 不同步抛）
>   ⇒ 改成 `.catch(()=>{})`
>
> **设置真的能记住（或者明确告诉用户记不住）**
> - 全站 17 处 `try{ localStorage.setItem }catch(_){}` 收进 `savePref()`：
>   写失败（配额满 / 壳里第三方存储被禁用 / 隐私模式）会提示**一次**
>   「本次会话有效，重启后会恢复默认」，并保持一个 `_LS_BROKEN` 标志
> - 下载保存位置：服务端把路径归一成空串时，不再当成「已恢复默认」——
>   那是**拒绝**，现在会保留你的输入并说明「路径不存在或不可写」
> - 「删除去向」：首读失败后 900ms 的重试回来时，不再用服务端旧值覆盖你在这期间
>   刚做的选择
>
> **视图不会被旧响应盖掉**
> - 「最近使用 / 已标记」补上世代令牌（`++viewGen`）：慢响应回来发现已被顶掉就作废。
>   此前在 G: 大库上点这两个入口再立刻点某个目录，旧响应会把目录视图盖成列表视图，
>   而面包屑还显示目录态（看着像「点目录没反应」）
> - 切换目录时**先快照再提交**：渲染抛错就回滚并重画，绝不停在「数据是新目录、
>   网格是旧目录」—— 那种状态下删除/打开大图会作用在看不见的数据上
>
> **其它**
> - 重启失败分流：连接被重启掐断 ⇒ 继续等它回来；HTTP 500 / 403 / 超时 ⇒
>   立刻恢复按钮并说明原因（原来一律吞掉，界面卡死 90 秒且按钮禁用）
> - 收藏分类计数只渲染数字形态并过 `esc`（此前是唯一未转义就进 innerHTML 的服务端数值）
> - 侧栏「是否在顶层」改按 `normPath` 比语义：大小写/分隔符不同、或换根残留的旧路径，
>   不再切出无意义的 `data-p` 指向错误目录
> - `attachTips` / `attachInert` 加幂等闩并保留 observer 句柄（重复调用不再叠监听）；
>   `attachInert` 的合并批处理补上取消对端定时器（每批 class 变更不再跑两遍）
>
> - **门禁**：`tests/p1fix_front_20261019_check.py` **14/14**（12 静态 + 2 条 node 实测）
> - **负控**：`dev/p1fix_front_negctl.py` **14/14 注入全部咬住** + 7 个文件 md5 逐字节还原
> - **判据自己踩的坑**：`func_body` 被形参默认值（`opts={}`）切错；A03 断「名字存在」
>   被负控咬穿（改成断守卫条件）；`_cnt` 的 esc 无法行为验证（非数字直接返回空，
>   走不到 esc）⇒ 只能由静态判据守
> - **回归**：`--tier quick --changed <7 个前端 JS>` ⇒ 快门 57 + 影响面 24 = **81 门** ·
>   21.9 分钟。首轮 **失败 3 / 81**，全部是**判据过期**（产品代码行为正确），按新结构
>   重写后复跑：`v4_batchD1` **73/73**（V37 还在比「‹ 返回目录」，而批次 B 早把该字符
>   换成了图标槽）· `p1fix_f2_check` **28/28** · `pAfix_e11` **45/45** ·
>   `possec_dedup_check` **12/12** ⇒ **最终失败 0 / 81**
> - 既有靶面 **0 / 7 失败**：`pAfix_batch_b` 84 · `accent_theme` 48 ·
>   `p1bfix_dialog_a11y` 75 · `pAfix_e12` · `pAfix_e15` 24 · `pAfix_e8` 41 ·
>   `pAfix_e7` 112。登记 **GATES 120 / ALWAYS_QUICK 57**
> - ⚠️ 本批只改前端 JS ⇒ 桌面版仍需重编才能生效；源码 zip 已过期
> - **下一批 = P2 剩余 23 条**：27 前端中段 9（F3+F4）· 28 前端下半（F5+F7）


> **第 25 级（「结论是错的」比「报错」更坏的十处 · 2026-10-19，仍属 V2.12.9）**
>
> 这一批没有一条会抛异常、也没有一条会写错误日志 —— 它们只是**给出错误结论**：
> 提示词还是老的、筛选结果少一块、「没有重复图」、还原成功但文件不在。
>
> **索引与 NSFW**
> - 索引判重从「秒级 mtime + 大小」改成**纳秒戳**（`PARSER_VER` 10→11 重建旧缓存）。
>   同一秒内同尺寸重写、或 `copy2`/`utime` 还原 mtime 的覆盖导入，原来会被判「没变」，
>   于是那张图**永久**保留旧的正/负向提示词、模型、LoRA 分类，只有「重建索引」能纠正
> - 索引缓存落盘失败时会清掉自己那份 tmp；启动新增 `_gc_data_tmp()` 扫数据目录的
>   `*.tmp`（**只清 5 分钟没动过的**，不误删另一个实例正在写的那份）
> - 索引落盘的 `root` 改由调用方传入 `myroot`。原来读全局值，换根瞬间可能写出
>   「root=新根、map=旧根内容」的缓存，下次装载后每张图刷一条「索引跳过」
> - NSFW 档位回落不再静默：设置里存着 `precise` 但模型文件不在时，日志会说明
>   「正在用 light 跑」，`/api/nsfw/status` 也带回 `requested_model` 与回落原因
>
> **回收站与删除**
> - `trash_gc` 不再把「缺 `t` 字段」当成「已超龄」—— 缺时间 = 不清楚 = **永不过期**，
>   并点名留痕。原来这类条目**下次启动就被永久删除**
> - 同一处的类型异常也不再抛（字符串 `t` / 条目不是对象）—— 原来会让**整个后台清理
>   线程静默死亡**，回收站从此无限增长而界面毫无提示。启动线程加了统一兜底 `_bg_guard`
> - 卷级回收站缓存（「本卷有没有回收站」「返回码不可信」）加了 TTL（60s / 300s）。
>   原来按卷永久有效 ⇒ 外接盘弹出/换盘、或回收站被关掉之后仍按旧判定走，
>   可能「删了永久销毁还回报成功」
> - 还原前校验目标是否仍在**当前**图库内。换过库根或盘符后点还原，原先会把文件写到
>   当前图库之外，用户在新目录里找不到，响应却是 `ok`
>
> **其它**
> - 重图检测把解不开的图统计出来（`failed` + 前 5 个文件名），不再静默漏检 ——
>   原来「没有重复图」可能只是「一张都没读进来」
> - 目录刷新指纹记**相对路径**并排序后哈希：同名子目录（`a/2024` 与 `b/2024`）
>   mtime 互换时不再互相抵消导致不刷新
>
> - **门禁**：`tests/p1fix_index_20261019_check.py` **21/21**（13 静态 + 8 实测）。
>   其中 A11~A13 是**回归锁** —— 开工核对发现 3 条早已闭环（NSFW 双检 / 签名用 ns /
>   fav_view 带 tags），只加锁不再改码
> - **负控**：`dev/p1fix_index_negctl.py` **12/12 注入全部咬住** + 终态复绿 + md5 还原
> - **本批自己踩的三个坑**：① NTFS 时间戳粒度 100ns，门禁里造「差 1ns」的前件会被
>   舍回原值（改成差 2000ns）；② 负控咬出 `B01` 是弱判据（只验「字段在」不验
>   「判重用了它」）⇒ 把判重抽成 `_idx_entry_fresh()` 直接打谓词；③ `trash_gc` 的
>   爆炸半径比审计写的大 —— `trash_orphans()` 里也有不加守卫的 `.get`，一并补了
> - **判据过期 1 处**：`p1bfix_recycle_check` 的 5 条断言写死 `_RB_LIE.get(...) is True`，
>   缓存值改成 `(True, 时刻)` 后同步改判元组（强度未降，另加「带 TTL 读」要求）
> - **回归**：`--tier quick --changed server.py` ⇒ 快门 56 + 影响面 14 = **70 门** ·
>   16.7 分钟 · **失败 0 / 70** + 2 门 rc=2 缺料。抖动 1 项：`pAfix_e10` 首轮
>   5 红（都是 `cargo test` 断言，现场是增量编译目录 `.lock` 删除报「拒绝访问」=
>   target 目录被另一个 cargo 占着），隔离复跑 **53/53** 全绿，手工单跑
>   `cargo test` **11/11** —— 环境事故，不是回归
> - 既有靶面 **0 / 12 失败**：`b4` · `b7stats` 57/57 · `recycle` 63/63 ·
>   `idx_building` · `nsfw_durable` · `nsfw_slim` 146/146 · `datasafe` ·
>   `p0fix_20261008` · `f5` 42/42 · `httpsec` · `handler` 62/62 · `migrate` 42/42。
>   登记 **GATES 119 / ALWAYS_QUICK 56**
> - ⚠️ 本批改了 `server.py` ⇒ 桌面版仍需重编；源码 zip 已过期
> - **下一批 = P2 剩余 35 条**（P1 70/70 全清）：26 前端 P2 上半 12 · 27 下半 · 28 筛选/批量


> **第 24 级（不报错的数据损失 · 2026-10-19，仍属 V2.12.9）**
>
> 这一批收的是**最恶心的一类 bug**：不抛异常、不写错误日志，数据就是少了一点。
> 用户看到的是「收藏偶尔少一个」「按标签筛出来的图比实际少」「清完缓存还剩几张」——
> 全是无法复现的口头报告。根源在于：收藏/标签/设置这些 JSON 都是
> 「整表读 → 改 → 写回」，而进程内锁只挡得住同一个进程里的线程。
>
> **跨进程锁**
> - 新增 `DATA_DIR/.data.lock` + `_data_lock()`：`msvcrt.locking(LK_NBLCK)` 非阻塞 +
>   退避重试（10ms 起、封顶 100ms、总预算 3s）。用内核区域锁而**不是** `O_EXCL` 锁文件，
>   是因为前者随进程退出自动释放，**不会留下 stale 锁**把下一次启动永久挡在门外
> - `_store_lock()` 把**39 处**「读-改-写」整段包住（收藏 3 / 分类 4 / 标签 7 / 标记 1 /
>   最近 2 / 回收站 4 / 还原迁移 6 / 删除清理 8 / 设置 setter 4）。
>   ⚠️ 只在 `save_*` 里加锁等于没修（A 读、B 读、A 写、B 写）
> - 拿不到锁不再静默：3s 超时 ⇒ `DataLockTimeout` ⇒ HTTP **409**
>   「另一个实例正在写入，请稍后重试」
>
> **其余 9 条同族缺口**
> - 清理前备份改成**带时间戳的多代**（保留 5 份）—— 原来是固定 `.bak`，误判清理一次后
>   下次启动就把它覆盖掉了，恢复窗口只有一个启动周期
> - `prune_favs` 写盘失败返回 0（原来同时说「本次改动未生效」和「已清理 N 条」）
> - `load_roots` 过滤非字符串（`roots` 里混进数字会让 `/api/roots` 整片 500）
> - `tags_filter` 用 `os.walk(onerror=…)` 收集不可读目录并记日志（原来整目录的图
>   凭空消失，界面既不报错也不提示，用户只会以为「标签没贴对」）
> - `inside_root` 的 `SOLO_DIR.resolve()` 进 try（便携模式数据盘掉线时不再整片 500）
> - `clear_solo_cache` 把删不掉的文件（被预览占用 / 只读）如实回给前端
> - `solo_prune` 把新鲜 `.part` 也计入张数上限，超限时**优先删 `.part`**
> - `load_favs` / `load_tags` 改走 `_cached_json`（原来在逐条循环里逐次读盘），
>   且**写后必须失效** —— 否则就是「刚贴的标签刷新就没了」
> - `_fixed_drives` 对可移动盘多做一次就绪判定（无媒体的读卡器盘符不再被枚举，
>   外接硬盘照常识别）
>
> - **门禁**：`tests/p1fix_datastore_20261019_check.py` **31/31**（约 4s）。A01~A07 锁本体 ·
>   A08~A17 九条缺口守卫 · B01~B07 实测（含**同进程两线程互斥**与
>   **两进程各写 50 条 ⇒ 最终 100 条**）· B08~B14 实测（多代备份 / 坏数据容错 / 缓存不陈旧）
> - **负控**：`dev/p1fix_datastore_negctl.py` **20/20 注入全部咬住** + 终态复绿 +
>   md5 逐字节还原
> - **踩到的坑**：Windows 上「打开锁文件」和「往锁区写那 1 字节」**也会抛
>   `PermissionError`** —— 第一版只把 `msvcrt.locking()` 包进重试，同进程第二个线程
>   直接炸（表现为并发批量贴标签丢一批，`Errno 13`）。已把「打开 + 补字节 + 加锁」
>   整段纳入重试
> - **判据过期 4 处**（改结构导致，均按新结构重写、未降强度）：`pAfix_e13` A6/A7、
>   `pAfix_batch_b` A2-4、`settings_persist` P18（对照组还要摘掉跨进程锁才复现得出丢失，
>   现在无锁丢 35 轮 / 有锁 0 轮）、`solo_api_check` 的 inside_root 静态断言
> - **回归**：`--tier quick --changed server.py` ⇒ 快门 55 + 影响面 14 = **69 门** ·
>   16.5 分钟 · **失败 0 / 69**（`pAfix_e13` 首轮红但隔离复跑仍红 ⇒ 判据过期，
>   按新结构改完复跑 43/43，不是行为回归）+ 2 门 rc=2 环境缺料（要打包好的 exe，
>   日常不打包属正常）。**这是 quick 基线首次 0 失败** —— 常驻红灯已在本轮前
>   的腐化对账里清干净，此后任何红灯都是真信号
> - 既有靶面 **0 / 10 失败**：`p1fix_datasafe` 65/65 · `p0fix_20261008` · `p1fix_b4` ·
>   `p1fix_f5` 42/42 · `p1fix_httpsec` · `solo_api` 31/31 · `dirusage_invalidate` 9/9 ·
>   `b12` · `settings_persist` 19/19 · `p1fix_handler` 62/62。登记 **GATES 118 / ALWAYS_QUICK 55**
> - ⚠️ 本批改了 `server.py` ⇒ 桌面版仍需重编；源码 zip 已过期
> - **下一批 = P2 剩余 48 条**（P1 70/70 全清）：25 索引/删除/视图 13 ·
>   26~28 前端 P2 35


> **第 23 级（同一件事，两套口径 · 2026-10-18 续，仍属 V2.12.9）**
>
> 这一批收的是服务端 15 处「**同一个概念在不同接口被区别对待**」的毛病。
> 没有新技术，全是口径不一：参数写错时，有的接口明确回 400，有的却静默替你
> 做了另一个动作；同一条路径，有的接口会拦住越界，有的不拦。
>
> **补上两种 HTTP 方法**
> - **HEAD 与 OPTIONS 一律 501**：健康检查、链接预览、断点续传探测全部拿不到响应头，
>   返回的还是 HTML 错误页；浏览器的跨源预检（OPTIONS）必然失败 —— 桥接脚本现在只发
>   最简单的 GET 才侥幸能用，一旦带自定义头就整条链路断掉。现在 HEAD 与 GET 返回**完全
>   相同的头**（含正确长度）但不发正文；OPTIONS 只对环回来源回许可头，其余一律 403
>
> **分段下载（视频拖进度）**
> - **请求多段范围时只发第一段，却回“成功”**：`bytes=0-0,2-3` 会被截成 `bytes=0-0`，
>   第二段被无声丢弃，响应还是 206。现在多段与畸形范围一律按「忽略范围」处理，
>   回 200 全量 —— 宁可多传，也不谎报部分成功
> - **写错的范围被当成合法**：`bytes=0-abc` 被当成「从 0 到结尾」并回 206。
>   现在整串匹配，不合法就不当范围请求
>
> **同一类错误，同一个响应**
> - **参数非法有的回 400、有的回 200 + 失败**：`/api/mark` 收到不认识的标记状态时
>   回的是 HTTP 200 只把 `ok` 置 false，任何按状态码判成败的调用方都会当成成功。
>   现在与贴标签、内容安全标注两个接口统一为 400
> - **未知操作被当成“切换收藏”**：`/api/fav` 收到不认识的 `op`（或拼错、或写成
>   `remove`）时，什么都不说，直接执行切换 —— 本意「取消收藏」可能变成「新增收藏」，
>   方向完全相反。现在 `op` 白名单之外一律 400，并补上真正的 `add` / `remove` 语义
> - **删除去向拼错就静默换去处**：把 `system` 写成 `systemm`，文件会悄悄进应用内
>   回收站，之后去资源管理器里还原当然找不到。现在只有不填才用设置里的默认值，
>   填错一律 400
> - **`clear` 写成字符串 `"false"` 也照清**：内容安全的人工纠正表（用户资产，改一条
>   都要重标）被 `{"clear":"false"}` 整个清空。现在只有字面 `true` 才清，其余 400
>
> **缺参数不等于同意**
> - **清缩略图缓存不填目标就默认清缩略图**：漏传字段本是调用方的错，却直接执行了
>   破坏性动作（9700 张缩略图要全部重生成）。现在必须显式指名清哪个
> - **彻底删除一个不存在的条目，回“已删除 0 个”**：用户点了「彻底删除」，界面提示
>   「已彻底删除 0 个文件」，真相是这个条目根本不在回收站里。现在如实带回哪些条目
>   不存在；一个都没删成时明确报失败
> - **回收站文件缺失时静默跳过**：这条上一轮已修（条目保留 + 如实回报），本轮补上
>   「key 本身不存在」这一种
>
> **路径校验补齐**
> - **`/api/tags_get` 是唯一不校验路径的读接口**：同区间的看图、元数据、缩略图都会
>   拦住根外路径，只有它不拦 —— 等于可以拿任意绝对路径去问「打过什么标签」，
>   借此探测文件是否存在。现在与它们同口径，根外直接 400
>
> **日志**
> - **局域网访问令牌被明文写进日志**：4xx/5xx 会把原始请求行落盘，而局域网模式下
>   令牌就在 URL 里（`?token=xxx`），于是令牌进了 `cmv.log` 与轮转备份。
>   异常路径早就剥掉了，主路径却没剥 —— 现在两处同款，落盘前一律抹掉查询串
> - **日志写不出去时，请求会永远转圈**：日志是直接写标准输出的，当拉起后端的父进程
>   （桌面壳 / 构建脚本）不读它时，管道写满后**每一个会记日志的请求都会卡死在写日志上**，
>   占用处理线程直到耗尽。而 2xx 不记日志，所以现场表现是「正常看图没事，一遇到缺图
>   就永远转圈」。现在日志走有界队列 + 独立写线程，队列满就丢弃并计数，请求线程永不等待
> - **声明的请求体长度大于实际发送时，整个线程被吊住**：只发一半就停，服务端会一直
>   等满，最长 120 秒。现在分块读 + 15 秒总预算，读不满立刻回 400 并断开
>
> **其它**
> - **收藏分类名不限长度**：5000 字的分类名会原样写进设置文件并把左栏分类区撑爆。
>   现在上限 32 字、拒绝控制字符，超限明确报错
>
> - **搜索结果从 500 条提到 2000 条**：单关键词搜索常命中上千张，原来只显示最新的
>   500 张，而且没有任何「还有更多」的出口 —— 底栏数字虽是真的，但列表被硬砍了。
>   现在上限可配（默认 2000，环境变量 `CMV_SEARCH_LIMIT` 可调），也可用 `?limit=`
>   临时指定（有上限保护）。**刻意不做分页**：标签 / 收藏 / 日期这些筛选是本地做的，
>   分页只会让「筛选只在已加载的那部分里生效」，与这条要修的毛病同源。超过上限时
>   底栏仍如实说明「仅前 N 条参与筛选」
> - **门禁**：`tests/p1fix_handler_20261018_check.py` **57/57**（34 静态 + 23 实测，
>   约 15s）。除逐条判据外，另有两条**跨接口对账**：六处非法输入必须一律 400；
>   四处破坏性动作在「缺省 / 写错」时都不得执行。搜索上限另有 3 条（静态 + 造索引快照实测）
> - **负控**：`dev/p1fix_handler_negctl.py` **35/35 注入全部咬住** + 终态复绿 +
>   源码 md5 逐字节还原。负控逼着加强了四条判据（原来只断「代码里有没有这句话」，
>   注入把条件改成恒假后照样绿）—— 改成断**条件表达式本身**和**分支体内**
> - **回归**：`--tier quick --changed server.py,frontend/js/filters.js` ⇒ 快门 54 +
>   影响面 20 = **74 门** · 27.4 分钟 · **失败 2 / 74**（`dialog_a11y` 69/2、
>   `pAfix_batch_b` 83/1，均为既有腐化，与前三批数字完全一致）+ 2 门环境缺料。
>   首轮另有 4 处**判据过期**（不是行为回归）：两处兜底改成共用一个出口、
>   `_read_body` 的 docstring 里写着旧实现、正则不许中间夹注释、搜索切片硬编码 `[:500]`
>   —— 全部按新结构调整判据后复跑转绿（51/51、18/18、41/41）
> - ⚠️ 顺带查出 `perf_hotpath` **把断言失败退成 2（环境缺料码）**，于是它红了很久
>   却一直显示成「未验证、不算失败」——红灯隐身。已改为 rc=1
> - **既有靶面 0 失败**：`httpsec` · `datasafe` · `response_intact` 18/18 ·
>   `vidpause` 15/15 · `p1fix_f5` 42/42 · `b4` · `b7stats` 57/57 ·
>   `p1fix_reentry` 33/33 · `download` 22/22 · `p0fix_20261008` · `stripmeta` 65/65
> - ⚠️ **顺带订正了一笔账**：未修复清单漏列了两条（CORS 来源不限 scheme/端口、
>   强制 JSON 的白名单漏 9 个写端点），且表头剩余数与正文实列条数不一致。
>   已按「raw 逐条编号 − 正文编号」重算：**已闭环 69 · 剩余 60**（本批 15 条已扣）。
>   这两条本批未动，留待下一批。
> - ⚠️ 本批只改 `server.py` ⇒ 桌面版仍需重编才生效；`ComfyMediaViewer V2.12.9 源码.zip` 已过期

> **第 22 级（桌面壳的进程与信任边界 · 2026-10-18 续，仍属 V2.12.9）**
>
> 这一批收的是桌面版外壳的 12 处缺陷。同一套毛病：**拿一个会失效、会被复用、
> 会被抢注、会被伪造成「这是谁的」的证据** —— pid、端口、响应头、页面地址，
> 每一样都可能换用户。**(P1 到此全部清完)**
>
> **关不干净的后端**
> - **外壳被强杀（任务管理器 / 注销 / 关机 / 杀软）时，后端一定变孤儿**：
>   原来的清理只在「正常退出」那条路上跑，外壳一被硬杀就全落空，后端接着占端口、
>   接着写索引，下次启动还可能两个进程抢同一个数据目录。现在后端在启动的第一时间
>   就被挂进一个「外壳一消失就整棵树陪葬」的系统作业对象里 —— 外壳以**任何方式**
>   消失，连同它解包出来的子进程一起被系统收走。挂的时机必须紧跟启动那一刻：
>   打包版是先解包再分叉，晚一步就漏掉分叉出去的那个
> - **收尾时按 pid 杀进程，可能杀掉别人的程序**：pid 会被系统回收复用，等外壳退出时
>   那个号码可能已经属于别的程序，而「杀整棵树」会连它的子进程一起带走。
>   现在杀之前先向系统核对「这个号码现在属于哪个程序文件」，不是自己的后端就不动
> - **杀进程失败被完全吞掉**：旧代码只看调用有没有抛异常，命令本身失败（没权限、
>   进程已消失）当成功。现在检查退出码、失败写日志，再补一条直接终止的兜底路径；
>   调用的也不再是「按名字找」，而是系统目录下的绝对路径（否则当前目录里放一个
>   同名程序就会被优先执行）
> - **后端启动即崩时，界面会白等一分钟才说「超时」**：等待就绪的那段只看端口通不通，
>   完全不看自己拉起的进程还在不在。现在每轮都看一眼进程状态，退出就立刻把退出码
>   写进启动画面，不再干等
> - **后端自行重启换代后，监控就以为它死了**：重启会让旧进程退出、新进程接管同一端口，
>   旧判据只看手上的进程句柄 ⇒ 换代即误报、监控终止。现在句柄失效后改看端口上
>   是否仍有自己的服务，正常换代不再误报
>
> **谁都能冒充的后端**
> - **只要本机有程序占住那个端口，外壳就会把它当成自己的后端**：就绪判据原来只是
>   「端口有 HTTP 响应」。现在每次启动生成一个一次性口令，经**环境变量**交给后端
>   （不走命令行，任务管理器里看不见），后端在每个响应头里回显，外壳逐字节核对 ——
>   不是自己拉起的那个进程就不认
> - **页面可以装载任意的本机网页**：地址白名单写的是「本机任意端口」，只要有人先占住
>   端口，外壳就会把那页面当自己的界面装进来，它还能反过来给外壳发指令。
>   现在白名单收紧到本次实际使用的端口，并给内嵌页面加了沙箱（禁止它导航整个窗口、
>   禁止它弹出新窗口之外的越权操作，但保留本地存储所需的同源能力）
> - **「消息来源可信」的校验是自己证明自己**：期望来源是从内嵌页面的地址反推的，
>   而那个地址本来就是外壳自己写进去的 —— 端口被抢注时两边一起错，校验永远为真。
>   现在期望来源由外壳在导航的同一句里写成常量，页面地址只作第二重核对，两票都中才放行
> - **外壳页拿到了用不到的一大批系统能力**：菜单、托盘、图像等权限是「默认全家桶」
>   顺带授予的，壳页一个都用不上。现在收成 8 条最小集（事件 2 条 + 窗口 6 条）
>
> **收尾与外观**
> - **每次启动多留一个 45 MB 的临时文件**：后端解包在改名失败的分支上没有清理，
>   下次启动再写一遍。现在每条失败返回路径上都清干净
> - **带换行的错误提示会让启动画面卡在重试里**：错误文本塞进页面脚本时只转义了
>   反斜杠和单引号，一个换行就能把语句截断，50 次重试全部失败、界面什么也不显示。
>   现在按白名单转义（换行、行分隔符、控制字符全覆盖）
> - **「壳 + 独立版」能同时开起来**：单实例锁按程序名加锁，两个不同的程序文件互不
>   相干，于是两份解包目录互相抽取。现在启动时先看常用端口段上是否已有另一台在跑，
>   有就明确提示，不再静默双开
> - **启动画面的光效颜色是写死的**：主题强调色早就改过，环带 / 卫星 / 脉冲 / 粒子
>   仍是旧的蓝色号。现在统一读主题令牌，粒子色板也从样式表取
> - **一处注释在撒谎**：说「由外壳告诉后端程序目录，避免数据落 C 盘」，实际数据仍在
>   用户数据目录（真正让数据跟着程序走的是程序目录里的便携标记）。这一处只改注释，
>   不改行为 —— 已经把两种用途写清楚
>
> - **门禁**：`tests/p1fix_tauri_20261018_check.py` **41/41**（34 静态 + 7 实测，约 15s，
>   不需要浏览器）。实测部分是：隔离起一台真后端，验三个出口都带口令头、隔离真的生效、
>   没有口令时不发头；用 node 真跑外壳页的消息处理（对源对来源 / 对源错来源 / 错源 /
>   没有常量 / 地址被改，5 个场景）；真跑 `cargo test`
> - **负控**：`dev/p1fix_tauri_negctl.py` **23/23 注入全部咬住**（20 静态 + 3 实测）+
>   终态复绿 + 源码 md5 逐字节还原。其中两条判据是被负控逼着改的：A17 原来查全文
>   「有没有退出码」—— 杀进程失败的日志里也有这三个字；A19 原来是「清理语句出现 ≥3 次」
>   —— 实际 4 处，删一处照样过。现已分别改成「切进那个分支体内查」和
>   「每条失败返回前两行内必须有清理」
> - **编译**：`cargo test` **11/11 ok**（新增 5 条）· `cargo check` rc=0
> - **回归**：`--changed 6 个文件`（`server.py` + 壳三件 + 能力表 + `main.rs`）⇒
>   快门 53 + 影响面 18 = **69 门** · 失败 2 / 69（`p1bfix_dialog_a11y` 69/2、
>   `pAfix_batch_b` 83/1，均为登记在册的既有腐化，与前三批数字完全一致）+ 2 门 rc=2
>   环境缺料（两门 e2e 都要打包好的 exe）。首轮另有一条 `datadir_isolation_check`
>   因**本批新门禁的隔离参数变量名**未被识别而翻红（实际是隔离的），改名后复跑 14/14 通过
> - **既有靶面 0 失败**：`pAfix_e10` 53/53 · `pAfix_e8` 41/41 · `pAfix_batch_a` 76/76 ·
>   `p0fix_shell` rc=0（H1a~H4 十条全通过）· `boot_anim` 62/62 · `shell_setpanel` 15/15 ·
>   `lbover_winctrl` 8/8。登记 **GATES 116 · ALWAYS_QUICK 53**
> - ⚠️ 本批动了 `main.rs` 与 `server.py` ⇒ **桌面版必须重编**
>   （`cargo clean -p comfy-media-viewer` + `cargo build --release`，换 sidecar 文件无效），
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期

> **第 21 级（回传队列与画布注入 · 2026-10-18 续，仍属 V2.12.9）**
>
> 这一批收的是「**只按编号记账，从不问这是谁的**」这一族毛病。八个问题长在
> 两个地方：把工作流送进 ComfyUI 画布的那条路，和「已打开页面直接接收」的队列。
>
> **画布注入（推）**
> - **调试端口上只要有东西应答，就当成自己的浏览器**：固定用 9333 端口，
>   而它可能被上次没退干净的实例、或别的自动化工具占着。旧逻辑只看
>   「端口能不能返回数据」，于是接下来的导航与脚本注入（那里面带着**整份工作流**）
>   会全部发给那个陌生目标 —— 轻则注入失败，重则工作流内容被第三方调试端点读走，
>   或者把你正在用的浏览器导航走。现在每次启动都向系统要一个空闲端口，
>   并且先核对对方确实是我们自己的 Edge，不是就不碰
> - **进程已经退出、但端口上还有浏览器时，每次「打开画布」都会再起一个**：
>   旧判据是「我手上这个进程句柄还活着吗」，句柄一死就重新拉起 —— 而新实例会
>   附着到已有实例后立刻退出，句柄永远对不上，结果是进程反复拉起、窗口不断堆积。
>   现在以端口上的实例为准，直接复用；拉起后一秒内会复查，起不来就老实报错
> - **带调试端口的浏览器永远不会关**：程序退出、点「重启程序」都不会回收它。
>   它会一直待在后台，调试端口对**本机任意程序**开放（能在里面导航、执行脚本），
>   还长期占着端口，反过来让上面两条更容易误判。现在退出与重启都会回收，
>   并清掉残留的实例锁
> - **ComfyUI 没开时，会先弹一个浏览器窗口再告诉你失败**：旧顺序是先拉起浏览器、
>   导航过去，你看到一个「无法访问此网站」的窗口，然后程序里才报错。现在先探活，
>   不可达就直接说明，并提示可以改用「送进已打开的页面」那种方式，不拉窗口
> - **拉浏览器失败时看到的是英文异常串**：现在会转成一句中文说明，
>   并附上同样的降级建议；同时把等待上限从最坏约 400 秒压到 15 秒
>
> **回传队列（拉）**
> - **队列满时会静默扔掉正要重投的那一件**：裁剪规则是「超过 20 件就砍队首」，
>   而载入失败后重新排队的工作流**恰好被放回队首** —— 于是刚失败、马上要重试的
>   那件被当成「最老的」直接删掉：队列里没有、日志里没有、放弃记录里也没有。
>   现在重投过的会优先保留，真被裁掉的一定会记进「已放弃」并在日志里点名
> - **回执对不存在的序号也回「成功」**：页面回报「已载入 / 载入失败 / 已放弃」时，
>   服务端此前一律回成功，连根本没取过的序号也照收，甚至会给「已放弃」记录里
>   写进一条并不存在的条目，让排查时看到假账。现在会明确区分「这次回执来晚了」
>   （正常竞争，不报错）与「这一件根本不在等待回执的状态」（明确回报未生效），
>   前端日志里也能看到「回执未生效」
> - **不带端口来取件的工作流会卡住两分钟**：这类件被记成「无主」，而旧接口见到
>   空端口直接拒绝，于是没有任何「放弃」请求能把它收回去，只能干等两分钟超时。
>   现在空端口就是「无主件」通道，页面放弃时会立刻回队列；同时这类请求只提示一次，
>   不会把日志刷满
>
> - **门禁**：`tests/p1fix_bridge_20261018_check.py` **64/64**（40 静态 + 24 实测）。
>   实测里几条关键的是：塞满队列后让一件重投、断言它裁剪后仍在；起两个本地假调试
>   端点（一个冒充 Edge、一个不是），断言冒充的那个不被接受；真起一个子进程再回收，
>   断言进程真的终止了（不是只把句柄置空）；ComfyUI 不可达时断言浏览器**零次启动**
> - **负控**：`dev/p1fix_bridge_negctl.py` **14/14 注入全部咬住** + 终态复绿。
>   ⚠️ 这批负控第一次跑就咬出了一个更严重的问题 —— 门禁自己的通过率算错了
>   （漏了过滤条件，导致「报了 FAIL 也照样显示 64/64 全过、退出码 0」）。
>   已修，并加了「断言条数必须等于 64」的校验：用例被删或漏跑也会翻红
> - **环境缺料不再伪装成失败**：`bridge_e2e` / `bridge_live` / `bridge_ui` 三门
>   此前把「ComfyUI 没开、素材盘没挂」记成 FAIL（与「代码真坏了」同码）。现在统一
>   返回「环境缺料」专用退出码并打印缺什么，驱动能一眼分开「该起环境」和「该改代码」
> - **回归**：`--changed server.py,frontend/bridge/comfy-cmv-bridge.js` ⇒ 快门 52 +
>   影响面 16 = **68 门** · 14.1 分钟 · **失败 2 / 68**（`p1bfix_dialog_a11y` 69/2、
>   `pAfix_batch_b` 83/1，均为登记在册的既有腐化，与上两批数字完全一致）+ 4 门 rc=2
>   环境缺料。本批门禁在驱动里自跑 **64/64（2.8s）**；`p0fix_shell` 本次 rc=0 全部通过
> - **既有靶面 0 失败**：`bridge_claim` 58/58 · `bridge_ack` 42/42 · `bridge_direct` 23/23 ·
>   `bridge_fe` 24/24 · `pAfix_e13` 43/43 · `pAfix_e7` 112/112；另三门环境缺料如实 rc=2。
>   登记 **GATES 115 · ALWAYS_QUICK 52**
> - ⚠️ 本批改了 `server.py` 与桥接脚本 ⇒ 桌面版仍需重编才生效；
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期（且新增了 `tests/_envguard.py`）

>
> **第 20 级（开发工具 · 2026-10-18 续，仍属 V2.12.9）**
>
> 这一批**不碰产品代码**，改的是我们自己的三件工具。它们的问题有一个共同形状：
> **报警器本身坏了** —— 工具在跑、在输出，但结论不可信。
>
> - **设计审计工具的退出码恒为 0**：无论它报多少问题，`node tools/design-audit.js; echo $?`
>   都是 `0`。接进任何流水线都等于「永远通过」，还会给人「检查过了」的错觉 ——
>   这是整条工具链最坏的一条。现在报问题就返回 1，干净才返回 0
> - **它只扫 8 个样式文件，实际有 11 个**（漏了 `nsfw` / `settings` / `timeline`），
>   于是「这些元素没写样式」的清单里 **72 项有 25 项是假的**（占比 35%）——
>   维护者照着它去补样式，改的是本来就有样式的元素。现在按目录枚举，写多少扫多少
> - **它把注释里的字当成现行用法**：注释里写着「这里以前用过 `var(--ac-dim)`，但那个令牌
>   从未定义」，工具就把 `--ac-dim` 报成「未定义变量」。4 条报错里 2 条是这么来的。
>   现在先剥注释再分析；带兜底值的引用降为提示，不再和真问题混在一起
> - **它的「样式有没有写到」用子串匹配**：查 `#a` 会命中 `#abc`，于是真正没写样式的元素
>   被判成「有样式」—— 该报警时不响。改成按选择器精确比对，并且不再把几十条
>   不可行动的清单当成失败（那只会把真问题淹掉）
> - **它遇到属性里含 `>` 的标签会解析错**（内联脚本、比较表达式都算），还可能把
>   模板字符串里的 `<div id="x">` 当成真元素。现在先剥 `script`/`style`/注释，
>   属性段按引号配对解析；括号不平衡时会指出**是第几行**的括号没闭合
> - **验收脚本把 12 张截图写进源码目录**（`tools\` 下，同名直接覆盖、没有开关）。
>   现在默认落到 `_artifacts/` 下，`SHOT_DIR` 可改、`--no-shots` 可关
> - **验收脚本里三条断言早已过期**：还在查那个被移除的「⋯ 更多」入口、要求工具条
>   **恰好 6 个控件**、要求页码槽位**恰好 7 个**。前者必然报错中断，后两者把后来
>   合法新增的时间轴视图、敏感内容三态全判成违规。现在改成查真实位置 +
>   控件白名单 + 「翻页时槽位数量恒定」
> - **它宣称「只读」，实际会改你的视图偏好**：主题 / 缩放 / 视图模式改完只还原一部分，
>   每页数量、敏感内容策略则完全不还原；而它的断言又依赖「每页 20 张」这个写死的数字，
>   于是同一个脚本在不同人的设置下给出不同结论。现在开跑前快照全部偏好、结束整体还原，
>   阈值改从界面当前值推导
> - **顺手关掉一条危险的「关菜单」写法**：用固定坐标 (700,500) 盲点一下，那个位置
>   很可能正落在一张卡片上 —— 非批量状态下会直接打开大图，把后续步骤全打乱。改用 Esc
> - 另有 **6 条**（壳验证脚本的进程回收 / 变量未初始化 / 写死路径 / 覆写源码日志 /
>   按进程名误判 / 他人机器路径）在此前的壳修复批次中已一并处理，本批补上
>   **防回退断言**，避免以后被改回去
>
> - **门禁**：`tests/p1fix_devtools_20261018_check.py` **43/43**（30 静态 + 13 实测）。
>   实测里最关键的一条是「**故意写一个未定义变量，工具必须返回 1**」——
>   这才是「能不能当门禁」的唯一证明；另有一条专门验「只在注释里出现不能报错」。
>   破坏性用例全在临时副本上跑（`CMV_FE_ROOT` 指过去），源码树一个字节都不动
> - **负控**：`dev/p1fix_devtools_negctl.py` **34/34 注入全部咬住** + 终态复绿
> - **回归**：quick 53 门（快门 51 + 影响面 2）。批跑在 `p0fix_shell` 这一步触发了
>   **已知缺陷**（该门 `POST /api/restart` 后新进程继承 stdout ⇒ 驱动等不到 EOF：
>   日志 0 字节、无汇总、后续门禁全无输出），其后 12 门未执行。余下 11 门用 `--gates`
>   补齐**全部 rc=0**（含本批门禁 43/43）；`p0fix_shell` 因本批**未改动 `tcheck.py`**
>   （md5 与开工前逐字节一致）且 `p0fix_tools` 已覆盖其静态断言，判定无缺口。
>   批跑已完成部分：**失败 2 / 41**（`p1bfix_dialog_a11y` 69/2、`pAfix_batch_b` 83/1，
>   均登记在册的既有腐化，与上一批数字完全一致）+ 3 门 rc=2 环境缺料
> - 本批未改产品代码，桌面版**无需重编**；`V2.12.9 源码.zip` 里含这两个工具脚本，
>   重打时须跑 `v2109_src_verify.py` 重新核对 md5

> **第 19 级（样式族 · 2026-10-17 续，仍属 V2.12.9）**
>
> 这 12 条没有一条会让界面报错或崩掉。它们只在**窗口拉到某个宽度**、**字号调到某档**、
> **换一次主题**、**按一次 Ctrl+P** 的时候现形 —— 平时看不出来，所以能一直躺在那里。
>
> - **字号拉大后工具条会把右边几个按钮挤出屏幕**：`#gridBar` 是单行 `nowrap` 弹性布局，
>   窗口一窄就横向溢出。实测最坏情况（940px 窗口 + 150% 字号）**溢出 302px、23 个控件跑到视口外**，
>   而那一排是无边框工具条、连横向滚动条都没有 ⇒ 用户看到的是「按钮不见了」。
>   改成允许换行 + 行间距：控件不再被推出，工具条自己长高（150% 时 46px → 94px 两行）。
>   30 组「视口 × 字号」实测全部 `溢出 0px / 越界 0 个`
> - **窄窗口下「当前在哪」完全消失**：宽度不足 900px 时侧栏收成抽屉，根目录按钮被推到
>   视口外（x=−297），而面包屑又被断点规则隐藏 —— 顶栏上一个位置信息都不剩。
>   现在面包屑留下来担这个职责，超长路径省略号收尾（820px 宽实测可见，48px）
> - **强调色有 20 处是手抄的**：`--ac-soft` / `--ring-soft` / 侧栏选中态 / 时间轴光晕 /
>   品牌渐变 / 品牌光晕 / `--s-ac…` 全是另写的 RGB 或 hex —— 换一次强调色要改 20 个地方，
>   而且深色段与亮色段行为分叉（亮色段本来就引用 `var(--ac-soft)`，深色段是裸值）。
>   现在一律用 `color-mix()` 从 `--ac` 现算
> - **⚠️ 顺手改出一个更隐蔽的错，被既有靶面当场抓住**：把固定深色区（并排对比页 / 视频条）的
>   强调色文字令牌写成 `var(--ac2-tx)` 之后，**亮色主题把它一起带深了** —— 自定义属性在
>   同一个元素上按层叠后的值消解，亮色主题把 `--ac2-tx` 改深，`--s-ac-tx` 跟着变。
>   本该是深色区的浅蓝 `#94B8FA`，实际读到 `#254FBC`（对比页标题发暗）。
>   修法：新增一组**不被任何主题段覆盖的深色锚点** `--d-ac / --d-ac2 / --d-ac-tx / --d-ac2-tx`，
>   `--ac*` 在深色段只是别名，固定深色区与品牌方块直接读锚点
> - **切到亮色主题时品牌标志会变色**：品牌渐变一旦引用 `--ac` 就跟着主题走（两套主题两份颜色）。
>   品牌是品牌、不是主题色 ⇒ 改读深色锚点，两套主题下都是同一枚深蓝
> - **每张卡片一层背景模糊**：瀑布流里同时有 60 个 `backdrop-filter`，滚动时合成层叠了 60 层；
>   文件名胶囊和角标上的虚化还把图片细节糊成一团。只保留真正需要的几处，
>   胶囊改为更高不透明度的纯色底（`.62 → .88` / `.45 → .75`）—— 滚动明显跟手
> - **压在图片上的文字没有描影**：图标 / 星标 / 选中框在浅色图片上直接看不见。
>   新增三档压图令牌（文字硬描影 / 图标投影 / 选中框强投影），把散落的裸黑描影收进去，
>   浅图深图都读得出来
> - **卡片标签的样式写了两份**：`gallery.css` 与 `tags.css` 各有一份 `.ct`，后加载的把前一份
>   **整段覆盖**（排版全丢、只剩语义色）⇒ 标签在网格里和在列表里长得不一样。合并成一处完整声明
> - **`--fs-xs` 这个令牌根本不存在**：视频条时间码引用了它。浏览器不报错、不进 console，
>   只是静默回退到继承的 14px —— **静态扫源码完全看不出来**，只有读 computed 值才发现。
>   改用已定义刻度
> - **NSFW 遮罩的图标与文字尺寸其实是写死的**：`clamp(34px,8.5cqw,62px)` 的中段要触到 62px
>   需要卡宽 ≥729px，而实测卡宽只有 206~286px ⇒ 中段永远低于下限，等于写死像素、也不跟字号变。
>   改成 `clamp(calc(30px*var(--fsx)),16cqw,calc(56px*var(--fsx)))`
> - **打印时会把敏感图一起打出来**：Ctrl+P 会把顶栏 / 侧栏 / 工具条 / 悬浮按钮全印上，
>   而被 NSFW 遮罩盖住的原图**会被打印到纸上**（遮罩层不打印，图却照打）。
>   新增整段 `@media print`：界面件全隐藏、被遮罩的图 `visibility:hidden`、遮罩底强制出墨
> - **骨架屏 60 个同时闪**：列表里每张卡都带一层微光动画，滚动时整屏在闪。
>   第 25 个之后停掉动画（实测 60 → 24 个在跑）
> - **门禁** `tests/p1fix_styles_20261018_check.py` **43/43**（A 段 31 静态 + B 段 12 实测：
>   30 组「视口 × 字号」溢出矩阵、打印媒介模拟、`--ac` / `--d-ac` 解析值对照、骨架动画计数）·
>   负控 `dev/p1fix_styles_negctl.py` **31/31 注入全部咬住**（24 静态 + 7 实测）+ ALL CLEAN + 复绿
> - **关键实测**：最重溢出 **302px → 0**、越界控件 **23 → 0**；卡片 `backdrop-filter` **60 → 0**；
>   骨架在跑 **60 → 24**；窄屏面包屑 820px 下可见（48px）；改 `--ac` 后 `--ac-soft` / `--ring-soft`
>   跟随而品牌渐变**不动**，改 `--d-ac` 后品牌渐变**跟着动**（品牌恒定 + 单一真相各一条）
> - **用户可见口径（发版说明必须写）**：窗口拉窄或字号调大时，工具条不再把右边几个按钮挤出
>   屏幕（会自己换行长高）；窄窗口顶栏能看到当前目录名；切换明暗主题品牌标志保持同一枚深蓝；
>   打印页面只出图片、不出界面控件，被遮罩的图不会被打出来
> - **回归**：`--tier quick --changed`（9 个 css + 桌面壳 style.css）⇒ 快门 51 + 影响面 12 = **63 门** ·
>   14.3 分钟 · **失败 2 / 63**（`p1bfix_dialog_a11y` PASS 69 · FAIL 2、`pAfix_batch_b` PASS 83 · FAIL 1
>   —— 均为登记在册的既有腐化，隔离复跑仍 rc=1）+ 3 门 rc=2 环境缺料（v29_e2e / copy_prompt / prompt_fix）；
>   本批新门禁在回归里自跑 **43/43**；相关靶面全绿（`accent_theme` **48/48** · `pAfix_batch_e` **67/67** ·
>   `pAfix_e5` · `p1fix_b7stats` · `p1fix_nav_p2` · `nsfw_durable` · `fsx_layout` · `timeline` …）。
>   首轮跑出 `pAfix_batch_e` 5 条红，查明是「判据与实现形式绑定」（要求 `--ring-soft` 必须字面 `rgba(`、
>   要求 `--ac-soft` 字面 hex、死令牌计数把新派生令牌算进去）⇒ 判据按**强度**重写（百分比仍是硬的）、
>   三个真死的令牌删掉，逐条记在报告 §28.8；其负控 12/12 复验成立
> - ⚠️ 本批改了 9 个 CSS + 桌面壳自带样式 ⇒ 桌面版仍需重编才生效；
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期
> - **下一批 = 审计 P1 剩余 16 条 · P2 剩余 67 条**（P1 已达 54/70 · P2 已达 26/96；
>   按 raw 口径 P2 剩 96 条）。按路线图下一批是**第 20 级：开发工具 18 条**
>   （把 `design-audit.js` 的退出码改成非 0 后可登记成门禁，以后样式类批次能省掉人工核对；
>   本批不碰产品代码，风险最低）


>
> **第 18 级（前端守卫族 · 2026-10-17 续，仍属 V2.12.9）**
>
> 这六条没有一条会崩。它们的共同点是**守卫写在了错误的位置**：有的压根没有，
> 有的在真正耗时的动作开始之前就已经放开了。
>
> - **掉盘时界面会永远停在「加载中」**：外接盘离线、或盘符变成「需要格式化」时，
>   读目录的请求会无限期挂着；而「加载中…」是一条 3 秒就消失的提示，之后界面停在
>   上一批内容上，**零线索**——分不出「还在读盘」和「已经坏了」。更糟的是挂起的请求
>   会一直占着连接（浏览器同源并发通常在 6 条左右），占满后连缩略图都开始排队，
>   整个界面像死了一样。现在：所有请求有 45 秒上限（导出、迁移这类长任务单独放宽），
>   掉盘会明确说「请求超时：服务在 N 秒内没有响应（磁盘可能已离线或不可读）」；
>   底栏显示持续的「正在加载目录…」直到加载结束；**切目录会主动中止上一次还在途的请求**，
>   不再让它白占连接
> - **切目录不再被迟到的旧响应带偏**：每 5 秒一次的目录轮询，如果那次往返刚好跨越了
>   你切目录的瞬间，旧目录的回答会被当成新目录的变化 ⇒ 触发一次完全没有必要的整目录重载
>   （还弹一句「检测到目录变化，已刷新」，其实什么都没变）。现在轮询会记住「这次问的是
>   哪个目录」，回来时对不上就直接丢弃
> - **「重建索引」不会连点出多条扫描**：以前连点 N 次就是 N 条线程同时扫同一棵树，
>   已经扫到的进度被清零重来（外接盘上尤其明显）。现在按钮在重建期间置灰、
>   点击入口另有一层拦截，重建一结束自动恢复
> - **切换数据目录的整个过程都有保护**：旧版本的防连点只覆盖了「弹窗弹出来」这一瞬间，
>   真正搬文件的那几分钟里其实是无保护的 —— 期间再点一次会并发写目标目录，
>   拿到的却是「已有一次迁移在进行中」，界面还把它报成「切换失败」，诱导你手工重启，
>   而重启正好会让这次迁移半途而废。现在守卫覆盖从「你点了确认」到「迁移真正结束」的全程
> - **回收站保留天数报的是真正生效的值**：如果部署时用环境变量固定了这个天数，
>   在设置里改数字会被写进配置文件但不生效。以前输入框会回填真值、说明文字也写真值，
>   唯独成功提示说「已设为 7 天」—— 而这条设置管的是**启动时的永久删除**。
>   现在提示语与输入框同源，并明确告诉你是被外部配置固定了
> - **改排序 / 筛选后回到列表开头，静默刷新仍停在原处**：在瀑布流里滚到第 5000 张再改排序，
>   以前会从新排序的中段开始、并把中间那几千张全部补渲一遍（一次操作主线程占用好几秒）；
>   现在筛选条件一变就回到顶部，而「目录里有新图」这种自动刷新照旧保持你当前的滚动位置
> - **回归**：`--tier quick --changed app.js,settings.js,filters.js,extras.js,state.js` ⇒ 快门 51 + 影响面 20 = **71 门** · 16.8 分钟 · **失败 2 / 71**（`p1bfix_dialog_a11y` PASS 69 · FAIL 2、`pAfix_batch_b` PASS 83 · FAIL 1 —— 均为登记在册的既有腐化，隔离复跑仍 rc=1）+ 4 门 rc=2 环境缺料（v29_e2e / v2107_e2e / copy_prompt / prompt_fix）；本批新门禁在回归里自跑 **47/47**；相关靶面全绿（`pAfix_e5` 120/120 · `pAfix_e6` 112/112 · `p1fix_b7stats` 57/57 · `p1fix_reentry` 33/33 · `p1fix_stripmeta` 65/65 · `p1fix_migrate` 42/42 · `h2_ghostctl` · `filter_chain` …）。登记 **GATES 112 · ALWAYS_QUICK 51**
> - **门禁** `tests/p1fix_guards_20261017_check.py` **47/47**（A 段 28 静态 + B 段 19 实测，
>   自起隔离服务 + 无头浏览器；用一个「只收连接、从不回包」的黑洞端口把「磁盘不可读」
>   复现成 100% 可触发的形态）· 负控 `dev/p1fix_guards_negctl.py` **32/32 注入全部咬住** + ALL CLEAN + 复绿
> - ⚠️ 本批改了 5 个前端文件（`app.js` / `settings.js` / `filters.js` / `extras.js` / `state.js`）⇒
>   桌面版仍需重编才生效；`ComfyMediaViewer V2.12.9 源码.zip` 亦已过期
> - **下一批 = 审计 P1 剩余 22 条 · P2 剩余 73 条**（P1 已达 48/70 · P2 已达 20/96；
>   按 raw 口径 P2 剩 102 条）。按路线图下一批是**第 19 级：样式族 12 条**（C1×3 + C2×3 + C2-P2×6）

> **第 16 级（B7 跨范围提示 · 标签计数口径 · 2026-10-17 再续，仍属 V2.12.9）**
>
> 这批只有一条病，但它是**「数字和列表各说各话」**里最难被察觉的一种：两个数字都不算错，
> 只是**统计的是两个不同的集合**。
>
> - **左栏「风景 12」点进去只有 9 条**：`tag_stats()` 数的是整个 `tags.json`（文件删了、标签还留着，
>   照样 +1；换过根之后旧目录的标签也照样 +1），而点进去的列表走的是「媒体格式 + 文件仍在 +
>   在当前根内」。`nav_stats` 的注释还写着「与 /api/tags_list 同一份 tag_stats()，保证标签计数一致」——
>   一致性是真的，但两份一致地错。用户不会想到「那三张图我删了」，只会认为列表漏了。
>   修法：计数与列表统一到 `_is_media_alive()`（媒体扩展名 + 文件仍在）+ 当前根范围，
>   左栏数字从此**等于**点进去的条数
> - **修这条会顺手造出一个更坏的 bug**：一旦按「文件还在不在」过滤，外接盘掉线时全部判定为「不在」
>   ⇒ 整库标签显示成 0，用户以为标签全丢了。所以守卫必须写在过滤**之前**：根目录读不到时**不过滤**，
>   计数退回全表口径，界面把数字标成 **「—」** 并说明「目录暂时读不到，数字未核实」
> - **不必为诚实付代价**：按文件在不在逐条判定本身要碰磁盘，所以加了 10 秒缓存；
>   缓存签名只含「根目录 + 路径集合」，**不含标签内容** —— 否则每点一次标签 chip 都要把全表重新查一遍
>   （外接盘大库上是几百毫秒的顿挫）。实测：给已有图加标签 **0 次**磁盘查询，新增一个标签路径才重算
> - **数字变小要说出来**：标签指向的文件没了时，左栏底部会出现一行「还有 N 个标签已失效」
>   （鼠标悬停有解释）。这条只在真的有时才出现，不是一个常驻的噪音
> - **门禁** `tests/p1fix_tagstat_20261017_check.py` **41/41**（A 段 23 静态 + B 段 18 实测，
>   含自起隔离服务对账 `/api/tags_list` 与 `/api/stats`）·
>   负控 `dev/p1fix_tagstat_negctl.py` **23/23 注入全部咬住期望断言** + ALL CLEAN + 复绿
> - **用户可见口径（发版说明必须写）**：左栏标签里的数字会比之前**小一些** —— 这不是标签丢了，
>   而是不再把「已删除文件 / 已换掉的旧目录」上的标签算进来；现在这个数字和点进去看到的条数一致。
>   外接盘没挂上时，标签数字显示「—」而不是一堆 0
> - **回归**：`--changed server.py,frontend/js/tags.js` ⇒ 快门 51 + 影响面 15 = **66 门**（13.2 分钟）⇒ **失败 1 / 65** + 4 门 rc=2 环境缺料；唯一失败项仍是 `p1bfix_dialog_a11y_check`（PASS 69 · FAIL 2，既有腐化，隔离复跑仍红 ⇒ 非抖动）；`p0fix_shell_20261009_check` 按既有纪律单跑（14.1s 全通过）；本批新门禁在回归里自跑 **41/41**
> - 相关既有靶面 **0 / 8 失败**（`p1fix_b7stats` 57/57 · `pAfix_e5` 120/120 · `pAfix_e6` 112/112 ·
>   `pAfix_batch_a` 76/76 · `pAfix_batch_e3a` 45/45 · `p1fix_f5` · `h2_ghostctl` · `p1fix_f2`）。
>   登记 **GATES 110 · ALWAYS_QUICK 51**
> - ⚠️ 本批改了 `server.py` + `frontend/js/tags.js` ⇒ 桌面版仍需重编才生效；
>   `ComfyMediaViewer V2.12.9 源码.zip` 亦已过期
> - **下一批 = 审计 P1 剩余 32 条 · P2 剩余 80 条**（P1 已达 38/70 · P2 已达 16/96）。
>   本批收的是审计「跨范围提示」里的最后一条，**不占这两个分母**


## 视频缩略图渲染真首帧 + LoRA 结构化显示（**已随 V2.12.9 源码包分发**）

> 用户反馈两条：  
> ①「视频『大图』模式下栏缩略图出问题了，不显示首帧，只有全黑界面上一个播放按钮」  
> ②「需要结构化 lora 显示，现在 lora 显示全部挤在一起」  
> 方案经用户选定：**1-A**（前端抽首帧）+ **2-A**（LoRA 独立卡片 + 权重徽章）。

### ① 视频缩略图 → 真首帧

**根因是两条独立原因叠加，且都是「从来没做过」而非「坏了」：**

| #  | 位置                                      | 现场                                                                                                 |
| -- | --------------------------------------- | -------------------------------------------------------------------------------------------------- |
| 1a | `server.py` `thumb_for()`               | `if not HAS_PIL or p.suffix.lower() not in IMAGE_EXTS: return None` ⇒ 视频请求 `/api/thumb` **一律 404** |
| 1b | `frontend/js/settings.js` `buildFilm()` | 视频分支写死 `'<div class="fb">'+ico("play")+'</div>'` ⇒ 胶片条格子**从不渲染任何帧**                                |
| 1c | `frontend/js/gallery.js`                | 主网格 `<video preload="metadata">` 同样不画帧                                                             |

黑底来自 `#lbFilm .f{background:var(--canvas)}`（`--canvas` 纯黑）—— 所以「全黑 + 一个播放按钮」是**必然产物**，不是异常。

**做法**：视频格子挂真 `<video preload="metadata" muted playsinline>` + **`src` 带 `#t=0.001` 媒体片段**。

- 用 `#t=0.001` 而**不是** JS 里设 `currentTime`：媒体片段让浏览器在解析阶段就 seek 到第 1 毫秒，  
  比「等 `loadeddata` 再设值等 `seeked`」稳（后者在元数据就绪前设值会被忽略，退回第 0 帧）。
- 用 `0.001` 而非 `0`：部分编码器在第 0 帧给的是**空白关键帧**，抽出来仍是黑的。
- **不动后端**：后端无任何视频解码能力（无 cv2/imageio/ffmpeg 依赖），加依赖会破坏  
  「纯 stdlib + Pillow」的打包前提。前端抽帧零依赖。
- 主网格那条改的是 **`data-src`** 而非 `src`：`vObs` 是直接把 `dataset.src` 赋给 `v.src` 的，  
  写成 `src` 属性会被它 `!v.src` 的判断当作「已挂载」而**永不补 src**。
- CSS：`#lbFilm .f video{object-fit:cover}` —— 视频多为 16:9 而格子是 1:1，  
  `contain` 会留上下黑边（看起来又像「没显示」），`cover` 裁两侧更接近缩略图观感。
- 主网格 video 无需改 CSS：`gallery.css` 既有 `.card video{width:100%;aspect-ratio:1;object-fit:contain}`  
  与 `body.cover` 开关已覆盖。

### ② LoRA 结构化显示

**根因一行代码**（`frontend/js/viewer.js`）：

```js
if(P.loras&&P.loras.length) rows.push(["LoRA",P.loras.join(", ")]);
```

实测取证（`dev/_probe_lora_shape.py`，4 个 LoRA 的真实工作流）：

- `parsed.loras` 是 **`list[str]`**，元素形如 `"名字.safetensors (0.8)"` —— **权重是尾部括号里的文本，不是结构化字段**；
- `join(", ")` 拼出 **179 字符**，而面板内容宽仅 **≈300px**（`#side` 340px 减内边距）；
- 更根本的是它走 `.mdl` 网格（左 70px 字段名），LoRA 被当作**单个值**渲染，**天然分行不了**。

**做法**：升格为独立区块 `metaLoras()`（`#meta .lorabox`），一条一行 + 权重右锚徽章。

- 权重拆分用正则 `^(.*?)\s*\(([\d.]+)\)$` —— **非贪婪 + 锚定结尾 + 限定数字**：  
  LoRA 名本身可能含括号（`foo (v2).safetensors (0.8)`），贪婪会吃掉名字里的括号；  
  限定 `[\d.]+` 保证 `(v2)` 不被误判成权重。
- **不改后端格式**：`"名字 (权重)"` 被索引 / 搜索 / 导出多处依赖（`server.py` `_strength_fmt` 已拍平）。
- 名字省略方向是 **rtl**（`direction:rtl;text-align:left`）：LoRA 的区分度主要在**尾部**  
  （`.safetensors` / `.pt` 前的版本号、风格词），从左往右截会把厂商前缀留下、把真正区分的那截截掉。
- 权重徽章**只读**（本轮不做点击改权重 —— 改权重是生成端的事），点名字复制完整原文（含权重）。

### 验证：`dev/v47_video_thumb_lora_check.py` — **24/24**

| 段     | 覆盖                                                                                                                     | 结果 |
| ----- | ---------------------------------------------------------------------------------------------------------------------- | -- |
| A（7）  | 源码级（**先剥注释**）                                                                                                          | 全绿 |
| B（10） | 真浏览器：胶片条 video 解出帧 `vw=320`、主网格 `vw=320`、LoRA 4 条 / 权重 `0.8,0.65,0.35,1` / 徽章右缘 `713×4` / 行高 `27,27,27,26` / 旧逗号长文本已消失 | 全绿 |
| C（7）  | 5 档视口 × 字号（1080p / 2K / 720p × 100% / 150%）LoRA 区块不溢出 + **2 项区分性自检**                                                   | 全绿 |

**回归**：M1 视频手动播放门禁 **40/40** · V4 批次 G3 **28/28** · toast 避让全绿（含「灯箱内 toast 与视频条交集面积 = 0」）· 桌面版 test5 门禁 **113/113**。

### 本轮踩坑留档

> ⚠️ **①「假通过」：`Emulation.setPageScaleFactor` 不驱动 `--fsx`。**  
> C 组第一版用 pageScale 模拟「150% 字号」，结果 1080p@100% 与 @150% 的几何数据  
> **完全相同**（`rowW=289` 两组一致）。是本项目的字号是**应用自己**的 `--fsx` 变量  
> （`settings.js` 里 `documentElement.style.setProperty("--fsx", ...)`），与浏览器 zoom 无关。  
> 改走真实入口后 100% vs 150% 得到 `rowW 289→425`、`metaW 339→509`。  
> **教训：凡「参数化了两个档位」的对照实验，必须断言两档产出**不同**数据**，  
> 否则等于只跑了一档却打了两行的绿。
>
> ⚠️ **②门禁里凭空假设接口。** 第一版视频素材想走 `POST /api/upload` —— 本项目**没有**这个接口  
> （只有 `/api/solo`，且 `solo_sniff` 只认图片魔数，视频一律 415）。这是 M1 与 test5 门禁  
> 都踩过的同一个坑。改走「页面内 `canvas.captureStream` + `MediaRecorder` 编码出 webm →  
> base64 传回 Python → 直接写进库根」。**教训：写验证脚手架前先确认接口存在，别照着别的项目的手感写。**
>
> ⚠️ **③CDP 自检别手搓 WebSocket。** 对比预览页的自检脚本第一版自己写握手，稳定  
> `ConnectionAbortedError`；换回项目根的 `ws_client.cdp_call/cdp_eval` 立刻正常。  
> 「别重写已验证脚手架」这条老教训再次生效。

## 视频改为「手动开始」（M1 · 2026-10-08）—— ⚠️ **本节是初版留档，已被 B1 / B1b 两轮修订取代**

> ⚠️ **读本节前先看上方 V2.12.9 段里的「视频中央播放按钮（B1b）」**：M1 的初版实现把三条入口  
> 都收窄成「只播不暂」、中央按钮播放中整个收起 —— 10-09 经两轮报障后已改为「三条入口对称切换 +  
> 中央按钮只在暂停态露面 + 点画面即暂停」。**本节保留的是当时的取舍与验证过程，不是当前实现。**

> 用户反馈：「视频点击进去之后能否不要自动播放，改成手动播放，突然开始有声音有点吓人」。  
> 方案经确认取**方案 2（默认手动 + 首帧海报 + 中央播放按钮）**。

### 一、问题

`frontend/js/viewer.js` 建 `<video>` 时带了**自动播放属性**且未静音 ⇒ 点开就播、直接出声。  
对比方案（静音自动播）被否掉：`bindVidBar` 每次打开都把音量复位（`muted=false`），  
一解除静音就会突然出声，翻下一个视频又要重新点 —— 等于把音量做成需要反复补救的动作。

### 二、改动（5 处，纯前端）

- `frontend/js/viewer.js`：去掉自动播放属性（保留 `playsInline`）；新增 `lbPlayFor(v)` / `hideLbPlay()`，  
  按钮显隐只由 `v` 现推（播放中隐藏 / 暂停或首帧显示）；`releaseStageVideo()` 收尾调 `hideLbPlay()`。
- `frontend/index.html`：新增 `<button id="lbPlay" hidden>`。⚠️ **挂在 `#stage` 之外** ——  
  挂进去会让点击命中 stage 从而触发 `nav.js` 的「点空白关大图」。
- `frontend/js/extras.js`：`bindVidBar` 的播放按钮收窄为**只负责开始**（`if(v.paused) v.play();`），  
  不再兼职暂停；中央按钮 / 空格 / 视频条三处汇到同一个 `v.play()`，只有一个播放入口。
- `frontend/js/nav.js`：空格键同样收窄为「只开始」。
- `frontend/css/viewer.css`：新增 `#lbPlay` 规则，尺寸用 `calc(84px*var(--fsx))`、位置用 `--sp-*`。  
  ⚠️⚠️ **居中基准是 `#stage` 而不是 `#lbMid`**：详情面板 `#side` 也在 `#lbMid` 里，  
  `left:50%` 会取「含面板」的中点 ⇒ 面板一开按钮就偏左（**实测 Δx=170px**）。  
  修法与 `#navR`/`#filmTgl` 同源：面板展开时中点左移面板半宽 `min(170px*--fsx,29vw)`。

### 三、验证（`dev/m1_video_manual_play_cdp.py`，CDP headless Edge）**40/40**

- **A 源码级 9 条**：无自动播放属性 / 保留 `playsInline` / `#lbPlay` 存在且初始 hidden /  
  播放入口已收窄 / `pause` 只剩逐帧两处 / 面板居中补偿存在 / 按钮在 `#stage` 之外。
- **B 行为级 10 条**（真实浏览器）：打开视频 `paused===true` 且 `currentTime===0`（**绝不自动播放**）·  
  按钮可见 · **点击后真播放且进度前进** · 播放中按钮自动隐藏 · 暂停后重现 ·  
  空格键能开始 · 关闭大图按钮收掉 · 打开图片时按钮始终隐藏。
- **C 几何级 20 条**：720p/900p/1080p/2K/4K × 100%/150% 字号 × **详情面板开/关** 共 20 格，  
  全部居中（Δx ≤ 1px）、不越界、不压顶栏与左右箭头；按钮尺寸随 `--fsx` 缩放（84 → 126）。
- **回归**：`tests/v2129_test5_desktop_check.py` **113/113** 不变；  
  `tests/v4_batchG3_check.py` **28/28**（视频条 V46 是本次改动的直接对象）；  
  `tests/toast_avoid_check.py` 全绿（含「灯箱内 toast 与视频条交集面积 = 0」）。

### 四、本轮踩的坑（都是**测试**的，产品代码一次没返工）

1. **注释冒充代码**：改动说明注释里**刻意**写了被删掉的写法（讲「为什么删」），  
   而断言是「源码里不得出现 X」⇒ **假红**。`viewer.js` / `extras.js` 两处都踩到。  
   处置：断言一律**先剥注释再判**，且注释里**不写出**被删的属性名。
2. **短样片 + 固定延时 = 假红**：`canvas.captureStream` 造的合成样片只有 ~1.17s，  
   前序步骤已播到 0.9s；「派发后等 900ms 再读 `paused`」这 0.9s 里视频**播到结尾**，  
   `ended` 一触发 `paused` 又变回 `true` ⇒ 空格键断言假红（实测 `ct=1.165 / ended=True`）。  
   处置：改**事件驱动**（监听 `play`），并把样片加长到 6s。
3. **合成事件 dispatch 到 `document` 自身收不到**：target 链不完整，绑在 `document` 上的  
   监听器接不住 ⇒ 必须派到真实元素（`#stage`）。派给 `<button>` 时还会踩到浏览器的  
   「空格激活按钮」默认行为，故统一在 `#stage` 上派发。

---

> **📌 关于下面这批「未发版」小节（2026-10-09 文档梳理时补记）**
>
> 以下小节标题里的「**未发版 / 待随下一版打包**」是**写作当时**的标注，与现在的实际状态已对不上 ——  
> 它们**绝大多数已随 V2.12.9 源码包（2026-10-09）发出**，少数更早的已随 V2.12.8 发出。  
> 按发版记录逐条对账如下。**标题保留历史措辞以便追溯，不做批量改写**：
>
> | 小节                              | 实际随哪一版发出        | 依据                                                     |
> | ------------------------------- | --------------- | ------------------------------------------------------ |
> | 左栏「位置」区去重 + 搜索默认                | **V2.12.9** 源码包 | 随 **4 号**进包（该号条目点名）                                    |
> | 底部浮层重叠                          | **V2.12.9** 源码包 | 随 **4 号**进包（B6 条已用 mtime 取证：源文件均早于 4 号 sidecar 编译时刻）   |
> | 批次 F 性能（`/api/list` 2494→154ms） | **V2.12.9** 源码包 | 源码已落地，早于首个 2.12.9 测试包                                  |
> | 设置页文案清理                         | **V2.12.9** 源码包 | 随 **3 号**进包                                            |
> | 批次 H 的 **H1 / H2**              | **V2.12.9** 源码包 | 随 **2 号**进包                                            |
> | 批次 H 的 **H3 / H4 / H5 / H7**    | **V2.12.9** 源码包 | ⚠️ 源码已落地，但**未在任何测试包条目中单独点名** —— 按「源码包含当时全部源码」计入，非字节级证据 |
> | 正向提示词读成「别的图」                    | **V2.12.9** 源码包 | 随 **1 号**编译（该号只编未落盘）后并入源码                              |
> | 批次 E-P5 静态资源条件请求                | **V2.12.9** 源码包 | 同上                                                     |
> | 体验批次 B+D                        | **V2.12.9** 源码包 | 同上                                                     |
> | V11 出图统计日历热力图                   | **V2.12.8**     | README V2.12.8 条目点名                                    |
> | V47 翻案                          | **V2.12.8**     | 随 **L4**（`will-change`）一同发出                            |
> | 启动动画优化                          | **V2.12.8**     | README V2.12.8 条目点名                                    |
> | L1 / L2 / L3 / L4               | **V2.12.8**     | README V2.12.8 条目点名                                    |
> | 体验批次 G3                         | **V2.12.8**     | README V2.12.8 条目点名                                    |
> | 测试基建 · 未完成清单 A 段收边              | —               | **纯测试侧**，不进包                                           |
>
> ⚠️ 要**字节级硬证据**的话，用 `PyInstaller.archive.readers.CArchiveReader` 解压对应包的内嵌条目再比对  
> （做法见 `dev/test6_embedded_frontend_check.py`，**不能明文搜字节流** —— 前端在 CArchive 里是 zlib 压缩的）。  
> 上表是按发版记录与 mtime 对账得出的，其中 H3/H4/H5/H7 四行属于推断，标注在此不等同于实测。

## 未发版 · 修复 · 回收站取证性能四连（B6-2c / B6-2b / C29 / C31）· **自 v3.0.0 回植**（**源码已落地，待随下一版打包**）

> 来源：`media-viewer-v3` 2026-10-10 ~ 10-11 落地的一簇**回收站取证性能**改动；
> 2026-10-16 遗漏项审计（`_v3_to_v2129_gap_report.md`）确认 **2.12.9 线全域零痕迹**，本轮整簇回植。
> 回植方式：从 v3 源按锚点提取函数体写入 2.12.9 单体 `server.py`，**判据一字未改**。

**为什么要回植（是隐患，不是已发事故）**

正式库 `delete_mode: "system"` ⇒ 删文件走的就是这条链。v3 实测数据：

| 项 | 数据 |
|---|---|
| `SHQueryRecycleBinW("C:\\")` | $I **61,334** 条时单次 **11.2 ~ 17.8s**（同机 G 盘 57 条 0.063s） |
| `_rb_records` 全量扫 | 191,372 个 $I 时 **30.91s** ⇒ 预筛后 **0.27s**（**105×**） |
| `/api/delete` 调用方超时 | **30s**（前端 fetch / 门禁 urllib） |
| 现场后果（v3 在案） | `delmode_check` C1 `TimeoutError`；`p1bfix_recycle_check` 跑到 **526.9s** |

⚠️ 本机当前**不发作**（2026-10-16 实测 `C:\` 仅 1,923 条 $I / 扫 0.01s —— 回收站刚清过），
但**回收站会重新积累**，v3 就是攒到 6 万人量级时炸的 ⇒ **属随时复发的隐患**。

**四件事**

| 编号 | 函数 | 改法 |
|---|---|---|
| **B6-2c** | `_recycle_bin_supported` | **目录探测优先**：新增 `_rb_dir_probe()` —— `<卷>\$Recycle.Bin` 存在 ＋ **当前用户 SID** 子目录存在且**实测可写**（建临时文件即删）⇒ 直接判 True，**不调 Shell**；只有探测不出结论（返回 `None`）才退回 `SHQueryRecycleBinW` |
| **B6-2b** | `_rb_records` | 新增按卷 TTL 缓存 `_RB_REC_CACHE`（20s，键 `(卷, 分钟桶)`）＋ `_rb_records_invalidate()`；`recycle_bin_delete` 的 **`finally` 里**作废本卷缓存（覆盖全部 return 分支，含异常与提前 return） |
| **C29** | `_rb_records(drv, since)` | ① **元数据预筛**：`os.scandir` **只 stat 不 open**（$I 的 `st_ctime` 即入站时刻）；② 命中条目 **≤8 线程**并行解析（`_rb_pool` ＋ 抽出的 `_rb_parse_one`）；③ **预筛为空 ⇒ 退化为全量扫** —— 硬约束，绝不因筛掉而放行 |
| **C31** | `_rb_records` 缓存命中 | 命中还要求 `hit[0] >= since`（**快照不早于窗口起点**），修 C29 分钟桶缓存漏判 |

新增助手：`_current_sid()`（`OpenProcessToken` ＋ `GetTokenInformation` ＋ `ConvertSidToStringSidW`，
**三处 argtypes 必须显式声明** —— 不声明时 ctypes 按默认 `c_int` 处理，`need.value` 恒 0、SID 静默取不到）、
`_RB_SYS_SIDS`（四个内置账户 SID，只作最后兜底、不作「个人回收站」依据）、`_RB_CTIME_SLACK = 120.0`（时钟偏差容差）。
另新增 `import concurrent.futures`。

**验证**

- 新门禁 `tests/agroupfix_20261017_check.py` —— **32/32 PASS / rc=0**，三段：
  A 段静态 20（tokenize 真剥注释后判结构，不认注释里的说法）；**B 段进程内实测 11**（真造 `$Recycle.Bin` 树、真调函数：
  目录探测**未调 Shell 0 次** · 全量 3/3 · 窗口内不误杀 3/3 · **窗口设在未来触发空集退化仍 3/3** ·
  TTL 缓存复用**同一结果对象** · `invalidate` 按前缀清空 · **C31 陈旧快照被拒并重扫** · `_rb_parse_one` 解析正确 ·
  `$Recycle.Bin` 不存在 ⇒ 返回 `None` 硬信号）；**C 段 1**（回植的 5 个函数体与 v3 原文**逐行等价**，仅日期标注归一化）。
- **负控 4 注入 / 4 翻红 / 还原后 md5 逐字节一致 ＋ 复跑 ALL CLEAN**：
  N1 绕过探测优先（强制走 Shell）⇒ 红；N2 删掉 `finally` 作废 ⇒ A16 红；N3 禁用空集退化 ⇒ B6 红；N4 去掉快照时刻校验 ⇒ B9 红。
- 回归：`delmode_check` **42/0** · `delmode_ui_check` **21/0** · `p1bfix_recycle_check` **63/0** ·
  `p1fix_datasafe_20261009_check` **65/65** · `p0afix_20261016_check` **35/35** · `static_check` 顶层函数重名「无」。
- ⚠️ 其中两门**首轮翻红，根因是门禁按旧签名写死、非产品缺陷**，已随签名更新（**判据只加强、未放松**）：
  · `p1bfix_recycle_check`：`defs["_rb_records"]` 用了旧签名（`body_of` 找不到 ⇒ 门禁异常中断）·
    `idx(cm, "_rb_records(root)")` 是旧调用点 · A13 的 `$I` 字节偏移断言指向 `_rb_records`，而解析已搬去 `_rb_parse_one` ·
    A14 的 `os.path.normcase` 同因。另**新增 A13b**（`_rb_records` 经 `_rb_pool()` 调 `_rb_parse_one`，钉住并行接线）。
  · `p1fix_datasafe_20261009_check`：3 处 `server._rb_records = lambda root: ...` 夹具不接受 `since=` ⇒ `TypeError`，已加 `, since=None`。

**版本号**：维持 **2.12.9**（审计修复批次不升版号）。

## 未发版 · 审计必修 · 主线 6 条（P0-1 / P0-10 / P0-11 / A9 / A10 / P1#5）（**源码已落地，待随下一版打包**）

> 来源：`media-viewer-v3/doc/合版后全代码审计报告-20261015.md`（**11 P0 / 74 P1 / 154 P2，全未修**）。
> v3.0.0 已搁置 ⇒ 判据改成「这条缺陷在 **2.12.9** 上成不成立」：
> **8 条 P0 是 v3 独有**（都在三方 `backend/` 与 `CMV3` 兼容层，随 v3 冻结），
> 另 **6 条在 2.12.9 上同样成立**且不依赖 `backend/`，本批一次修完。
> **版本号维持 V2.12.9**（审计修复批次一律不升版号）。

| # | 缺陷 | 位置 | 修法 |
|---|---|---|---|
| **P0-1** | root 可登记为盘符根（`C:\`）⇒ `inside_root` 的 `root in q.parents` 对**整卷恒真** ⇒ `/api/delete` 等端点等于对全盘放开，**任意文件可被删** | `server.py` `/api/root` + `inside_root` | 新增 `_is_volume_root()`（判据 `q == q.parent`，覆盖盘符根 / UNC 共享根 / 文件系统根，空串与认不出的值 fail-closed）；`/api/root` 拒收并回 400；`inside_root` 判定口兜底；`load_roots` / `default_root` / 启动段各过滤一次历史态与命令行传入的坏根 |
| **P0-10** | 新建收藏分类：`api(...).catch(()=>{})` 吞掉写失败，界面**无条件**弹「已创建分类…」，用户重开程序发现分类没了 | `frontend/js/nav.js` `#lbCat` | 改按服务端回执判成败（`ok` 或「分类已在服务端表里」= 重名幂等）；失败回滚内存 `extraCats`、复位下拉并明确报错 |
| **P0-11** | 重启程序：tick 第一件事探 `/api/stats`，而**旧进程**在等待期恒 200 ⇒ 第一次 tick 就 `location.reload()`，排在其后的 `restart_failed` 分支**永不可达** ——「起新进程失败」被当成「重启成功」 | `frontend/js/settings.js` `doRestart` | 改按 `/api/info` 的 **pid 换代**判「新进程接管」，且**先**判 `restart_failed`（非空即报错返回） |
| **A9** | `purgePaths` 只改内存 + 重算视图，**不 `++viewGen`** ⇒ 删除期间回来的在途加载（自动刷新 `silentReload` / 提示词搜索）拿旧快照整片覆盖 `S.items`，**已删卡片复活**、计数回跳 | `frontend/js/batch.js` `purgePaths` 的 `commit()` | 在 `applyFilter()` **之前** `viewGen++`，按 state.js「权威视图世代」约定作废在途加载 |
| **A10** | `_toastPush` 同文案合并时**只累计 ×N、不换 action** ⇒ 连删两批都发「删除完成 + 撤销」时，点「撤销」执行的是**第一批**的回调，撤销到别的图 | `frontend/js/app.js` | 抽出 `_toastActionBtn(el, action)`，新增分支与合并分支**共用**：合并时把按钮文案与回调一并换成最近一次；本次不给 action 则**摘掉**旧按钮 |
| **P1#5** | `/api/search` 静默截断 500，返回的 `total` 是**索引总数**（非命中数）⇒ 前端底栏「命中 500 项」是假话，结果被阉割而用户无从察觉 | `server.py` `search_index` + `frontend/js/filters.js` | 返回补 `matched`（切片前命中数）与 `truncated`（向后兼容，`total`/`results` 口径不变）；前端据此显示「命中 N 项（结果过多，仅前 500 条参与筛选）」 |

### 验证

新增门禁 **`tests/p0afix_20261016_check.py` — 35/35 PASS / rc=0**，三段判据：

- **A 段静态 22 条**（Python 用 `tokenize` 真剥注释、JS 剥块/行注释）：锚点存在性 + **结构判据**
  （如 A4 要求是 `if _is_volume_root(Path(new)):` 直接条件，而非被 `if False and …` 短路的死分支）。
- **B 段进程内实测 6 条**：`_is_volume_root` 真值表 10/10（盘根 / UNC / 空串 / `/` ⇒ True；普通目录 ⇒ False）；
  `inside_root` 在 `root=卷根` 时对整卷路径返回 False、正常 root 语义不变；
  **真起 HTTP 服务**：`POST /api/root {C:\}` ⇒ **400**，`POST /api/root {正常子目录}` ⇒ 200（未误伤合法换根）；
  `search_index` 返回结构含 `matched`/`truncated`。
- **C 段 Node 行为 7 条**：把 app.js 的 `_toastLive` / `_attachDetail` / `_toastActionBtn` / `_toastPush`
  抠出来 + 最小 DOM stub **真跑**：同文案两次不同 action ⇒ 合并为一条、点按钮执行**最近一次**的回调、
  计数 ×2；同文案且本次不给 action ⇒ 摘掉旧按钮。

### 负控（`_negctl_p0a_20261016.py`，4 注入 / 4 翻红 / 还原后复绿）

| 注入 | 翻红判据 |
|---|---|
| N1 `/api/root` 校验被 `if False and …` 短路 | A4 + **B4 端到端**（实测返回 `{'ok': True, 'root': 'C:\\'}`） |
| N2 `purgePaths` 去掉 `viewGen++` | A18 |
| N3 合并分支去掉 `_toastActionBtn(live, action)` | A21 + C3 + C5 |
| N4 重启改回探 `/api/stats` | A15 + A17 |

每个注入的还原写在 `finally` 里，还原后**逐文件 md5 比对一致**并**单独复跑门禁**确认 `ALL CLEAN`（ε-12 N1 的纪律）。

### 本轮踩的坑（**门禁夹具**的，不是产品代码）

C 段的 `El.prototype.remove` 首版写成 `children.filter(function(x){ return x !== this; })` ——
回调里的 `this` **不是**实例（普通函数不继承外层 this）⇒ 谁也没删掉，C5 假红。
修法：`var self=this;` 后再用 `self`。**教训：给 DOM 写 stub 时，凡在回调里用 `this` 都要先落成局部变量。**

---

## 未发版 · 新功能 · 大图删除后自动接替（下一张 / 上一张）· **自 v3.0.0 回植**（**源码已落地，待随下一版打包**）

> 用户需求：**「看大图删图不退出」** —— 大图里删掉一张会退回网格，搞不清刚看到哪张。
> 背景：v3.0.0 线已实现（`doc/大图删除后自动接替方案.md`，台账 C49，2026-10-12），
> 但 **v3 暂时搁置、后续开发以 V2.12.9 为主** ⇒ 2026-10-16 回植到本线。
> **版本号维持 V2.12.9**（用户拍板，六处版本位不动）。
>
> **口径**（沿用 v3 那次四问四答的拍板）：**下一张优先、到底回上一张** ｜ **只改删除** ｜
> **附加项两项都做**（撤销删除后回大图 + 网格滚到当前卡）。
> v3 那处的「改三方 1 行钩子」在本线**不适用** —— 2.12.9 没有 classic 骨架 / 分页
> `interceptFilter`，那条 `CMV3-LOCAL-FIX(FE1)` 无需回植（回植面反而**比 v3 少 1 个文件**）。

### 根因

`frontend/js/nav.js` 的 `#btnDel`（按钮与 Delete 键的**唯一**入口）删成功后**无条件**执行
`closeLb(); S.idx=-1; applyFilter();` ⇒ 大图被强行关掉，用户失去「刚才在哪」的上下文。
项目里本就有「视图重建后按路径把 `S.idx` 指回正确对象」的成熟范式
（`keepIdxByPath`，`filters.js:762`，V2.9.0 P0 修复）—— 本次把它从「保留**自己**」
扩成「保留**邻居**」，**不引入新机制**。

### 改动点（4 个前端文件）

| 文件 | 位置 | 改动 |
|---|---|---|
| `frontend/js/filters.js` | `:788` | 新增 `pickSuccessorPath(list, i0, dir)`：按**路径**取邻居，跳过不可打开的占位项（`dirgroup` / `tlmore`），同方向到底则反向 |
| 同上 | `:802-832` | 新增 `_focusPend` / `focusAfterViewRebuild()` / `_viewRebuildInFlight()` / `mvConsumePendingFocus(force)` / `mvClearPendingFocus()`（后两个挂 `window`） |
| 同上 | `:934` | `promptSearch()` 收尾紧挨既有 `keepIdxByPath(_keepCur)` 补一句 `mvConsumePendingFocus(true)` —— 本函数是提示词模式下 `S.view` 的**唯一**重建出口 |
| `frontend/js/nav.js` | `:218-235` | `closeLb()`：开头作废在途接替声明（用户显式关大图 > 自动接替）；焦点归还分支新增「**焦点已无主 ⇒ 滚到当前项**」 |
| 同上 | `:256+` | `#btnDel` 核心改写：删除前在旧列表算邻居 → splice `S.items`/`S.view` → `applyFilter()` → 接替或（无可开项时）`closeLb()` → 记「来源」供撤销用 |
| `frontend/js/batch.js` | `:209` | `purgePaths(paths, onCommit)` 增加回调（**唯一的「视图已重建」挂点**，挂在 `applyFilter()` 之后） |
| 同上 | `:257-276` | 新增 `_lastLbDel` / `mvNoteLbDelete()` / `_reopenAfterUndo()`（轮询 ≤6s 等文件回到 `S.view` 再 `openLb`，带让位判据） |
| 同上 | `:278+` | `undoDelete()` 接线：**读后即清** + 60s 过期 + 还原后回到刚还原的那张 |
| `frontend/js/gallery.js` | `:192-226` | 新增 `MV_REVEAL_STEP` / `MV_REVEAL_JOB` / `mvScrollToCurrentCard()`（复用既有 `renderUpTo`，闭区间上界语义一致） |
| 同上 | `:747` | `deleteOne()` 走 `purgePaths` 的 `onCommit` 兑现接替（本线**保留** 200ms 淡出，故**不**照 v3 改写为同构） |

### ⚠️ 与 v3 的两处实现差异（回植时**必须**改，不能照抄）

1. **异步在途判据**：v3 判 `CMVQuery.state.loading`；本线的异步重建出口是 `promptSearch()`
   ⇒ 改判 `_viewRebuildInFlight()`（`#qmode==="prompt"` 且 `parseQuery(raw).text` 非空，
   与 `applyFilter` 第 543 行的早退条件**同一套**）。
2. **收尾那次调用必须带 `force`**：`promptSearch` 末尾那时 `#qmode` 仍是 `"prompt"`、文本仍在，
   不 force 会被自身的在途判据挡在门外 ⇒ 接替永不兑现。这是回植时**最容易漏**的一点
   （门禁 G17 专门用打点钉住它）。

### 验证

新增门禁 `tests/c49_lb_delete_successor_check.py`（CDP 实机 + 隔离夹具 + 静态判据）
**52/52 PASS，rc=0**，单跑 ~36s。关键 6 条：

- **同步路** —— 删第 3 张 ⇒ **大图不关**、就地接替到第 4 张、视图 10→9、被删文件确已不在磁盘；
- **方向到底** —— 删列表最后一张 ⇒ 接替**上一张**（img10 → img09）；
- **无可开项** —— 视图只剩 1 张时删掉 ⇒ 这时**才**退回网格、`S.idx` 归 -1；
- **异步路** —— 提示词搜索态下删除 ⇒ 打点证明「先挡后放」：
  `[["pend", …pmp3.png], ["consume", false], ["consume", true]]`（不带 force 那次被在途挡下，
  收尾带 force 才兑现）；
- **撤销回大图** —— 撤销后文件回到磁盘**且大图重新打开到刚还原的那张**（撤销不再只做一半）；
- **滚位** —— 关大图时焦点无主 ⇒ 当前卡被滚进视野（实测 `top=158 / bot=363 / innerHeight=400`）。

回归（改动落在共用函数 `purgePaths` / `undoDelete` / `closeLb` 上，必须跑）：
`pAfix_e6_check` **112/112**（E6-5 就是 `purgePaths` 的合并逻辑本体）·
`p1fix_f2_check` **28/28** · `delmode_ui_check` **21/0** · `audit_fav_idx_check` **ALL PASS**。
另：四文件 `node --check` 全过。

### 遗留

- 桌面版 exe（`dist-desktop`，2026-10-12 18:46）与**已分发**的
  `ComfyMediaViewer V2.12.9 源码.zip`（2026-10-09 10:29）**都不含本功能** ——
  按「日常修复不打包」口径本次不出产物；要试功能走 `start_dev.bat` 源码直启，
  要出包请单独说。
- v3 线那份 `doc/大图删除后自动接替方案.md`（含 §7 判据全表）**未随本线**，
  回植依据是代码实体而非该文档；如需留档可另行拷入 `doc/`。

## 未发版 · UI · 左栏「位置」区去重 + 搜索默认改「提示词」（**源码已落地，待随下一版打包**）

> 用户截图报「这边一排三个 output，我都搞不清具体干什么的」+「搜索框默认改成提示词，不要文件名」。

### 一、位置区「一排三个 output」去重（A 方案）

CDP 实测确认三处显示根目录名：① 顶栏面包屑 `#crumbs` ② 左栏 `#sideNav` 根行  
③ 左栏 `#rootBtn`。其中 ②③ 显示的**是同一个根名**，属纯重复；① 是路径面包屑（职责不同，保留）。

- `frontend/index.html`：删掉「根目录」`.subh` 子标题；`#rootBtn` 内新增 `.rs-hint` 落点。
- `frontend/js/settings.js` `buildSideNav()`：**顶层（cur===root）不再画根行**  
  （`nav.innerHTML=""`），改为把总量写进 `#rootBtn` 的 `.rs-hint`（`N 项`，数据源仍是  
  `S.stats.total`，与左栏「库 · 全部」同源）；进入子目录时照旧渲染「根行 + 逐级层级」——  
  窄屏下 `#crumbs` 被 `responsive.css` 隐藏时这里是**唯一**的路径导航，所以不能整块删  
  （「砍掉左栏路径」的方案因此被否）。
- `frontend/css/layout.css`：新增 `#left .rs-hint` 规则（`flex:none` + `nowrap`，  
  窄栏时优先压缩带 ellipsis 的 `.rs-name`，数字不被切）。

效果：顶层左栏从 **2 处** output 降到 **1 处**；全屏 2 处（+ 顶栏面包屑，职责不同）。  
子目录态仍 3 处（面包屑 / 根行导航 / 切换器），但三者语义各自明确。

### 二、搜索范围默认值 → 「提示词」

- `frontend/index.html`：`#qmode` 的 option 调序为 `提示词 / 文件名` 且**显式**标 `selected`  
  （不再依赖「第一个 option」这个隐式规则，后人调序不会悄悄改掉默认值）；  
  placeholder 改为与 `nav.js` prompt 分支**逐字一致**的文案 —— 否则会出现  
  「框里写着搜文件名、实际在搜提示词」的自相矛盾。
- 文件名搜索**没有消失**：手动切回「文件名」，或直接 `name:关键字`（两种模式都生效）。
- ⚠️ **顺带修掉一个既有 bug**：「切回文件名」这条路原本是**坏的** —— 见下方「四」。

### 三、门禁

- 新增 `tests/possec_dedup_check.py`（**12 判据** = 静态 A1/A2/A2b/A3 + 反真空 N1/N2
  - CDP 运行期 S1~S5 + 反真空 S5b），登记进 `GATES`（**82 → 83 门**）  
    ＋ 三条 `AFFECT_RULES`（`index.html` / `settings.js` / `css/*`）。
- `tests/folder_page_check.py`：新增 `G0`（默认值 = prompt）/ `G0b`（placeholder 与  
  prompt 分支不矛盾），并在原搜索用例前**显式切回 `name`**，把「默认值」与「模式行为」解耦。
- `tests/v4_batchG2_check.py`：B5 段前**显式切回 `name`**（同款解耦）—— 它测的是  
  「结果数变化 ⇒ 播报」，合成图无提示词元数据，默认 prompt 模式下会假红。
- `tests/datadir_isolation_check.py`：新增 **A6/A6b** —— 「同一次起服务调用里  
  `--app-dir` 不得重复」（防补丁与文件原有实现叠加，见下方「四」）。现 **14 PASS / 0 FAIL**。
- `tests/h1_genparam_check.py`：A5 判据由「全页 `.subh` 总数 == 5」改为**归属语义**  
  （「`#wfSec` 之外没有分区持有 `.subh`」＋「`#wfSec` 内 == 4」）—— 位置区那个 `.subh`  
  已随本次去重删除，总数守恒不再成立，**归属**才是该钉的东西（负控 6/6 全 OK ＋ 还原后复绿）。

### 四、同批修掉的两个既有 bug（都是被这次改动/门禁逼出来的）

**① `nav.js` 切搜索范围抛 `ReferenceError`（用户可见的真实故障）**

`#qmode` 的 `onchange` 里写着 `pTok++`，而该标识符早在 ε-6 E6-4 就并入了 `state.js` 的  
`viewGen`（`filters.js` 有迁移注释）⇒ 用户一切换「提示词 / 文件名」就抛  
`Uncaught ReferenceError: pTok is not defined`，**后面的 `applyFilter()` 根本不执行**  
⇒ 「切换后界面没反应」（静默失效）。

**为什么长期没被发现**：默认值原为「文件名」，绝大多数人从不切换；这次把默认改成  
「提示词」后，「切回文件名」成了必经操作才浮出来。已改为 `viewGen++` 保留原意  
（作废在途搜索/加载后重算视图）。

**② `tests/v281_merge_check.py` 的隔离断言稳定假红**

A5 批量补丁给它塞了 `*ISO_ARGS`，而该文件**自带**一套 `"--app-dir", APP_DIR`  
⇒ 命令行里 `--app-dir` 出现**两次**，`_preparse_app_dir()` 只认其中一个  
⇒ 「生效的沙箱」与「断言比较的 `APP_DIR`」不是同一个 ⇒ A5 隔离断言恒红。  
已撤掉 `_iso` 那套（保留文件原有的完备实现）。**门禁侧的防线 = 新增 A6/A6b**  
（扫全库 176 个文件，同一次调用里 `--app-dir` 重复即报红）。

**验证**：`v281_merge_check` **12 PASS / 0 FAIL** · `v4_batchG2_check` **87 PASS / 0 FAIL**  
（B15「全程 0 未捕获异常」由红转绿，正是 ① 的端到端证据）· `possec_dedup_check`  
**12 PASS / 0 FAIL**（S5b 注入 `pTok++` 复现原报错 ⇒ 判据非恒真）· `datadir_isolation_check`  
**14 PASS / 0 FAIL** · 真实数据目录复核**无污染**（`favorites.json` 2 B、  
`prompt_index.root` 仍指 `<ComfyUI>/output`）。

## 未发版 · 测试基建 · 未完成清单 A 段收边（A4 · A5 · A8 · A10）（**纯测试侧，产品代码未动**）

> 用户令「先做 A 吧」—— 指 `doc/未完成清单-20261006.md` 的「A · 立即可做」段。  
> 本轮闭环 **A4 / A5 / A8 / A10**；**A2**（`V2.12.9-test3` 待用户双击验证）与  
> **A9**（`%TEMP%` 953 MB，卡在杀软白名单）需用户出手。

### 一、一句话

四项都不是功能 bug，是**测试基建债**：一条判据腐化（A4）、一批门禁在写用户真实数据目录（A5）、  
一堆一次性脚本没归位（A8）、一条清扫白名单漏项（A10）。**改动全在 `tests/` 与 `dev/`。**

### 二、A5（最重）：15 个文件接入数据目录隔离 ＋ 新建防复发门禁

**问题**：门禁起 `server.py` 时不隔离 `DATA_DIR` ⇒ 临时素材写进 `%LOCALAPPDATA%\ComfyMediaViewer\`，  
其中 **`prompt_index.json` 的 `root` 被改成 `%TEMP%`** = 真实库索引被整表覆盖。  
2026-10-06 首次发现，2026-10-07 **复发过一次**（H1 回归里的 `u7_check`）。

**做法**：

- 新建共享模块 **`tests/_iso.py`**（3 行接入）：建沙箱程序目录 ＋ 写 `portable.flag`  
  （`{"dir": <沙箱>/data}`）⇒ 返回 `--app-dir` 参数 ＋ `cleanup()`。  
  ⚠️ **只传 `--app-dir` 无效** —— `_resolve_data_dir()` 仅在 `portable.flag` 存在时才用程序目录。
- **15 个文件**接入（10 条真起服务门禁 ＋ 5 个新抓出的漏网），全部带**运行期断言**  
  （读 `/api/sysinfo.data_dir` 二次确认落在沙箱内 —— **只看门禁自己绿会被静默失败骗过**）。
- ⚠️ `perf_sysinfo_budget` 的断言**必须放在计时循环之后**：该门前提正是「紧接启动后第 1 次  
  `/api/sysinfo` 必冷」，插在计时之前会预热 30s TTL ⇒ **A2 恒绿（假绿）**。

**新建防复发门禁 `tests/datadir_isolation_check.py`**（12 项 · 1.3s · 不起服务）：  
A 段 AST 语义扫描（**96 处起服务调用点 / 93 个文件**，三种隔离写法任一认账）＋ 两条反真空判据  
＋ B 段 `_iso.py` 运行期自检。**门禁一上线就抓出两类真洞**（价值自证）：

1. **5 个此前完全未被发现的漏网** —— 把「指向 server.py」的识别从「只认字面量」扩到  
   `str(HERE / "server.py")` / `os.path.join(...)` 等四种形态后，覆盖面 **45 处/43 文件 → 96 处/93 文件**；
2. **补丁脚本把未导入的模块名塞进文件** —— `mv_reveal_test.py` 的 `os`、`static_cache_check.py`  
   的 `json`。⚠️ 这是**纯运行期 `NameError`，`py_compile` 与既有门禁全都看不见** ⇒ 已固化成本门 A5/A5b 判据。

**登记**：`GATES` **81 → 82 门**（`ALWAYS_QUICK` **35 → 36**）。

### 三、A4：`v281_merge_check` P0-1f 判据腐化（门禁 **11/1 → 12/0**）

判据&#x62FF;**「`#grid [data-p]` 首屏渲染卡片数」**&#x5F53;全量数。无限瀑布流每批只渲染 `BATCH=100`  
（`frontend/js/gallery.js:155`）⇒ 只要筛选结果 ≥ 100，**筛后与初始的首屏卡片数就是同一个被钳住的值**  
（都是 99）⇒ `cards < n_all` **恒不成立**。历史能 PASS 三十多次，只因那时 i2i 累积 < 99；  
i2i 真实结果 **114 张**（占 9832 的 1.1%）—— 刚越过 100 就越界。**功能本身一直是好的。**  
修法：改吃 **`#count` 分子**（与同门 P0-1c 同源；H7 之后「筛后 / 总数」两态通吃）。

### 四、A8 / A10（小项）

- **A8**：6 个一次性诊断脚本归档 `_artifacts/oneshot_tools_20261007/` ＋ `MANIFEST.txt`；  
  `_sweep_trace.py` 的留档副本补相对路径指向 `dev/`（它 `import _sweep_fixtures`，那是**长期工具**）；  
  同步改 `dev/_sweep_fixtures.py` 注释与诊断报告第八/九节路径。
- **A10**：判定 `cmvchk` / `cmvchk_bd` **均属本项目**（前者是 `tests/_negctl_batchac_n1.py` 的  
  跨步骤坏文件产物、后者是 `tests/_negctl_batchbd_n1.py` 漏清理的备份目录）⇒ `PATTERNS` 补  
  `r"cmvchk[A-Za-z0-9_.\-]*"`（**字面前缀，不放开成 `cmv*`**）＋ 根因侧补 `shutil.rmtree` ＋  
  白名单回归 `_sweep_pat_check.py` **0 项异常**。

### 五、顺带挖出：**14 个门禁「红不了」**（A12 已记档 · 主体已修）

**根因**：`dev/auditfix_regress.py` 判红绿**只看 rc**，而下列门禁收尾只有  
`print("done N/M")` / `print(结果)`、**从不以非零退出** ⇒ 它们的 FAIL 在每轮回归里  
**完全不可见**（与项目纪律「**exit 0 ≠ 通过**」正面对撞）。

**全量体检**（`GATES` 全 82 门 × AST 找「数据相关的非零退出」路径）：共 **14 门**中招。

| 门禁                                                                                  | 处置                                                                                                                                                |
| ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `u8e_check` · `u7_check` · `u15_check` · `b12_check` · `f26_check` · `f28v17_check` | ✅ 已补 `sys.exit(0 if 全过 else 1)`                                                                                                                   |
| `accent_theme_check`                                                                | ✅ 同上（本就有 PASS/FAIL 框架 ⇒ 机械补）                                                                                                                      |
| `static_check`                                                                      | ⏸ **未修**：报告型脚本（无 PASS/FAIL 框架），其「悬空引用」启发式对**运行期动态创建的 DOM**（`catMenu`/`rootMenu`/`tagInput`/`catInputMask`）有 6 处**假阳性** ⇒ 要变真门禁得先加运行期 id 白名单（设计决策） |

**修完立刻见效**：`u15_check` 补上退出码后**首次现形 1 条既有的红** ——  
`亮色主题 --tx3 已压深（#767E8E）`，与 `u8e_check` 的 J 段是**同源同款**的锚点腐化  
（V19 之后亮色 `--tx3` 已经是有意压深的 `#646C7A`）。两处均已改为**语义判据**  
（对亮色底算 WCAG 对比度 ≥ 4.5:1 ＋ 亮色段确实接管，色值不写死）  
⇒ `u8e_check` **68/68** · `u15_check` **73/73** · `accent_theme_check` **46/46**。

**另记 A11（新账，未擅改）**：`v2105…v2127` 共 **16 个**「版本快照门禁」都写  
`'#767E8E' in tokens.css 原文` —— V19 之后该串**只剩注释里的一次出现**  
⇒ 判据**只因注释而恒真**（「静态判据禁子串命中」的活反例）。已在未完成清单记档，  
等用户在「剥注释比 / 同步新值 / 整体退役」之间定夺。

### 六、本次**没动**的（仍需用户）

- **A2**：`dist-desktop\` 四份并存（V2.12.7 正式 ＋ 三个 -test）＋ **`V2.12.9-test3` 待用户自己双击验证**  
  —— 沙箱启动的 GUI 进程会随命令会话回收，**AI 起不了常驻桌面窗口**。
- **A9**：`%TEMP%` 剩 **30 项 / ~953 MB** 夹具 —— 卡在**把 `%TEMP%` 加进腾讯电脑管家「信任区」**  
  （不加白名单时删除会被拖到 0.85~1.6 s/个并随机插 30 s 停顿 ⇒ 清完要数小时）。

## 未发版 · 修复 · 底部浮层重叠 —— 提示条盖住批量条 / 视频条（**源码已落地，待随下一版打包**）

> 用户截图报「**右上角的批量按钮点击后会出现横幅重叠**」，并要求排查同类问题。

### 一、一句话

不是单点 bug，是**一类结构性问题**：所有「底部居中」的浮层彼此没有避让，谁 z-index 高谁通吃。  
用 CDP 探针在真实渲染页里把页面级浮层**两两求交**，查出 **2 处真实冲突**（批量条 / 灯箱视频条），  
另 **5 个候选经实测排除** ⇒ 修法做成「可扩展清单 + 门禁」，防止下一条底部操作条再踩。

### 二、量化（修复前 · `dev/_overlap_probe.py` · 7 视口 × 4 场景）

| 场景                                                  | 重叠对                 | 覆盖比                    | 被遮挡控件 |
| --------------------------------------------------- | ------------------- | ---------------------- | ----- |
| 批量条开（1280/1920/1920@150%/2560/3840/620/560 —— 全部档位） | `#batchBar` × toast | **1.00**               | 5~6   |
| 灯箱 + 视频条（1280 / 1920@150% / 2560）                   | `#vidBar` × toast   | **0.89 / 0.89 / 0.59** | —     |

被盖的按钮实测为 `全选` / `清除` / `对比` / `#标签` / `导出…` / `删除所选`。  
判据不是「看着被盖住」，而是 `elementFromPoint(按钮中心)` 命中**不在按钮内**  
⇒ **不是看不清，是整块吃掉了命中**（点不动）。

### 三、根因

```
#batchBar  bottom: calc(var(--bot-h) + var(--sp-3));  z-index: --z-raise (300)
#toastStack bottom: calc(var(--bot-h) + var(--sp-4)); z-index: --z-toast (650)
#vidBar    bottom: var(--sp-4);                       z-index: --z-vbar  (  8)
```

三条**都水平居中**、底距只差 `--sp` 一档 ⇒ 竖直方向必然交叠；  
toast 层级刻意最高（设计上「必须压在菜单之上」）⇒ **只能几何避让，调 z-index 解决不了**。

### 四、改了什么（4 个产品文件 + 探针 / 门禁 / 负控）

- `frontend/css/gallery.css`：`#toastStack` 底距改走 `var(--toast-bottom, 原值)`  
  —— 变量未设时**逐像素回落**修复前行为（无遮挡物场景零影响）。
- `frontend/js/app.js`：新增 `TOAST_AVOID` 清单（`#batchBar` / `#vidBar`）+ `syncToastLift()`  
  —— 量测遮挡物**真实矩形**（不写死高度，随 `--fsx` 与窄屏 padding 自适应）；  
  触发点 5 处：弹出前 / `resize` / `--fsx` 变化。  
  ⚠️ `--fsx` 观察回调**自己也写** `--toast-bottom`（同为 style 变更）⇒ 做「值比对早退」防自激死循环。
- `frontend/js/batch.js`（批量条开关）· `frontend/js/extras.js`（视频条显形）·  
  `frontend/js/nav.js`（视频条收起）：共 3 处触发。
- 新增 `tests/toast_avoid_check.py`（门禁）· `dev/toast_avoid_negctl.py`（负控）·  
  `dev/_overlap_probe.py`（**通用浮层重叠扫描器**，以后 UI 加浮层可直接复用）。

### 五、验证

| 项                          | 结果                                                                  |
| -------------------------- | ------------------------------------------------------------------- |
| 探针（修复后 · 7 视口 × 4 场景）      | 重叠对 **0** · 被遮挡控件 **0**                                             |
| 新门禁 `toast_avoid_check`    | **56/56**（A 段静态 11 条 + B 段 CDP 45 条）                                |
| 负控 `toast_avoid_negctl`    | **9/9**（8 例静态注入 + N2 运行期：注入后 B 段 **104 行失败**、`overlap=12586`；还原后复绿） |
| 门禁回归（AFFECT_RULES 命中 12 条） | 见 `_artifacts/reports/overlap_fix_20261007/`                        |

### 六、同类排查矩阵（"排查同类"的结论）

| 候选浮层                             | 是否冲突      | 结论                            |
| -------------------------------- | --------- | ----------------------------- |
| `#batchBar` 批量条                  | **是（P1）** | 已修（覆盖比 1.00）                  |
| `#vidBar` 灯箱视频条                  | **是（P2）** | 已修（0.59~0.89）                 |
| toast × `#catMenu` / `#rootMenu` | 否         | **刻意**压菜单（原注释已写明，属设计）         |
| `#toTop` 回到顶部                    | 否         | 右下角，与居中批量条 1280~3840 实测 0 交集  |
| `#sideTgl` 详情把手（仅 ≤620px）        | 否         | 只存在于灯箱内；灯箱开时批量条已被全屏盖住 ⇒ 无同屏机会 |
| `#lbFilm` 灯箱胶片条                  | 否         | `flex:none`，参与布局，非浮层          |
| 卡片内角标 `.cap/.crdtags/.sel`       | 否         | `z < --z-vbar` 且被卡片裁切         |

### 七、回归定性（12 门 `--gates` 子集，31.1 分钟）

**8 门全绿**：`toast_avoid_check` 38.3s · `h5_toolmenu_check` · `h2_ghostctl_check` ·  
`v4_batchD3_check` 118/0 · `audit_fav_idx_check` · `p1bfix_recycle_check` 60/0（814.6s）·  
`pAfix_e6_check` 111/0 · `pAfix_e7_check` 111/0。

**4 门红，逐条定性完毕 ⇒ 本次浮层改动零回归：**

| 门禁                 | 判定               | 归属                                                                                                            |
| ------------------ | ---------------- | ------------------------------------------------------------------------------------------------------------- |
| `v2107_e2e_check`  | ❌ 环境事故           | `EXE NOT FOUND: dist\`（本轮无单文件版产物，留待发版时跑）                                                                      |
| `delmode_check`    | ❌ 环境事故           | A/B 段全 PASS，C 段真删进系统回收站的 `POST /api/delete` **30s 超时**                                                        |
| `delmode_ui_check` | ❌ 环境事故           | 布局 8/8 + F1–F13 全 PASS；F14 `EVAL_ERR: timed out`（同一接口卡住）+ F15 连带；**清理步骤操作回收站也超时 60s**；切回 app 后 F16–F20 全 PASS |
| `solo_ui_check`    | ❌ 真缺陷（**非本轮引入**） | 批次 F·F5 缓存漏接失效，见第八节；已修 + 复跑 **66/66**                                                                         |

两条 `delmode` 同源：**本机 Windows Shell COM 回收站调用异常缓慢/卡死** ——  
旁证是 `p1bfix_recycle_check`（同为真删回收站）本次跑了 **814.6 秒**，而正常门禁是秒级。

### 八、连带修复：设置页「单图暂存」数字 30s 不更新（**独立既有缺陷**）

> ⚠️ 这一处**不是**本轮浮层改动引入的，是回归定性时被牵出的**既有缺陷**；  
> 记录在此只为「同一轮工作」的完整可追溯。

- **症状**：`solo_ui_check` 报 `FAIL 5 占用行同步刷新为 0 | 单图暂存 · 1 个758 B` ——  
  磁盘已清空（同段 `left == 0` 是 PASS），但界面数字仍是旧值。
- **真因**：批次 F·F5 给 `_dir_usage()` 加了 **`DIR_USAGE_TTL = 30.0`** 秒短缓存后，  
  `/api/cache_clear{what:"solo"}` 走 `clear_solo_cache()` 时**漏接** `_dir_usage_invalidate(SOLO_DIR)`  
  （对照：thumbs 在 `clear_thumb_cache()` 内、trash 在 `purge_trash()` 内都接了）。  
  缓存作者在注释里已写明「清除 / GC 之后必须主动失效」，属**布线遗漏**而非设计取舍。
- **取证**（`dev/_solo_ttl_probe.py`，纯后端 HTTP，不启浏览器）：
  | 时刻        | 后端 `/api/sysinfo.solo`      | 磁盘实际    |
  | --------- | --------------------------- | ------- |
  | 清除前       | `count:1 bytes:758`         | 1 个     |
  | 清除后**立刻** | **`count:1 bytes:758`（旧值）** | **0 个** |
  | 清除后 +31s  | `count:0 bytes:0`           | 0 个     |
- **为何历史 30+ 次全 PASS**：TTL 缓存是 **2026-10-06 批次 F** 才引入的，  
  而 `solo_ui_check` 在 F 批之后**这是第一次跑**（H 批回归轮清单里没有它）—— 属「F 批漏网」，非偶发。
- **修复**：`server.py::clear_solo_cache()` 末尾补一行  
  `_dir_usage_invalidate(SOLO_DIR)`（与 `clear_thumb_cache()` 同构，共用同一条注释措辞）。
- **验证**：取证脚本复跑 T1 立刻 `count:0`；`solo_ui_check` 复跑 **66/66 全绿**。

### 九、新增门禁 `dirusage_invalidate_check`（**80 → 81 门**）

洞的本质是「**加了缓存、漏接失效**」的结构性风险（将来加第四个目录会重演），故立门禁：

- **A 段静态（4 条）**：AST 抠 `_dir_usage(X)` 的实参集合 D 与 `_dir_usage_invalidate(Y)` 的集合 I，  
  断言 **D ⊆ I**（真值同源，不写死目录清单）；另含 `clear_solo_cache` 函数体回归锁（A4）——  
  集合判据抓不到「写在了别的函数里」，故需 A4 钉住。
- **B 段运行期（5 条）**：隔离起服务，solo / thumbs 两条真清除链路 ——  
  **清除后不等 30s TTL，立刻**回读 `sysinfo` 必须归零。
- **负控 3/3**（`dev/dirusage_negctl.py`）：N1 删 solo 失效行 → A2/A4/B 段红；  
  N2 删 thumbs 两处失效 → A2/B 段红；**N3 统计错目录 → A 段如期全绿（盲区确认）、红由 B 段承接**  
  ⇒ 证明 B 段不可替代。每例还原后复跑 **9/9 复绿**，`server.py` 逐字节还原。
- 已登记 `GATES` + `AFFECT_RULES`（`^server\.py$`）。

### 十、工具侧：A/B 对照脚本加「救援入口」

`dev/_overlap_ab_compare.py` v1 只有「内存快照 + `finally` 换回」，上次跑到 900s 被 SIGTERM 硬杀  
⇒ `finally` 未执行、`frontend/js/app.js` **滞留成修复前版本**（靠重跑补丁脚本才救回）。  
v2 补了**磁盘快照（在换源码之前落盘）+ 独立 `--restore-only` 救援入口**（幂等，已自检 2 次）。

完整表、判据说明与遗留项见 **`doc/浮层重叠排查-底部浮层-20261007.md`**。

## 未发版 · 优化 · 批次 F「性能根因」—— `/api/list` 2494 → 154 ms（**源码已落地**）

> 起因：用户令「① 看看还有可以做的性能优化和架构优化 ② UI 感觉顶栏+侧栏累赘重复」。  
> 第一问的实测挖出一个**根因级**发现：`/api/list?rec=1` 端到端 **2494 ms**，  
> 而同样一件事纯计算只要 41 ms —— 差 60 倍。逐段剥离后真凶只有一个。

### 一、根因：一行「零缓存」乘以一万次

`nsfw_fields()` 在**逐条循环**里被调用 → 每次都调 `nsfw_enabled()` → `load_settings()`，  
而 **`load_settings()` 零缓存**（每次 `read_text` + `json.loads`）。  
一次 `/api/list` = **9726 次读盘**；settings.json 只有 306 B，开销全在 open/read/parse 本身。

进程内直调 `api_list()` 逐段剥离（取证脚本 `dev/perf_inproc_list.py`）：

| 版本                     | 耗时                    |
| ---------------------- | --------------------- |
| 现行                     | 2616 / 2727 / 2851 ms |
| 摘掉 `nsfw_fields`（换空实现） | 97 ms                 |
| 仅给 `load_settings` 加缓存 | 830 ms                |

### 二、落地内容（6 项）

| #      | 改动                                                                                                          | 位置                                         |
| ------ | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| **F1** | NSFW 总开关提出逐条循环：`nsfw_ctx()` 返回 **5 元组**（含 `enabled`），`nsfw_fields()` 改读 ctx，**不再自己调** `nsfw_enabled()`      | `server.py` `nsfw_ctx()` / `nsfw_fields()` |
| **F2** | `load_settings()` 加 `(mtime_ns, size)` 键缓存；`save_settings()` 落盘后**主动失效**                                    | `server.py:802`                            |
| **F3** | 抽公共工具 `_cached_json()` / `_invalidate_json()` —— 把「读盘零缓存」这个**类别**消掉，而不是只修今天踩到的那个；命中返回**浅拷贝**（调用方普遍「读→改→写回」） | `server.py`                                |
| **F4** | `search_index` **先排序切片、再算 nsfw**（排序键是 `mtime`，与 `n`/`ns` 无关 ⇒ 换序不改变结果集与顺序）                                  | `server.py`                                |
| **F5** | `_dir_usage()` 加 30 s TTL 缓存；`clear_thumb_cache` / `gc_thumbs` / `trash_purge` 三处**主动失效**                   | `server.py`                                |
| **F6** | `list_templates()` 按「文件名 + size + mtime_ns」整表指纹缓存（**不能**只看目录 mtime —— Windows 上覆盖写同名文件不改目录 mtime）           | `server.py`                                |

### 三、实测（同一台机器 · 同一 9687 张库 · 索引空闲稳态）

| 端点                        | 改前                | 改后                | 降幅       |
| ------------------------- | ----------------- | ----------------- | -------- |
| `/api/list?rec=1`（端到端）    | 2494 ms           | **154 ms**        | **-94%** |
| `/api/list?rec=1`（进程内计算）  | 2616 ms           | **52 ms**         | -98%     |
| `/api/search mode=prompt` | 1036 ms           | **133 ms**        | -87%     |
| `/api/sysinfo`            | 339 ms            | **13 ms**（第 2 次起） | -96%     |
| `/api/templates`          | 冷 1181 / 稳态 97 ms | **0.7 ms**（命中）    | -99%     |
| `load_settings()` × 9726  | ~1750 ms          | **37.3 ms**       | -98%     |

### 四、新增门禁（现有 66 门**一条都拦不住**这个 bug）

| 门禁                                  | 断言                                                                                                                                                                                             |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tests/perf_hotpath_check.py`（41 项） | AST 扫全库：**逐条循环里禁止调用** `load_settings`/`load_favs`/`load_tags`/`nsfw_enabled`/`nsfw_available`；`nsfw_fields()` 内不得调 `nsfw_enabled()`；+ **6 条进程内行为反证**（写设置后立即生效 / mtime 不变也生效 / 坏值不钉住 / 缓存真的省时间） |
| `tests/perf_listbudget_check.py`    | `/api/list?rec=1` ≤ 400 ms（三次采样 + 极差 ≤ 400 ms + 响应体 ≤ 4 MB）                                                                                                                                    |
| `tests/perf_timerbudget_check.py`   | 前端 `setInterval` ≤ 8、间隔 ≥ 300 ms、裸调用必须写「常驻」注释                                                                                                                                                  |
| `tests/perf_sysinfo_budget.py`      | `/api/sysinfo` 第 2/3 次 ≤ 第 1 次的 60%（TTL 缓存真的生效）                                                                                                                                                |

**负控 11/11 成立**（`dev/perfF_negctl.py`：注入 → 抓到 → 还原 → 复绿，还原放 `finally`、写回用二进制保 LF）。  
⚠️ 首轮只有 **7/11** —— 4 条漏网**全是门禁判据自身的缺陷**，已逐条修掉：

- 判据被**自家 docstring** 命中（`_dir_usage` 的 docstring 里写了 `DIR_USAGE_TTL`）⇒ 改 AST 判据
- 判据只看文本不看**分支**（`_cached_json` 的未命中分支也有 `dict(val)`）⇒ 改结构化定位**命中分支**
- 行为判据拿「首次冷盘」当基准，不走缓存时后续也因 OS 页缓存变快 ⇒ 改「**强制未命中 vs 命中**」同次对照
- 门禁崩溃时输出被块缓冲吞掉（负控误判「没抓到」）⇒ `-u` + 顶层异常兜底（崩溃也必须吐「结果：」行）

### 五、顺手补的历史缺口

`tests/cache_stale_check.py` / `tests/static_cache_check.py` / `tests/prompt_fix_check.py`  
**从未登记进 `GATES`**（与 `prompt_textn_check` 完全同型的事故：门禁写好了却不在清单里，  
于是「跑绿」只覆盖到它没覆盖的地方，谁也不知道）。本批一并补登 ⇒ `GATES` 66 → **73 门**，  
`ALWAYS_QUICK` 30 → 35 门。

### 六、本批未做（有意）

- **F7** `SIG_TTL` 1.5 → 4.5 s：风险中（须先确认「手动刷新」走 `/api/rescan` 清签名，否则表现为「点了刷新没反应」）⇒ 留作「批次 F2（可选）」。
- **F8** `nav_stats()` 缓存：同上。
- **P3 架构级**（`/api/list` 服务端分页 = 已登记的 F24 · 索引分片 / SQLite · 统一 JSON 缓存工具）：**建议先不做**。  
  先把 2.5 秒变 0.15 秒；剩下 154 ms 里约 100 ms 是 2.42 MB JSON 的序列化 + 传输，那才是 P3 要解决的，  
  但改造面很大 —— 前端的分页 / 无限流 / 时间轴分组 / 批量全选 / 筛选 chips **全部假设「手里有全量数组」**。
- gzip：localhost 无收益，等 LAN 开通再做。

> 配套方案文档：`doc/优化方案-性能架构与UI简化-20261006.md`（含 UI 简化「批次 H」方案 ——  
> **H1 / H2 / H3 / H4 / H5 / H7 全部落地 ⇒ 批次 H 收官**（H1 · H2 于 2026-10-07、其余于 2026-10-06）；  
> **H6 经用户拍板撤回不做**；⚠️ **H3 的门禁已退役** —— H2 删掉了它锚定的 `#favcat`，  
> 其仍有效的不变量（`#favSec` 子节点守恒）已迁入 H2 门禁的 A12）。

## 未发版 · 优化 · 设置页文案清理 · 「不给用户看内部口径」（**源码已落地，待随下一版打包**）

> 用户看设置页截图后反馈：「**设置界面内的这些文字说明我感觉有些不应该向用户展示的**，你全面梳理一下」→ 改吧。

### 一、一句话

设置页 5 个页签共 **51 条静态说明文字 + 8 处动态文案**做了全量清点（不靠肉眼翻截图），  
按「写的是**我们怎么实现的** 还是 **你需要知道什么**」逐条判定 ⇒ **说明段 11 条 798 字 → 8 条 364 字（-54%）**，  
开发口径关键词命中 **12 → 1**（仅剩 1 处有意保留的 tooltip）。

### 二、四个根因（比逐条更值得记）

1. **把「实现」当成了「说明」** —— 21 处实现名词（后端 / 服务端 / 桥接脚本 / 推理线程数 / 目录指纹 / 轮询 / 尺寸已全部相对化 / 索引表）。
2. **变更日志泄漏进 UI** —— 数据·分析工具说明段里直接写 **`H5（2026-10-06）把它们从顶栏「工具▾」下拉收进本页`**  
   （全项目**唯一**一处把批次号写进用户可见文案；其余 4 处都在代码注释里）。
3. **把内部诊断指标做成了用户设置项** —— 「扫描缓存」整块（2 行数值 + 93 字原理）。
4. **同一句话说两遍** —— 内容页「全本地推理」副标题 ⇄ 说明段；数据目录 tooltip ⇄ `#ddHint` 逐字重复。

### 三、改了什么（4 个源码/门禁文件 + 2 个文档）

- `frontend/index.html`（**19 处**）：删「扫描缓存」整块 · 删 H5 变更日志句 · 删「删除是后端执行的…」·  
  `Pillow → 图片处理引擎` · 删 `nsfw_manual.json` 文件名 · 删「推理线程数限在 4」· 精简 8 段（字体 / 目录变化 / 下载 /  
  灵敏度 / 显示方式 / 找回旧目录 / 人工纠正 / 检测）· 术语口径 3 处 · onnx 路径收进 tooltip。
- `frontend/js/settings.js`（**5 处**）：`#ddHint` 71 字重复说明 → **一行状态** · 删 `setScanSig/setScanCache` 同步 ·  
  索引状态去「增量校验」· `#nsfwHint` 去与副标题同义句但**保留不可用原因分支** · 删 `#nsfwModelHint` 赋值。
- `tests/f26_check.py`（**6 处**）：撤掉「扫描缓存」块那 3 条 UI 断言（**后端 `/api/sysinfo` 的 scan 断言保留**）+ 1 处死数据采集 + 头部口径「三块 → 两块」。
- `doc/使用说明.md` + `tests/f26_shot.py`（**6 处**）：手册去「扫描缓存状态」、补第 4 个按钮；  
  **顺带订正 H5 遗留的过期入口**（手册仍写「顶栏 `⋯ 工具`」为查重/出图统计入口 —— 该下拉早已拆除）。

### 四、门禁回归（**11 条全绿**）

| 门禁                       | 结果              | 门禁                | 结果                |
| ------------------------ | --------------- | ----------------- | ----------------- |
| `f26_check`              | **66/66**（改过）   | `v4_batch3_check` | **VERDICT: PASS** |
| `f28v17_check`           | **150/150**（改过） | `u7_check`        | **107/107**       |
| `hint_fix_check`         | **63/63**       | `download_check`  | 失败项：无             |
| `h5_toolmenu_check`      | **39/39**       | `nsfw_slim_check` | **146 / 0**       |
| `h2_ghostctl_check`      | **58/58**       | `nsfw_check`      | **71 / 0 / 0**    |
| `settings_persist_check` | **19 / 0**      |                   |                   |

数据目录无污染（`prompt_index.json` 仍指真实库 / 9782 条；`nsfw_manual.json` 16 条真实路径 mtime=10-06 ⇒ 用户有效数据）。

### 五、⚠️ 连带发现：`f28v17_check` 的 5 条**既有红**（与本次改文案无关）

首轮 **145/150**。按纪律隔离定性 ⇒ **不是本次引入**：① 2026-09-17 发布回归记录还是 **150/150**，  
09-18 那次 148/150 ⇒ 红出现在那之后；② 门禁**硬编码**「21 行 / 26 键帽 / 26 键序列」，  
而 `KEY_GROUPS` 后加了 `[["N"], "内容显示方式：隐藏 ⇄ 模糊 ⇄ 显示"]` ⇒ 实际 22 / 27（**锚点腐化**）；  
③ 另 2 条是焦点断言 —— 面板打开时 G1·V38 / P1-20 的 `inert` 冻住背景，`#hintTrig`（底栏）**按设计**聚焦不了，  
而门禁把「前置」写在**打开之后**（必然失败，且令「关闭后焦点归还」失去意义）。

**修法（只修门禁，不动应用）**：数量/序列断言改为**从 `KEY_GROUPS` 现算**（真值同源，以后增删快捷键不用再改门禁）；  
焦点前置移到 `key("?")` 之前。修完 **150/150**。

---

## 未发版 · 优化 · 批次 H-H2 · 幽灵控件清零（**批次 H 收官项** · 源码已落地，待随下一版打包）

> 用户在 H1 收尾后说「**开**」⇒ 开 **H2** —— 批次 H 的最后一项（中风险 · 状态外迁）。

### 一、一句话

把 4 个隐藏 `<select>` 承载的筛选状态**全部外迁**到 `S.filters` 状态对象；  
**删掉**两个纯幽灵（`#filter` / `#favcat`），**保留**两个只读视图（`#wfClass` / `#markState`）。

### 二、决策（用户 2026-10-07 拍板）

| 控件                                | 处理               | 依据                   |
| --------------------------------- | ---------------- | -------------------- |
| `#filter`（类型 all/image/video/fav） | **从 DOM 删除**     | 从不显示 ⇒ 纯幽灵           |
| `#favcat`（收藏分类）                   | **从 DOM 删除**     | 从不显示 ⇒ 纯幽灵           |
| `#wfClass`（工作流分类）                 | **保留 · 退化为只读视图** | 会出现在「工作流」视图且**真的能用** |
| `#markState`（标记状态）                | **保留 · 退化为只读视图** | 会出现在「已标记」视图且**真的能用** |

> **「幽灵控件」的定义被本批精确化 =「状态寄存在隐藏 DOM 里」**，而不是「元素存在」。  
> 因此静态普查（`dev/ui_dom_census.py`）仍会数到 2 个「默认 `display:none` 的 select」——  
> **这是有意保留的**：它们已不再承载状态（值由 `syncFiltersUI()` 单向从 `S.filters` 推下来，  
> `onchange` 只回写状态），性质不再是幽灵。

### 三、改了什么（9 个文件）

| # | 文件                         | 改动                                                                                                                                                                                                                                     |
| - | -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 | `frontend/js/state.js`     | `S` 新增 `filters: { type:"all", favcat:"*", wfClass:"any", markState:"*" }` —— 筛选状态的**唯一来源**                                                                                                                                            |
| 2 | `frontend/js/filters.js`   | 新增 `syncFiltersUI()` + 4 个 setter（`setTypeFilter` / `setFavCatFilter` / `setWfClassFilter` / `setMarkStateFilter`）为**唯一写入入口**；`clearAllFilters` / `renderChips` / `applyFilter` / `promptSearch` / `_sig` / `_psig` 全部改读 `S.filters.*` |
| 3 | `frontend/js/settings.js`  | 6 处改净：`buildFavNav` / `syncFavNavSel` / `buildLibNav` / `setLibFilter` / `loadLibView` / `_lightTick`                                                                                                                                  |
| 4 | `frontend/js/nav.js`       | 删 `#filter.onchange` / `#favcat.onchange`；保留的两个 onchange 改指向 setter                                                                                                                                                                    |
| 5 | `frontend/js/extras.js`    | `loadFavView` 改读 `S.filters.favcat`                                                                                                                                                                                                    |
| 6 | `frontend/js/favorites.js` | 删掉对 `#favcat` 的 `fillCatSelect(...)` 调用                                                                                                                                                                                                |
| 7 | `frontend/js/gallery.js`   | 2 处改读 `S.filters.wfClass` / `S.filters.type`                                                                                                                                                                                           |
| 8 | `frontend/index.html`      | **删除** `<select id="filter" hidden>` 与 `<select id="favcat" style="display:none">`；`#wfClass` / `#markState` 保留（加注释说明已退化为只读视图）；3 处分区注释更新                                                                                               |
| 9 | `frontend/css/layout.css`  | `#filter,#sort{...}` 收窄为 `#sort{...}`                                                                                                                                                                                                  |

- **为什么必须连数据源一起改**：`#filterChips` 原先读的是**幽灵 select 的 `.value`** 来渲染  
  （`filters.js` 的 `renderChips`）—— 只删 DOM 不迁状态，chips 会立刻全空。
- 侧栏 select 数：**7 → 6**（`#favcat` 与 `#filter` 中 `#filter` 不在侧栏，实际减 1）。

### 四、门禁与负控

| 项                                | 结果                                                                                                                                                                                                                                                                                    |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 新门禁 `tests/h2_ghostctl_check.py` | **58/58**（A 段 **16** 项真解析 DOM + 结构判据；B 段 **42** 项 CDP 真交互 + 5 视口几何）                                                                                                                                                                                                                   |
| 新负控 `dev/h2_negctl.py`           | **12/12 成立**（基线 + **10** 注入面 + 还原复绿）                                                                                                                                                                                                                                                  |
| 负控注入面                            | N1 `#favcat` 加回 ⇒ A1 A9 A12 · N2 初值 `type:all→image` ⇒ A4 · N3 setter 改名 ⇒ A5 · N4 残留 `$("#filter")` ⇒ A6 · N5 CSS 加 `#filter` ⇒ A7 · N6 onchange 不回 setter ⇒ A8 · N7 去掉 `syncFiltersUI()` ⇒ A11 · N8 越白名单写 `S.filters` ⇒ A10 · N9 `#wfClass` 改名 ⇒ A2 A3 · N10 去掉 `display:none` ⇒ A3 |
| 登记                               | `GATES`：`h3_favcat_home_check` **出** / `h2_ghostctl_check` **入** ⇒ 仍 **79 门**；`AFFECT_RULES`：h2 挂到 **9 个**受影响文件                                                                                                                                                                       |
| 定向回归                             | `--gates h2,h1,h4,h5,h7,u7,audit_fav_idx,v4_batchD3` ⇒ **8/8 全绿 · 0 失败**（4.3 min）：u7 `107/107` · v4_batchD3 `PASS 118 · FAIL 0 · SKIP 1` · audit_fav_idx `ALL PASS` · 其余 PASS                                                                                                         |
| 归档                               | `_artifacts/reports/batchH_20261006/h2/`（含 `_H2.md` · `h2_gate_report.txt` · `h2_negctl.txt` · `regress/*_after_h2.txt`）                                                                                                                                                              |

### 五、h3 门禁退役（H2 的连带处置）

`#favcat` 被删后，`tests/h3_favcat_home_check.py`（主题 = 「`#favcat` 归位 `#favSec`」）失去锚点  
（退役前实测 A 段 **6 红 / 2 假绿**）。

- **退役**为墓碑（运行即打印说明并 **0 退出**，已**移出** `GATES`）；`dev/h3_negctl.py` 同样退役。
- 仍有效的不变量**迁移**至 H2 门禁：`#favSec` 直接子节点守恒 → **A12**；收藏分类点选后状态/高亮同步 → **B7/B8**。
- ⚠️ 尤其点名 h3 的 A1「`#favcat` 唯一存在」：它用 `re.findall(r'id="favcat"')` 计数，  
  判据是「**≤1 即通过**」。H2 删掉元素后，唯一还会命中的是 `index.html` 里**解释删除原因的注释文本**  
  ⇒ **断言静默变真（假绿）**。这是项目纪律「**静态判据禁用子串命中**」的又一实例  
  （同 H1 的 `#wfSec` 更名时踩过）。

### 六、B10 首轮「假红」的定性（**守纪律：首轮 FAIL 必须隔离复核再定性**）

首轮 B 段 55/56，唯一红项 **B10**：目录视图里点「全部清除」后 `S.filters.wfClass` 仍是 `'full'`。

- 回读**三个历史版本**（`_artifacts/backup_before_d3` · `pB_20260920` · `backup_before_batchG2`）的  
  `clearAllFilters`，三份一字不差：
  ```js
  if(libMode==="workflow"){ libMode=""; $("#wfClass").value="any"; $("#wfClass").style.display="none"; }
  ```
  ⇒ **H2 之前就只在「工作流」视图内复位 `#wfClass`**，H2 忠实保留了该语义。
- 结论：是**断言写过头**（在目录视图里人为塞入 `wfClass='full'` 这个 UI 根本走不到的状态，再要求被清）。
- **订正**：把「`wfClass` 复位」这条断言挪到它**真正可达**的位置 ——「工作流视图内」。  
  订正后新增的 `B5` 断言 PASS（证明它在可达路径上确有覆盖力），`B10` 只保留目录视图语义。

## 未发版 · 优化 · 批次 H-H4 · 左栏末块「筛选」→「其他」更名 + 瘦身（**源码已落地，待随下一版打包**）

> 用户在 H7 收尾后说「**开**」⇒ 开 **H4** —— 方案「批次 H」里末块的分区整理。

### 一、改了什么（4 个文件 · 全是搬迁与文案，**零业务逻辑**）

| # | 文件                        | 改动                                                                                                                                                                 |
| - | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1 | `frontend/index.html`     | ① `#fDim` / `#fModel` / `#fSampler` 三个下拉由 `#filtSec` **迁入 `#wfSec`** 的 `.lbox`（紧跟 `#wfClass`）；② `#filtSec` 的 `<h4>` 文案「筛选」→「**其他**」，只剩 `#dateRange` + `#markState` |
| 2 | `frontend/css/layout.css` | 分组注释订正（org 组末块「筛选」→「其他」；原注释停在 V2.9.2 口径）                                                                                                                           |
| 3 | `frontend/js/app.js`      | 折叠模块头注释更新分区清单，并写明「改标题**文案**不动记忆，改 **id** 才会」                                                                                                                       |
| 4 | `frontend/js/extras.js`   | 第 219 行注释由「常驻左栏『筛选』分区」改为「随『工作流类型』同区」                                                                                                                               |

- **JS 零改动**：`extras.js` / `filters.js` 一律按 **id** 取值（`$("#fModel")` …），搬迁对它们完全透明。
- **为什么搬**：模型 / 采样器 / 分辨率与「工作流类型」同属**生成参数**一个维度  
  （方案 §3.2 U1：同维度却被两个分区隔开，中间还夹着 收藏 / 标签 / 格式）。  
  待 **H1** 把 `#wfSec` 更名为「生成参数」并加子标题（类型 / 模型 / 采样器 / 尺寸）。

### 二、关键决策：只改显示名，**不改 id**

`#filtSec` 这个 id **有意保留不改** —— 它有两个不可放弃的用途：

1. **折叠记忆的键**：`app.js` 用 `sec.id` 作 `localStorage["mv.sidecol"]` 的 key；  
   改 id ⇒ 老用户该区块的折叠状态变孤儿键、区块回到默认态。
2. **两条门禁的锚点**：`tests/u7_check.py` 的 `SEC_ORDER` / `SEC_GRP`（断言分区 id 序列与分组），  
   以及 `tests/h3_favcat_home_check.py` 的 A3 / B1b（断言「`#favcat` 不在 `#filtSec` 内」）。

⚠️ 第 2 条是**负断言**：一旦 `#filtSec` 不存在，`closest('#filtSec')` 恒为 `null`、  
`home != "filtSec"` 恒为真 —— 两条断言会**静默变绿**（形同虚设）。  
这正是项目纪律里反复出现的「锚点腐化 / 静默 no-op」陷阱，故宁留 id 不改。

### 三、门禁与负控

| 项                               | 结果                                                                                                                                          |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| 新增 `tests/h4_othersec_check.py` | **55/55**（A 段 **16 项纯静态** + B 段 **39 项 CDP**）                                                                                               |
| 负控 `dev/h4_negctl.py`           | **8/8 成立**（6 注入面 + 基线 + 还原复绿）                                                                                                               |
| 回归 7 条                          | `static_check` 正常（顶层函数 229 · 无重名）· `u7` **107/107** · `b12` **193/193** · `h3` **26/26** · `h4` **55/55** · `h5` **39/39** · `h7` **46/46** |

- A 段**真解析 HTML 层级**（`html.parser` 维护元素栈），不用子串判据 ——  
  本批自己就往 `index.html` 写了说明注释，子串判据必被假命中。
- B 段含**真点击折叠 / 真读写 `localStorage` / 刷新后旧键兼容 / 5 视口几何**。

**负控抓出一个真实的门禁弱点（已修，值得记）**：首轮 N5（往 `#wfSec` 多塞一个 `#dateRange`，  
模拟「搬迁留残影」）只触发 A12，而期望的 A4 / A7 没红。诊断确认是**门禁的洞**而非期望写错 ——  
原实现用「最近 `.lsec` 祖先」单值记录，**同一 id 出现在两个分区时后写覆盖先写**，  
于是「跨区重复」被掩盖。修法：改用「**归属分区集合**」判据（唯一归属 `== {sid}`），  
并新增 **A14 侧栏 select 总数守恒（== 7）** 与 A12 互为双保险。修后 N5 触发 `A4 A7 A12 A14`。

**登记**：`GATES` 77 → **78 门**（H4 约 60 s 属慢门，**不进** `ALWAYS_QUICK`，后者仍 35）；  
`AFFECT_RULES` 挂 4 个改动面（`index.html` · `app.js` · `extras.js` · `css/*.css`）。

> **口径订正**：方案 §4.3 表 H4 行写「分区变化 6 → 6」，与落地基数（7 个分区）差 1 ——  
> 该列本意是「**分区数不变**」，H4 确实不减分区（门禁 A2 守住）。已在方案文档订正。

## 未发版 · 优化 · 批次 H-H1 · 左栏「工作流类型」→「生成参数」更名 + 四组子标题（**源码已落地，待随下一版打包**）

> 用户在 H4 收尾后说「**开**」⇒ 开 **H1** —— 批次 H 的倒数第二项。

### 一、改了什么（5 个文件 · **零物理搬迁**、零业务逻辑）

| # | 文件                        | 改动                                                                                                                                                                                            |
| - | ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 | `frontend/index.html`     | ① `#wfSec` 的 `<h4>` 文案「工作流类型」→「**生成参数**」；② 加 4 个 `.subh` 子标题（类型 / 模型 / 采样器 / 尺寸）；③ 三个下拉**排序**由 尺寸/模型/采样器 改为 **模型/采样器/尺寸**（与子标题一致，也是「先选模型、再选采样器、最后看尺寸」的自然细化序）；④ 头尾注释；⑤「其他」区注释里「待 H1 更名」改为「已更名」 |
| 2 | `frontend/css/layout.css` | **仅注释**订正 —— **无 CSS 规则改动**：子标题直接复用既有 `.subh`（「位置」区「根目录」同款，`:428`，带尾部发丝线）                                                                                                                     |
| 3 | `frontend/js/app.js`      | 仅注释：折叠模块头的分区清单更名                                                                                                                                                                              |
| 4 | `frontend/js/extras.js`   | 仅注释：三下落点由「工作流类型」改为「生成参数」                                                                                                                                                                      |
| 5 | `frontend/js/gallery.js`  | 仅注释：空状态提示里的分区名                                                                                                                                                                                |

- **JS 零功能改动**：`extras.js` / `filters.js` 一律按 **id** 取值，**排序变化对它们完全透明**。
- **保留未动的「工作流类型」字样**（有意）：`filters.js` 的 chips 文案「工作流类型：文生图」、  
  `WFK` 变量名等指的是**筛选概念**（工作流类型的取值），比笼统的「生成参数」更精确，  
  不属于「分区名」。本项只改**分区名**的引用。

### 二、关键决策一：**分区数保持 7，不做「7 → 6」**

方案 §4.3 表 H1 行原写「分区 7 → 6」。但 **H4 已把「筛选」演进为保留的「其他」分区**  
（只剩 `#dateRange` + `#markState`），此时要再减一个分区只能二选一：① 把「其他」硬塞进  
「生成参数」（`dateRange` / `markState` 语义上不属生成参数）；② 取消「格式」分区  
（方案结构图暗示的口径，但 H1 文字清单里根本没有「格式」）。  
**用户 2026-10-07 拍板取「只更名 + 子标题」** ⇒ 本项口径按实订正为 **7 → 7**，  
与 `b12_check` / `u7_check` 的既有断言（「左栏 7 分区」）一致。

### 三、关键决策二：**只更名，不改 id**

`#wfSec` **有意保留不改** —— ① 它是折叠记忆的键（`app.js` 用 `sec.id` 作  
`localStorage["mv.sidecol"]` 的 key，改名 ⇒ 老用户折叠状态变孤儿键）；  
② 是 `u7_check` 的 `SEC_ORDER` / `SEC_GRP` 与 `h4_othersec_check` 的 A5/A6 的锚点。  
门禁 A1 + A13 + **B6/B7（老折叠键仍生效）** 钉死该决策；负控 **N4**（id 改 `genSec`）  
实测触发 **11 条红**。

### 四、门禁与负控

| 项                               | 结果                                                                                                                                                        |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 新增 `tests/h1_genparam_check.py` | **55/55**（A 段 **17 项纯静态** + B 段 **38 项 CDP**）                                                                                                             |
| 负控 `dev/h1_negctl.py`           | **8/8 成立**（6 注入面 + 基线 + 还原复绿）                                                                                                                             |
| 回归 10 条                         | `static_check` · `u7` **107/107** · `b12` **193/193** · `h1` 55/55 · `h3` 26/26 · `h4` 55/55 · `h5` 39/39 · `h7` 46/46 · `fsx_layout` · `pAfix_batch_e3a` |

- A 段**真解析 HTML 层级**，且含两个**全局守恒量**：`.subh` 总数 == 5（位置区 1 + 本区 4）、  
  侧栏 select 合计 == 7。判据 `A7`/`B3` 断的是「**子标题 → 紧随其后第一个带 id 的元素**」  
  这条**文档序邻接**，不是「同分区即算绑定」—— 后者会让「子标题挂错控件」永远看不出来。
- B 段含**子标题真可见与顺序 / 真 `nextElementSibling` 邻接 / 真点标题折叠（4 子标题 +  
  `#wfNav` + 三下全隐藏）/ 真 `localStorage` / 刷新后旧键兼容 / 5 视口几何**。
- 负控 N3（子标题文案互换）的注入必须**借中间占位符** —— 直接「模型→尺寸」再「尺寸→模型」  
  会互相抵消（第二次命中的正是第一次刚写出来的那行）⇒ 注入变静默 no-op。已写进注释。

**登记**：`GATES` 78 → **79 门**（H1 约 60 s 属慢门，**不进** `ALWAYS_QUICK`，后者仍 35）；  
`AFFECT_RULES` 挂 4 个改动面（`index.html` · `app.js` · `extras.js` · `css/*.css`）。

### 五、顺带修复：`u7_check` 污染用户数据目录（A5 清单第 6 条）

H1 的 10 条回归跑完做收尾核验时，实测发现 **`prompt_index.json` 被覆盖成 12 条 TEMP 索引**  
（`root=%TEMP%\cmv_u7_*`）—— 真凶是 `u7_check`：它用 `--root <TEMP素材>` 起了服务，  
但**没隔离 `DATA_DIR`**，于是 server 把索引写进了 `%LOCALAPPDATA%\ComfyMediaViewer\`。

- **修复**：按 A5 记录的正确写法加隔离 —— `--app-dir <临时>` + 在该目录写  
  `portable.flag`（`{"dir": <临时>/data}`）。⚠️ 关键：**只传 `--app-dir` 无效**，  
  `_resolve_data_dir()` 仅在程序目录存在 `portable.flag` 时才用程序目录。
- **恢复**：真实索引从 `prompt_index.json.bak-negctl-20261006b` 恢复  
  （20,406,485 B · `root=<ComfyUI>/output` · 9742 条）。
- **验证**：修复后复跑 `u7_check` 仍 **107/107**，且跑完回看真实数据目录 ——  
  `favorites.json` 仍 `{}`、`prompt_index.json` **mtime 未被触碰** ⇒ 隔离真生效。
- **顺带实测**：全库扫描「起了 server 但无隔离」的门禁 = **19 条**（非早前粗估的 ~120 条），  
  已登记进未完成清单 A5 待办。

> **口径订正**：方案 §4.3 表 H1 行的「7 → 6」、以及其下方结构对照图（把「格式」画作并入后消失）  
> 与 H1 的文字清单互相矛盾 —— 已按用户拍板订正为 **7 → 7**，并在方案文档注明。

## 未发版 · 优化 · 批次 H-H7 · 顶栏计数改为「筛选后 / 总数」唯一表达（**源码已落地，待随下一版打包**）

> 用户在 H5 收尾后说「可以」⇒ 开 **H7** —— 方案文档「批次 H」里的第三项（低风险 · 加信息）。

### 一、`#count` 补上分母，并锁住底栏不再重复

`frontend/js/filters.js` · `applyFilter()` **一处改动**：

```js
const totalN = favMode ? S.items.filter(it=>it.fav).length
             : (libMode==="recent"||libMode==="marked") ? S.items.length
             : src.filter(it=>it.type!=="dir").length;
const cntDen = (totalN>seqN) ? ` / ${totalN}` : "";
```

- **有筛选** ⇒ `12 / 18 项`（知道自己在多少张里筛出了多少张）；**无筛选** ⇒ 仍只写 `18 项`。
- **分母与分子同源**：取**当前数据源**未加任何筛选时的条目数；收藏 / 最近 / 已标记三个  
  跨目录视图取**该视图的全集**，不是整个 `S.items`（否则收藏视图会写成「2 / 9687 项」）。
- **搜索 / 时间轴两条路径明确不加**：前者走 `/api/search`（范围含子目录）、后者 `seqN`  
  含日期组头行 —— 分子口径都不同源，硬配分母反而误导。展开文件夹分支保持「N 个文件夹」。
- **底栏那一半是「早前已完成」**：`renderPager()` 里那个重复总数（`#botTotal`）此前批次已删，  
  本轮加静态判据（`renderPager` 内不出现「项」）锁住不让它长回来。

> 左栏「位置」根项的 `根目录 · N 项` 是**全库递归**口径（`nav_stats()`），与顶栏的  
> **当前层**口径不同源，不算重复；且那是 V30 有意加的，故不动。

### 二、门禁与负控

| 项                                  | 结果                                                                                                                                                                                                                                                            |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 新增 `tests/h7_count_denom_check.py` | **46/46**（A 段 15 项纯静态 + B 段 31 项 CDP 真交互 / 5 视口）                                                                                                                                                                                                              |
| 负控 `dev/h7_negctl.py`              | **8/8 成立**（6 个注入面首轮即中，含还原复绿）                                                                                                                                                                                                                                  |
| 回归 12 条                            | `v4_batchG2` **87/0** · `pAfix_e3a` **40/0** · `pAfix_e3b` **66/0** · `pAfix_e5` **120/0** · `folder_page` **18/0** · `timeline` **136/136** · `tl_jump` 8/8 · `v4_batch3` **57/0** · `b12` **193/193** · `static_check` 正常 · `h3` **26/26** · `h5` **39/39** |

`v281_merge_check` P0-1c 假红已修（H7 文案变更引起的取值腐化：它用 `(\d+)\s*项` 读 `#count`，  
新文案下会命中**分母**；已改为只吃分子）；P0-1f 是在案既有项，与 H7 无关。

### 三、顺手修掉一个「门禁污染用户数据」的系统性问题

B 段首轮发现收藏视图条目数不对（期望 3 实测 6）—— 排查后确认**不是实现问题**，  
而是**门禁在污染用户真实数据**：收藏表 / 设置 / 缩略图 / **提示词索引**都挂在 `DATA_DIR` 上，  
而 `--no-remember` **只管「常用目录」**。实测被污染：`favorites.json` 共 12 条（4 轮累计）·  
`prompt_index.json` 25 条（索引 `map` 被整表覆盖）。

**修法（含一次自我纠错，值得记）**

> ❌ **第一版修法是错的**：只给服务传 `--app-dir <临时目录>` —— **什么也没隔离**。  
> `_resolve_data_dir()` 仅在 **`portable.flag` 存在**时才用程序目录，否则一律  
> `%LOCALAPPDATA%\ComfyMediaViewer`。  
> 更麻烦的是当时**误以为已修**：那一次跑之前刚好手工清空过收藏表，B6a 碰巧通过  
> ⇒ **假绿**；下一轮又读到 6 条才露馅。

正确写法（`dev/_datadir_isolation_probe.py` 实测取证）：

| 写法                                         | `/api/sysinfo` 的 `data_dir`                   | 结论       |
| ------------------------------------------ | --------------------------------------------- | -------- |
| 只传 `--app-dir`                             | `C:\Users\...\AppData\Local\ComfyMediaViewer` | 仍是真实目录 ✗ |
| `--app-dir` + `portable.flag{"dir": <临时>}` | `<临时>\data`                                   | 落到沙箱 ✓   |

已按后者修好 3 条门禁（`h7` / `h3` / `h5`）。**验证方式**：跑完门禁后回看真实数据目录 ——  
`favorites.json` 仍为 `{}`、`prompt_index.json` 不存在 ⇒ 隔离确实生效  
（只看门禁自己绿没用，那可能是假绿）。

**污染已清理**：`favorites.json` 复位 `{}`（累计 12 条）、`prompt_index.json` 删除，  
备份为 `.bak-negctl-20261006` / `.bak-negctl-20261006b`。

> ⚠️ **清理时又踩一个坑**：第二次清理时 `prompt_index.json` 已经是 **19.5 MB**，  
> 其 `root` 是 `<ComfyUI>/output`、`map` **9742 条** —— 这**不是污染**，  
> 而是 `v281_merge_check` / `b12_check` **跑真实库门禁时正常重建**的**用户有效索引**  
> （这两条门禁本来就用真实库）。被按「一律删除」处理 ⇒ 误删，**已从备份恢复**。  
> 教训：**清理前先读 `root` 判断归属**，指向 `%TEMP%\cmv_*` 的才是污染。

> ⚠️ 全项目还有约 120 条门禁起服务时未隔离 `DATA_DIR`（相当一部分用临时素材），  
> 已记入「未完成清单」A5，按需分批收口（批量改需全量回归验证）。

> 归档：`_artifacts/reports/batchH_20261006/`（H7 件在 `h7/` 子目录 + `regress/` 回归原始输出）。

## 未发版 · 优化 · 批次 H-H5 · 顶栏「工具▾」拆除，查重 / 出图统计归位设置面板（**源码已落地，待随下一版打包**）

> 用户在 H3 落地后说「可以」⇒ 开 **H5** —— 方案文档「批次 H」里的第二项（低风险 · 换门）。

### 一、拆掉顶栏「工具▾」，两个低频入口进设置面板「数据」页

顶栏原先有个 `#btnMore`（⋯）下拉触发器，菜单里**只有两项**：查重 / 出图统计。  
两项都是**要跑一遍全库扫描的低频操作** —— 为它们在顶栏常驻一个下拉触发器不划算。

| 项                 | 内容                                                                                                                                                                                                                                                                                                                                                                    |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 改动（4 个文件）         | ① `frontend/index.html`：删 `#btnMore`；`#pageData` 新增「分析工具」区（`#setDupes` / `#setStats` 两个带图标按钮）；隐藏宿主 `#moreBox` **保留**<br />② `frontend/js/batch.js`：删 `$("#btnMore").onclick` 菜单块（原 `popupMenu` 两项）<br />③ `frontend/js/settings.js`：图标映射撤 `#btnMore .ic`、增 `#setDupes` / `#setStats .ic`；`setupSettingsPanel` 内加转发绑定<br />④ `frontend/css/settings.css`：新增 `.set-icb` |
| **实现取「转发」而非「搬家」** | 两项的**真正实现**（`bigDialog` 逻辑）仍绑在隐藏宿主 `#btnDupes` / `#btnStats`（`js/extras.js`）上，设置页按钮只转发一次 click ⇒ **业务逻辑零改动**，`extras.js` 一行未动                                                                                                                                                                                                                                         |
| ⚠️ 转发必须「先关抽屉」     | 两项都会开全屏 `bigDialog`；抽屉若还盖着就是**两层浮层叠着**（`#setMask` 与 `.bigMask` 同为 `--z-mask`），Esc 归属也含糊。绑定写作 `b.onclick=()=>{ close(); h.click(); }`                                                                                                                                                                                                                                  |
| CSS 隔离            | `display:inline-flex` 只写进 `.set-icb`，**不能**写进通用的 `.set-btns button` —— 否则「维护」区四个纯文字按钮的文字会从居中变左对齐                                                                                                                                                                                                                                                                      |
| 收益                | 顶栏 `.tbtn` **6 → 5**（实测口径；方案初稿写的「8 → 7」偏高 —— 把 `#crumbs` / `#qbox` / `#count` 也算进去了，已订正）                                                                                                                                                                                                                                                                              |

### 二、门禁与负控

| 项                               | 结果                                                                                                                                                                                                     |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 新增 `tests/h5_toolmenu_check.py` | **39/39** —— A 段 12 项纯静态（真解析 id 集合 / 祖先链 + **代码模式** `$("#btnMore")` 而非裸 id 子串）；B 段 27 项 CDP 真点击 + 5 视口                                                                                                 |
| 负控 `dev/h5_negctl.py`           | **7/7 成立** —— N1 加回 `#btnMore` ⇒ A1/A5 红；N2 去掉「先关抽屉」⇒ A8b 红；N3 删 `#setDupes` ⇒ A2/A3 红；N4 改宿主 id ⇒ A4 红；N5 改 `extras.js` 绑定 id ⇒ A9a 红；**还原后复绿**                                                       |
| 同步改锚点（3 个门禁）                    | `b12_check` 顶栏按钮数 6→5 + 「工具菜单只剩两项」块改写为「设置页入口走得通」；`v4_batch3_check` F 段从 `#catMenu` 改到设置页按钮（**图标语义不变** dupe / chart）；`cdp_multi_viewport.py` 的 `R('#btnMore')` → `R('#btnSettings')`                    |
| 登记                              | `GATES` 加 `h5_toolmenu_check`（约 17 s，慢门，不进 `ALWAYS_QUICK`）；`AFFECT_RULES` 挂 4 个改动面（index.html / settings.js / batch.js / `css/*.css`）                                                                  |
| 回归（按项目纪律只跑相关门禁 7 条）             | `b12_check` **193/193** · `u7_check` **107/107** · `v4_batch3_check` **57 通过 / 0 失败** · `f26_check` **69/69** · `shell_setpanel_check` **15/15** · `refresh_btn_check` **38/38** · `static_check` 正常完成 |

> **静态判据为什么不能用裸 id 子串**：本批自己就往 `index.html` 与 `batch.js` 写了  
> 「别在这里重新加回 `#btnMore`」的注释 —— 子串判据会被**自家注释**假命中。  
> 所以 A1 走真解析的 id 集合、A6 走 `$("#btnMore")` 代码模式。

### 三、首轮 3 项红全部隔离定性 —— 无一属于 H5 的功能回归

| 红项                                             | 定性                                                                            | 处理                                      |
| ---------------------------------------------- | ----------------------------------------------------------------------------- | --------------------------------------- |
| `v4_batch3` F 段「工具菜单 查重 = dupe」/「出图统计 = chart」 | **H5 有意变更引起的锚点腐化**（该段点 `#btnMore` 弹菜单后读 `#catMenu .cmi` 的图标，菜单已拆 ⇒ 取到 `None`） | 判据改到设置页按钮（图标语义不变），复跑绿                   |
| `b12` B 段「页签数量为 4」实测 5                         | **既有腐化，与 H5 无关**（设置面板后来加了「内容」NSFW 页签）                                         | 改为**按 `index.html` 真值动态取期望**（今后加页签不再腐化） |

> 本会话第三次撞上「锚点腐化」（前两次：`u7_check` G 段的 `--tx3` 色值自 V19 起误红半个多月；  
> 本次 `v4_batch3` 与 `b12`）。共同教训：**硬编码期望值型判据迟早腐化** ——  
> 能改成「真值同源」或「语义判据」的都要改。

> 归档：`_artifacts/reports/batchH_20261006/`（H5 件在 `h5/` 子目录，回归原始输出在 `regress/`）。

## 未发版 · 优化 · 批次 H-H3 · 收藏分类状态载体归位（**源码已落地，待随下一版打包**）

> 用户令「**H6 不要动，还是保持三个按钮，先开 H3**」。H6（NSFW 三态收口为单按钮胶囊）**撤回不做**；  
> 本批只做 H3 —— 方案文档「批次 H」里的第一项（低风险 · 纯搬家）。

### 一、H3 · `#favcat` 搬回「收藏」分区

「收藏分类」在界面上**只有一个入口** —— 左栏「收藏」分区的 `#favNav` 分类列表；  
另有一个**始终 `display:none`** 的 `<select id="favcat">` 作状态载体，承载当前选中的分类名，  
供 `loadFavView` / `applyFilter` / `buildFavNav` / `syncFavNavSel` 读取。  
它原先躺在 `#filtSec`（「筛选」分区）里 —— 与收藏毫无关系的位置。

| 项     | 内容                                                                                               |
| ----- | ------------------------------------------------------------------------------------------------ |
| 改动    | `frontend/index.html`：该 `<select>` 由 `#filtSec` 的 `.lbox` 移至 `#favSec`，与 `#favNav` 同处（**直接子节点**） |
| 零行为变化 | id 不变 ⇒ 5 处引用全部零改动；仍 `display:none` ⇒ 界面入口不增加（`#favNav` 仍是唯一入口）                                  |
| 收益    | 「收藏分类」的状态与入口同处一区；**并为 H4「筛选分区瘦身」扫清障碍**（否则删分区会带走一个仍在用的状态节点）                                       |

### 二、顺带修复：「进了收藏夹视图，左栏高亮闪一下就没」

- **症状**：点「收藏」分区任一分类进收藏夹视图，那一项的高亮约几百毫秒后消失。
- **根因**：`buildFavNav()` 用 `innerHTML` 整片重写 `#favNav`，会把 `.on` 抹掉；  
  而 `_lightTick`（350 ms 轮询）只要感知到 `favMode` 翻转就重建这一区。
- **取证**（`dev/_h3_probe_b2c.py`：时间线采样 + `MutationObserver`）：  
  点击后 **50 ms** `.on='*'` → **200 ms** 已被重建抹除 → 此后不再恢复。
- **修法**：`buildFavNav()` 末尾补 `syncFavNavSel()`，让**所有**重建路径都自带正确高亮（1 行）。
- 属**既有缺陷**，与 H3 无关；因与 H3 同域（收藏分区）故一并收口。

### 三、门禁与负控

| 项                                  | 结果                                                                                                                 |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| 新增 `tests/h3_favcat_home_check.py` | **26/26** —— A 段 8 项纯静态（`html.parser` **真解析 DOM 层级**，`--quick` 秒级）；B 段 18 项 CDP 真 DOM / 真交互 / 多视口                  |
| 负控 `dev/h3_negctl.py`              | **4/4 成立** —— N1 搬回 `#filtSec` ⇒ A2/A3/A4/A6 红；N2 去掉 `display:none` ⇒ A5 红；**还原后复绿**                               |
| 回归（按项目纪律只跑相关门禁）                    | `u7_check` **107/107** · `v4_batch3_check` **57 通过/0 失败** · `v4_batch1_check` **87 通过/0 失败** · `static_check` 正常完成 |

> **B2c 是刻意设计的「稳态断言」**（等待跨越 350 ms 重建 tick 再采样）。首轮实现只在点击后  
> 同步采样，会放过上面那个既有 bug —— 门禁的「等异步内容一律轮询、不用固定 sleep」纪律再添一例。

### 四、顺手修掉一个「门禁锚点腐化」（已红半个多月无人知）

`tests/u7_check.py` 的 G 段原断言「亮色 `--tx3` == `#767E8E`」，那是 V2.9.2 的口径。  
**V19（2026-09-18）为达 WCAG AA 有意把它压深为 `#646C7A`**（白底 4.08:1 → 5.29:1，  
见 `tokens.css` 亮色块注释），但 u7 的期望值没跟着更新 ⇒ **自 9-18 起一直误报红**；  
而 `u7_check` **从未登记进 `GATES`**，于是长期无人发现。

两条修法，从根上防再犯：

1. 该判据由**硬编码色值**升级为**对比度语义判据**（`--tx3` 落在 `--panel` 底色上 ≥ 4.5:1），  
   色值随设计怎么调都不会再腐化；另加一条「亮色 / 深色各自定义（不共用同一个值）」。
2. **补登** `u7_check` 进 `GATES`，并在 `AFFECT_RULES` 里挂到 `frontend/index.html` 与  
   `frontend/js/settings.js` 两个改动面。

### 五、H6 撤回（不做）

用户 2026-10-06 拍板：工具条 NSFW **保持三个按钮不动**。理由：三态各自的可见性本身就是它的价值 ——  
一眼看清当前停在「隐藏 / 模糊 / 显示」、以及引擎不可用时是缺库还是缺模型；  
收成单按钮胶囊等于把状态藏进一次点击之后。方案文档 §4.1 已同步标注，  
U3 由「真重复」改为「**保留重复**（有意为之）」。

> 归档：`_artifacts/reports/batchH_20261006/`（README + 门禁/负控/探针原始输出 + `regress/`）

## 未发版 · 修复 · 正向提示词读成「别的图」（KJNodes `string` 字段 + 显示节点缓存）（**源码已落地**）

> 用户反馈：两张 Krea2 图（`Krea2-20260930101031` / `Krea2-20260930100648`）读出的正向提示词  
> **完全相同**，且**都不是这两张图的**。两张图一张是镜面地球、一张是枯树城堡，提示词却是  
> 一段「破败楼梯间 + 水手服女学生 + 鬼面」的正文。

### 一、根因（两个缺陷叠加）

条件链路的真实形状（`KSampler.positive` 侧）：

```
569 CLIPTextEncode.text ──连线──> 560 TE_text_display.text   ← 显示缓存（上一张图的残留，两图相同）
                                     └ input_text ──连线──> 566 JoinStrings
                                                              ├ string1 ← 556 TriggerWord Toggle
                                                              └ string2 ← 561 StringConstantMultiline.string  ← 真原文
```

- **缺陷 1（主因）**：候选字段只给「类名含 `string`/`primitive`」的节点补了 **`value`**，  
  而 KJNodes 的 `StringConstantMultiline`（`ComfyUI-KJNodes/nodes/nodes.py:91`）提示词字段**就叫 `string`**  
  ⇒ 读不到真原文。
- **缺陷 2（放大器）**：首轮收不到任何文本时，`collect_texts` 会**回退 `cache_ok=True`** 重走一遍，  
  把「显示类节点跳过缓存」的规则**关掉** ⇒ 于是收集 `TE_text_display` 的 **widget 缓存**。  
  该缓存是运行时写回的上一次显示值，所以两张图**读到同一份、且是别的图的**提示词。

### 二、修法（`server.py` 两处候选字段）

1. `collect_texts.visit()` 的候选字段：`cand = keys + ("value",)` → `cand = keys + ("value", "string")`。  
   `string` 排在标准字段**之后**，且仍受「类名含 string/primitive」的守卫限制 —— 不会抢 `text`/`prompt`。
2. 追加触发词分支（2026-10-06，用户要求带上）：
   ```python
   if "triggerword" in ct:
       cand = cand + ("orinalMessage",)      # LoraManager TriggerWord Toggle
   ```
   字段名就是 **`orinalMessage`**（原生拼写，少一个 g），值与前端 active 词表一致。  
   该节点常经 `JoinStrings` 拼在正文**之前**，同属正向提示词。

### 三、验证

| 项                                          | 结果                                                                                                                                                                                                                                                                             |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 门禁 `tests/prompt_stringfield_check.py`（新建） | **31 PASS / 0 FAIL**（A 静态 / B 构造 / C 样图 / D 逐字 / E 通用性）                                                                                                                                                                                                                        |
| 负控 `dev/stringfield_negctl.py`（新建）         | **N1 去 string · N2 删显示缓存跳过 · N3 去触发词 —— 三类退化均翻红** + 还原字节一致 + 复绿 31/0                                                                                                                                                                                                           |
| 隔离单变量（全库 9683 张，positive 对比）               | **相同 9683 · 收益 0 · 丢失 0 · 改写 0**（零副作用）                                                                                                                                                                                                                                         |
| 样图实测                                       | `…100648` → 触发词 + `Melancholic painting style…ancient black tree…Gothic cathedral…`（1010 字，对上枯树城堡）· `…101031` → 触发词 + `Cinematic surreal fantasy scene…mirrorlike surface…planet Earth`（3462 字，对上镜面地球）· **两图不同** · 且 `parsed.positive` 与「触发词 + `\n` + 节点 `561.string`」**逐字相等** |
| 提示词门禁回归                                    | `stringfield` 31/0 · `textn` **32/0** · `fix` 9/0 · `copy_prompt` 25/0 · `tip_step1` 56/0                                                                                                                                                                                      |

**顺带修好 2 个既存门禁缺陷**（均与本次功能改动无关）：

- `tests/prompt_textn_check.py` 的 `load_mod` 漏了 `sys.path.insert` ⇒ `import nsfw` 崩，  
  **该门禁从未真正跑起来过**；修后 32 项全跑且全绿。
- 同文件静态断言写死旧写法 `cand = keys + ("value",)` ⇒ 被本次合法扩展打红；  
  改成语义判据（取那一行，判 `value`/`string` 都在），避免下次扩展再假红。

### 四、追加：带上 LoRA 触发词（2026-10-06 已落地）

原先列为「待定取舍 ①」，用户拍板**带上**。取证与影响面：

- **字段取证**：`orinalMessage` 在**全库 9683 张里只被 `TriggerWord Toggle (LoraManager)` 一类节点持有**  
  （1042 处）⇒ 白名单守卫式加它**零误伤**；两张样图里 4 个触发词**全部 `active=True`**，  
  与 `orinalMessage` 拼回结果**完全一致**，故取该字段就是精确值。
- **本机影响面 = 0**：那 1042 张图的触发词节点**挂在画布上但未接进提示词链路**  
  （`KSampler.positive` 直接指向 `CLIPTextEncode` 的字面量 `text`，无任何下游引用 556）  
  ⇒ 全库对比**相同 9683 · 改写 0**。触发词真正接进链路的形态**只有归档的两张样图**，  
  故门禁靠 **B 段内存构造用例**（`mk_obj`）+ **E 段反例**（非 TriggerWord 节点上的同名  
  `orinalMessage` 不得被收）兜住。
- **修复后输出**：`parsed.positive` = 触发词 + `\n` + 正文（`…100648` 1062 字 = 51 + 1010 · `…101031` 3514 字 = 51 + 3462）。

### 五、仍未纳入：显示缓存回退（用户 2026-10-06 决定「暂时不改」）

若把「显示类节点有上游时一律不收缓存」做成硬规则，本机会有 **5 张** `Krea2-2ST-*` 的 positive 变空  
—— 而它们现在显示的其实是 **JSON 串**（`{"aspect_ratio":"3:4","high_level_description":…}`），本就不是提示词。  
即「显示错内容」vs「什么都不显示」，维持现状。

## 未发版 · 批次 E-P5 · 静态资源条件请求（缓存命中 98.9%）（**源码已落地，待随下一版打包**）

> 承接 `doc/全面梳理-UI与性能-20261006.md` §8.5.1 与专项评估 `doc/批次E评估-缓存三项-20261006.md`。  
> 评估曾把 P5 列为「中高风险」，**评估报告推翻该判断**：`cache_stale_check.py` 断的是 `/api/file`  
> **媒体**响应，与静态资源分支不碰面，且 `_send_file` 早有同款条件请求逻辑可照抄 ⇒ 下调为低风险。已落地。

### 一、改了什么（`server.py`，1 处调用点 + 1 个新方法）

- 静态资源分支（`/css/` `/js/` `/assets/` `/bridge/`）由内联 `no-store` 改为委派 `self._static(path)`；
- 新增 `_static()`：`Cache-Control: no-cache` + `ETag`（`mtime_ns`-`size`）+ `Last-Modified`，  
  命中 `If-None-Match` / `If-Modified-Since` 回 **304**，并**显式发 `Content-Length: 0`**（否则 keep-alive 下客户端会等 body 挂死）。

### 二、为什么不用 `max-age`（关键取舍）

静态资源**文件名不带内容 hash**（`app.js` 而非 `app.a1b2c3.js`）。  
若用 `max-age`，换版本后浏览器在有效期内**不会回源**，用户会拿着旧 JS/CSS 跑新后端 —— 比性能问题严重得多。  
故只用 `no-cache`（语义 = **每次复用前必须回源校验**），靠 304 省掉 body 传输。

### 三、实测收益（CDP 真机取证）

| 轮次        | 静态资源传输字节      |
| --------- | ------------- |
| 冷缓存（首轮导航） | **714,485 B** |
| 热缓存（次轮导航） | **7,723 B**   |
| 降幅        | **98.9%**     |

交叉验证：`/js/app.js` 二次请求回 **304 + 0 字节**。

### 四、验证与回归

- **批次门禁** `tests/static_cache_check.py` **35 PASS / 0 FAIL**：逐前缀（css/js/bridge）形态 +  
  A4a-d 「内容改了必回 200 + 新内容」（反证不被 304 蒙混）+ A6 ⭐「仅 mtime 变 ⇒ ETag 必变」+  
  B1 页面仍 `no-store` + B2 媒体响应未误伤。
- **负控** `tests/_negctl_staticcache_e1.py`：**N1**（改回 `no-store`）/ **N2**（改 `max-age=31536000`）  
  **双红**，还原放 `finally` 且还原后单独复跑门禁确认复绿。
- **真机取证** `tests/cdp_verify_p5_cache_20261006.py` **6 PASS / 0 FAIL**（抓 `performance.getEntriesByType('resource')` 两轮导航传输字节）。
- **回归 10 项**：7 项直接绿；另 3 项经隔离复跑定性为**与 P5 无关**，并**顺带修好 2 个预存在的门禁缺陷**：

| 项             | 定性                                                                                    | 处置与修复后                                                              |
| ------------- | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `v4_batch3`   | **假 FAIL**：目录选择器盘符/目录树是异步渲染，门禁固定 `settle(1.5)` 拍快照，负载高时拍到空                            | 补 `wait_until` 轮询等就绪 ⇒ **57/0 PASS**                                |
| `cache_stale` | **门禁自身 bug（预存在）**：`import ws_client` 早于 `sys.path.insert` ⇒ 崩溃，后半段 A3/A4/A5 **从未执行过** | `sys.path` 提到 import 前 ⇒ **9/0**（A3/A4/A5 首次真跑且全绿）                  |
| `pAfix_e15`   | **门禁锚点腐化（预存在）**：锚的是 2026-09-28 已**有意移除**的旧「卡片流」（`cardDrift`/`#bootFlow .card`）        | A12 锚改 `coreIn`、B3 改数 `#bootField .pt`（实量 56）⇒ **24/0**；负控 N12 同步改锚 |

> 三项定性详情：`_artifacts/reports/batchE_20261006/regress/_TRIAGE.md`

## 未发版 · 体验批次 B+D · 图标收官 + 维护债清账（**源码已落地，待随下一版打包**）

> 承接 `doc/全面梳理-UI与性能-20261006.md`。批次 A（UI 收边）+ C（性能止血）已于同日先行落地，  
> 本批做剩下的 B（图标收官）与 D（维护债清账）。**两个批次一次做完再统一验**（用户指定节奏）。

### 一、图标收官（用户可见）：站点里最后 7 处「非图标手段」全部收口

此前站点里有几处仍用**字符 / emoji / CSS 手绘**当图标 —— 它们在不同 Windows 字体下渲染差异明显  
（`⏳` `👉` 尤其），且是全站唯一不走图标体系的地方：

| 位置                | 原状                         | 改为                             |
| ----------------- | -------------------------- | ------------------------------ |
| 列表表头右键菜单·列显隐      | 列名前缀 `✓ `                  | `check` 图标                     |
| 底栏分页条             | 左右箭头用 `‹` `›` 两个字符         | `chevronLeft` / `chevronRight` |
| 出图统计弹窗·构建中提示      | `⏳ 索引仍在构建…`                | `clock` 图标                     |
| 桥接脚本安装完成弹窗        | `👉 现在请完全关闭 ComfyUI…`      | `warn` 图标                      |
| 顶栏搜索框左侧放大镜        | **两个 CSS 伪元素手绘**（圆 + 矩形手柄） | `search` 图标                    |
| 大图页「复制 prompt」成功后 | 按钮尾挂一个字符勾 ` ✓`             | 按钮图标槽切成 `check`（900ms 还原）      |
| 面包屑「返回目录」         | `‹ 返回目录`                   | `arrowUpLeft` 图标               |

**顺带删掉 1 枚死图标**：`ICO` 里 `heart` 全前端（含 CSS / 桌面壳页）零引用，  
且「收藏」语义已由 `star` / `starFill` 承担 ⇒ 删除（`ICO` 63 → 62）。

> 注意：原先流传的「28 枚零调用」是**统计口径偏差**（漏掉了静态槽位表与动态 `ico(变量)` 调用点），  
> 真零调用只有这一枚。详见梳理报告 §8.1。

新增一个通用小件 `.ico-in`（行内文字里的图标槽）：`.iico` 全局是 `display:block`，  
直接塞进一段文字里会断行，本类用 `inline-flex` 包一层、尺寸取 `1em` ⇒ 随所在文字字号自动缩放。

**两处刻意保留**（放不下 svg，非疏漏）：下拉框 `<option>` 里的 `★ 收藏`、搜索语法里的 `★`。

### 二、维护债清账（观感不变）

| 项                           | 处置                                                                                  |
| --------------------------- | ----------------------------------------------------------------------------------- |
| 压图层 8 处裸 `rgba(10,12,16,α)` | 新增基准色令牌 `--ovl-rgb`，一处改、全局生效（α 深浅按各控件权重就地保留）                                        |
| 时间轴 / NSFW 眼睛的**不跟随字号**的偏置  | 原来 `calc(var(--sp-1) - 3px)` / `+ 2px` 写死像素 —— **字号放大到 150% 时遮挡会错位**，改为令牌并跟 `--fsx` |
| 视频条音量条 / 桌面壳品牌方块            | 写死 72px / 18px ⇒ 跟 `--fsx`                                                          |
| 第 5 档字距                     | 新增 `--ls-caps`（原只有两档 `.4` / `.6`）                                                   |
| 第 5 档时长                     | `.16s` 归并进 `--dur-fast`；旋转 `.9s` / 脉冲 `.7s` 补为 `--dur-spin` / `--dur-pulse`         |

### 三、补 4 条性能门禁（`tests/perf_budget_check.py`）

这几类改动「小库测不出来、7,000+ 张才暴露」，此前没有任何门禁拦得住：

- **单次渲染卡数上限**（`BATCH ≤ 100` —— 被人改成 10000 不会有人发现）
- **常驻定时器数量与清理守卫**（再加一个 `setInterval` 不会被发现）
- **热路径静态守卫**（`applyOff` 的视图短路 / 增量贴批被改回全量不会翻红）
- **热路径节点访问量实测**（node 真跑 `applyOff` 并计数 `querySelectorAll`：  
  网格视图 `0` 次 / 列表视图全量 `2` 次 / 增量 2 节点 `4` 次）

### 四、验证与回归

**批次门禁**：`batchBD_check.py` **62/0** · `perf_budget_check.py` **28/0** ·  
负控 `_negctl_batchbd_n1.py` N1+N2 双红且还原后复绿 ✅

**CDP 多视口实测**（新建 `tests/cdp_verify_batchBD_20261006.py`，自起 headless Edge，  
6 视口 × 字号档，读数不靠截图）：**104 PASS / 0 FAIL / 0 SKIP**

- 搜索框放大镜：`.qico` 内为 `svg.iico[data-i=search]`，与宿主**中心误差 0.00px**，  
  旧手绘伪元素 `::before/::after` 已无内容；
- 分页箭头：切分页模式后 `.pgnav` 内为 `chevronLeft/chevronRight`，  
  按钮内居中 **dx=dy=0.00**、与页码数字同一水平线 **Δcy=0.00**、分页条不横向溢出；
- 行内图标 `.ico-in`：尺寸 = **1em**（20px→20.00 / 40px→40.00，证明**随字号缩放**而非写死像素）；
- 大图复制按钮：初始 `copy` → 点后切 `check` → 900ms 还原 `copy`；
- 卡片文本残留字符图标：6 视口 × 亮/暗 **全为 0**。
- （另记两个探针前提：默认无限瀑布流下 `#pager` 是**故意清空并隐藏**的，量分页须先切模式；  
  `#btnCopy` 仅在有正向提示词的图上显示。）

**既有门禁回归**（本批次影响面 16 项）：**全绿**。其中**连带更新 1 个门禁** ——  
`v4_batchD3_check.py` 的 B7 原本数「菜单文本里的 `✓` 字符」，本次把列菜单勾选态换成  
`icon:"check"` 的 svg 后必然翻红 ⇒ 判据改为数 `svg.iico[data-i="check"]`。

## 未发版 · V11 · 出图统计日历热力图（**源码已落地，待随下一版打包**）

> 「昨天 V11 还在待做清单里」，今日落地。出图统计面板的每日产出从**条形图**升级为  
> **月历式日历热力图**：一行一周、周一→周日横向排，最近几周往下堆，颜色深浅＝当天出图数。  
> 条形图给的是数字，看不出趋势；格子图一眼扫过去就知道哪几天高产、哪段日子停更。
>
> **排布改版（2026-09-30，用户实测反馈）**：首版是 GitHub 式「一列一周」纵排，用户指出**反直觉**——  
> 已改为月历式横排（上表「宽度策略」的横向滚动条款随之作废：横排固定 7 列，任何视口都放得下，  
> 不会再溢出）。星期标签从隔行省略（一/三/五/日）改为七个全显示。

### 一、改了什么

| 条目        | 改动                                                                                   | 文件                |
| --------- | ------------------------------------------------------------------------------------ | ----------------- |
| **热力图本体** | `heat()` 按周对齐渲染：缺的天补 lv0（不消失）、每周必须从周一起算、窗口＝最近 N 周（4~12，自动）                           | `js/extras.js`    |
| **分级**    | 五档 `lv0..lv4`，口径 `max>4 ? ceil(n*4/max) : n`（小样本直接按张数分档，避免「只有 1~2 张时全糊成一色」）          | 同上                |
| **配色走令牌** | 分级用 `color-mix(in srgb, var(--ac) N%, var(--canvas))` 派生 —— 换主题 / 换强调色自动跟上，不必回头改五处颜色 | `css/dialogs.css` |
| **每格出口**  | 全天（含停更）都挂 `data-tip`「2026-09-03 · 无产出」/「2026-09-28 · 20 张」，沿用全站唯一出口纪律                | 同上                |
| **尺寸纪律**  | 格子 `--hc:calc(13px*var(--fsx))`，大字号下跟着长（禁写死像素）                                       | 同上                |
| **宽度策略**  | 放得下不虚增滚动区；放不下（窄屏 + 大字号 + 满 12 周）走横向滚动，**绝不压扁格子**                                     | 同上                |
| **空态**    | 无每日产出数据时给 `.heatEmpty` 并解释原因（缺 mtime 的图不进时间桶，见 `server.py` ε-11 §6.4），不是一片空白         | 同上                |

### 二、两个数据坑（写之前必须知道）

- `by_day` **只含有产出的天** ⇒ 停更的日子必须补成 lv0，否则「停更」看起来像「那天根本不存在」，趋势直接失真。
- 后端 `[-30:]` 取的是**最近 30 个产出日**，不是 30 个自然日 —— 稀疏出图时参照毫无意义（可能横跨数月）。  
  所以前端窗口按**周数**算、上限 12 周，更老的天整段截掉，不把图拉成望不到头的长带。

### 三、验收

- 新 e2e 探针 `tests/stats_heatmap_check.py` **26/26**（CDP headless Edge，**mock `/api/stats` 后点 `#btnStats` 走真 UI 路径**）：  
  构造数据含停更段 ⇒ 复算出「29 格 = 28 天 + 1 个对齐 pad / 28 个 tip / lv0..lv4 = [24,2,1,0,1]」逐项对齐；  
  `color-mix` 实测算出 `rgb(59,107,224)`（品牌钢蓝，非失效色）；fsx 1→1.5 格子 13→19.5px；  
  320 视口 + fsx1.5 + 满 12 周确有滚动余量；空态三类断言。

---

## 未发版 · V47 翻案 —— 渲染提示由「依据不成立」改为「条件性有用」（**源码已落地**）

> 待做清单把 V47（`will-change` / `contain`）判为「已证伪 · 建议不做」，依据是「全站 0 处 + 桌面机 220 项实测无掉帧」。  
> **昨天 L4 的黑块实报把这条结论打了一半**：那条依据只证明了「不要全站撒」，没有证明「所有场景都不需要」。

### 一、为什么翻案

- L4（屏蔽图大图偶发黑块）证明：`filter:blur(46px*fsx)` 挂在整屏大图上会走独立 render surface，  
  在「打开时解码未完就跑 blur」与「缩放时 transform 触发重光栅化」两个窗口产出 stale surface ——  
  加 `will-change:filter,transform` 让层常驻后收敛。**这不是优化，是修渲染 bug。**
- 旧结论缺的是**对立场景的检验**：当时库里不存在「大面积 + 大 filter + 内容会变」的元素，自然测不出来。

### 二、新判据（三条同时命中才加，否则别动）

| 条件                                 | 为什么                           |
| ---------------------------------- | ----------------------------- |
| 面积大（近视口级或尺寸不可控）                    | 小元素重绘成本本就低，层提升省不下东西、白占显存      |
| 带 filter / backdrop-filter（半径越大越要） | 背景模糊要持续取样身后内容，代价是被取样面积的倍数     |
| 内容会变（解码 / 滚动 / transform / 播放）     | 静态元素一次画完就稳定，没有「surface 过期」的机会 |

按此落地两处：`#stage.nsfw-blur > img,video`（L4 必修）与 `#catMenu`（60vh + 滚动 + backdrop-filter，  
且是 `createElement/remove` 的短命元素，常驻层**零隐形成本**）。**其余 4 处小面积静态 backdrop-filter 不补。**

### 三、配套门禁（防这次翻案被做成全站撒）

- 新 `tests/render_layer_check.py` **9/9**：静态锁「全站 `will-change` 声明**恰好 2 处**且挂在已认可的两个选择器上」  
  （用剥注释后的 CSS 计数，防自己的文档骗过——与 nsfw_slim_check 的 Z1 元断言同一纪律）；  
  computed 验两处生效、非屏蔽态回到 `auto`（不白占合成层）。

### 四、教训

凡以「属性 0 处」为由判某优化项不成立时，必须同时回答「**有没有某个场景，用上它才是对的？**」——  
否则这条结论会随新场景出现而悄悄失效。已写入 `doc/待做清单-体验线V.md` §附 末。

---

## 未发版 · 启动动画优化 —— 弥散构图 / 密度 / 交接（**源码已落地，待随下一版打包**）

> 用户令「优化一下启动的动画」。壳页 `#boot` 三段式结构与设计约束不变，四处观感升级。

### 一、改了什么

| # | 项        | 旧                                      | 新                                                           |
| - | -------- | -------------------------------------- | ----------------------------------------------------------- |
| 1 | **弥散构图** | 半径写死 235~435px，1080p 只围着方块一小圈、画面下方大片留白 | 半径按视口长边 30%~~52% 自适应（clamp 240~~1000），大屏铺满、小窗不溢出            |
| 2 | **在场密度** | 可见区间 22%~58%（约 36% 时长），1.7s 帧仅 3 张卡可见  | 可见区间 15%~72%（约 57%），同卡数下密度约 +60%；2K/4K 卡片数提至 14             |
| 3 | **色相收敛** | 8 色蓝紫青混杂                               | 全系向品牌钢蓝（≈220°）收敛，保留两个青色点缀                                   |
| 4 | **交接淡入** | 遮罩淡出后 iframe 硬切出现                      | `#app-frame` 初始 opacity:0，load 后加 `.ready` 与遮罩淡出交叉（.32s）    |
| 5 | **阶段文字** | 静态「正在启动媒体服务...」                        | 省略号呼吸（`::after` + clip-path steps），失败态 / reduced-motion 自动停 |

### 二、验证

- 结构门禁 `tests/boot_anim_check.py` **41/41**（卡片数上限语义 12→14 同步）；e2e 全链路 `boot_anim_e2e_check.py` **12/12**（注入 → 真加载 → `.ready`+`.hide` → `.gone` / 失败态遮罩保持）。
- 出图对比：1.7s 帧可见卡 3→9 张，3s 帧 9→11 张且四面到角；`_artifacts/shots/boot_anim_sheet.png`。

### 三、注意

- 壳页改动**需重编 Rust 才进桌面版**（编译期嵌入）；本批按纪律只落源码，随下次发版生效。

---

## 未发版 · L4 修复 —— 屏蔽图大图偶发黑色色块遮蔽模糊区（**源码已落地，待随下一版打包**）

> 用户实报：屏蔽的图进入大图模式后，**偶发**出现黑色色块遮蔽模糊区，主要在左上角；  
> 切走软件再切回来黑块就消失。偶发 + 切窗自愈 = GPU 合成问题特征，不是 CSS 写错。

### 一、根因

- 大图屏蔽的实现是 `#stage.nsfw-blur > img{filter:blur(calc(46px*var(--fsx)))}`（nsfw.css）——  
  **46px 起、无封顶**（fsx=1.5 时 69px）的大半径 blur 挂在可能数千万像素的大图上，  
  Chromium/WebView2 会让带 filter 的元素走**独立 render surface**（GPU 中间纹理）。
- 两个 stale-surface 触发窗：  
  ① **打开时**：viewer.js 里 `decoding="async"` + src 同帧挂 blur —— blur pass 可能跑在解码完成前，  
  空纹理输出被标记「已就绪」不再失效 → 黑块驻留（GPU 光栅化从左上角开始，所以黑块多在左上角）；  
  ② **缩放/平移时**：bindZoom 改 `style.transform` 触发 filter 层重投影，tile 部分重光栅化 +  
  大半径 blur 的 downsample 链中间纹理复用，同样出 stale tile。
- **切走窗口再回来** = Chromium 全量 invalidate 重新光栅化（图像此时早已解码完）→ 消失，与实报完全吻合。

### 二、修法（`css/nsfw.css`，遮蔽强度不降）

| 条目        | 改动                                                                                                                                                                  |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **半径封顶**  | `blur(min(calc(46px*var(--fsx)),64px))` —— 原式无封顶，GPU 开销随字号疯长；封顶后只有 fsx≥1.4 的极端字号微降，46/64px 都远超「完全不可辨认」阈值，防护不减                                                       |
| **层稳定**   | `will-change:filter,transform` —— blur 层常驻独立合成层：class 挂/摘不再重建层结构（合并/拆分正是 stale surface 高发路径）；缩放平移走合成器重投影，少触发整层重光栅化。与 bindZoom 写 `style.transform` 不冲突（声明提示 vs 内联赋值） |
| **核选项备案** | 若实机仍偶发：WebView2 `additionalBrowserArguments` 加 `--disable-gpu-compositing`（软件合成 100% 绕过，代价整体性能），不默认开，已写入 nsfw.css 注释                                                |

### 三、验收

- 静态门禁 `tests/nsfw_slim_check.py` **146/146**（新增 A13 半径封顶 + A13b will-change，正则锚定规则本体防「注释冒充代码」；遵守该门禁 Z1 元断言——断言一律用剥注释的 `css_nc`）。
- 新 computed 探针 `tests/lbnsfw_blur_gpu_check.py` **12/12**（CDP headless Edge 自起自停）：  
  默认 fsx=1 blur=46px；**fsx=1.5 时封顶 64px**（原式会 69px）；img/video 的 willChange 均含 filter+transform；  
  反证：摘掉 nsfw-blur 后 filter 回到 none。
- 偶发 GPU 问题无法本地稳定复现，本批为**结构性防御**（把两个触发窗关小）；请用户实测观察复发频率。

---

## 未发版 · L3 修复 —— 浏览器 Timer 守护化写法炸服（**源码已落地，待随下一版打包**）

> 用户实测（start_dev.bat）：启动即 `[FATAL] 未捕获异常: TypeError: Timer.__init__() got an unexpected keyword argument 'daemon'`。

### 一、根因

- ε-13（§6.6）把两处浏览器定时器写成 `threading.Timer(…, daemon=True)`——但 **`Timer` 构造器签名是 `(interval, function, args=None, kwargs=None)`，从不接受 `daemon` 关键字**（`threading.Thread` 收，`Timer` 不收），任何 Python 版本都必炸。
- 炸点两处：`server.py` 主启动开浏览器（原 7788，无 `--no-browser` 即触发）+ 托盘/激活唤起浏览器（原 6107）。
- **为什么发版门禁没抓到**：e2e 起服全带 `--no-browser`，主启动炸点不执行；且 ε-13 门禁 A15 的断言**就是按这个 bug 写法写的**（要求源码里存在 `Timer(…, daemon=True)` 字符串），把 bug 锁进了门禁。
- **影响面**：V2.12.7 网页版 exe 双击启动必炸；桌面版后端因壳带 `--no-browser` 启动无恙，但托盘激活路径同样带伤。

### 二、修法

| 位置                             | 改动                                                  |
| ------------------------------ | --------------------------------------------------- |
| `server.py` ×2                 | `Timer` 改为构造后 `_t.daemon = True` 属性赋值（语义不变，仍是守护定时器） |
| `tests/pAfix_e13_check.py` A15 | 断言反转为「两处 Timer 均属性式 + 旧 kwarg 写法绝迹」，并把炸服原因写进断言描述    |

### 三、验收

- 构造级实证：venv(3.13.14) 与打包用 Python 均「kwarg 必炸 / 属性赋值 OK」（`dev/_timer_daemon_probe.py`）。
- 整服真跑（`dev/_l3_boot_probe.py`，8977 端口、patch 掉 webbrowser 免弹窗）：服务正常起、0.6s 定时器触发 `webbrowser.open`、无 FATAL。
- ε-13 门禁 `pAfix_e13_check.py` **43 / 43**（A15 语义修正后全绿）；全仓扫 Timer 无其他 `daemon=` 残留（`threading.Thread(…, daemon=True)` 10 处系合法用法，不动）。

---

## 未发版 · L1 修复 —— 大图顶栏压到桌面壳窗口按钮（**源码已落地，待随下一版打包**）

> 用户实测（截图 QQ20260927-141415.png，窗口 1082 物理宽 @125% DPI = 866 CSS px）：  
> 灯箱顶栏右端「下载 / 删除」与悬浮的「最小化 / 最大化 / 关闭」重叠。  
> 取证：`_artifacts/reports/lbover_20260927/`（重叠区间 = CSS 宽 620~约980px，断点跟随不了 `--fsx`）。

### 一、改了什么

| 条目                    | 改动                                                                                                                                                                        | 文件                   |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| **滚动兜底上移到基础规则**       | `#lb-top` 恒为横向滚动容器（`overflow-x:auto;overflow-y:hidden;flex-wrap:nowrap`），放不下即裁切 + 可滚，**绝不压进窗口按钮让位区**；滚动条隐藏（`scrollbar-width:none` + `::-webkit-scrollbar`，同 `#lbFilm` 先例） | `css/viewer.css`     |
| **responsive.css 去重** | ≤620px 的 `#lb-top` 规则撤掉 `overflow-x:auto;flex-wrap:nowrap`（兜底只此一处，防双源漂移）                                                                                                  | `css/responsive.css` |
| **滚轮横滚**              | 纵向滚轮转 `scrollLeft`（与 `#lbFilm` 同款交互）                                                                                                                                      | `js/viewer.js`       |

### 二、验收

- 新静态门禁 `tests/lbover_winctrl_check.py` **8 / 8**（兜底四件套 / webkit 滚动条隐藏 / responsive 去重 /  
  滚轮 handler / 让位规则仍在 / `.acts` 贴右语义不变 / tooltip 仍为 body 级浮层不受裁剪），已登记回归台账（62→63 门）。
- `v4_batch2_check.py` **81 / 81**（第④节断言语义同步：「放得下 ≤1px；放不下须收进横向滚动」）。
- 实机复测 `dev/lbover_probe2_20260927.py`：CSS 500~1082 全宽 `overflow-x:auto` 生效，  
  760px 截图确认右端干净裁切、让位区零遮挡；工具：`dev/lbover_probe_20260927.py`（壳页 stub + 跨源 iframe 复刻桌面壳）。

### 三、根因备忘

- `#lb-top` 子项几乎全是 `flex:none`，放不下时溢出右侧让位区；旧滚动兜底只在 ≤620px。
- **为什么以前没发现**：测试默认 100% 缩放，1082 CSS px 恰好放得下；用户 125% DPI 下同一窗口只有 866 CSS px，正落裸奔区间。验 UI 兼容时**物理分辨率 ≠ CSS 视口**，必须按 `物理 ÷ DPI` 折算。

### 四、L1-2 追加（2026-09-28，V2.12.8-test 用户实测「删除」仍与窗口按钮重叠）

- **补刀根因**：CSS 的 **overflow 裁切发生在 padding box 边缘，不是 content box** —— 上轮给 `#lb-top` 加的「`padding-right:138px` 让位 + 滚动兜底」组合里，**溢出内容会画进 padding 让位区、直到容器外缘才被裁掉**。上轮探针的 `maxCtrlR=817 > winL=728` 布局重叠是实情，但当时用 760 截图判定「视觉干净」——恰好那次控件边界没落进让位区间，**验证有漏洞**。
- **修法**：`#lb-top` 让位从 padding 改走 **`border-right:138px solid transparent`**（tags.css，in-shell 下）——border 在 padding box 之外，溢出内容裁切在 **border 内缘 = 让位边界**，视觉上绝不进窗口按钮区；背景默认画满 border box，顶栏背景条仍横跨整窗；全局 border-box 下排版与原方案一致。`#top` / `#cmpBar` 非滚动容器（overflow:visible），border 挡不住其溢出内容，维持 padding 让位。
- **验收**：L1 静态门禁 9 项全过（新增 A6b 锁 border 让位）；探针复测 padR=0 + border 生效；**760 窄视口截图实锤溢出内容裁切在让位边界、窗口按钮区零内容**，1082@125% 用户场景「删除」恰好停在窗口按钮左界。测试版 exe 已重打（PyInstaller + cargo 全链路），`v2128_desktop_check` **46/46**。
- **通用教训**：**「padding 让位 + overflow 裁切」不是防护组合**——凡「滚动容器内右侧留缓冲/让位」的需求，让位必须走 border（或外层裁切），padding 区是溢出内容的可绘制区。

---

## 未发版 · L2 修复 —— 千问 2.1 工作流负向提示词被读成正向（**源码已落地，待随下一版打包**）

> 用户实测（QW21-20260922145354_00001\_.png）：千问 2.1 工作流出图，详情面板正向 / 负向提示词内容一模一样。

### 一、根因

- 千问 2.1 用 `TextEncodeQwenImage21` **单节点双输出**：slot 0 = 正向条件、slot 1 = 负向条件，KSampler 的 positive / negative 都连到它。
- CMV 遍历条件连线时**忽略输出槽位**：两侧都进 522，且都命中它的 `prompt` 字段顺线爬到上游正文 ⇒ 负向 = 正向复制。
- 该工作流 CFG=1 本无负向（`negative_prompt` 是空字面量），正确答案是负向为空，而不是虚构一份。

### 二、修法（`server.py`）

| 条目                    | 改动                                                                                      |
| --------------------- | --------------------------------------------------------------------------------------- |
| **负向侧只认 `neg*` 专属字段** | 新增 `_neg_input_keys` 受限匹配（negative_prompt / negative / neg 等）：字面量直接读；是连线则只顺该连线回溯；没有就不虚构 |
| **堵住 `prompt` 顺线**    | 负向侧不再沿通用 `prompt` 连线取词——正是这一步把正向正文抄成了负向                                                 |
| **正向对称保护**            | 正向 `stop_keys` 追加 `neg*` 键，防止反向把负向连线读进正向                                                |
| **全空老实返回空**           | 负向无内容 → 空串，界面不渲染负向块（旧行为是复制正向）                                                           |

### 三、验收（隔离单变量对比，全库 9372 张）

- 影响面：**58 张**（全部为含 `TextEncodeQwenImage21` 的 QW21 图）。
- 正向改写 **0**（必须 0）／负向真丢失 **0**（必须 0）／负向改写 **0**；58 张虚构负向**全部纠正为空**。
- 新门禁 `tests/l2_qwen21_dual_check.py` **11 / 11**（静态 5 + 样图 4 + 内存构造 2），已登记回归台账（63→64 门）。
- 回归样图归档 `_artifacts/regress/l2_qwen21/`；对比报告 `_artifacts/reports/l2_qwen21_20260927/isolation.md`。

### 四、语义备注

负向本就存在的图（`negative_prompt` 字面量或连线）**不受影响**；只有「负向被虚构为正向复制」的图会从「错误显示」变为「不显示负向块」。

---

## 未发版 · 体验批次 G3 —— 呈现与流畅（V44 / V45 / V46 / V52 / V53 / V55｜**源码已落地，待随下一版打包**）

> 取证先行：`doc/UI美化与流畅度审查报告-2026-09-27.md`（静态扫描 + 真实库 9,311 项实机探针，  
> 把 V44 拖了 9 天的「开工前先做运行期实测」补齐 —— 高分屏发糊拿到实锤：缩略图下发 213px vs 显示需 238px×DPR）。  
> 归档：`_artifacts/reports/v4_batchG3_20260927/`。

### 一、改了什么

| 条目                       | 改动                                                                                                                                                                                                                                                      | 文件                                                       |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| **V44 缩略图按 DPR 取图** ⭐    | `thumbURL(it, dpr)` 加 `&s=` 档（2x=640，服务端缓存键本就含 size ⇒ **后端零改动**）；卡片 `<img>` 发 `srcset="…1x, …2x"`，DSF=2 运行期实测 `currentSrc` 走 640 档                                                                                                                      | `state.js` · `gallery.js`                                |
| **V45 解码与优先级**           | 卡片/大图 `<img>` 加 `decoding="async"`；一批前 6 张 `fetchpriority="high"`（`i<6` 只落首个渲染批）                                                                                                                                                                        | `gallery.js` · `viewer.js`                               |
| **V46 视频自绘控制**           | 大图 `<video>` **撤原生 `controls`**（跟不了主题与 `--fsx`）+ `playsInline`；`#vidBar` 补自绘 **进度条 + 时间（tabular-nums）+ 音量**（V35 的 `input[type=range]` 全局自绘自动生效）；静音按钮与音量滑条双向回显。⚠️ **卡片 poster 留档不做**：`/api/thumb` 走 PIL、只认 `IMAGE_EXTS`，视频首帧需 ffmpeg 截帧 ⇒ 引新依赖不值，待真实需求再议 | `viewer.js` · `extras.js` · `index.html` · `dialogs.css` |
| **V52 大图相邻预取** 🆕        | 打开/翻页 600ms 后预取左右邻居各一张（**仅图片**）；`closeLb` 清空。实测本地翻页 50~78ms，冷缓存/外接盘会放大 ⇒ 把延迟挪到用户看图的时候                                                                                                                                                                   | `viewer.js` · `nav.js`                                   |
| **V53 网格续载 fragment** 🆕 | `renderMore` 一批 BATCH=100 张从逐个 `appendChild` 改为 fragment 一次插入                                                                                                                                                                                           | `gallery.js`                                             |
| **V55 脚本 defer** 🆕      | `index.html` 13 个 `<script src>` 全部加 `defer`（保序并行下载）                                                                                                                                                                                                    | `index.html`                                             |

### 二、验收

- 新门禁 `tests/v4_batchG3_check.py` **35 / 35**（A 静态 13 + B 运行期 22：卡片属性 / 2x 实体 ≥500px /  
  视频全链路（撤 controls · playsInline · 拖 seek 跟随 · 拖音量 0.4 · 时间在走）·  
  **B4 预取进资源时间线（只认 `/api/file` 原图通道）** / **B7 DSF=2 重渲染真取 640 档** / 零异常零 err toast）。
- 负控 `dev/v4bG3_negctl.py` **5 组全部成立**（N1 2x 档失效 ⇒ B2b+B7 红 / N2 丢 decoding ⇒ B1c 红 /  
  N3 摘预取 ⇒ B4b 红 / N4 fragment 退回 ⇒ A10 红 / N5 撤 defer ⇒ A13 红），**ALL CLEAN** + 收尾复绿 35/0。
- 全量回归 `dev/auditfix_regress.py --tier full` **62 门**（GATES 登记 G3 后 61→62），结果见归档。

### 三、踩到的坑

1. **`v.playsinline=true` 是无效代码** —— 小写只是 JS 扩展属性，不是 IDL 属性；必须驼峰 `v.playsInline=true`。  
   门禁 B3c 首跑就抓出来了（`!!v.playsInline` 为 false）。
2. **B4 预取断言的假绿**：资源时间线里邻居的 `/api/thumb` 本就被网格懒加载过 ⇒ 判「预取发生」必须**只认 `/api/file` 原图通道**，否则破坏预取后断言依然为真（负控 N3 第一轮就是这么漏过去的）。

## V2.12.7（2026-09-24；**审计批次 ε-10：§6.7 剩余 6 条 + ε-11：§6.4 一致性/口径 9 条 + ε-12：§6.3 性能 4 条 + ε-13：§6.6 设置/数据目录/生命周期 13 条 + ε-14：§6.8 其他 5 条+留档 + ε-15：§6.7 次项 csp:null 收口**；**已打包发版 2026-09-25：网页版 exe + 桌面版 + 源码包 三件套**）

> 版本号 = BUG 修复（2.12.6 → 2.12.7），四处同步：`server.py APP_VERSION` / `tauri-app/src-tauri/Cargo.toml` / `tauri.conf.json` / `frontend/index.html`（×3）。  
> **版本号纪律（2026-09-24 用户指定）：审计修复批次一律不再升版号，统一记在本版本下**（ε-11 曾短暂到 2.12.8，已回退合并）。  
> 归档：`_artifacts/reports/pAfix_e10_20260924/`、`pAfix_e11_20260924/`、`pAfix_e12_20260924/`、`pAfix_e13_20260924/`、`pAfix_e14_20260924/`、`pAfix_e15_20260924/`。
>
> **ε-15（§6.7 次项 `csp: null`）后，报告 §6.1~§6.8 主体连同次项全部清零**。

### 批次 ε-10（§6.7 剩余 6 条，逐条回源码取证后坐实）

> 归档：`_artifacts/reports/pAfix_e10_20260924/`（门禁 54/0/0 · 负控 12/12 + ALL CLEAN）。

| 条   | 问题                                                                                     | 修法                                                                           |
| --- | -------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 7-3 | 模板回传：负强度 LoRA 的「名字 (-1)」整串被当文件名写进 `widgets_values[0]`（拆分正则 `[\d.]+` 不吃负号），ComfyUI 节点报错 | 正则加负号 `(-?[\d.]+)`                                                           |
| 7-4 | 模板回传：多 CLIPTextEncode 模板里，负向未按标题识别时兜底乱猜，负向提示词覆盖第二个正向节点且无报错                             | 兜底只允许双侧未识别整对猜；单侧识别出仅两个编码器才取另一个，否则不写                                          |
| 7-5 | A1111 参数解析：值内 `xx: yy`（`Lora hashes: "a: h, b: h"`）被误当新键切分，前键只剩半截 + 垃圾键                | 新键 lookahead 收紧为大写开头 `[A-Z]`                                                 |
| 7-6 | 桌面壳无单实例保护，双开起两份后端写同一份 cmv-data                                                         | `tauri-plugin-single-instance`（第一个注册）+ 后端 spawn 挪进 setup（第二实例在插件 init 即退出）   |
| 7-7 | 壳等后端「就绪」只看 TCP 可连（抢注者的服务也算），且端口全忙仍回退起始端口                                               | 就绪判定改 `GET /api/info` 验 `Server: MediaViewer/` 头（与后端自探测同判据）；端口全忙直接报错         |
| 7-9 | 后端就绪后壳不再监控存活（后端死 = UI 全挂零提示）；壳 panic 路径不清理后端                                           | panic hook + 全局 pid 槽兜底杀树；就绪后 `try_wait` 轮询，后端死后**先探身份**（自重启接管则静默），真死则壳页横幅告警 |

### 依赖面（计划外修复，⭐ 引入 single-instance 时暴露）

- `schemars 0.8.22(preserve_order) ⇄ indexmap 1.9.3` 在 **rustc 1.98.1** 下编译断裂：indexmap 的 build.rs 用 autocfg 探测 sysroot 里的 std **失效**（不 emit `has_std`）⇒ rustc 走无默认泛型分支 ⇒ E0107。
- 修复：`Cargo.toml` 显式加 `indexmap = { version = "1.9.3", features = ["std"] }`（feature 联合注入）+ **`[workspace] resolver = "1"`**（schemars→indexmap 链在 proc-macro 隔离舱里，resolver 2 合并不进 std feature——`cargo tree` 实测两节点分立）。
- 网络口径：crates.io 直连被污染（SSL SNI）、两个本机代理均不通 ⇒ 依赖经 **rsproxy 镜像**拉取（命令行 `--config` 注入，不改工程配置）。

### 门禁（ε-10）

- 新增 `tests/pAfix_e10_check.py`（A 静态 34 + B 真函数直调 15 + C `cargo test` 实跑 5 = **54 / 0 / 0**）
  - 负控 `dev/pAfix_e10_negctl.py`（11 条注入 + 反向对照 `N10z` 只改注释应全绿，**12 / 12 + ALL CLEAN**）；**门数 55 → 56**。
- C 段是真的把 `main.rs` 编译并跑单测（编译通过 = Rust 侧最强验证），依赖经 rsproxy 镜像拉取（见上方「网络口径」）。

### 批次 ε-11（§6.4 一致性/口径：原列 11 条，2 条已被 F1/F4 批次修掉，本批落地 9 条）

> 归档：`_artifacts/reports/pAfix_e11_20260924/`（门禁 45/0/0 · 负控 12/12 + ALL CLEAN）。

### 修复内容

| 条                | 问题                                                                       | 修法                                                                                       |
| ---------------- | ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------- |
| marks/marked     | nav_stats 里 `mark_stats` 全量统计（含文件已删的）与 `marked`（仅存活）口径不一致，左栏数字与点进去的列表对不上 | mark_stats 加 isfile 守卫只数存活标记，badge / marks_view 同口径                                      |
| media_census     | 索引构建期回退旧普查值，返回值无 stale 标记，消费方当真值                                         | 回退时 `stale: true`，新鲜扫描显式 `stale: false`                                                  |
| meta_batch       | 现场解析被 3000 上限截断无信号，筛选维度静默缺失                                              | 哨兵键 `__meta_truncated` + extras 聚合守卫与截断 toast                                            |
| find_dupes       | 查重结果截 100 组不带信号（truncated 只反映扫描上限）                                       | truncated 补「组数 >100」分量                                                                   |
| stats_view       | mtime 缺失条目把统计起点拉到 1970，横轴被撑爆                                             | mt≤0 不进时间桶（bytes/Top10 照常）；全零时 span=None                                                 |
| 迁移               | 遇同名文件静默跳过，来回切换观感等同数据丢了                                                   | 小文件（≤1MB）比内容：同内容跳过、不同内容旧文件备份 `.cmv-conflict-*` 后写入（P0-2 不覆盖底线不变）；返回 `conflicts` + 前端文案同步 |
| 缩略图裁切            | 「裁切/适应」改了不落盘（抽屉里唯一不持久化项）                                                 | `localStorage["mv.fit"]` 写入 + 启动恢复                                                       |
| 新建标签             | 名字被 toLowerCase 改写（后端 \_norm_tag 不做小写归一）                                 | `_new` 项用原始输入，q 只用于匹配                                                                    |
| EXIF Orientation | 剥元数据连 Orientation 一起丢，导出 JPEG/WebP 躺倒                                    | 仅 Orientation≠1 时 PIL `exif_transpose` 转正再剥（`_make_stripper` 包装三个调用点）；ComfyUI 图零开销       |
| 统计面板             | building=true 时渲染「看似全量」的部分数据                                             | 卡片区上方常驻提示条（done/total + 已扫描部分说明）                                                         |

### 顺带修复

- stats_view 潜在崩溃：全部条目无 mtime 时 `time.localtime(None)` TypeError —— span 改可空。
- ⭐ 自测抓出：迁移判等只看 size+mtime 会被「同秒写入的不同内容」骗过 ⇒ 小文件比内容（纪律㉛）。

### 门禁

- 新增 `tests/pAfix_e11_check.py`（A 静态 27 + B 真函数直调 18 = 45 条）+ 负控 `dev/pAfix_e11_negctl.py`（12 注入全成立 + ALL CLEAN）；**门数 56 → 57**。

### 批次 ε-12（§6.3 性能：报告实列 8 条，4 条已被 F1/F4 批次修掉，本批落地 4 条）

> 归档：`_artifacts/reports/pAfix_e12_20260924/`（门禁 33/33 · 负控 12/12 + ALL CLEAN；baseline 与修后实测见 README §三）。

| 条                           | 问题                                                                                                               | 修法                                                                                              |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| syncCardTags O(n²) 残留       | 单卡路径已被 WeakMap 覆盖，但 `prepCardTags` 逐项调、WeakMap miss（网格刚重渲染）时每项全量回查 ⇒ O(n·m)，实测 3597 项全带标签 49.7ms → 修后 3.3ms（15×） | 抽 `syncCardTagsInto`；`prepCardTags` 单次遍历建 path→el Map（O(n)）逐项命中；单卡路径不变                          |
| datadir 迁移阻塞请求线程            | `_migrate_data` 在 HTTP 请求线程同步 copy2，大库阻塞几十秒~分钟                                                                   | `_DD_MIG` 任务槽 + 后台线程迁移（完成后才写便携标记）+ `GET /api/datadir_status`；前端 ddGo 轮询到终态再走原收尾；并发迁移拒绝；异常落槽不静默死 |
| find_dupes 无防环              | junction 自环让同一目录反复入栈，limit 预算被环吃掉（实测 40 图被计 400 次）                                                               | `visited` realpath 判重（与 `_index_builder` 同款）                                                    |
| POST body 无上限 + 无 socket 超时 | ~25 处 `rfile.read(Content-Length)` 无上限（声明 10G 读爆内存）；Handler 无超时，半开连接永久占线程                                        | `MAX_BODY_BYTES=64MB`，do_POST 顶部统一闸门（超限 413 + 断连防 keep-alive 污染）；`Handler.timeout=120`          |

### 门禁

- 新增 `tests/pAfix_e12_check.py`（A 静态 14 + B 前端 8 + C 动态 11 = 33 条）+ 负控 `dev/pAfix_e12_negctl.py`（12 注入全成立 + ALL CLEAN）；**门数 57 → 58**。
- ⚠️ 负控 N1 事故（纪律㉜）：首轮注入后还原代码异常 ⇒ 源码滞留注入态、第二轮负控假阳性；修复 = 还原进 finally + 门禁复绿后重跑。

### 批次 ε-13（§6.6 设置 / 数据目录 / 生命周期：原列 14 条，1 条推翻，本批落地 13 条）

> 归档：`_artifacts/reports/pAfix_e13_20260924/`（门禁 43/0/0 · 负控 12/12 + ALL CLEAN）。

| 条         | 问题                                                                                   | 修法                                                                       |
| --------- | ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ |
| 6.6-2     | 「立即重启」经数据目录切换的 mvRestart 直调绕过按钮守卫，连点并发起多个新进程抢端口                                      | settings.js `doRestart` 模块级 `restarting` 防重入（失败/超时路径复位放行）                |
| 6.6-3     | /api/sysinfo 未就绪就能提交切换（弹窗目标路径显示空串）                                                   | `ddSwitchInner` 顶部守卫：真值未到手拒绝并主动刷新                                        |
| 6.6-4     | `datadir_for()` 与 `_resolve_data_dir()` 便携口径分叉：flag JSON 的 dir 覆盖只有一侧生效，切换目标显示错、切回也错 | 抽 `_portable_flag_dir()` 共用同一套解析                                         |
| 6.6-5     | 13 处 JSON tmp 名只带线程号不带 PID：两进程（重启竞态）线程号撞名 ⇒ 临时文件互踩、数据悄悄损坏                            | `_tmp_tag()` = `PID.线程号` 全量替换（solo part 名 `%d`→`%s`）                     |
| 6.6-6     | `_fixed_drives` 只认 DRIVE_FIXED：外接盒（用户 G:）若是可移动类型则探测不到也选不到                            | 收入 DRIVE_REMOVABLE(2)；网络盘/光驱维持排除                                         |
| 6.6-7     | `default_root` 里 `Path.cwd()`/`home()` 在 try 之外求值：cwd 被删时连兜底都走不到                     | 求值全包进 try，终极兜底落程序目录                                                      |
| 6.6-8     | `add/del_preset_cat` 锁外读、锁内整体覆盖：并发 add 后写者抹掉先写者                                      | 判重（读）+ 删改 + 覆盖全程进锁；20 线程并发实测 0 丢失                                        |
| 6.6-9     | `_ensure_edge` 旧 Edge 句柄静默丢弃：假死时再 spawn 同 user-data-dir 新实例，旧的无人回收                   | spawn 前 terminate→wait→kill；CDP 可达才复用                                    |
| 6.6-10    | 回环请求未禁用系统代理：本机设 HTTP_PROXY 时单实例唤起 / CDP / ComfyUI 通信全被劫持（用户环境实测存在）                   | `_OPENER_NO_PROXY`（空 ProxyHandler）统一改走 5 处 localhost 请求；门禁 C1/C2 死代理对照实证 |
| 6.6-11    | `threading.Timer` 非守护：启动 0.6s 内退出被拖住并反向弹浏览器                                          | 两处加 `daemon=True`                                                        |
| 6.6-12    | `os._exit(0)` 跳过托盘清理，重启后通知区残留旧图标                                                     | `_TRAY_ICON` 全局登记；restart_self 在 `_exit` 前 `stop()`                      |
| 6.6-13    | `_bring_new_window_to_front` cls=None 时「有标题就抢」：4 秒窗口期里弹出的无关窗口被抢到前台                   | cls=None 必须 `title_hint`（文件名）命中；`launch_with_default_app` 传 `path.name`  |
| 6.6-14    | 读盘归一化静默丢弃：favorites 的 `t`=0/缺失、tags 全非法名 → 整条消失无痕迹                                   | 逐条 + 汇总 log 留痕                                                           |
| ~~6.6-1~~ | ~~待生效切换无法撤销~~                                                                        | **推翻**：现版本 ddSwitch 未被 pending 阻断，切回原模式即撤销（P1-16 守卫已在）                   |

### 门禁（ε-13）

- 新增 `tests/pAfix_e13_check.py`（A 静态 23 + B 直调 16 + C 实跑 4 = 43 条；B9/B10 为 20 线程并发实测、C1/C2 为死代理对照实跑、B13 实测外接盘 G:\ 入列）+ 负控 `dev/pAfix_e13_negctl.py`（12 注入全成立 + ALL CLEAN；还原在 finally——纪律㉜）；**门数 58 → 59**。
- ⚠️ 负控首轮 3 漏检 + A16 恒真式（真 Bug）：补判据并拆 A16a/A16b 后复跑全绿。

### 批次 ε-14（§6.8 其他：原列 15 条，9 条已被前批修掉或推翻，本批真修 5 处 + 降级留档 1 处；**报告 §6.1~§6.8 主体就此清零**）

> 归档：`_artifacts/reports/pAfix_e14_20260924/`（门禁 18/0 · 负控 12/12 + ALL CLEAN）。

| 条      | 问题                                                                                                      | 修法                                                                                                          |
| ------ | ------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| 8-5    | POST 路由未消费 body（/api/restart、/api/activate 等不读 body 的路由）→ keep-alive 下残留字节被当下一个请求的请求行，解析出乱码             | do_POST 闸门后**统一消费** body 存 `self._post_body`；19 处路由 + api_solo 全部改从槽取；Content-Length 缺失兜底空字节；门禁 C5 同连接二连发实证 |
| 8-3a   | `/api/delete` 路由层全程无 `inside_root`（同源校验被绕过时可删任意盘文件）                                                     | 删除循环逐条校验：根外进 failed 如实回报（单条保持旧响应语义）                                                                         |
| 8-3b   | `/api/mark` 空 state（取消标记）分支跳过校验，可对任意路径清记录                                                               | 统一要求 root 内，与设置分支同口径（404）                                                                                   |
| 8-2b   | `/api/tags_filter` 显式 base 无校验，GET 可对任意目录做标签查询、借结果集探测根外文件存在性                                            | base 非空时要求 inside_root，否则 400                                                                               |
| 8-4    | `_send_file` 等 3 处只捕 BrokenPipe/ConnectionReset，漏 ConnectionAbortedError（Windows 强杀连接抛的是它，漏捕刷 ERROR 日志） | 三处同补                                                                                                        |
| 8-7 残留 | 批量删除确认后无进行中反馈（大批量含系统回收站 COM 调用好几秒静默，用户会再点）                                                              | onOk 起手 busy 状态条 + 三条结束路径（截断/系统回收站/常规）全部复位                                                                  |
| 8-1    | `/api/batch_export` dest 不校验                                                                            | **有意不校验**（导出语义=用户自选目录；§5.1 已降级），docstring 留档依据                                                              |

**复核推翻/已被前批修掉 9 条**：`/api/browse`（设计保留——目录选择器语义）、清空回收站文案（items 全量，N 即全清数）、删除失败 clear（P1-1 已修）、搜索页码/\_sig（F4 等已修）、clearAllFilters（已修）、收藏筛空（已修）、批量贴标签 chip（已修）、catInputMask（F3 P2-4 有意共用+\_dismiss）、aria 残留（data-mvl 登记）、DEL_MODE（DEL_MODE_READY）——逐条取证见归档 README。

### 门禁（ε-14）

- 新增 `tests/pAfix_e14_check.py`（A 静态 10 + B 前端 2 + C 隔离真服务实测 6 = 18 条；C 段子进程起真服务 + LOCALAPPDATA 隔离 + 无代理 opener，C1 用 root 外真实文件 notepad.exe 做删除拒绝实证、C5 为 keep-alive 残留 body 的 e2e 实证——修前必红）+ 负控 `dev/pAfix_e14_negctl.py`（12 注入全成立 + ALL CLEAN，还原在 finally）；**门数 59 → 60**。

### 批次 ε-15（§6.7 次项 `csp: null` 收口：报告 §6.1~§6.8 主体**连同次项**就此全部清零）

> 归档：`_artifacts/reports/pAfix_e15_20260924/`（门禁 24/0 · 负控 12/12 + ALL CLEAN）。

- **壳页外链化**（`dev/_e15_externalize.py` 字节精确搬移，index.html 20,801 → 1,804 B）：内联 `<style>` → `tauri-app/frontend/style.css`、内联 `<script>` → `tauri-app/frontend/app.js`（内容一个字节不动）。
- **`tauri-app/src-tauri/tauri.conf.json`**：`csp: null` → 显式策略 `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self' data:; connect-src 'self' ipc: http://ipc.localhost; frame-src http://127.0.0.1:*; object-src 'none'; base-uri 'self'`。
  - `frame-src http://127.0.0.1:*`：后端端口运行期由 main.rs `eval` 注入 iframe.src，绝不硬编码；`connect-src` 覆盖 Tauri v2 Windows IPC（`ipc:` / `http://ipc.localhost`）；`object-src 'none'` + `base-uri 'self'` 收紧默认面。Tauri 自身初始化脚本的 nonce/hash 由 Tauri 在 csp 非空时自动追加。
  - **路线取舍**：报告建议 nonce/hash；本批取**外链化**（更稳）——hash 每改壳页就要重算、坏了静默断功能（窗口按钮全死），外链化零维护。
- **门禁**：`tests/pAfix_e15_check.py`（A 静态 13 + B 实机 CSP 执法 11 = 24 条）。B 段 = 壳目录由**带 CSP 头**（运行期从 conf 解析）的 http.server 伺服 + 无头 Edge：零违规 / CSS 真生效（body==#141518）/ app.js 真执行（卡片 12 张）/ 按钮可点 / **跨源 iframe 真加载** / ⭐对照组内联脚本页**被拦**（证明非 report-only）。
- **波及门禁同步适配**（逐一复跑全绿）：`pAfix_e8_check`（A0 改读 app.js + 伺服路由，41/0）· `shell_setpanel_check`（translate_path 补 <u>shell</u> 前缀，15/15）· `boot_anim_check` / `boot_anim_e2e_check`（目录伺服型免改，41/0 / 12/0）。
- 负控 `dev/pAfix_e15_negctl.py`（12 注入：csp 回退 null / +unsafe-inline / 删 frame-src / 删 IPC / 松 object-src / 空串 / 重新内联×2 / 外链丢失 / on* / 锚点漂移×2 —— **首版 N11/N12 两轮漏检**：改名须避开锚点子串且锚点多处出现须全量替换）；**门数 60 → 61**。
- ⚠️ **桌面壳重编留发版**（壳页 tauri-build 编译期嵌入，`cmv-release-package` 已含 cargo clean -p 重编步骤）。

### 发版（2026-09-25 · 三件套 + 说明书 + 介绍页）

> **产物**：`dist\ComfyMediaViewer V2.12.7.exe`（网页版单文件，**45,189,137 B**）·  
> `dist-desktop\ComfyMediaViewer Desktop V2.12.7.exe`（Tauri 桌面壳，**53,340,160 B**）·  
> 工程根 `ComfyMediaViewer V2.12.7 源码.zip`（**76 项**，其中桌面端 **14 项**）；  
> 说明书 `dist\ComfyMediaViewer V2.12.7使用说明.docx`（82,897 B）与介绍页 `ComfyMediaViewer V2.12.7 介绍.html` 同步更新。  
> 旧版产物（V2.12.5 exe / docx / 源码包 / 介绍页、V2.12.6 桌面版）已移 `backup\`。

| 产物       | 门禁                             | 结果            |
| -------- | ------------------------------ | ------------- |
| 网页版 exe  | `tests/v2127_e2e_check.py`     | **178 / 178** |
| 桌面版      | `tests/v2127_desktop_check.py` | **58 / 58**   |
| 说明书 docx | `tests/v2127_docx_verify.py`   | **10 / 10**   |
| 源码包      | `tests/v2127_src_verify.py`    | **112 / 112** |

- ⚠️ **ε-15 改了壳页**（内联 `<style>` / `<script>` 外链成 `style.css` / `app.js`），桌面版**必须重编 Rust** 才带得走。  
  已按 `cmv-release-package` §8 走完 `cargo clean -p comfy-media-viewer` + `cargo build --release`；  
  依赖仍经 **rsproxy 镜像**拉取（crates.io 直连 SSL SNI 被污染，同 ε-10 口径）。
- **ε-15 顺带要求源码包增收两个壳页文件**（`tauri-app/frontend/style.css` / `app.js`）——  
  少了这两个，拿到源码的人重编出来的桌面版**窗口按钮全不工作**。
- 桌面门禁用**差异窗口四格反证**确认壳里嵌的是本版 sidecar，并新增 ε-15 断言：  
  三个壳页源文件的 mtime 必须**早于**壳产物（编译期嵌入，晚于 ⇒ 这个包不含该改动）。
- **三门门禁都是 clone 上一版后按本版口径订正的**（不改动旧版脚本 —— 它们各自描述各自那一版产物）。  
  共订正 3 类过期硬数字，根因都是「clone 来的门禁带着上一版的数字」：  
  ICO 图标集 `61 → ≥61`（V2.12.7 实测 **63**）· G2 页签 / 面板 `4 → 三者配对且 ≥4`（实测 **5**，V2.12.5 合入 NSFW 多出「内容」页签）·  
  V17 速查面板行数 / 键帽 `21 / 26 → ≥21 / ≥26`（实测 **22 / 27**）。**能写成关系式的别写死数字**，下次换版就不用改。
- **dist 收尾**：e2e 在 `dist\` 产生的 `cmv-data\` 与 `src-tauri\binaries\cmv-data\` 残留已外移到  
  `_artifacts/dist_run_residue_20260925\`（发版目录对用户必须是干净的）。

---

## V2.12.6（2026-09-23；**审计批次 ε-1 ~ ε-8 累积 + `_MEI` 解包目录治理 + 门禁自身修复**；**本次只出桌面版**）

> **版本口径（用户 2026-09-23 指定）**：ε-1 / ε-2 / ε-3a / ε-3b / ε-4 / ε-5 与 `_MEI` 批次此前一直挂在  
> `doc/审计遗留项收口与排期.md` 顶部，写着「**V2.12.6 于下批发版时一并落，现在不动 `APP_VERSION`、不写 CHANGELOG、不打包**」。  
> 本次由用户「**版本改 2.12.6，只要桌面端**」落地 —— 六处活声明已同步：`server.py` 文件头与 `APP_VERSION`、  
> `tauri-app/src-tauri/Cargo.toml`、`tauri-app/src-tauri/tauri.conf.json`、`frontend/index.html` 三处版本标识  
> （`<title>` / 顶栏 `.tb-ver` / 侧栏 `.ver`）、`doc/使用说明.md` 标题。
>
> **本次发版范围 = 只要桌面端**：**已产出** `dist-desktop\ComfyMediaViewer Desktop V2.12.6.exe`（约 50.8 MB，内嵌后端 exe 同时更新）。  
> 单文件网页版 exe / 源码 zip / 介绍页**本次不出** —— `dist\` 下仍是 V2.12.5 的旧产物，未动。

### 〇、本版是什么 —— 一次「质量收口」版，没有新功能

V2.12.5 是合入第三方支线后的**存量收口版**；V2.12.6 接在它后面，清的是**审计报告的剩余欠账**：  
按 `_artifacts/reports/audit_20260918/代码审计总报告.md`（P0 2 / P1 39 / P2 108）逐批推进，  
外加一个**不在原审计清单里**、由现场反馈「C 盘又被测试填满」切进来的 `_MEI` 批次。

| 批次                                           | 内容                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | 门禁 / 负控         | 归档                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------- | --------------------- |
| **ε-1** 视觉与令牌 / CSS 令牌层                      | P1-23 / 24 / 28 / 29 / 30 —— **P1 至此全部清零（39/39）**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | 67/0 · 12/12    | `pAfix_e_20260920/`   |
| **ε-2** JS 行为层                               | 6 条 P2：抽屉抢 Esc/Tab · 菜单滚动误关 · 末项键盘可达且有效 · 视频未释放 · 大图无失败态 · 复制无降级                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    | 92/0 · 21/21    | `pAfix_e2_20260920/`  |
| **ε-3a** gallery / filters                   | F4 全条 **9 条 P2**：收藏视图假空状态 · `_cardEl` 泄漏 · 每卡 6s timer · rowSpan 全遍历 · 提示词搜索不复位页码 · `_sig` 缺字段 · `#count` 口径 · 收藏无令牌 · 标签空状态口径                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | 40/0 · 13/13    | `pAfix_e3a_20260920/` |
| **ε-3b** settings / favorites                | 净 **6 条 P2**：时间轴索引栏全量重建 / 滚动高亮全表遍历 · 分页下跳组**静默切瀑布流并写 localStorage** · 左栏「格式」计数是全库口径 · `/api/info` 失败静默 ⇒ `DEL_MODE` 停在默认 · `refreshFavCats` 失败静默 ⇒ 分类下拉变空 · 两弹窗共用 `#catInputMask` 顶替时**挂起的 Promise 永不 resolve**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | 66/0 · 17/17    | `pAfix_e3b_20260920/` |
| **ε-4** 静默失败 / 吞异常                           | §6.1 十条要点中的 **8 条**：`trash_purge` 静默 pass（删不掉的文件成了**不可见孤儿**）· `trash_move` 回滚 · `/api/delete` 元数据回写 `meta_failed` · `trash_restore` `idx_stale` · `thumb_for` 零痕迹 · `png_meta` 遇 IDAT 就 break（**IDAT 之后的 tEXt 永远读不到**）· 500 全链路静默 · `statsPolls` 预算按调用次数算                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | 42/0 · 25/25    | `pAfix_e4_20260922/`  |
| **ε-5** §6.5 收口                              | 逐条回读源码取证 + **6 条修 + §6.1 遗留 1 条**：UNC 路径面包屑 · 长文本出口 · 标签树展开 · 缩略图列宽/热区 z-index · 对比度口径订正 · 内联 px 令牌化 · 「失败」与「本来就没有」结构区分                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | 104/0/0 · 52/52 | `pAfix_e5_20260923/`  |
| **ε-6** §6.2 竞态/令牌 + 门禁基础设施                  | **C3**：回归驱动**单实例锁 + 双层超时**（本条是「卡死 1h4m」事故的直接防线）· **B1**：§6.2 九条**逐条回读**后收口 —— 统一「权威视图世代」令牌 `viewGen`（**单向**：权威加载 `++`、附属加载只快照）· `api()` 检查 HTTP 状态码 · `browseTo` 二次 `await` 补守卫 · `purgePaths` **两批合并**（真 BUG）· 数据目录切换文案                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | 111/0/0 · 31/31 | `pAfix_e6_20260923/`  |
| **ε-7** §6.7 桥接侧 7-1 / 7-2                   | **7-1**：连败 3 次原以 `ack` **永久销毁**该件 —— 而 `ack` 的语义是「已成功载入」⇒ **「放弃」被记成「送达成功」**（件销毁、无记录、CMV 侧完全不知道）。改为 **新增 `/api/pull/drop`**（件同样终结、不再重投，但**留一条账** `PULL_DROPPED` ⇒ 用户下次推送时被告知「上次有件被放弃了，可重新发送」）；`ack` **一个字节都不动**。同时 **重试退避放服务端**（`PULL_BACKOFF=(0,0,4,12)`，nack 按 `try=` 打 `not_before`，`_pull_ready()` 判时刻 —— **跳过 ≠ 丢弃**）⇒ 3 次尝试耗时 3s → **7.2s**；**toast 去重** 3 条 → **2 条**。**7-2**：`done` 是页面级内存对象、**F5 即空** ⇒ 「载入成功但 ack 丢失」时服务端 120s 后重投会被**载入第二遍**（凭空多一张画布）⇒ 落 **sessionStorage**（`cmv.bridge.done`，有界 200）；同一端口多标签页此前在服务端是**一个页面** ⇒ 新增 **`tabId`** + 服务端旁挂 `BRIDGE_TABS`（`BRIDGE_SEEN` 的**端口语义保持不变**）。⚠️ **安全面**：新端点是**带写副作用的 GET** ⇒ 必须登记 `WRITE_GET_PATHS`（否则重开 P1-38 那个「外网页面即可销毁用户工作流」的口子）                                                                                                                                                                 | 111/0/0 · 38/38 | `pAfix_e7_20260923/`  |
| **E5-4b** 缩略图列宽度语义（ε-5 遗留收口）                 | ε-5 复核时**新发现**（不在审计报告里）：`COLS` 里缩略图列写作 `{c:"thumb", ro:"resize"}` —— 值名 `"resize"` 字面像「**支持**拖宽」，而五处守卫全把它当「**禁止**拖宽」用（`ro === "resize" \|\| ro === "all"` → skip）⇒ 那个列既拖不动、也不进 `mvListCols()` 快照，`w:62` 成了**永不生效的幽灵值**，且 ε-5 刚修好的「表头与数据行同读 `--lc-thumb-w`」在用户侧**一个入口都没有**。⇒ 删掉该列的 `ro`（与普通列同权：**可拖宽**），`--lc-thumb-w` 这才真正可被用户改。⛔ **隐藏能力刻意保留**：缩略图列今天就能隐藏，且 `layout.css` 的 `.card.thumb-off>img` 是 **P1-22 专门为它修过**的 —— 改成「不可隐藏」等于**删功能**（我最初的建议里带了这一半，复核后**撤回**）。⚠️ **门数不变（仍 53）**：本批不新增门禁，只扩 `pAfix_e5_check`（+16 条）与同步 `v4_batchD3_check`（B9 收窄 + 新增 B9b）                                                                                                                                                                                                                                                                                                        | 120/0/0 · 59/59 | `pAfix_e5b_20260923/` |
| **ε-8** §6.7 壳页 7-8 / 7-10（Tauri 壳消息闸门）      | **7-8**（安全面）：壳页的 `message` 监听**只校验 `ev.source`、不校验 `ev.origin`**。而 `WindowProxy` **跨导航存活** ⇒ iframe 一旦被导航到别的源，`ev.source !== frame.contentWindow` **依然为假** ⇒ 那个外部页面可直接调 `drag()` / `toggleMax()`（两者**无参数**、不需要任何内部约定）；叠加 `tauri.conf.json` 的 `csp: null` ⇒ 非纯理论。修法 = **两道闸**：① 来源窗口必须是本 iframe ② 来源 origin 必须与 iframe **当前** `src` 同源；期望 origin **从 `frame.src` 推导**（端口是运行期由 `main.rs` 探测后注入的，**绝不硬编码**；也**不能**放宽成「是 localhost 就放行」—— 攻击者就在**同机另一个端口**）。**7-10**：`bar-h` 的 `d.h` 只做**隐式转换**（`d.h > 0`）⇒ `"500"` 会被接受、`NaN` / `Infinity` 静默失效、**`1e9` 会把三个窗口按钮撑到 1e9px 高、顶栏被整块盖住**（按钮区 `pointer-events:auto` 还挡点击）。修法 = **三验** `typeof` / `isFinite` / 上限；上限取 **`window.innerHeight`**（按钮与应用顶栏**同一行**，顶栏高**不可能**超过整个视口 —— 报告建议的 `clamp(28,64)` 被否：它会把窄视口下合法的 `height:auto` 撑高误拒）。⚠️ **判定骨架是负控 `N60b`**：把 origin 校验删掉后跨源泄漏**必须真的复现**（若不复现则 7-8 判定要**撤回**）—— 实测复现 ⇒ 成立 | 41/0/0 · 12/12  | `pAfix_e8_20260923/`  |
| **ε-9** CDP 门禁**基础设施债**（**纯测试侧 · 不改任何产品代码**） | 两笔债：① 8 门用**固定** Edge profile ⇒ 同一门的**两次运行**互相抢单例（上次残留 ⇒ 本次 `FATAL CDP 未就绪`）；② 多数门禁**不收自己的 Edge 树**（单跑一门泄漏 0 → 8 个进程）。修法 ＝ 新建助手 `tests/_edge_util.py` （`uniq_prof` 唯一化 + `kill_edge` 收尾）+ 8 门接入 + 驱动补「每门**跑完**也 sweep」。⭐ **实测把修法定死**：`taskkill /F /T /PID <Popen.pid>` 对 Edge **根本无效** —— `Popen` 返回的 pid 是**启动器**（拉起真正的 browser 后自己就退了）⇒ `taskkill` 返回 128、**一个都没杀**；改成**按自己的 profile 路径**精确清扫 ⇒ 14 → 0。⭐ **判定骨架是负控 `N9E`**：把 prof **退回固定路径**后「自我耦合」**必须真的复现**（否则本批定性要撤回）—— 实测复现（门禁 B2 变红）⇒ 成立。⛔ **报告口径被推翻**：九更/十更写的「约 20 个门禁**共用** `cmv_d1\edgeprof`」**不成立**（当前 0 个门禁用它）；真固定的是 **8 门**且**各用各的目录** ⇒ **门与门之间并不互耦**，真耦合是「同一门的两次运行之间」                                                                                                                                                                                                                                | 46/0/0 · 18/18  | `pAfix_e9_20260923/`  |

> 批次明细（含逐条复核表与「复核推翻报告口径」的记录）见 `doc/审计遗留项收口与排期.md` 的「四更」~「**十八更**」。

### 一、`_MEI` 解包目录治理（本版最该记住的一条）

**症状**：`%TEMP%` 里堆了 **173 个 `_MEI*` 目录 ≈ 5.2 GB**，C 盘被吃满 —— 而它**不是门禁造的，是 CMV 自己的 exe 留下的**  
（`--onefile` 每启动一次解包一份，正常退出会自动删，但**被强制结束就删不成**）。

**两条独立成因，各修一处**：

| # | 成因                                                     | 后果                                                                                                             |
| - | ------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- |
| ① | 桌面壳退出走 `taskkill /PID x /T /F`，把 bootloader 父进程**一起杀** | 「删目录」这步永远走不到 ⇒ 整目录原封留下（实测 16.2 MB / 11 条目完整）                                                                   |
| ② | 「重启程序」起新进程**没清 PyInstaller 的解包环境变量**                   | 新 bootloader 认定「已解包」而**复用旧目录**，旧 bootloader 又去删它 ⇒ **把正在运行的新实例资源目录打残**（实测条目 **11 → 4**）⇒ **点重启后界面白屏 / 资源 404** |

**修法**：① 由**启动自清**兜底（`_sweep_stale_meipass()`，五条判据缺一不可：前缀 / 是目录 / **带随包归属标记 `mei_owner.txt`** / 非当前 `sys._MEIPASS` / mtime 早于本次启动）—— 强杀路径防不胜防，改成「谁进来谁打扫」，累积上限压到**恒为 1**；② 由 `_restart_env()` 清掉实测命名的 `_PYI_APPLICATION_HOME_DIR` / `_PYI_ARCHIVE_FILE` / `_PYI_PARENT_PROCESS_LEVEL`（外加老命名 `_MEIPASS2`）。

**验证**：门禁 `tests/pAfix_mei_sweep_check.py` **PASS 30 · FAIL 0 · SKIP 0**（A 静态 14 + B 进程内直调 7 + C 实机 9）· 负控 **16/16 + 源码 ALL CLEAN** · 另做**机制 A/B 对照**（迷你 onefile 探针 exe）：  
父子 `sys._MEIPASS` 由「相同」变「各自解包」、父 bootloader 退出耗时 9.1s → 2.2s、新实例 `_MEIPASS` 条目 **4 → 11**。  
⚠️ 两个认知修正：成因 ② 的危害**不是「留残留」而是「打残新实例」**；且 **173 个残留来自强杀、与重启无关** ⇒ 两个方案都必要，不能只修一个。  
归档 `_artifacts/reports/v2126_mei_20260923/`。

### 二、门禁自身的修复（比产品改动更值钱的部分）

- **Task #34 三项门禁缺陷**：① `v2107_e2e_check` 期望值更新为实测口径（5 页签 / 22 行 / 27 键帽）且退出码 `2 → 1`（不再被驱动记成「环境缺料 SKIP」而把真失败藏住），并修掉一处**自己写出来的自伤**（页签计数把容器 `<nav class="set-tabs">` 一并算进去 ⇒ 恒红）⇒ **141/141**；② `solo_ui_check` 两处 `openLb(1)` 硬编码下标改**按名定位**（服务端按 mtime 倒序，跨秒就漂 ⇒ 批量随机红）⇒ **66/66**；③ `auditfix_regress.py` 兜底从「等 5s、只跑一次」升级为**三分类**（绿 ⇒ `FLAKY` 不计失败／红且有判定行 ⇒ `FAIL`／**没跑完无判定行 ⇒ 未定性，计入失败数**）。
- **`nsfw_slim_check` 批跑红定性**：它是 ε-3a / ε-3b / ε-4 三轮全量回归的**唯一红项**，最终钉死为**五条门禁自身缺陷 + 一条固定共用 PROFILE 的单例耦合**（与产品无关），加固 12 处（`TESTROOT` 跑前重建 · 收敛判据 `wait_index()` · 探针空判 · 按 PID 杀整棵树 · 每次唯一 PROFILE …）。
- **ε-5 总结出「要防的六种假绿」**&#x5E76;写入门禁头部：探针范围过窄（固定字符窗口把块注释里的同名 anchor 罩进隔壁函数）· 子串判据太弱（`has_str("row err")` 被 `row errX` 命中）· **永真断言**（用被测常量驱动循环又用同一常量断言）· 清理缺陷（只 `kill()` 父进程 ⇒ Edge 子进程持有 profile 句柄 ⇒ `rmtree(ignore_errors=True)` **静默失败**，改为先 CDP `Browser.close` + 无条件 `taskkill /F /T` + 重试，并把「删净」做成**一条断言**）。
- **两处「差点写错结论」的自我纠错（ε-5）**：  
  ① **对比度 4.64 → 5.29** —— `tags.css` 写的是 `background:var(--panel2)`，light 下按字面值手算只有 4.64（不达标），  
  但 `base.css` 有一条**亮色专属覆盖**把它改成 `--panel`(纯白) ⇒ 真值 **5.29，达标**。为此专门写了  
  `diag_sugbg.py` 打**逐级背景链**取证：**同层 `--panel2` 仍解析成 `#EDF0F6`，只有 computed 渲染值才作数**  
  —— 这是「禁止按 CSS 字面值手算对比度」这条新纪律的来源（已写进设计规范 §3.5 ⑦）。  
  ② **全量回归「卡死 1h4m」是环境事故，不是产品回归** —— 主循环其实 12:49–13:21 就跑完了，是随后  
  **第二、三个驱动进程对**在重跑主循环、13:52 又起了新 Edge ⇒ 多个驱动抢同一批 `%TEMP%` 夹具。  
  已把「**跑完必须核验只有一个驱动实例**」（看 `regress_summary.txt` 的 mtime 与 `%TEMP%` 文件时间戳）  
  写进执行纪律与 `regress-batch-triage` skill；另发现**驱动没有整体超时**，列为待决项。
- **ε-6 把上面这条待决项做成了机制（C3），并又抓出 12 个「验证基础设施自己」的坑** ——  
  其中 **2 个是真正的假绿通道**，比产品 BUG 更危险（它们负责判定「有没有问题」）：
  - ⛔ **「整段跑不起来」被 `SKIP` 掉，而 SKIP 不影响退出码** ⇒ 缺 Pillow / `ws_client` 时门禁  
    `skip("C 段整体")` ⇒ **rc=0** ⇒ 驱动记 **PASS** ⇒ **最要紧的实机段一条没跑，回归里却是绿的**。  
    已改为 `stage_blocked()` 记 **FAIL**（想只跑静态段就显式 `E6_STAGE=A/AB` —— 那叫**声明**，不是蒙过去）。
  - ⛔ **负控汇总自己判等错**：写了 `r[2] == "不成立"`，而 verdict 实际是「不成立（门禁没红…）」  
    这种**带括号的长串** ⇒ 判等**恒假** ⇒ 屏幕列着 6 条不成立、汇总却报「**不成立 0**」。  
    已改为按前缀分类 + 单列「未跑」，退出码语义定为 `0` 全成立 / `1` 有不成立 / `2` 全成立但有未跑。
  - 其余 7 条：`js_body` 被默认参数 `{}` 带偏 · 用剥 Python 注释的助手去剥 JS · 用 JS 注释判定去查 Python ·  
    手写引号状态机被**正则字面量**带偏 · 子串判据把 `"tasklistX"` 算成 `"tasklist"` ·  
    注入「打歪」（打在赋值 / 别的注释句上，而不是**守卫本身**）· **`os.execve` 跨解释器实测段错误**（rc=139、零输出）。  
    ⇒ 结论写进执行纪律与归档：**遇到「负控不成立」先核对「注入点 == 断言依赖点」，再怀疑断言本身**。
- **ε-6 收尾又抓出 3 条，全是被「删除」引出来的（比前 9 条更贵）** —— 三条指向同一件事：  
  **本机（WorkBuddy 沙箱）的文件删除是按轮计量的；同一轮删得多了，之后的删除不是报错，而是  
  「被拦下 + 直接把进程终止」**（从外面看极像「脚本莫名崩了 / 卡住了」）。实测三处被拦目标：  
  `_artifacts/.regress.lock` ×2、`_artifacts/tmp/_e6_gc_pid.txt` ×1。三条坑与修法：
  - ⛔ **驱动收尾清扫撞配额 ⇒ 整个驱动挂死**：首轮回归 16:59 就写完了 `regress_summary.txt`  
    （34.2 分钟、失败 2/52），随后打印「跑完清扫」标题后**一行输出都没有、进程挂死 13 分钟**  
    （17:12 被人工 `taskkill`）；`atexit` 来不及跑 ⇒ **锁不释放**、夹具也没清掉，而外面看像「还在跑」。  
    已改：清扫跑**子进程 + 300s 超时**（超时连树种杀），挂住/被杀都不影响退码与释放锁，并加 `--no-sweep`。
  - ⛔ **门禁把临时文件写在工程目录里 ⇒ 门禁在批跑里必红**：`ROOT/_artifacts/tmp/_e6_*` 的第一条  
    `os.remove` 就被拦下、进程被终止（输出止于 B15）；而 52 门里各门禁删 `%TEMP%` 的 Edge profile  
    一路绿灯 ⇒ 已把本段临时件全改 `%TEMP%/cmv_e6_tmp`。
  - ⛔ **门禁往真锁写假锁 ⇒ 真锁被改写 + 删除被拦**：B21~B24 原做法是往真 `_artifacts/.regress.lock`  
    写 holder 的假锁再 `os.remove` ⇒ 那段时间单实例保护失效、驱动退出时认不出自己的锁（首轮留下  
    pid 已死的锁）。原来靠「驱动内部跑时跳过」规避，而**跳过等于这段没验证**。已改：驱动支持  
    `MV_REGRESS_ROOT` 覆盖 root ⇒ 假锁只写在 `%TEMP%/cmv_e6_drvroot`，**真锁一字节不动**，  
    并新增 `B24b` 反证（实测真锁 pid `8460 → 8460`）。  
    ⇒ 环境规律与拆招办法已写进归档 §5.3 / §六（L5、L6）与 `regress-batch-triage` skill：  
    **回归一律带 `--no-sweep` 跑**；收尾清扫改为「我出 `--manifest` **可审清单**（本次 45 项）+  
    用户在沙箱外跑 `clean_test_fixtures.bat`」—— 因为在沙箱里 `--apply` 实测跑 7 分钟、C 盘可用  
    **不升反降**（44 G → 42 G），正是用户 2026-09-23 已立的硬性认识（沙箱内删除**不释放空间**）。
- **复跑结果（ε-6 收尾，同日）**：修完上述三处 + 既有门禁改名后，  
  **全量回归 失败门禁数 0 / 52**（33.1 分钟，另 2 项 `rc=2` 环境缺料不算失败）·  
  `pAfix_e6_check` **A59 · B86 · C111 · SKIP 0**（`结果：PASS 111 · FAIL 0`）·  
  `p1bfix_batch_b_check` **PASS 99 · FAIL 0 · SKIP 0**（原 96/3）·  
  负控 **31/31 成立 + 源码 ALL CLEAN**（基线按新驱动 md5 重立后复验）。  
  首轮的 2 项红**全部定性为门禁自身缺陷**（真锁删除被拦 / 硬编码旧令牌名），**无一条是产品回归**。

### 三、ε-7（§6.7 桥接侧 7-1 / 7-2）—— 一个**语义纠正**与一组**验证教训**

- **语义纠正（7-1 的病根）**：原先「连败 3 次 ⇒ 发 `ack` 了结」这句代码在**语法上没错、在语义上是错的** ——  
  `ack` 在服务端等于「已成功载入 ⇒ 销毁该件」，于&#x662F;**「放弃」被系统记成了「送达成功」**：  
  件销毁、服务端零记录、CMV 侧无从得知，用户以为工作流已经进画布了。修法上**刻意保留 `ack` 不动**  
  （它是「成功」的唯一语义，不该再背「放弃」这个第二含义），另开 `/api/pull/drop`：件**同样终结**、  
  **不再重投**，但留一条有界的账（`PULL_DROPPED`，20 条）⇒ 前端下次推送时能说「上次有 N 件没能载入，可重新发送」。  
  ⚠️ 复核**推翻**了报告对这条的措辞修正：报告写「实际只有 1 条 toast，**没有刷屏**」——真机实测是  
  **3 条 error toast 在 4.5s 内连发、无任何退避**。
- **退避为什么放服务端**：前端 `tick()` 是**整页共享的一个循环**（`busy` 一把闸），在那里面等 4 秒会把  
  取件、心跳、别的件**一起**停 4 秒 —— 而 `BRIDGE_TTL(25s)` 的存活判定正是靠这个循环喂的（P1-33 刚修完这个坑）。  
  **队列天然是逐件的**，所以「只为某一件延迟」这件事属于队列：`bridge_nack` 按 `try=` 给件打 `not_before`，  
  `bridge_take` 的三处取件分支都过一遍 `_pull_ready()`。⚠️ **跳过 ≠ 丢弃**（未到时刻的件仍留在队列里）。
- **F5 前件（7-2 的真 BUG）**：`done` 原先是页面级内存对象，**刷新即空**；而「载入成功但 ack 丢失」时  
  服务端会在 `BRIDGE_ACK_TTL(120s)` 后把**同一 seq** 重投 ⇒ 刷新过的页面**再载入一遍**，凭空多一张画布。  
  改为落 `sessionStorage`（seq 是服务端全局唯一、跨进程不撞号 ⇒ 按 seq 记是安全的），写入有界（200 条）。  
  门禁 C 段在真浏览器里造了这条前件：**reload 后 `done` 仍在 ⇒ 重投不再重复载入（`loads=0`）**。
- **多标签页（7-2 的另一半）**：`PORT = location.port` **只有端口维度**，而 `BRIDGE_SEEN` 的 key 就是端口  
  ⇒ 同一端口的两个标签页在服务端看来是**一个页面**。新增 `tabId`（存 sessionStorage：刷新不变、新标签新号）
  - 服务端 `BRIDGE_TABS`（**旁挂**一份账）。⚠️ **`BRIDGE_SEEN` 的端口语义保持不变** —— 存活判定与单实例兜底  
    都依赖它；`tab` 为空时只更新端口账 ⇒ 老版脚本行为**与改动前完全一致**。
- ⛔ **安全面（本批最该记住的一条）**：`/api/pull/drop` 是**带写副作用的 GET**，必须登记进 `WRITE_GET_PATHS`，  
  否则**重新打开 P1-38 那个口子**（任意外网页面 `<img src="…/api/pull/drop?seq=N">` 即可销毁用户正在等载入的工作流）。  
  门禁**两段一起守**：`A41` 看「有没有登记」、`B11-1/B11-2` 真发一个 `cross-site` 请求看「没登记时会不会**真的被打穿**」，  
  并配 `B12` 反证环回来源照常可用。
- **验证侧的三条教训（比产品改动更值得记）**：  
  ① **门禁 A 段首跑 19 条假红，全部是判据自身缺陷** —— `py_body` 的「逐行三引号状态机」在 **300KB 的 `server.py`**  
  上中途失准 ⇒ **15 条服务端判据集体假红**（看起来像「服务端改动全没做」）；`find("WRITE_GET_PATHS")` 取到的是  
  **使用处**（5381 行）而非**定义处**（5786 行）的窗口；行首 `^` 不带 `re.M`；`ck(extra)` 把元组交给 `%` 格式化  
  直接把门禁打断在第 5 条判据上。⇒ 与 ε-6 同一个教训：**门禁自己的助手坏了时，输出看起来像「产品全错」**。  
  ② **「把源码剥注释」只解决判据假绿的一半**：负控 N25→A46 连报两轮不成立 —— 第 1 轮以为是注释里也写着  
  「可重新发送」，改用剥注释源码后**仍红**；第 2 轮真因是 `重新发送` 四个字**也出现在提示文案的字符串里**，  
  而判据查的是**裸子串** ⇒ **改判据本身**（查**带引号的按钮标签**且连上 `$("#btnOpen").click()`）。  
  另两条（N6→A19 / N26→A47）是**注入的新名是旧名的超集**（`cmv.bridge.tabX` / `st.tabsX`）⇒ 子串照样命中  
  （ε-6 的 `tasklist` vs `tasklistX` 同款）。**⇒ 判「某个标识符/按钮/出口在不在」一律查带引号的完整字面量或连动作。**  
  ③ **「改动作废既有判据」是本批的主线风险**：改了回执语义（放弃：ack → drop）、函数签名  
  （`bridge_touch(port, tab)`）、版本号（`@version 1.3.1 → 1.4.0`）、等待耗时（退避令 3 次尝试 3s → 约 7s）  
  ⇒ **2 个既有门禁文件的 6 处判据当场失效**。做法固定为：**先 grep 既有门禁 → 逐处同步 → 写明  
  「这是行为变了、判据必须跟着变」的理由**；反面是**绝不允许「为了让门禁变绿而放宽判据」**。
- **验证结果**：新门禁 `tests/pAfix_e7_check.py` **111 / 0 / 0**（A 静态 55 · B 直调 38 · C 实机 18；  
  ⚠️ 门禁打印的「小计」是**累计值** —— A 55 → B 93 → C 111，**总条数 111**）· 新负控  
  `dev/pAfix_e7_negctl.py --with-c` **38 / 38 成立 + 源码 ALL CLEAN** · **全量回归 53 门（新增本门）**。

### 四、E5-4b（缩略图列宽度语义）—— 一条**被自己推翻一半**的建议 + 两组**验证教训**

**先说结论**：`ro:"resize"` 确实是自相矛盾的值，但矛盾在**命名读法**（`ro` 描述的是「被禁掉的能力」  
还是「该列支持的特性」？），**不在行为**。我最初的建议是「放开 ⇒ 可拖拽、**不可隐藏**」，  
复核后**撤回「不可隐藏」这一半** —— 缩略图列今天就能隐藏，且那是 **P1-22 专门修过**的能力  
（藏表头 + 藏行内主图），改成不可隐藏等于**删功能**。最终只放开「拖宽」。

**1. 门禁新判据首跑就假红 —— 被我自己写的注释骗**  
`A26d`（缩略图列定义里已无 `ro` 键）用 `re.search` 找列定义，结果匹配到**注释** ——  
`columns.js` 的注释里原样写着历史写法 `{c:"thumb", ro:"resize"}`（用来解释这次改动的由来）。  
⇒ 改用 `find_code()`（逐个匹配、**跳过落在注释里的那一个**）。与 ε-7 的 N25 同族：  
**判据读源码时，「解释性文字」与「代码」必须分开**。

**2. 负控的一处判据过松，本批顺手修掉**  
原判定 `hit = exp in out`，而门禁的 `ck()` **每条都打印**（通过也打）⇒ `exp in out` **会被 PASS 行满足**  
⇒ 注释里写的「红在**期望的那一条**上」**从来没被真正验证过**，退化成「门禁在**某处**红了就算 ok」。  
改为只认 `FAIL` 开头的行。修完复跑 **59 / 59 仍全部成立**（说明既有 52 条注入本来就精确命中，  
这处过松**没有**掩盖过假绿，但它随时可能掩盖）。⇒ **这是「验证基础设施自己」的第 10 类坑。**

**3. 多视口实测的第一版对照是错的（用错的对照）**  
窄屏 + 150% 把缩略图列拖到上限会**顶爆表头**（720p +412 / 900p +447 / 1080p +162）。  
我最初拿 `model` 当对照，它在**所有**视口都溢出 `+0` ⇒ 看着像「thumb 是坏的」。真因在 CSS 弹性上：  
`#listHead .lh-model{flex:0 1 …}` **可收缩**（拖宽被自身吸收，结构上不可能溢出），  
`#listHead .lh-thumb{flex:0 0 …}` **刚性**。⇒ 换成同类的 `size` / `time` 后，溢出量完全同量级  
（+397 / +432 / +147）⇒ **结论：窄屏把刚性列拖到上限顶爆表头是列系统的既有特性，不是本批引入。**  
**对照列必须与被测列同类（弹性相同）** —— 这是本工程假绿清单第 5 类「用错的对照」的新面孔。

- **验证结果**：`pAfix_e5_check` **120 / 0 / 0**（+A26c~~A26g 5 条静态、+C8e~~C8h5 11 条实机）·  
  `v4_batchD3_check` **118 / 0 / 2**（B9 名单收窄 + 新增 B9b 正向反证）· 负控 **59 / 59 成立 + ALL CLEAN** ·  
  多视口 × 字号 **61 / 0**（5 档视口 × 2 档字号 + 1 组同类对照）· **全量回归 53 门（门数未增）**。

### 五、ε-8（Tauri 壳页消息闸门）—— 一条**必须靠负控才能判定**的安全项 + 三条验证教训

**先说结论**：7-8 的判定能不能成立，**读源码答不了** —— 关键在「`ev.source` 到底够不够挡换源」。  
本批的骨架就是一条**反证**：把 origin 校验删掉（负控 `N60b`），看跨源消息是否**真的**泄漏进 `drag()`。  
实测**泄漏复现**（`B2` 变红）⇒ 判定成立、修复必要。**若不复现，本批应当撤回 7-8 的判定。**

**1. 修法的两条边界（都是被否掉的替代方案）**

- **不硬编码端口**：端口是运行期由 `main.rs` 探测后写进 `frame.src` 的 ⇒ 写死必然错端口，  
  结果是**把合法消息全拒**（功能直接死）。故期望 origin **从 `frame.src` 推导**。
- **不放宽成「是 localhost 就放行」**：攻击者的页面就在**同一台机器的另一个端口**上，  
  它的 origin 也满足这个前缀。负控 `N65b` 专门打这条（打穿了 ⇒ 证明这不是修复）。

**2. 本批最值钱的副产品：判据助手在「真实内容」上失准（负控 `N64` 抓到）**  
`in_comment_js()` 判「这一行是不是 `//` 注释」时，是在**原文**里找 `//` —— 而本批期望 origin 的写法里  
**就有** `'http://127.0.0.1:8765'` 这样的字符串 ⇒ **URL 里的 `//` 被当成行注释** ⇒ 那一行被判为  
「在注释里」⇒ `find_code()` 直接跳过 ⇒ **`A6`（「不许硬编码端口」）假绿**。  
修法：判 `//` 之前先把**字符串字面量的内容**剥掉（保留引号位置与转义）。  
⇒ 与 ε-5「判据助手在真实内容上失准」同族，且**只在特定注入下才暴露** —— 这就是「每批必须配负控」的实证。

**3. 落地时自查修掉的第二条：门禁退出码是「死路径」**  
原写 `if SKIP and not PASS: sys.exit(2)`，而 A 段恒产出 PASS ⇒ 该条件**永远为假** ⇒  
真缺 Edge 时 B/C 整段 SKIP、门禁**仍返回 0**、被回归驱动记成 `rc=0`（**绿**）——  
与「门禁必须自证退出码 —— 恒返回 0 会被驱动吞成假绿」直接冲突。改为按**具体 SKIP 名**判。

**4. 真浏览器段首跑假红：判据没错、位置错了**  
`C·c7c`（「`1e9` 之后变量仍是 38px」）首跑 `got=56px`。根因是**断言的摆放位置** ——  
它是「`1e9` 被拒之后」的后置条件，却写在 11 个用例的循环**之后**，读到的是最后一个用例  
（**故意放行**的合法值 `56`）留下的状态。⇒ 补一条 `C·c7r`（重发 `1e9`）。  
**教训**：真浏览器用例**有状态** ⇒ 后置条件必须与所描述的动作**相邻**；  
静态判据无状态，所以这类坑**只在真浏览器段出现**。

**5. 差点踩的坑：驱动的 `[sweep]` 会杀掉「并发」跑的真浏览器**  
`sweep` 只杀「带 `--headless`」或「`--user-data-dir` 落在 `%TEMP%\(cmv|mv)`」的 msedge ——  
而本批门禁的 Edge **两个条件都命中** ⇒ 并发跑必被杀，且表征是「CDP 未就绪」这种**看起来像产品坏了**的假红。  
⇒ 真浏览器段与全量回归**严格串行**。

- **验证结果**：门禁 `tests/pAfix_e8_check.py` **41 / 0 / 0**（A 静态 16 + B 来源闸门 10 + C `bar-h` 边界 15）·  
  负控 **12 / 12 成立 + 源码 ALL CLEAN**（含 `N60b` 换源反证 / `N65b` 宽名单反证 / `N69` 回退实害）·  
  **全量回归 54 门**（门数 53 → 54，`--no-sweep`）失败门禁数 **1 / 54** —— 新增的 `pAfix_e8_check`  
  在**串行批量环境**里同样 **41 · FAIL 0 · SKIP 0**（`rc=0`，不是「只能单独跑」）；  
  其余 53 门中与本批相关者全绿。唯一红项是 `delmode_check` 的**环境性失败**（C 盘回收站 **127,216 条 / 6.4 GB**  
  顶爆其回收站枚举探针的 60s 超时；**该门不读任何前端源码**、当天早些时候三轮均为 `41/0`  
  ⇒ **非本批回归**），详见 `pAfix_e5b_20260923/README.md` §3.4 与 `doc/审计遗留项收口与排期.md` §七-A。

### 六、ε-9（CDP 门禁基础设施债）—— **判定骨架仍是负控**，外加一条被实测推翻的“标准写法”

这一批**不改任何产品代码**，改的是「怎么测」。之所以单独成批：它决定了后面每一批 §6.4 / §6.6 / §6.8  
的回归结果**可不可信** —— 门禁本身会互相干扰时，红的不一定是代码。

**① Bayes 式的取舍：先验 vs 实测**

业界写「关掉浏览器」的标准做法是 `taskkill /F /T /PID <subprocess.Popen 的 pid>`，  
我原本也是这么写的。实测把它打死了：

| 观测                          | 值                                                     |
| --------------------------- | ----------------------------------------------------- |
| `Popen` 返回的 pid             | **29360 —— 是「启动器」**，把真正的 browser(30472) 拉起来就**自己退出**了 |
| `taskkill /F /T /PID 29360` | **returncode = 128**（进程已不在）⇒ **一个都没杀**                |
| 改成按 profile 路径精确清扫          | **14 → 0**，一击全清                                       |

⇒ 这也意味着工程里**原有的**那句「`taskkill /F /T /PID` 只收自己这棵树」（`v23_batchA` / `mv_rootsel`）  
其实**一个进程都没收到**。助手的主路径因此定为「按自己的 profile 路径清扫」，`/T /PID` 降级为无害的尝试。

**② 判定骨架：负控 `N9E`（不是 `N9C`）**

本批最该被质疑的一句定性是「固定 profile ⇒ 自我耦合」。它的**唯一**验证方式是：  
把 prof **退回固定路径**，看同样场景（先造一个残留 Edge 占住该 profile）下门禁是不是**真的又红**。  
实测：红了（B2 rc=1）⇒ 定性成立。**若不红，本批修法就没依据，必须撤回。**

**③ 一条报告口径被推翻**

九更 / 十更写「约 20 个门禁**共用** `Temp\cmv_d1\edgeprof`」。逐字取证：**当前没有任何门禁用它**  
（`cmv_d1` 只在 `nsfw_slim_check.py` 的**注释**里复述这句话；另一个是 `cmv_d1gate`，**不同路径**且已唯一化）。  
真固定的 **8 门各用各的目录** ⇒ **门与门之间不互耦**。  
但这个估数已被抄进 5 处（含代码注释与 4 个文档脚本）—— 抄了四轮的估数会被后来的读者当成硬事实。

**④ 四条自己的坑（都在 §六 纪律里登了号）**

1. **否定类判据会被「文档里的禁止性说明」骗到**：`_edge_util.py` 的 docstring 写着  
   「**严禁** `taskkill /F /IM msedge.exe`」⇒ 「不得出现 `/IM`」判成假绿（负控 `N93` 才抓出来）。  
   ⇒ 第三条口径 **`code_no_doc`**：剥注释 + **多行字符串**（≈docstring），**保留单行字符串**（真实取值在那儿）。
2. **路径是拼出来的**：8 门里有一半写 `os.path.join(BASE, "edgeprof")` ⇒ 窄正则 `[^)]*` 在第一个右括号截断  
   ⇒ 加变量链展开 `_expand_prof`（含 `tempfile.gettempdir()` 代换）。
3. **`B5` 把人为场景残留当泄漏**：B 段自己种的那 8 个场景 Edge 也在同一目录下 ⇒ 必须**双特征**计数。
4. **`ck()` 形参顺序**随手写成 `(name, cond)`、全篇却按 `(cond, name, extra)` 调用 ⇒ 断言名变 bool  
   （自己写的门禁，照样会写错 —— 这条跟 ε-9 的主题正好互相印证）。

**⑤ 零风险项**：清空 C 盘回收站（127,216 项 / 6.4 GB）由用户完成 ⇒ `delmode_check` 的 C7 探针恢复可用。

## V2.12.5（2026-09-20；**合入第三方支线的三个功能**（NSFW 内容安全 / 换根迁移 / 下载抹元数据）+ **我方 V2.10.9 之后的各批审计修复** + **BUG 修复：正向提示词重复**；**已打包发版**：exe + 桌面版 + 源码包 三件套）

> **版本口径（用户 2026-09-20 指定）**：本次修复**计入 V2.12.5**。V2.12.5 是合入第三方 `ComfyMediaViewer V2.12.2 源码.zip` 分支后的版本（`server.py` 的 `APP_VERSION`、`Cargo.toml`、`tauri.conf.json`、`frontend/index.html` 三处版本标识、`使用说明.md` 标题均已改到位）。
>
> **发版性质 —— 这是一次「存量收口型发版」**：V2.10.9（2026-09-18）之后的全部改动，都按「日常修复不打包」纪律**只改了源码、一直没出产物**，横跨**十几批**（体验批次 D3、审计首批 7 项、N-1、P1 批次甲/乙/丙/丁、门禁加固与订正、合入第三方 V2.12.2 支线、审计批次 α/β/γ、UI 批次 δ-1 / δ-2 / δ-2b / δ-2c，外加「门禁自身的一处假省事」「NSFW 随包决策」「提示词重复修复」）。本轮由用户「**全部发版，V2.12.5**」一次性收口 —— **三件套一起出**：① 单文件网页版 exe ② 桌面版 Tauri 壳 ③ 源码 zip。下表逐批列明，每批都有归档与门禁可查。
>
> **本版最该被记住的两件事**：① **NSFW 内容安全随包分发** —— 推理引擎（onnxruntime 3 个 DLL 35.8 MB）+ 模型（9.84 MB）都打进 exe，代价是**体积 14.5 MB → 实测 43.05 MB**（打包前按未压缩估算为约 60 MB，UPX 压完实际 43 MB），换来的是**装完即可用、不联网也能用**（离线可用是硬要求）；② **正向提示词重复修复** —— 见下文 §一，全库 9080 张隔离对比 `收益 0 / 丢失 0 / 改写 0`。

### 〇、版本沿革补账 —— **V2.11.0 → V2.12.2（第三方支线，还原）**

**这件事必须写清楚**：V2.11 / V2.12 **从来没有被任何一方落过版**。证据有三：  
① 第三方源码包 zip 名叫 V2.12.2，但**包内 `server.py` 的 `APP_VERSION`、`Cargo.toml`、`tauri.conf.json` 全是 `2.10.8`**；  
② 该支线的 `CHANGELOG.md` / `README.md` / `使用说明.md` **一律停留在 V2.10.8**，V2.11/V2.12 一个字没记（从桌面那份  
`ComfyMediaViewer V2.12.2 源码.zip` 里解出的三份文档已核对确认）；  
③ 我方于 2026-09-19 把该支线合入后，按用户指定直接落到 **V2.12.5**。

所以下表是**按支线自己的 5 份设计与审查文档 + 合并体检报告还原的演进脉络**（不是从他们的 CHANGELOG 抄的，  
因为那份文件根本没写）。每一行的依据都列在最右列，便于日后核对：

| 支线迭代        | 内容                                                                                                                                                                                                             | 依据                                                                                                              |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **V2.11.0** | **NSFW 内容安全起步**：新增 `nsfw.py`（341 行，onnxruntime 推理）+ `models/nsfw/nsfwjs.onnx`（10.3 MB，MobileNetV2 五类）+ `frontend/css/nsfw.css`；**三态显示**（隐藏 / 模糊 / 显示）；服务端算分 + 落盘缓存，`/api/list` 带字段；设置页新增「内容」页；大图模糊 + **人工纠正表** | `内容安全_NSFW检测与切换_设计方案.md`（抬头写明目标版本 V2.11.0）· 合并报告 §1.3                                                           |
| **V2.11.1** | **快速人工归类**（在大图 / 网格上直接把某张纠正成「安全 / 不安全」）                                                                                                                                                                        | 合并报告 §4.5（大图按钮组冲突一处注释）                                                                                          |
| **V2.11.3** | 缓存改**按根目录分文件**；扫描中切根时**中止落盘**（部分结果不白干，其他根不受牵连）；`defaults` 与 `drawings` 两类**不计入分数**                                                                                                                             | `代码审查_V2.11.x_NSFW更新代码_审查报告.md`（表 3 / 表 9 两条明写 V2.11.3）· 迁移设计方案 §关联                                             |
| **V2.11.4** | **五处修复**：`_load_nsfw_cache` 坏条目清洗 · `nsfw_fields` 加 `isinstance` 守卫 · `_save_nsfw_cache` / `_nsfw_migrate_legacy` 两处 tmp 清理 · `gallery.js` 的 `setNsfwManual` 大图守卫                                              | `代码审查_V2.11.x_NSFW更新代码_审查报告.md` §八（V2.11.4 已实施并验证）；`代码审查_V2.12.0_换根迁移_审计报告.md` §五第 81 条确认「V2.11.4 五处修复**全部在位**」 |
| **V2.12.0** | **换根迁移**：根目录被移动 / 改名 / 换盘符 / 换盘后，按**指纹匹配**把「NSFW 检测结果 + 人工纠正 + 收藏 + 标签 + 标记 + 最近浏览」迁回新位置；新增 `/api/root/migrate` 与 `/api/migrate_report`，设置页保留**手动兜底**入口                                                        | `根目录变更_标记找回与迁移_设计方案.md` §九实施记录（V2.12.0，已验证）                                                                     |
| **V2.12.1** | V2.12.0 的**审计修复**：抓 3 🟡 + 4 🔵，重点是「快照 → 重写 → 落盘」整段进各自表锁（并发 toggle 不再互相吞，实测 40 并发 **40/40 幸存**）、**切根即中止**、新旧同路径直接 400、迁移只写盘不刷内存（P13 定级不修）、手动 / 自动迁移共用 `running` 守卫                                             | `代码审查_V2.12.0_换根迁移_审计报告.md` §六修复落地记录                                                                            |
| **V2.12.2** | **下载抹元数据 + 下载保存位置**：新增 `strip_mp4_meta` / `strip_gif_meta` / `_mp4_boxes`（**等长清零**，不破坏 `moov` 偏移表）；抹除白名单 **4 → 6** 格式；新增 `/api/save_download` 与设置项「下载保存位置」；`X-Clean-Applied` 响应头让前端**如实报**有没有擦掉                | `下载抹除与保存位置_实施记录.md` · 合并报告 §1.3                                                                                 |

> ⚠️ **关于 V2.12.3 / V2.12.4**：经过以上核对，**这两个号没有对应的任何版本**（既不在支线也不在我方的史料里），  
> 只是 gap 区间的编号；合入后用户指定直接落 **V2.12.5**，跳号是有意为之，不是漏记。


### 〇·二、我方自 V2.10.9 之后的批次（同样计入 V2.12.5）

上一版**已发版**是 V2.10.9（2026-09-18）。之后按「日常修复不打包」纪律一直在改源码，这些改动一并计入 V2.12.5：

| 批次                                                          | 内容                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | 门禁 / 依据                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 体验批次 **D3**                                                 | V18 空状态等收尾；期间还抓出「目录下有子文件夹时 V18 空状态**整段不可达**」（`S.view` 含合成导航卡 ⇒ `!S.view.length` 恒假）并按**真内容**计数修复 —— ComfyUI output 按日期分层，**有子文件夹才是常态**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | `v4_batchD3_check`（116/116）· 见 `_artifacts/reports/v4_batchD3_20260918/`                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| 审计**首批 7 项**                                                | P0-1 / P0-2 / P1-1 / P1-5 / P1-8 / P1-9 / P1-21                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | `_artifacts/reports/audit_fix_20260919/README.md`                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **N-1** 系统回收站谎报失败                                           | `SHFileOperationW` 对**确实成功**移入回收站的文件也返回 `rc=2` ⇒ 长期误报失败                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | `_artifacts/reports/audit_fix_n1_20260919/` · 新增 `tests/p1bfix_recycle_check.py`                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| P1 **批次甲**（静默失败与数据安全）                                       | P1-2 回收站还原 partial 如实上报 · P1-3 `trash_gc` 保留天数可查可配可关 · P1-4 标记 / 最近记录写盘失败不再报假成功 · P1-6 脏值抗扰 · P1-7 查重未勾选补确认框                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    | `p1fix_batch_a_check` **31/31** · 负控 9/9                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| P1 **批次乙**（可访问性与布局）                                         | P1-14/15/16：快速连点换目录时**旧响应覆盖新签名**（`dirinfo` 缺陷令牌守卫）等                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | `_artifacts/reports/audit_fix_p1b_20260919/`                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| P1 **批次丙**（桥接）                                              | P1-31/32：桥接错误响应不再静默、取件超时主动放弃（客户端 release / 服务端同端口租约回收）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | `_artifacts/reports/audit_fix_p1bd_20260919/`                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| P1 **批次丁**（对话框语义层）                                          | P1-20b：`.bigMask` / `#catInputMask` 补 `role="dialog"` + `aria-modal="true"` + 焦点移入 / 归还                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | 同上                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 门禁加固与订正                                                     | G2 门禁「注入态跨 evaluate」偶发红（20 轮采样 20/20 抛 `window.__desc is not a function`）⇒ 注入挪到 B0 后 + 新增 B0b 校验、9 处探针改内联、B15 前置校验错误钩子 ⇒ **85 → 87 条**；另订正两条**在教错误做法**的旧门禁（`v4_batchD2_check` 34/34、`audit_fav_idx_check`）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | `_artifacts/reports/audit_fix_p1bd_20260919/`                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **合入第三方 V2.12.2 支线**                                        | 72 块改动 · 8 处冲突人工解决（一条「覆盖全部冲突」的元规则）· 保留我方 P0/P1/N-1 全部修复 · 新增 3 条门禁                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | 新增 `nsfw_check` **71** · `download_check` **22** · `root_switch_check` **7**；**全量 42 门 · 失败 0**（21m57s）；负控 **5/5**（含 `download_check` ffmpeg 探测的负控）                                                                                                                                                                                                                                                                                                                                                              |
| **审计批次 α**（静默失败与安全面，2026-09-20）                             | **P1-38** 写副作用 GET（`/api/pull` 等）拒跨站 —— 原先任意外网页面 `<img src="…/api/pull">` 即可**取走并销毁排队工作流**；**P1-39** 新增落盘日志 + `excepthook`（无控制台 exe 下崩溃不再「零痕迹」）；**P1-34** `restart_self` 改为**先起进程成功才关监听**（原先起不来就端口没了进程还在、界面死）；**P1-35** 壳内不再 `DETACHED_PROCESS`（原先重启出的后端成常驻孤儿）；**P1-36** 壳页启动失败提示去掉 `&&` 短路吞消息；**P1-37** 后端 exe 释放失败透出真因（原先 `let _ =` 吞错，升级时必现）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | 新增 `pAfix_batch_a_check` **76/76** · 负控 **8/8**（源还原 ALL CLEAN）· **全量 40 门 · 失败 0** · 归档 `_artifacts/reports/pAfix_a_20260920/`                                                                                                                                                                                                                                                                                                                                                                                   |
| **审计批次 β**（数据一致性与竞态，2026-09-20）                             | **P1-12** 卡片菜单停留期间列表刷新 → 菜单项**闭包存 path、点击时反查下标**（原先拿旧下标打开别人；查不到明确告知）；**P1-13** 改名/删标签后**内存与卡片 DOM 不同步** → 新增 `applyTagRenameLocal(map)`（子标签按**前缀就地推导**，不依赖异步的 `SUGGEST_TAGS`；最长前缀优先；改名后去重）；**P1-15** 切根后**旧索引线程仍回写** → 引入**代际令牌 `IDX_GEN`**（四道闸 + 异常闸，不 join 不 kill，旧线程自己闭嘴）；**P1-16** 数据目录迁移**可重入** → `ddBusy` 闸 + `finally` 复位；**P1-18** 批量贴标签 N×M 次请求且**计数谎报** → 服务端新增 `op:"add_many"`（一把锁一次落盘，返回真受影响的 `files`）；**P1-19** 失败集合比对用了**未归一化路径** → 改 `normPath(it.path)`；**P1-10/P1-11** 特殊列表**漏掉筛选链** → `promptSearch` 与 `favMode`/`recent`/`marked` 分支统一接上 `queryFilter` + 格式/元数据/工作流/日期；**P1-17** 标签联想**下标越界 + 猜测式取项** → `closeSug` 清干净、`showSug` 夹下标、Enter 取不到就落回输入原文                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | 新增 `pAfix_batch_b_check` **97/97** · 负控 **11/11**（源还原 ALL CLEAN）· 真浏览器 **24/24** · **全量 41 门 · 失败 0**（20m33s）· 归档 `_artifacts/reports/pAfix_b_20260920/`                                                                                                                                                                                                                                                                                                                                                         |
| **审计批次 γ**（桥接与桌面壳，2026-09-20）                               | **P1-33** 桥接「等 ComfyUI 前端就绪」造成 **30s 心跳黑洞 > 服务端 `BRIDGE_TTL(25s)`** → CMV 误判该页离线并**另开窗口**，用户拿到**两份工作流**。修法两处：① **解耦**——`tick()` 不再 `return apply(it)`（原先 `await` 链把 30s 等待挂在取件循环的 `busy` 上，其间**一个 `/api/pull` 都发不出**），改裸调用，`busy` 立刻释放、取件循环按 1.5s 节奏继续；② **补心跳**——`waitApp` 内每 `HEARTBEAT_MS(5000ms)` 打一拍 `/api/pull`（复用同一 `url()`：服务端对任何非空 `port` 都 `bridge_touch`，空轮询返回 `{"seq":0}` 也照样刷新「在线」）。解耦的副作用**同一件可能被并发重投** → 引入 `loading` 序号挡并发载入（双路解锁，异常路径也不漏）。`@version 1.2.0 → 1.3.1` + 文件头补 v1.3.1 段落说明预算/TTL 数量关系                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | 新增 `pAfix_batch_g_check` **45/45** · 负控 **8/8**（源还原 ALL CLEAN）· 真浏览器 **8/8**（关键证据：越过 `BRIDGE_TTL` 后端口**每拍仍在线**）· **全量 42 门 · 失败 0**（25m09s）· 归档 `_artifacts/reports/pAfix_g_20260920/`                                                                                                                                                                                                                                                                                                                           |
| **UI 批次 δ-1**（敏感内容文案 + 模糊卡片瘦身，2026-09-20；用户截图反馈）            | **① 文案不再直白**：工具条标签「成人内容」→「**敏感内容**」（含 `aria-label` / `data-tip` / `settings.js` 两处说明 / 两处 CSS 注释同步）；工具条那颗红眼睛**保留**（它是「这排按钮管的是被挡住的图」的颜色语义锚点）但 `filter:saturate(.6)` 降饱和 —— 只挂 `.nsfw-lbl .ic`（图标）不挂整块标签，避免文字一起发灰；红色令牌 `--err` 不动（卡片眼睛/大图眼睛共用，那里要满饱和示「危险」）。**② 模糊卡片瘦身**：中央遮罩 **4 层 → 2 层** —— 删掉冗余的 `.nv-rate`（红色 NSFW 徽标：整卡已糊+盖着遮罩）与 `.nv-show`（「显示」按钮：整层已可点），新增 `.nv-icon`（大号眼睛，接替徽标的视觉锚点），`.nv-ttl` 文案从状态描述改为**动作指令**「已屏蔽 · 点此查看」，`.nv-conf`（置信度）改 **hover 才淡入**，模糊态 `.wicon`（PNG/尺寸角标）**隐藏**（原先被挤到 `left:39px` 避让眼睛，正是拥挤源）。图标尺寸用 `clamp(34px,8.5cqw,62px)` 随卡片缩放（实测常规视口贴 34px 下限、撑到 660px 长到 56px）。**⚠️ 行为不变**：遮罩点击仍是「揭开这一张」（`NSFW_REVEAL.add`）**不是**打开大图 —— 历史上让遮罩吃掉首次点击会导致大图闸门永久失效，门禁 A10/T10 专门钉死                                                                                                                                                                                                                                                                                                                                                                                                                                          | 新增 `nsfw_slim_check` **75/75**（静态 16 + 实机 5 视口 × 10 项几何 + clamp 有效性 + hover + 揭开链路）· 负控 **10/10**（源还原 ALL CLEAN）· 预览多视口 **48/48** · **全量 44 门 · 失败 0**（26m35s）· 归档 `_artifacts/reports/d1_20260920/`                                                                                                                                                                                                                                                                                                             |
| **UI 批次 δ-2**（敏感内容「未检测」三态收口，2026-09-20；用户实报**假成功**）         | **用户原话**：「如果没有去设置页面运行模型建立数据库，首页的敏感内容切换是失效的，但是现在没有任何的提示」。实测比描述更糟 —— **不是置灰无反应，是假成功**：引擎装好（`available/enabled` 均真）但**一次没跑过检测**时，工具条三档是亮的、点了有反应（`blur→hide`）、还弹「已隐藏 NSFW 内容」，可**一张图都没被过滤**（列表里每张仍 `n="unknown"` ⇒ `isNsfw()` 恒假）。控件「报成功」而实际什么都没干，比直接置灰更糟 —— 用户会以为图已安全。**病根**：判据把两件事混成一件 —— `nsfwOn()` 只问「引擎装没装好」，没问「跑没跑过」。**修法**：拆成三态（`state.js` 新增 `nsfwScanned()` / `nsfwReady()` / `nsfwNoEngine()`，`nsfwScanned` 按 `counts.nsfw+sfw+unknown > 0` 判、**不用 `done>0`**（那是收集阶段进度，会误判））：① **未检测（琥珀 `--warn` 系，不降透明度）** —— 三档**仍可点**，点击由 `setNsfwMode` 前置闸门拦下：**不写 `NSFW_MODE`、不写 localStorage**，只弹 `toastAction` 提示 + **[去开启]** → 自动开设置页内容页签 + 「开始检测」脉冲高亮（`.flash`，`prefers-reduced-motion` 下不动画）；② **未装引擎（`--err` 灰 + `saturate(0)` 去色）** —— 按用户补充要求「未安装插件时敏感内容的红色也变成灰色」，红眼不再冒充「正在保护」；同时 hover 也不得点亮回红；只说明原因、**不给可点按钮**（无路可走别画按钮）；③ **就绪 → 正常**，且扫描完成的**第一拍自动转回正常态**（`nsfwSyncUI` 里 `scanPulsed` 闩）并收起设置页警示行。**连带收紧**：`nsfwFilter` 闸门 `nsfwOn()→nsfwReady()`（这是假成功的直接根因）、`viewer.js` 大图「标为 NSFW」按钮同改（未检测时标了也没有视觉变化）、工具条点击**去掉 early-return**（原先在这里漏掉「未检测」态）、快捷键 `N` 未就绪时也 `preventDefault` 并给出路（不许静默吞键）、设置页新增 `#nsfwModeWarn` 琥珀警示行说明「为什么不生效 + 怎么办」 | `nsfw_slim_check` **136/136**（新增静态 D 段 20 条 + 实机 E 段 15 条 + **元断言 Z 段 2 条**：两态真实 computed 颜色 / hover 不变红 / 行为闸门「模式不被改」+「弹出可点出路」+「去开启真的开出设置页并落在内容页签」/ 就绪态「不外挂任何滤镜」）· 负控 **20/20**（新增 T11–T20：恒真 / `done>0` / 退回 `nsfwOn` / 去色回退 / 琥珀回退 / 警示行删除 / early-return 复活 / 出路删除）· 预览页 `dev/nsfw_3state_preview/三态方案预览.html`（浅深双主题四态对照）· **全量 44 门 · 失败 0** · 6 个核心文件的 md5 基线另存 `_artifacts/_d2_baseline.md5`（本项目无 git，手改后无参照）· 门禁新增 **Z 段元断言**（自检：禁止再用未剥注释的 `css` 原文匹配，防「注释冒充代码骗绿」）· 归档 `_artifacts/reports/d2_20260920/` |
| **UI 批次 δ-2b**（遮罩打开方式收紧，2026-09-20；用户反馈**误触**）              | **用户原话**：「我觉得整图全局任何地方点击都能解开屏蔽有点不妥，很容易误触，还是改成解开屏蔽和恢复都要通过左上角的红色眼睛，顺便也把中间的文案改了，删除点此查看，眼睛图案上加上一个×」。**改动**：① 遮罩从 `pointer-events:auto`（整层可点）**改回 `none`** —— 退化成纯视觉层，点哪都没反应，从根上消掉误触；`gallery.js` 里遮罩自己的 `onclick` 一并删除，揭开/恢复**只走左上角那颗红眼**（此前是两套入口）。② 中央文案 `已屏蔽 · 点此查看` → **`已屏蔽`** —— 遮罩既然不可点，再写动作指令「点此查看」就是骗人（点了没反应）；「怎么打开」改由遮罩的 `data-tip` 悬停气泡承担（「点左上角的眼睛单独查看这张」），不占版面、入口也不丢。③ 中央图标 `eye`（纯眼睛）→ **新增 `eyeHide`（眼睛+×）** —— 配「已屏蔽」纯状态描述，一眼就是「看不了」。**⚠️ 关键取舍**：`eyeHide` 是**新增图标**，**没有改 `eyeOff`** —— 后者（睁眼+斜杠）还被「标为 NSFW」按钮/菜单共用，那是「标记分类」语义、不是「揭开/遮挡」，改它会串味。④ 大图左上角眼睛（`viewer.js`）同步改用 `eyeHide`，与卡片同一套规则。**负控方向随之反转**（旧 T6/T10 断言的是「整层可点」，现在断言「不可点 / 无 onclick」）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | `nsfw_slim_check` **144/144**（A5/A5b 改判 `pointer-events:none`、**A10 遮罩无 onclick**、A10b 有 data-tip、A11 图标=eyeHide、A11b 文案=已屏蔽且非注释代码不含「点此查看」、A11c 大图同步、A12/A12b 图标集新增 eyeHide 且 eyeOff 未动；B 段 5 视口实测 `pointer-events:none`；**B_reveal0 点遮罩不揭开**）· 负控 **22/22**（T6 改回可点 / T10 加回 onclick / **T10b × 丢了** / **T10c 文案回退**）· 预览页 `dev/nsfw_3state_preview/遮罩改版预览.html`（改前/改后/已揭开 三态对照）· **全量 44 门 · 失败 0** · 归档 `_artifacts/reports/d2b_20260920/`                                                                    |
| **UI 批次 δ-2c**（遮罩图标回退 + 顺带修复一处遗留破损，2026-09-20；用户反馈**图标太花**） | **用户原话**：「眼睛图标不要带×了，还是回到之前的斜杠版本吧」。**改动**：① 遮罩中央图标从 δ-2b 临时加的 `eyeHide`（眼睛+×）**回到 `eyeOff`（斜杠眼）**，并**连 `eyeHide` 的图标定义一起删掉** —— 留着它，以后很容易又被哪处 `ico("eyeHide")` 悄悄捡起来（这正是 δ-2b「另造一枚」埋的隐患）。**两个状态同形**（盖着是斜杠眼、揭开也是斜杠眼），按下只换态不换图。② 大图左上角眼睛（`viewer.js`）同步回 `ico("eyeOff")`。**⚠️ 顺带修复一处「不是本次改动」的遗留破损**：`nsfw.css` 里未检测态红眼的基础降饱和规则 `filter:saturate(.6)` 曾被改成 `filter:none`（δ-1 的「工具条红眼降饱和 60%」设计意图丢了），而同一段注释、`noengine` 的「必须排在它之后」注释、`#nsfwCtl.undetected .nsfw-lbl:hover .ic{filter:saturate(.6)}`、门禁 A6 + 两条实测断言**全都仍在假设它存在** ⇒ 门禁 141/3。修为 `#nsfwCtl.undetected .nsfw-lbl .ic{filter:saturate(.6)}`，三态滤镜链复正：**就绪＝本色红（none）/ 未检测＝降饱和 .6 / 未装引擎＝saturate(0) 去色**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | `nsfw_slim_check` **144/144**（A11 改判「=斜杠眼 eyeOff」、A11c 改判大图 `ico("eyeOff")`、**A12 反向断言图标集里不再有 eyeHide**、A12b eyeOff 未被改形）· 负控 **24/24**（**T10b 改判「改回眼睛+×」**、**T10d 图标集塞回 eyeHide 定义**、**T7a/T7b 拆成正反两条**：未检测态降饱和丢失 / 就绪态被挂上降饱和）· **全量 44 门 · 失败 0** · 预览页 `dev/nsfw_3state_preview/遮罩改版预览.html`（三态对照，图标已同步斜杠眼）· 基线 `_artifacts/_d2c_baseline.md5` · 归档 `_artifacts/reports/d2c_20260920/`                                                                                                                        |
| **门禁自身的一处「假省事」**                                            | `download_check` 找 ffmpeg 时**只搜两层**（`LOCALAPPDATA/*/*/ffmpeg.exe`），而本机 ffmpeg 实际在一层（`%LOCALAPPDATA%\oopz\ffmpeg.exe`），早年靠 `Application Data` junction 凑成两层才搜到 ⇒ mp4 那 6 条（等长清零 / 元数据读取 / framemd5 逐帧一致）**一度整段走 SKIP**。给候选补一层后恢复 **22/0/0**。教训：**SKIP 必须单独计数**，否则「42 门全绿」会把这段覆盖空白一起吞掉                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | 负控：去掉那一层候选 ⇒ 立刻回到 `16/0/1`，且 `framemd5` 断言从输出里消失                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **NSFW 随包决策（1A / 3进）**                                      | `ComfyMediaViewer.spec`（`excludes=[]` + `datas` 收 `models/nsfw/*.onnx`）、`models/nsfw/README.md` 改「随包分发 · 离线可用是硬要求」、`dev/_v2125_src_pack.py` 收 `.onnx` 且兜底断言反向为 `assert _onnx`、`nsfw.py` 冻结态文案改「本版未打进推理引擎（构建环境缺依赖）」、`tests/nsfw_check.py` 口径同步 —— **五处必须联动**，否则「界面说的话」与「包里有什么」会对不上。代价：exe **14.5 MB → 实测 43.05 MB**（onnxruntime DLL 3 个 35.8 MB + numpy ≈ 15 MB + 模型 9.84 MB，打包前估约 60 MB，UPX 压完 43）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | 五文件联动校验 `tests/nsfw_check.py`；详见当轮工作记录「P3-D 决策翻转补丁」                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **提示词重复修复**（本次）                                             | 见下文 §一                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | `display_cache_dedup_check` **11/11** · 全库隔离 **0 丢失 / 0 改写**                                                                                                                                                                                                                                                                                                                                                                                                                                                     |

> 补账所需的原始资料按版本归档在 **本对话检索路径**：`_artifacts/reports/merge_v2122_20260919/`  
> （包清单 / 四份比对 / 分叉矩阵 / 72 块改动 / 冲突逐条定位 / 42 门回归输出）与各 `_artifacts/reports/audit_fix_*_20260919/`。

### 一、修复：正向提示词重复（同一段正文出现两遍）

用户反馈（2026-09-19）：V2.10.9 读取 Krea2 工作流出的图，**正向提示词框里正文重复了一遍**。

**症状量（实测）**：

| 样图                                    | 修复前正向长度 | 修复后        | 变化               |
| ------------------------------------- | ------- | ---------- | ---------------- |
| `Krea2-2ST-20260919192244_00001_.png` | 2815 字  | **1407 字** | −1408（正好一份 1407） |
| `Krea2-2ST-20260919194213_00001_.png` | 2377 字  | **1188 字** | −1189            |
| `Krea2-2ST-20260919194657_00001_.png` | 2297 字  | **1148 字** | −1149            |

**根因（后端解析，不是前端渲染）** —— 该工作流的条件链路是：

```
KSampler.positive → [25] CLIPTextEncode（text 是连线）
   → [145] easy showAnything   text = "A+B 完整句"    ← 显示节点运行时把内容写回 widget 的【缓存副本】
                               anything = 连线 →
      [142] CR Text Concatenate → [143] CR Text "A" + [144] CR Text "B"   ← 真正的原文
```

`_walk_nodes` 是「访问本节点 → 继续回溯**所有**连线」，于是 145 的缓存收一遍、143/144 的原文又各收一遍，  
结果就是 `A+B / A / B` 三块拼起来，**中文正文出现两次**。凡是「把上游内容写回 widget」的显示节点  
（`easy showAnything`、`ShowText|pysssss` 的 `text_0`、CR 系列显示节点……）都会有这个现象。

**改法**（`server.py` 的 `collect_texts.visit()`）：

| # | 改动                                                                                                                              | 目的                                        |
| - | ------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| 1 | class_type 含 `show` / `display` 且该节点**还有可回溯的连线输入**（`_links_ahead()`，与 walk 同一套 `stop_keys`）⇒ **跳过缓存副本**，只收上游原文（含 `text_N` 多块分支） | 从源头消除重复，不靠事后比对内容去重（内容包含判断会误删用户**故意重复**的词） |
| 2 | **首轮收不到任何文本**时把 `cache_ok` 置 True 再走一遍（旧行为兜底）                                                                                   | 孤立缓存节点不会被收空 ⇒ 实测 `丢失 = 0`                 |

**验证**：

| 项目                                        | 结果                                                                                          |
| ----------------------------------------- | ------------------------------------------------------------------------------------------- |
| 全库隔离对比（旧模块 vs 新模块，G 盘图库 9080 张）           | `same = 18160` · **收益 0 / 丢失 0 / 改写 0**                                                     |
| 新增门禁 `tests/display_cache_dedup_check.py` | **11 / 11 PASS**（含**负控**：旧模块解析同三张图必然出现重复块，200% 会红）                                          |
| 既有门禁回归                                    | `prompt_textn_check` **32/32** · `prompt_fix_check` **9/9** · `copy_prompt_check` **25/25** |
| 归档语料                                      | `_artifacts/prompt_dedup/` 3 张（**图库里一张该工作流样本都没有**，必须留作回归）                                   |
| 备份                                        | `backup/backup_before_displaydedup/server.py`                                               |

**遗留（已知、未处理）**：`_walk_nodes` 用栈（LIFO），多源头时**收块顺序与输入顺序相反** —— 本例显示成「正文在前、风格词在后」，而工作流里 `CR Text Concatenate` 是 `text1 + text2`（风格词在前）。只影响阅读顺序、不影响内容；要改成输入顺序得动遍历顺序，属独立改动，先量再改。

### 二、本版改动文件

| 文件                                                   | 说明                                                         |
| ---------------------------------------------------- | ---------------------------------------------------------- |
| `server.py`                                          | `collect_texts.visit()`：显示类节点缓存去重 + `cache_ok` 兜底（唯一功能性改动） |
| `tests/display_cache_dedup_check.py`                 | **新增**门禁（11 项，含负控与内存构造的兜底用例）                               |
| `dev/probe_display_dedup.py`                         | **新增**全库旧/新逻辑隔离对比脚本                                        |
| `_artifacts/prompt_dedup/*.png`                      | **新增** 3 张样图回归语料                                           |
| `doc/CHANGELOG.md` · `doc/使用说明.md` · `doc/README.md` | 文档计入 V2.12.5                                               |

### 三、发版产物（2026-09-20，**已打包发版** —— 全三件套）

用户指令「全部发版，V2.12.5」⇒ 按「全部 = 三件套」口径一次出齐：

| 产物          | 路径                                                  | 说明                                                                                             |
| ----------- | --------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| 单文件网页版 exe  | `dist/ComfyMediaViewer V2.12.5.exe`                 | **43.05 MB**（V2.10.9 的 15.2 MB → 约 43 MB：onnxruntime 3 个 DLL + numpy + 模型 9.84 MB 都在包里，UPX 已压） |
| 用户说明书 docx  | `dist/ComfyMediaViewer V2.12.5使用说明.docx`            | 由 `build_manual.py` 从 `doc/使用说明.md` 整体生成（md 唯一内容源）                                             |
| 桌面版 Tauri 壳 | `dist-desktop/ComfyMediaViewer Desktop V2.12.5.exe` | sidecar（后端 exe）替换后 `cargo build --release` 重编 —— **编译期嵌入，换文件不重编无效**                            |
| 源码 zip      | `ComfyMediaViewer V2.12.5 源码.zip`                   | 73 项（其中桌面端 12 项），**含模型权重**（决策 3）                                                               |
| 介绍页         | `ComfyMediaViewer V2.12.5 介绍.html`                  | 在 V2.10.9 页基础上改版本号 + 插入本版亮点段                                                                   |

旧版产物一律移入 `backup/`（V2.10.9 的 exe / docx / 介绍页）。

### 四、验证（发版前门禁）

回归驱动 `dev/v2125_regress.py`（= `auditfix_regress.py` 的 44 门全集 + 本版四件套 + 介绍页多视口），  
产物归档 `_artifacts/reports/v2125_release_20260920/`。四件套门禁从 `tests/v2109_*` clone 后  
**替换掉版本特化的硬断言**（图标数 61→63、`#3B6BE0` 聚焦色、`eyeHide` 等），  
改锚点围绕本版真实变化（NSFW 三态与随包 / 提示词去重 / 图标回退 / 换根迁移 / 下载抹元）。

## V2.10.9（2026-09-18；存量收口 —— **D1 交互手感** + **D2 可访问性与提示** + **标记角标修复** + **G1 浮层与滚动** + **G2 读屏硬伤**；**全三件套已发版**：网页版 exe + 桌面版 + 源码包，附说明书与介绍页）

> **本版性质 = 存量收口**：V2.10.8 之后落地的 5 批改动（D1 / D2 / 标记角标修复 / G1 / G2）**全部只改源码、从未打包**（按发版纪律「日常修复不打包」）。这一版一次性把 5 批发出去。  
> ⚠️ **版本口径**：从 V2.10.8 升 V2.10.9（用户指定，+0.0.1）。⚠️ 经核对，D1 / D2 / 标记角标修复此前确实未随 V2.10.8 发出（V2.10.8 源码包内 D1 的 `rng-track` / `mkCrumbs` / `--t-int` 特征均为 0 命中），故本版一并收口。

### 一、本版包含的 5 批（根因、改法、门禁见下方同名段落）

| # | 批次                                  | 一句话                                                          | 本批门禁                                                                                          |
| - | ----------------------------------- | ------------------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| 1 | **体验批次 D1**（V33尾 / V32 / V35 / V37） | 交互手感：按下遮罩 / 自绘滑块 / 面包屑                                       | `tests/v4_batchD1_check.py` **73 / 73**                                                       |
| 2 | **体验批次 D2**（V31②③ + V16 出口）         | 提示气泡收口 + 无文字按钮 `aria-label`                                  | `tests/v4_batchD2_check.py` **32 / 32** · `v31_tip_step1_check` **56 / 56**                   |
| 3 | **标记角标修复**                          | 标记后角标被「滞后统计快照」抹掉                                             | `tests/mark_badge_check.py` **5 / 5**                                                         |
| 4 | **体验批次 G1**（V38 / V39）              | 浮层 `inert` 冻结背景 + 滚动条占位                                      | `tests/v4_batchG1_check.py` **49 / 49**                                                       |
| 5 | **体验批次 G2**（V40–V43 + V16①②③ + V19） | 读屏硬伤：状态播报 / 列表语义 / ARIA 收口 / `sr-only` / roving / 焦点陷阱 / 对比度 | `tests/v4_batchG2_check.py` **85 / 85** · `contrast_wcag_check` **PASS 21 / FAIL 0 / SKIP 4** |

### 一六、发布后文档复核（2026-09-18 收尾）

三件套发出后，对**用户可见文档**做了一轮复核与重构（**只动文档，不动任何源码 / 不改产物版本**）：

| 文件                                       | 问题                                                                                                                                 | 处理                                                                                                                                        |
| ---------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `ComfyMediaViewer V2.10.9 介绍.html`       | ① V2.10.9 只有一句话总结 + 4 张薄卡片，与前面版本体例不符；② **页脚版本号仍写 `V2.10.8`**（真 BUG）                                                                | ① 5 批展开为 **7 张亮点卡**（讲人话讲收益）；② 页脚改 `V2.10.9`；③ 首屏段落补全五批小结。**卡片 61 → 64**                                                                   |
| `doc/使用说明.md`                            | 「本版亮点」首条起于 V2.10.8，V2.10.9 只出现在「历史摘要」                                                                                              | 置顶**补写 7 条 V2.10.9 亮点**（按前版体例）。630 → 659 行                                                                                                |
| `dist/ComfyMediaViewer V2.10.9使用说明.docx` | 未含上述补写                                                                                                                             | 由 `build_manual.py` 重新生成（**73025** 字节）；`v2109_docx_verify` **10 / 10**                                                                    |
| `doc/UI优化与美化构想.md`                       | ① **append-only 写法**：开头压了 10 个「时间线补记」块，没有「做了哪些 / 还剩哪些」的总视角；② **状态标记陈旧**（V23/V24/V25/V26/V32/V33/V35 实际已落地，文中仍标未做）；③ 缺 V44–V51 详案小节 | ① 重写开头为 **§ 进度总账表（V1–V51）** + **§ 批次时间表** + 精简 §〇 体检结论；② 修正 **11 处小节标题 + 3 处父级标题**的状态；③ 补写 **8 个小节**（V44–V51）；④ 修掉重复的「§九」编号。1146 → 1244 行 |
| `tests/intro_multi_viewport.py`          | 卡片数期望值随内容变化                                                                                                                        | 期望 `.item` **61 → 64**；门禁 **9 / 9 PASS**                                                                                                  |

**总账表口径**（截至 V2.10.9，V1–V51 共 51 条）：✅ **已落地 33** · ⬜ **未做 13** · ❌ **已证伪 3** · ⏸ **已降级 1** · （**V36 预留未分配**）。

> ⚠️ 复核时发现总账小结初稿写「已落地 30」但表内实为 **33**（V39 既出现在「视觉语言」又出现在「补录」组，重复且 V40/V41 漏计）—— 本次一并订正，并删除 V39 重复行。

### 二、发版产物（2026-09-18，**已打包发版** —— 全三件套）

| 产物      | 路径                                                  | 说明                 |
| ------- | --------------------------------------------------- | ------------------ |
| 网页版 exe | `dist\ComfyMediaViewer V2.10.9.exe`                 | 单文件                |
| 桌面版     | `dist-desktop\ComfyMediaViewer Desktop V2.10.9.exe` | Tauri 壳            |
| 源码包     | `ComfyMediaViewer V2.10.9 源码.zip`（工程根）              | 含桌面端源码             |
| 说明书     | `dist\ComfyMediaViewer V2.10.9使用说明.docx`            | 由 `doc/使用说明.md` 生成 |
| 介绍页     | `ComfyMediaViewer V2.10.9 介绍.html`（工程根）             | 单页物料               |

### 三、验证（发版前门禁全绿）

> **全量门禁**：`tests/v2109_e2e_check.py` **180 / 180**（exe 端到端：版本四连 + 令牌/图标/动效锚点 + G1/G2 浮层与读屏锚点 + 多视口 0 溢出）；`tests/v2109_src_verify.py` **114 / 114**（源码包完整性 + md5 一致 + 禁止项 + 文档/源码锚点）；`tests/v2109_docx_verify.py`（说明书与 md 同源、版本一致，见 Phase E）。  
> **既有批次门禁回归全绿**：`v4_batchG1_check` 49/49 · `v4_batchG2_check` 85/85 · `v4_batchD1_check` 73/73 · `v4_batchD2_check` 32/32 · `mark_badge_check` 5/5 · `contrast_wcag_check` PASS 21 / FAIL 0 / SKIP 4。

## V2.10.8（2026-09-17；体验版 —— **设计令牌体系收官**（V23–V26）+ **V4 图标体系全量落地**（四批 · 165 处字符图标 → 矢量）+ **信息密度与动效**（V8 详情分层 / V28 视图转场 / V15 骨架 / V29 时间轴竖轴 / V14 微反馈）+ **左侧栏折叠卡顿修复**；**全三件套已发版**：网页版 exe + 桌面版 + 源码包，附说明书与介绍页）

用户口径（2026-09-17）：

- 「全部发版，版号 2.10.8」

**版本号口径**：本版**不加新功能、不改数据口径、不改交互契约** —— 7 个工作批全部落在**体验线**  
（令牌 / 图标 / 密度 / 动效）外加一个折叠手感的 BUG 修复。按版本规则本应按**功能号**计  
（V2.10.7 → V2.11.0），但**用户指定 2.10.8**，故以用户指定为准：源码、壳工程、文档一律以 **2.10.8** 落版。

> ⚠️ **本版的性质是「存量收口」**：V2.10.7 发版之后落地的 7 批改动**全部只改源码、从未打包**  
> （按发版纪律「日常修复不打包」）。因此这一版**一次性把 7 批发出去** ——  
> 从 V2.10.7 升上来的用户会同时看到**令牌 / 图标 / 密度 / 动效 / 折叠手感**五类变化。

### 一、本版包含的 7 批（根因、改法、门禁见下方同名段落）

| # | 批次                  | 一句话                                                                    | 本批门禁                                                  |
| - | ------------------- | ---------------------------------------------------------------------- | ----------------------------------------------------- |
| 1 | **体验批次 A**（V23–V26） | 令牌体系收官：语义色拆成「当底色用 / 当文字用」两套、视觉特效令牌化、裸值与「半令牌」收敛、焦点环统一                   | `tests/v23_batchA_check.py` **89 / 89**               |
| 2 | **体验批次 1**（V4）      | 卡片 / 目录卡 / 列表 / 右键菜单 / 分类菜单 / 时间轴箭头 图标化；`ICO` **28 → 41**              | `tests/v4_batch1_check.py` **85 / 85**                |
| 3 | **体验批次 2**（V4）      | 大图顶栏与对比页 图标化（含视频条 6 键、动态状态 ▾↔▴ / 🔊↔🔇 / ☆↔★）；`ICO` **41 → 54**        | `tests/v4_batch2_check.py` **81 / 81**                |
| 4 | **体验批次 3**（V4）      | 弹窗 / 菜单 / 目录选择器 / 回收站 / 标签 / 筛选 chip 图标化，19 处字符 → 矢量；`ICO` **54 → 59** | `tests/v4_batch3_check.py` **57 / 57**                |
| 5 | **体验批次 4**（V4）      | 左栏与空状态图标化 —— **V4 收官批**；`ICO` **59 → 61**                              | `tests/v4_batch4_check.py` **44 / 44**                |
| 6 | **体验批次 C**          | V8 详情面板三层卡片 · V28 视图转场 + 缩略图渐进 · V15 骨架 · V29 时间轴竖轴与时间点 · V14 操作微反馈    | `tests/v4_batchC_check.py` **57 / 57**                |
| 7 | **左栏折叠卡顿修复**        | 折叠位移由 `width` 改 `margin-left`，消掉第 0 帧三类瞬跳与内部逐帧重排                       | `tests/left_fold_check.py` **48 / 48**（5 档视口 × 3 字号档） |

### 二、图标体系（V4）收官口径

- `ICO` 图标集：**28 → 61**（四批净增 33 个）。全部 `viewBox="0 0 16 16"`、`stroke-width:1.5`、外廓极径 **≤ 7.0**；
- 累计换掉**字符 / emoji 图标 165 处**。仅剩两类**有意豁免**：`<option>` 里放不下 svg（下拉项去掉装饰字符）、说明文案里的符号；
- `ico(name, cls)` 统一输出 **`data-i="<name>"`** —— 门禁从此能**直读图标名**做断言，不必再靠截图目测。

### 三、一条必须留档的发版事实：V2.10.7 桌面版不含批次 A 的壳页改动

`dev/v23_shell_tail.py`（体验批次 A）在 **2026-09-16 19:41** 改了 `tauri-app/frontend/index.html`  
（壳页 `--brand-grad` / `--glow-ac` 令牌化，与应用侧品牌方块对齐），而 **V2.10.7 的桌面版是当天 12:40 打的**  
（`dev/pack_v2107_desktop_try3.py`）。壳页内容是 **`tauri-build` 编译期嵌入**的，换文件无效 ——  
所以**已发布的 V2.10.7 桌面版不含这次同步**（它的壳页仍是裸渐变值）。

**本版重编 Rust 时自然补上** ⇒ V2.10.8 桌面版是**第一个带壳页品牌令牌同步**的版本。

> 这类「源码改了、产物没重打」的窗口期，只在**桌面版**出现（网页版 exe 是运行期读 `frontend/` 整目录，  
> 只要重打就同步；桌面壳页却是编译期嵌入）。以后**改壳页必须重编 Rust**，无论后端有没有动。

### 四、发版产物（2026-09-17，**已打包发版** —— 全三件套：网页版 exe + 桌面版 + 源码包，附说明书与介绍页）

| 产物      | 路径                                                  | 大小 / 说明                                                                             |
| ------- | --------------------------------------------------- | ----------------------------------------------------------------------------------- |
| 网页版 exe | `dist\ComfyMediaViewer V2.10.8.exe`                 | 15,199,257 B（PyInstaller 单文件，`frontend/` 整目录嵌入）                                     |
| 桌面版     | `dist-desktop\ComfyMediaViewer Desktop V2.10.8.exe` | 23,279,104 B（壳 `09b3f4e2cc65`，内嵌 sidecar `84c9cbc27646`）                            |
| 源码包     | `ComfyMediaViewer V2.10.8 源码.zip`                   | **61 项**（根 8 + `frontend/` + `doc/` + `tools/` + 桌面端 Tauri 壳 12 个源文件）· **约 796 KB** |
| 说明书     | `dist\ComfyMediaViewer V2.10.8使用说明.docx`            | 70,647 B（由 `doc/使用说明.md` 经 `build_manual.py` 整体生成）                                  |
| 介绍页     | `ComfyMediaViewer V2.10.8 介绍.html`                  | 28,975 B                                                                            |

> **源码包体积只记到 KB 级**：`CHANGELOG` 本身就在源码包里，写**精确字节数**会让「记的数」改变「包的大小」—— V2.10.8 实测 f(n) 恒落在 814728–814733，与 n 永不相交，**不动点不存在**，任何交替回填都会在 ±1 字节上振荡。精确字节数与 md5 记在包外的 `_artifacts/reports/v2108_release_20260917/README.md`。
>
> 旧版（V2.10.7 的 exe / docx / 源码 zip / 介绍页）已归档至 `backup\`。  
> 验证：网页版 `tests/v2108_e2e_check.py`、源码包 `tests/v2108_src_verify.py`、  
> 桌面版 `tests/v2108_desktop_check.py`、说明书 `tests/v2108_docx_verify.py` 全绿。

## （**已随 V2.10.9 发版**）体验批次 G1 —— 浮层与滚动（V38 浮层冻结背景 + V39 滚动条占位）

> **本批开头先做了一件更重要的事**：原计划的「浮层滚动锁 / `overscroll-behavior` / 渲染提示」三条依据  
> **经实测全部不成立**（本项目**第 3 次**踩同一坑，前两次是 V33 / V34）⇒ 只落地实测站得住的两条。见 §二。
>
> 另：本轮的「UI 美化还剩什么」全量审核**新挖出 14 条此前任何构想文档都没有的缺口**，  
> 已编号 **V38–V51** 补录进 `doc/构想总览.md` §三 章七（含本节的两条）。

### 一、改了什么（2 处）

| # | 条目                | 改动                                                                   | 实测依据                                                                                              |
| - | ----------------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| 1 | **V38 浮层打开时冻结背景** | `frontend/js/app.js` 新增 `attachInert()`：全屏浮层开启时给背景加 `inert`，关闭时移除    | 改前**大图打开后连按 14 次 Tab，14/14 全部落到背景**（`#btnUp` → `#qmode` → `#q` → `#btnRefresh` …）⇒ 键控用户会迷失到看不见的层里 |
| 2 | **V39 滚动条占位**     | `frontend/css/gallery.css` 的 `#gridwrap` 加 `scrollbar-gutter:stable` | 改前 220 项溢出时 `clientWidth=1298`、筛到 10 项不溢出时 `=1308` ⇒ **内容横向跳 10px**（每改一次筛选条件卡片都抖一下）               |

**V38 实现要点**：

- **一处收口**，不在 4 个文件的开合函数里逐个加 —— 开合点分散在 `settings.js` / `viewer.js` / `nav.js` / `batch.js`，  
  逐个加必漏（D2「同一件事的两个出口必须同批做」的同款教训）。用 `MutationObserver` 盯 `class` 变化  
  （`attributeFilter:["class"]`；我们只写 `inert` ⇒ **不自激**），`rAF` + `setTimeout(60)` 双排程合并密集渲染。
- **判据统一走 `.on` 类**（`#lb` / `#cmp` / `#setMask` / `#hintMask`）—— 别按 HTML 属性猜，见 §三.1。
- **逐元素显式幂等设置**：`top` / `main` / `left` / `content` / `bot` 每次都写一遍（**不写「仅当 X 才设」的分支**），  
  避免任何一条路径漏掉解冻、把界面永久冻死。
- **两条边界**：① `#left`（窄屏抽屉本体）与 `#leftTgl`（开合开关）在抽屉模式下**必须留活**，否则抽屉里点不动；  
  ② `#toastStack`（读屏播报出口）与 `#batchBar`（批量操作条）**永不冻结**。

### 二、⚠️ 实测推翻的三组依据（**未做，留档**）

| 原判据                                                           | 实测结论                                                                                                                                                                                                                                                                                    |
| ------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 「浮层背景仍能滚 —— body 滚动锁 0 处、`overscroll-behavior` 0 处」           | ❌ **不成立**。四种场景全部实测**无穿透**：① 宽屏左栏滚到底继续滚 ② 大图舞台滚轮 ③ 大图 `PageDown`/空格 ④ 窄屏抽屉滚到底继续滚 —— `#gridwrap.scrollTop` 均**纹丝不动**。根因：主滚动容器 `#gridwrap` **不在任何浮层的祖先链上**（`#lb` / `#left` 都是 `fixed` 且为 `body` 子元素）⇒ scroll chaining 无处可去；窄屏另有 `#navBack` 遮罩挡着。⇒ **不做**（触控板惯性滚动无法在本机 headless 复现，不作为排期依据） |
| 「渲染提示 `will-change` / `contain` / `content-visibility` 全 0 处」 | ❌ **不做**。桌面机 220 项实测与浮层动画**均无掉帧表现**。「属性没写」≠「有问题」                                                                                                                                                                                                                                        |
| 「`@container` / `@media print` / 快捷键集中表」                      | ⏸ 未做（属 **G6 结构工程**，收益偏长期）                                                                                                                                                                                                                                                               |

> ⚠️ **这是本项目第 3 次「静态扫到 0 处 ≠ 用户真会遇到问题」**（前两次：V33 过渡补齐、V34 滚动条统一）。  
> 纪律收紧：**凡「某属性 0 处」型判据，排期前必须做运行期实测**（已写进 `doc/构想总览.md` §三 补录口径）。

### 三、踩到的坑（三条都是**作者自己的**，且全靠门禁抓出来）

1. ⚠️ **判据不能按 HTML 属性猜**：`#setMask` / `#hintMask` 的 `hidden` **只是「首帧不闪」的初始态** ——  
   `settings.js:1054` / `1381` 明写 `mask.hidden=false;`「hidden 只作初始态；开合一律走 `.on` 才能过渡」。  
   首版按 `hidden` 判 ⇒ 初始化时该属性已被移除 ⇒ 判据**恒为「开着」** ⇒ 背景一上来就被**永久冻死**。  
   门禁首轮 B1 红（`setHidden:false hintHidden:false`）；用 `Page.addScriptToEvaluateOnNewDocument`  
   装了**从文档创建开始**的 `inert` 变化日志，看到「只在 t=74 SET 一次、之后再无变化」才定位到根因。  
   **修法**：判据回源码核对，统一走 `.on`（与同文件 `isOpen()` 同源）。
2. ⚠️ **`inert` 是继承语义，断言不能用「自身属性」**：`#leftTgl` 在 `#main` 内、自身没有 `inert` 属性，  
   但它**确实被冻住了**。首轮门禁唯一那次 Tab 穿透就是它（第一版冻结集合里既没有 `main` 也没列它）；  
   修好产品后二轮又因「读自身属性」误报 3 条红（B2/B5/B6）。**判据改成 `closest('[inert]')`（有效冻结）**&#x540E;归零。
3. ⚠️ **负控脚本的解析又踩同款坑（这次是换行）**：门禁日志由 `subprocess` 直接写文件 ⇒ 换行是 `\r\n`；  
   负控读日志时用 `newline=""` 原样读入，正则写的却是 `失败项：\n` ⇒ 中间那个 `\r` 让它**永不匹配**，  
   报出「rc=1 但失败 0 条 · 命中 **否**」的**假报告**（D2 那次是 `strip()` 吃掉前导空格，症状一模一样）。  
   **修法**：读日志用默认通用换行模式，再按「失败项：」块取行；并加一条自检 ——  
   「块在、但一条都没解出」时打印原文。

### 四、验收

- 新增门禁 `tests/v4_batchG1_check.py` —— **49 / 49**（A 静态 23 + B 运行期 26）。  
  两条核心断言：**B3「Tab 不再穿透到背景」**（改前 14/14 穿透 → 改后 **0** 次）·  
  **B11「溢出 / 不溢出 `clientWidth` 相同」**（改前差 10px → 改后差 **0**）。
- **负控**：2 组，各自点亮对应断言（N1「不冻结」⇒ B2/B3/B5/B6 四条红；N2「抽屉冻 `#left`」⇒ A5/B7 四条红），  
  恢复源用**开跑前现拍快照**，md5 一致。
- **回归**：`dev/v4bG1_regress.py`（**18 项** = D2 的 17 项 + 本批新增门禁）。  
  计数沿革：批次 C 12 → D1 15 → D2 17 → **G1 18**。

### 五、遗留

- **V16 的 ①②③**（网格 roving tabindex / `Esc` 逐层 / 抽屉焦点陷阱）与 **V19** 仍未做 ⇒ 归 **G2**；
  > ✅ **已在 G2 补齐**（2026-09-18，见下一节）。
- **G2 另有 4 条本轮补录**：V40 状态播报 `aria-live` · V41 网格列表语义 · V42 半套 ARIA 收口 · V43 `sr-only`；
- 本轮改动**已随 V2.10.9 全部发版**（三件套 + 文档同步，见顶部 V2.10.9 伞段落）。

## （**已随 V2.10.9 发版**）体验批次 G2 —— 读屏硬伤（V40 状态播报 + V41 网格列表语义 + V42 半套 ARIA 收口 + V43 `sr-only` + V16 ①②③ + V19 对比度）

> **本批不改版本号、不出产物**（发版纪律）。范围 = 「**谁能被读到、焦点能走到哪**」这一整条链：  
> G1 把「**浮层外不该进焦点链**」这半边做掉了（`inert`），G2 补上另外半边 ——  
> **背景里该进链的东西有没有名字、能不能走到、走完能不能回来**。
>
> 为什么这 6 条必须同批：V16 ①②③（roving / `Esc` 分层 / 焦点陷阱）与 V38 / V40 **同源** ——  
> 分开做必返工（G2 实测果然如此，见 §三）。

### 一、改了什么（6 条）

| # | 条目                 | 改动                                                                                                                                                                                                         | 实测依据（改前）                                                                                                                                      |
| - | ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 | **V40 状态播报**       | `index.html` 新增 `#livePolite`（`role=status` / `aria-live=polite` / `aria-atomic=true`）与 `#liveAlert`（`role=alert` / `assertive`）两个 `sr-only` 区；`app.js` 新增 `announce()`，`_toastPush` 与 `setBotState` 双出口接入 | `aria-live` · `role="status\|alert\|log"` · `aria-atomic` **三者全 0**；`#toastStack` 只是空 div ⇒ **「操作结果是什么」读屏完全听不到**                              |
| 2 | **V41 网格列表语义**     | `#grid` 加 `role="list"`；`gallery.js` 卡片构造处加 `role="listitem"`                                                                                                                                              | `role="list"` / `role="listitem"` **0 处** ⇒ 读屏读到「一堆 div」，不知道是列表、更不知道有多少项                                                                      |
| 3 | **V42 半套 ARIA 收口** | 4 个页签补唯一 `id` + `aria-controls`；4 个面板补 `role="tabpanel"` + `aria-labelledby`；页签加 roving（Arrow / Home / End）；抽屉 Tab 陷阱排除 `tabindex=-1`                                                                      | 已有 `role="tablist"` + 4×`role="tab"` + `aria-selected`，但 `role="tabpanel"` **0** · `aria-controls` **0** ⇒ **半套 ARIA 比不做更误导**（宣布「选项卡」，却找不到面板） |
| 4 | **V43 `sr-only`**  | `frontend/css/base.css` 新增 `.sr-only`                                                                                                                                                                      | 全站 **0 处** ⇒ 只有 `aria-label` 一条路，**放不了「12 张 · 其中 3 张视频」这类读屏专用拼接文案**（V40 正需要）                                                                  |
| 5 | **V16① 网格 roving** | `gallery.js` 新增 `gridSyncRoving()` 唯一入口 + `#grid` keydown；卡片默认 `tabIndex=-1`                                                                                                                               | 60 张卡里 **0 张可 Tab**，焦点在卡片上按 Tab **直接跳出整个网格**到 `#hintTrig`                                                                                     |
| 6 | **V16③ 焦点陷阱与归还**   | `#lb` / `#cmp` 补 `role="dialog" aria-modal="true"`；`app.js` 新增 `attachTrap()` 做末位 Tab 环绕；四处归还焦点（大图 / 对比层 / 设置抽屉 / 快捷键抽屉）                                                                                   | 打开 `#lb` / `#cmp` 后 `activeElement` **仍在 BODY**、关闭也不归还；`#cmp` 只有 2 个可聚焦元素、12 次 Tab 有 **4 次掉到 BODY**                                           |
| 7 | **V19 对比度固定项**     | 新增门禁 `tests/contrast_wcag_check.py`；**修真缺陷**：亮色 `--tx3` `#767E8E` → `#646C7A`                                                                                                                              | 该门禁**首跑就抓到**：亮色主题 `#count` / `#botMsg` / `.set-hint` / 未选中页签 在白底仅 **4.08:1**（< WCAG AA 的 4.5）                                                 |

**V40 实现要点**：

- **两个区、两种语气**：`polite`（成功 / 中性，排队播报）与 `assertive`（失败，打断当前朗读）。  
  判据是 toast 的 `kind`：`err` / `warn` 走 alert，其余走 polite。
- **同文案 1.2s 去重**：toast 与底栏状态**经常在报同一件事**（如「已复制」），不去重会被读两遍。  
  记 `el._last` / `el._at`，同文案同区 1200ms 内不重复写入。
- **结果数播报复用 `#count` 的文本**（不另算一遍）：保证「屏幕上的数字」与「读出来的数字」**永远同源**，  
  并**抑制首帧**（初次渲染那次数 60 项不算「变化」）。
- **`busy` 刻意不播**：索引进度百分比会刷屏（每秒一条），只播 `done` / `err` / `warn`。

**V16① 实现要点**：

- **唯一入口 `gridSyncRoving(target)`**：目标由**调用方传**（而不是从 `gridCur` 推）——  
  首版先改 `gridCur` 再 sync，导致**旧入口永不清**、一次移动后出现**两张卡都 `tabindex=0`**（门禁 B8 抓出）。
- **`perRow` 按「当前行」算**，不是「第一行有几张」：卡片宽度跟 `--fsz` 变，第一行数量在窗口 resize 后可能不一样。
- 两处渲染出口（`renderMore()` / `renderUpTo()`）都必须收口调用，否则滚动加载后 roving 丢失。

### 二、⚠️ 门禁抓出的真缺陷（V19）

`tests/contrast_wcag_check.py` **首次运行就有 4 条红**：亮色主题下 `.set-hint` / `.set-tab:not(.on)` / `#count` / `#botMsg`  
的对比度都是 **4.08:1**（阈值 4.5）。根因是 `tokens.css` 的**亮色 `--tx3` 一直是 `#767E8E`** ——  
V2.9.2 那轮只修了暗色主题（`#8A93A3` 在深底上够亮），**亮色被漏掉**。

⇒ 改 `#646C7A`：白底 **5.29:1**、浅灰面板（`#F4F6FA`）上 **4.89:1**，两个背景都过线。  
修后 `PASS 21 · FAIL 0 · SKIP 4`。

> 这个缺陷**任何静态检查都发现不了** —— 色值本身合法、令牌引用也没写错，  
> 只有**取真实渲染色算 WCAG 公式**才会露出来。所以 V19 的性质是**纪律**（发版前固定动作），  
> 已把它与 `accent_theme_check.py`（46/46，查**令牌值**）一起写进回归清单：**一个查令牌、一个查渲染色**。

### 三、⚠️ 本轮最有价值的发现：跨批次耦合

**现象**：设置抽屉的「关闭后归还焦点到触发点」逻辑 **`lastFocus` 一直都在**，但**从来无效**。

**根因**（G1 埋的）：触发元素在 `#content` / `#main` 里 —— 而这两个容器**正是 G1 用 `inert` 冻结的对象**。  
**`inert` 子树的元素根本聚焦不了**，`focus()` **静默失败**（不报错、不抛异常、`activeElement` 停回 BODY）。  
冻结在关闭时才解除，而 `close()` 里的 `lastFocus.focus()` 排在解除**之前** ⇒ 永远是空操作。

**修法**：`close()` 里先调 `window.mvSyncInert()`（G1 暴露的**同步**解冻出口），**再** `focus()`。

**为什么这条最值钱**：

- 它是**跨批次**的 —— 单独看 `settings.js` 永远看不出问题（代码完全正确）；  
  单独看 G1 的 `inert` 也看不出问题（背景确实该冻）。**只有把两批放一起才现形**。
- 因此门禁写成了**顺序断言**（`index("mvSyncInert") < index("….focus")`）而不是「有没有调用」——  
  后者对上面这个 BUG **全绿**。
- 负控 N2 就是把这个顺序**反过来** ⇒ `A15 + B10` 两条红，载荷 `mark='' desc=BODY.standard`  
  **自解释**了「焦点掉回 BODY」这个事实。

### 四、⚠️ 踩到的坑（门禁自身的，全部修掉并固化进模板）

1. ⚠️ **清 profile 用 `shutil.move` ⇒ 在 setup 阶段打断整轮门禁**：上一轮 Edge 的子进程还占着  
   `edgeprof\Default\Network\Cookies` ⇒ `WinError 5/32` ⇒ 异常抛在 A 段之后、B 段之前 ⇒  
   **只有 A 段结果、没有「结果：」总结行、没有「失败项：」块**（**7 个门禁同款**）。  
   症状极具误导性：负控解析到 0 条失败 ⇒ 报「负控**未成立**」，看起来像「破坏没生效」，  
   实际是**红得彻底但被崩掉了**。  
   ⇒ **修法**：**每次用全新 profile 目录**（`PROF = "%s_%d" % (PROF, int(time.time()))`），不再 move 旧目录。  
   顺带解决本工程早有的另一个坑（复用 profile ⇒ 新 Edge 把 URL 交给已存在实例、CDP 端口不再监听）。
2. ⚠️ **`JSON.stringify` 会把值为 `undefined` 的键整个丢掉**（不是变成 `null`）：  
   探针写 `mark: a && a.dataset ? a.dataset.g2m : null` —— 看似有兜底，但焦点**没归还**时  
   `a.dataset.g2m` 是 `undefined` ⇒ **`mark` 键在 JSON 里消失** ⇒ Python 侧 `r["mark"]` 直接  
   `KeyError` ⇒ 门禁**崩在断言上**，把「红」藏了起来（就是第 1 条里那个「没总结行」的直接原因）。  
   ⇒ **修法**：探针的每个字段都必须是**恒定的原始类型**（`mark: (a&&a.dataset&&a.dataset.g2m)||""`），  
   别依赖「有兜底分支」。
3. ⚠️ **崩溃路径不打总结行** ⇒ 负控 / 回归只解析到空结果 ⇒ **假绿**。  
   ⇒ **修法**：门禁装 `sys.excepthook`，**任何未捕获异常都追加 `FAIL("GATE-CRASH …")` 并照常输出总结行**，  
   把「门禁自己坏了」与「产品坏了」明确分开。hook **必须早装**（B 段在文末汇总代码之前执行）。
4. ⚠️ **门禁首轮抓出的产品 BUG（V16①）**：roving 的旧入口没被清 ⇒ 一次方向键移动后**两张卡都是 `tabindex=0`**。  
   断言写成不变式（「网格里**恰好**一张」）才抓得到 —— 如果只断言「目标卡是 0」就会全绿。
5. ⚠️ **测试自己立的触发器可能是隐形的**：B12 测 `#bCmp` 的焦点归还，但 `#bCmp` 在 `#batchBar` 里、  
   `#batchBar` 只在**批量模式**可见 ⇒ 不先 `setBatch(true)` 的话 `.focus()` 是**空操作**，  
   `activeElement` 停在上一个场景的遗留元素上 ⇒ 看起来像「归还失败」，其实是**测试没把触发器立起来**。

### 五、验收

- 新增门禁 `tests/v4_batchG2_check.py` —— **85 / 85**（实测分布：A 段 47 + B 段 38）。  
  核心断言：**B7「网格里恰好一张卡 `tabindex=0`」**（roving 不变式）·  
  **B10「关闭大图后焦点归还到触发它的那张卡」**（改前 `mark=''` / `desc=BODY`）·  
  **B11「末位 Tab 环绕回首位」**（改前掉到 BODY）· **B5「结果数播报与 `#count` 同源」**。
- 新增门禁 `tests/contrast_wcag_check.py` —— **PASS 21 · FAIL 0 · SKIP 4**（V19 固定项）。
- **负控**：4 组，全部成立 —— N1「拆掉 `#lb` 的陷阱注册」⇒ `A12`+`B11`；  
  N2「`closeLb` 顺序反转」⇒ `A15`+`B10`；N3「`#grid` 去掉 `role=list`」⇒ `A8`+`B6`；  
  N4「卡片默认 `tabIndex=0`」⇒ `A18`+`B7`+`B8`。恢复源用**开跑前现拍快照**，6 个文件 md5 全部一致。
- **回归**：`dev/v4bG2_regress.py`（**20 项** = G1 的 18 项 + 本批新增 2 个门禁）。  
  计数沿革：批次 C 12 → D1 15 → D2 17 → G1 18 → **G2 20**。
  > 驱动自己也补了 `sys.exit(1 if bad else 0)` —— 原先只看输出不给退出码，上层会把它读成假绿。

### 六、遗留

- **G3（图片呈现）**：V44 高分屏缩略图 `srcset` / V45 解码与优先级 / V46 视频呈现 —— 3 条；  
  ⚠️ 开工前先做**运行期实测**（V44 现在只有「`srcset` 0 处」这条静态判据，按 G1 的教训不算数）。
- **G4**：V18 空状态 · V9+V27 卡片瘦身 · V10 · V11 收窄版 · V30 位置区冗余；  
  **G5**：V20 主题包 · V4 尾账 · V14 尾；**G6**：V49 容器查询 · V50 打印样式 · V51 快捷键集中表。
- 本轮改动**已随 V2.10.9 全部发版**（三件套 + 文档同步，见顶部 V2.10.9 伞段落）。

## 体验批次 D3 —— 列表列管理 + 空状态铺开 + 位置区收敛（V10 + V18 + V30）· **已随 V2.12.5 发版**

> **本批当时不改版本号、不出产物**（发版纪律：日常修复不打包，只有说「发版 / 全部」才出三件套）；  
> **现已随 V2.12.5 一次性收口发版**（2026-09-20，用户「全部发版，V2.12.5」）。  
> 范围 = 构想里被用户点名的三项：**V10 列表列管理（完整版）** + **V18 空状态铺开（4 处）** + **V30 位置区收敛**。  
> 构想出处 `doc/UI优化与美化构想.md`（V10 / V18 / V30）；排期 `doc/构想总览.md` §四 D3。  
> 归档 `_artifacts/reports/v4_batchD3_20260918/README.md`（改前改后对照、负控 9 组、门禁自缺陷记档）。  
> **本批是「门禁抓出 5 个真缺陷」的一批** —— §四逐条记档，这 5 条都不是靠看代码看出来的。

### 一、一句话

三件事各自独立、都是「用户看得见但没法调」的缺口：  
**列**能显隐、能拖宽并记住（11 列全覆盖，窄屏自动渐进隐藏）；**空状态**从「只有搜索无结果一种」  
铺到**五种场景**（回收站 / 工作流类型 / 格式筛选 / 时间轴日期组 / 标签与收藏）；**位置区**在顶层目录时  
不再重复显示自己，改成显示**总张数**。全批**零后端改动**（列宽走 `localStorage`，与 `mv.view`/`mv.dens` 同族）。

### 二、改了什么

| # | 文件                          | 改动                                                                                                                          | 规模                    |
| - | --------------------------- | --------------------------------------------------------------------------------------------------------------------------- | --------------------- |
| 1 | `frontend/js/columns.js`    | **新增模块**：11 列元数据表 + 显隐 / 拖宽 / 持久化 / 右键菜单                                                                                    | **213 行新文件**（10305 B） |
| 2 | `frontend/index.html`       | `#listHead` 11 个 `<span class="lh">` 各补 `data-col` 锚点；引入 `js/columns.js`                                                    | 11 + 1                |
| 3 | `frontend/css/layout.css`   | 列宽变量默认值落到 **`body{}`**（不是 `#listHead{}`）；表头 / 数据行统一改读 `--lc-*-w`；`.lch-off` / `.lch-resizable::after` / `body.lch-dragging` | 新增 1 块 + 改 20 余处      |
| 4 | `frontend/js/gallery.js`    | 6 个字段格 + 星标格补 `lv-cell` / `data-col`（让数据行能被列开关命中）；**新增 `emptyStateFor(n)`** 5 分支空状态                                         | 7 格 + 新函数             |
| 5 | `frontend/js/extras.js`     | 回收站空态改用统一 `emptyState(...)` + `.trash-empty` 样式钩子                                                                           | 1 处                   |
| 6 | `frontend/js/settings.js`   | **V30**：`buildSideNav()` 顶层行改显示总张数；**新增 `loadStats()` 在总数变化时重建该行**；**幽灵行防护**（根路径未知时先空着）                                     | 3 处                   |
| 7 | `tests/v4_batchD3_check.py` | **新增门禁**（静态 A1–A12 + 运行期 B0–B19，含负控锚点断言）                                                                                    | **新增文件 52904 B**      |
| 8 | `tests/persist_ui_check.py` | **顺带修门禁自缺陷**：U6 版本号写死 `V2.8.3` ⇒ 改为从 `APP_VERSION` 反推                                                                       | 1 处                   |
| 9 | `tests/v29_e2e_check.py`    | **顺带修门禁自缺陷**：EXE 路径写死 `V2.9.0` ⇒ 改为 glob 取 `dist\` 最新 exe 并反推 VER；找不到则干净 SKIP（rc=2）                                         | 1 处                   |

### 三、三个关键设计（都是被实测逼出来的）

1. **V10：CSS 变量必须写在 `body` 上，不能写在 `#listHead` 上（本批最大坑）**  
   变量**只继承给后代，不继承给兄弟**。第一版把 `--lc-*-w` 写在 `#listHead` 的内联样式上 ——  
   表头自己变宽了，**数据行（`#grid .card .lv-*`）是 `#listHead` 的兄弟**，一个字都没收到 ⇒  
   拖完变成「表头 132px / 数据行 72px」，完全错位。  
   改法：`columns.js` 里 `const root = document.body;`，所有写入都落在 `body` 上；  
   并在门禁里加了一条**反断言** `"#listHead{--lc-" not in lay` —— 防止后人「顺手」把默认值又搬回表头块  
   （第二版就是这么回归的：CSS 里残留的 `#listHead{--lc-thumb-w:62px;…}` **遮蔽**了 body 的值，  
   结果反过来变成「表头 72 / 数据行 132」）。
2. **V10：列宽持久化走 `localStorage` 而不是 `/api/prefs`**  
   `/api/prefs` 目前只认 `delete_mode` 一个键，为一个纯前端观感项去扩后端接口不值得；  
   `mv.lcols` 与既有的 `mv.view` / `mv.dens` / `mv.sidecol` **同一族**，刷新即生效、后端零改动。  
   **红线**：`applyOff()` 隐藏列只动 `.lch-off`，**`display:none!important` 全表恰好 1 处**（就是这条），  
   门禁 A4 专盯这个数 —— 多一处就说明有人往别处也塞了 `!important` 隐藏。
3. **V30：`S.root` 在 `/api/list` 返回之前是空串 ⇒ 会画出一行「幽灵行」**  
   这条**不是看代码看出来的**，是门禁高频采样（120ms）抓到的：`t=2.00s` 时该行是  
   `data-p="" data-tip="" .nm=""` —— 没名字、没提示，肉眼一扫就过去了。  
   成因：`loadStats()` 拿到总数后调 `buildSideNav()`，而 `S.root` / `S.path` 只在 `load()` 内部赋值。  
   改法：`if(!root){ nav.innerHTML=""; return; }` —— 根路径未知时先空着，等「已知路径」的那次重建补上  
   （与 `buildLibNav` 的「…」占位同一思路）。顺带修好一条**旧缺陷**：在子目录里会显示  
   「根目录 · 240 项」，现在加了 `cur===root` 守卫。

### 四、门禁抓出来的 5 个真实产品缺陷（本批最有价值的部分）

> 这 5 条全部是**运行期**门禁抓的，静态扫描一条都发现不了 —— 再次印证「『静态扫描 0 命中』≠ 没问题」。

| # | 缺陷              | 现象                              | 根因                                         | 修法                            |
| - | --------------- | ------------------------------- | ------------------------------------------ | ----------------------------- |
| 1 | **V10 列宽错位（重）** | 拖完表头 132px / 数据行 72px           | 变量写在 `#listHead`，数据行是**兄弟**不是后代            | `const root = document.body;` |
| 2 | **V10 遮蔽回归**    | 反过来 72 / 132                    | CSS 里 `#listHead{--lc-*}` 残留，**遮蔽** body 值 | 默认值搬 `body{}` + 反断言           |
| 3 | **V30 顶层提示空**   | `hint=''` 而 `S.stats.total=243` | `buildSideNav()` 跑在 stats 之前               | `loadStats()` 在总数变化时重建        |
| 4 | **V30 子目录误报**   | 子目录里显示「根目录 · 240 项」             | 缺 `cur===root` 守卫                          | 加守卫                           |
| 5 | **V30 幽灵行（新）**  | `t=2.00s` 出现 `data-p=""` 的空行    | `S.root=""` 时已触发重建                         | 根路径未知时 `nav.innerHTML=""`     |

### 五、门禁与负控

- **门禁 `tests/v4_batchD3_check.py`**：静态 A1–A12（含 A4 `display:none!important` 恰 1 处、  
  A8 「没有自造菜单函数」、A10 「认出格式筛空」绑定到 `emptyStateFor` 的**分支条件**而非数 `FMTS` 出现次数）
  - 运行期 B0–B19。**最终 116 PASS / 0 FAIL / 1 SKIP**。  
    唯一 SKIP 是**合理的**：时间轴「按日期分组后为空」构造不出来 —— 临时库里的图全是当天生成，  
    分不出「今天以前」的组，缺前置条件时按规矩 SKIP 而不是硬凑一条假绿。
- **负控 `dev/v4bD3_negctl.py`（9 组）全部成立**，其中 3 组一跑就暴露了**门禁自己的弱断言**：  
  `!important` 在 `layout.css` 里出现 2 次、`popupMenu` 在 `columns.js` 里 4 次、`FMTS` 在 `gallery.js` 里 4 次 ⇒  
  **子串断言被破坏后依然为真**。改法：断言收紧到**规则 / 调用点 / 函数体内的分支条件**  
  （`display:none!important` 计数 == 1；`head.addEventListener("contextmenu"` + 无 `__selfMenu`；  
  `typeof FMTS!=="undefined" && FMTS && FMTS.size` 必须出现在 `emptyStateFor` 的函数体里）。  
  收紧后重跑，3 条全部**如预期变红**。
- **排期前先运行期实测**：V18 的「格式筛空」一开始在**根目录**测，那里有个 `sub` 子目录 ——  
  **目录卡片不参与工作流类型 / 格式筛选**（没有元数据也没有扩展名），所以永远剩 1 张卡，  
  门禁报「没空」。这不是产品问题，是**测试地点选错**；改到 `sub`（无子目录）里测，一次就过。

### 六、回归

`dev/v4bD3_regress.py` 驱动 **24 道门禁**（G2 的 20 道 + `v4_batchD3_check` + `persist_ui_check` +  
`tl_jump_check` + `v29_e2e_check`），**24/24 通过**（含顺带修好的两道门禁自缺陷）。

---

## （**已随 V2.10.9 发版**）体验批次 D2 —— 可访问性与提示（V31 第②③步 + V16 出口）

> **本批不改版本号、不出产物**（发版纪律）。范围 = **D2 的「属性 / 机制」层**：  
> **V31 第②③步**（`data-tip` 全站铺开 + 清掉冗余 `title`）+ **V16 的 `aria-label` 出口**。  
> 两者**必须同批**：`data-tip` 与 `aria-label` 是**同一件事的两个出口**（鼠标 / 读屏），  
> 分开做必然有一半元素被漏掉 —— 而 `attachTips()` 顺手把 `aria-label` 一并写上最省事。  
> 构想出处 `doc/UI优化与美化构想.md` §六（V31 / V16）；排期 `doc/构想总览.md` §四 D2。  
> 归档 `_artifacts/reports/v4_batchD2_20260918/README.md`（改前改后对照、负控报告、6 条踩坑记档）。

### 一、一句话

第①步只让「有 `data-tip`、无 `title`」的 11 处元素**能出**提示；这一步把全站统一到 **`data-tip` 一个出口**，  
并**借 `attachTips()` 顺手给带 `data-tip` 的元素补 `aria-label`** —— 后者就是 V16 的出口层。  
**全批零布局、零交互逻辑改动**，只在「属性 / 机制」层。

### 二、改了什么

| # | 文件                                         | 改动                                                                   | 数量                      |
| - | ------------------------------------------ | -------------------------------------------------------------------- | ----------------------- |
| 1 | `frontend/index.html`                      | **删 `title`**（双写元素，保留 `data-tip`）                                    | **34**                  |
| 2 | `frontend/index.html`                      | **`title` → `data-tip`**（原先只有 `title` 的元素）                           | **26**                  |
| 3 | `frontend/index.html`                      | **表单控件保留原生 `title`**（有意跳过）                                           | 18（10 仅 `title` + 8 双写） |
| 4 | `frontend/js/*.js`                         | 同样两件事：删双写 / 改名，含动态赋值 `X.title=` → `X.dataset.tip=`                   | **52** 处替换              |
| 5 | `frontend/js/app.js`                       | `attachTips()` 判据：「排除带 `title` 的」→「**排除表单控件（`TIP_FORM`）**」           | —                       |
| 6 | `frontend/js/app.js`                       | **新增 `aria-label` 补齐**（`WeakSet` 身份 + `MutationObserver` + `rAF` 节流） | —                       |
| 7 | `frontend/index.html`                      | 补两个**从无任何提示**的按钮：`#navL` / `#navR`（大图页翻页）                            | 2                       |
| 8 | `frontend/js/gallery.js`                   | 顺手修一处：模板多出一个引号 ⇒ 渲染出 `title="…""`（浏览器当空属性忽略）                         | 1                       |
| 9 | `frontend/css/base.css` · `js/settings.js` | 注释同步（旧注释还在说「只有 data-tip，别加 title 免得双气泡」）                             | 3                       |

**静态数字自洽**：`index.html` 含 `title` 的标签 **78 = 60（改）+ 18（表单保留）**；`data-tip` 标注 **55 → 83**；  
改动前后**标签总数 451 → 451**（结构未动）。**运行期**：`[data-tip]` **189** · `[title]` **18（全部是表单控件）**。

### 三、三个关键设计（都是被实测逼出来的）

1. **判据为什么从「有没有 `title`」收窄成「是不是表单控件」**  
   第①步**必须**按 `title` 排除（那时 48 处双写还没清，靠它保证零双气泡）；第②③步把非表单的 `title` 清干净后，  
   唯一还剩 `title` 的正是**表单控件**（保留原生 `title` 作降级，见 V31 既定取舍）⇒ 判据顺势收窄到 `tag`。  
   **负控必须能区分两者**，所以门禁 §B6 造了一对**形态完全相同**的元素（都有 `data-tip` + `title`、都 fixed 可见），  
   只有 `tag` 不同：`<select>` **不出**气泡 / `<span>` **出**气泡 —— 只看「不出气泡」是不够的  
   （那可能是探针坏了），**同形态对照**才排除这种假绿。
2. **`aria-label` 的「身份」问题（门禁 B7 逼出来的真问题）**  
   第一版写「没有 `aria-label` 就补上」—— **错的**：`app.js` 里手动同步过一次之后，该元素就带上了  
   「人工写的」身份，再走 `if(!hasAttribute("aria-label"))` 永远被跳过 ⇒ **最大化⇄还原、标签 AND/OR/NOT  
   切换后，读屏会一直念旧文案**。而那恰恰是「按钮状态变了」的场景，不更新等于没做。  
   改法：用 `WeakSet` 记「这个名字是**我们**写的」（不往 DOM 里塞标记属性），后续 `data-tip` 变就跟着改；  
   **人工写过 `aria-label` 的元素（如壳页三个窗口按钮）永不覆盖**、有 `aria-labelledby` 的**完全不碰**。
3. **`MutationObserver` 要盯 `data-tip`，但不能自激**  
   动态节点（卡片列 / 标签树 / 弹窗 / 时间轴组）靠 `childList` + `subtree` 兜；动态改 `data-tip` 也要同步名  
   ⇒ 再听 `attributes`，但**必须** `attributeFilter:["data-tip"]` —— 裸听 `attributes` 会被「自己写 `aria-label`」  
   自激成死循环。批量渲染用 `rAF` 合并（9000 张图逐张 append 会打出上万次回调）；  
   **页面不可见时 rAF 不触发**，用 `setTimeout(flush, 60)` 兜底（headless 门禁下 rAF 是否跑没有保证）。  
   **实测一次新增 200 个带 `data-tip` 的节点，26ms 全部补齐。**

### 四、删掉 21 处不一致的 `title` 会不会丢信息？—— 逐条核对过，不会

双写元素里 **21 处 `title` 与 `data-tip` 文本不一致**，模式高度规律：**`title` 是短标签，`data-tip` 是长说明**。

| 元素              | `title`（短） | `data-tip`（长，删 `title` 后气泡显示这个）       |
| --------------- | ---------- | ------------------------------------- |
| `#btnRefresh`   | 刷新         | 刷新：立即重扫当前目录（快捷键 R）                    |
| `#btnSettings`  | 设置         | 设置（外观 / 行为 / 数据 / 关于）                 |
| `#btnMore`      | 工具         | 工具：查重 / 出图统计                          |
| `#btnBatch`     | 批量选择       | 批量选择：单击卡片勾选 · Shift 连选 · Ctrl 点击可直接进入 |
| `#fit`          | 缩略图裁切 / 适应 | 缩略图裁切/适应：适应=完整显示整张图（默认），裁切=铺满卡片       |
| `.dKeepNew`（查重） | 每组只保留最新的一张 | 每组只保留修改时间最新的一张                        |

⇒ **`data-tip` 全部包含或等价于 `title` 的信息**，删 `title` 零信息损失；且气泡另有三点好处：  
**无 ~1s 延迟、跟随主题与 `--fsx`、可样式化**。

### 五、守住的兼容点

| 兼容点                                    | 怎么守住的                                                        |
| -------------------------------------- | ------------------------------------------------------------ |
| 48 处双写元素**零双气泡**                       | 「表单保留 `title` + 非表单删 `title`」这个组合 ⇒ 运行期断言 `[title]` 里没有一个非表单 |
| 表单控件的原生提示（`input` / `select`）          | **刻意**不改：18 处全跳过，门禁 A6 / B2 双向断言                             |
| 「悬停看全名」类语义（根目录路径 / 菜单项路径 / 条件标签 / 列表列） | 属性名换了、**语义不变**；`tests/mv_rootsel_test.py` 同步改读 `dataset.tip` |
| 数据对象的 `title` 字段（时间轴分组 `g.title`）      | **不动**：它是 `{key,title,sub,…}` 的字段，渲染层再取；门禁用**白名单**排除，不靠正则一刀切 |
| 壳页三个窗口按钮的人工 `aria-label`               | `attachTips` 只认自己写的（`WeakSet`），人工的永不覆盖                       |
| 换行符                                    | 全部读写走 `newline=""`：改动前后逐文件比对 **LF / CRLF 全部一致**              |

### 六、验收

- `tests/v4_batchD2_check.py` **32 / 32**（静态 17 + 运行期 15）：`TIP_FORM` 含 4 类表单控件 ·  
  旧判据 `hasAttribute("title")` 已移除 · `WeakSet` 身份 + 不碰 `aria-labelledby` ·  
  `attributeFilter:["data-tip"]` · `rAF` + 定时器双排程 · **`index.html` 非表单无 `title`（0 处）·  
  `data-tip` ≥ 80（实测 83）** · 运行期 `[data-tip]` **189** · `[title]` **18 且全是表单** ·  
  **可见的无文字按钮缺名 0（改前 27）** · 卡片动态元素（qa/more/star/starcat/cap）都有可访问名 ·  
  `#btnRefresh` / `#leftTgl` 出**自绘气泡** · 表单 / 非表单同形态对照 ·  
  **AND→OR→NOT 切换时 `data-tip` 与 `aria-label` 始终同步** · 200 节点 26ms · 全程 0 未捕获异常。
- 既有门禁 `tests/v31_tip_step1_check.py` **56 / 56**。同步改了它三处判据：  
  ① 静态判据「排除带 `title` 的」→「按 tag 排除表单控件」；② 运行期负控 B4 从「双写元素不出气泡」→  
  「**同形态对照**」（select 不出 / span 出）；③ 新增 §A6 防回归（非表单无 `title` · `data-tip ≥ 80` ·  
  JS 里无 DOM 的 `.title=` 赋值，**白名单**排除 `filters.js` 的 `g.title` —— 那是数据字段）。
- **负控自检**（门禁自身的可信性）：把 `TIP_FORM` 置空 ⇒ **B6 变红**；去掉初始化 `label()` ⇒ **B3 变红**  
  （各 rc=1）；跑完从**开跑前现拍的快照**恢复并复核 md5 一致。
- **回归**：`dev/v4bD2_regress.py`（**17 项** = D1 的 15 项 + 本轮 `v4_batchD2_check` + 被顺带改过的  
  `mv_rootsel_test`）⇒ **17 项 · 0 失败**。⚠️ 首轮是 16 绿 1 红，红的是 `v4_batchD1_check` 报  
  `FATAL 前端未就绪` —— 查下来是**门禁脆弱**（本机 8999 被 WorkBuddy 自己的 `--serve` 随机占用），  
  与 D2 改动**无关**；给门禁加端口前检后 D1 单独复跑 **73/73**、全量复跑 **17/17**。详见 §七 第 4 条。  
  逐项输出在 `_artifacts/reports/v4_batchD2_20260918/regress_summary.txt`。

### 七、三条新纪律（本批踩出来的）

1. **`aria-label` 有「身份」问题**：「没有就补」会让**已经补齐过**的元素被**永久跳过**  
   （状态切换后读屏一直念旧文案）⇒ 用 `WeakSet` 记「自己写的」身份，人工写的永不覆盖。  
   这条对所有「自动补 `aria-*`」的场景都成立。
2. **`MutationObserver` 必须 `attributeFilter`**：自己写 `aria-label` 会把自己**自激**成死循环。  
   顺带：`rAF` 在**页面不可见时不触发** ⇒ 任何靠 `rAF` 批处理的逻辑都要有 `setTimeout` 兜底，  
   否则 headless 门禁下会「产品没问题、断言永远不满足」。
3. **负控脚本「判定哪条断言红了」的解析要自己验**：`d2_negctl.py` 原先写  
   `l.strip().startswith("  - ")` —— `strip()` 已经把前导空格吃掉 ⇒ **恒不命中**，  
   表现为「rc=1 但失败 0 条 · 命中 否」的**假报告**。改成按 `失败项：` 块解析后才报出真结果。
4. ⚠️ **固定端口会被本机其它程序随机占用，而 `up(port)` 只判 TCP 连通 ⇒ 会静默连上别人的服务**  
   （本轮回归挖出来的**门禁脆弱**，**不是产品问题**）：`v4_batchD1_check` 首轮报 `FATAL 前端未就绪`  
   （空等 90s），而它静态 17/17 全过、其余 15 项门禁也全绿。查下来是**本机 8999 被 WorkBuddy 自己的  
   `--serve` 随机拿走**（`workbuddy.exe` 启动时随机绑端口；该进程另有 9000 / 9009 / 9023 三条 ESTABLISHED）。  
   门禁的 `up(PORT)` 见「有人在监听」立刻返回 True，但 `server.py` 因端口被占**进程早已退出**  
   ⇒ Edge 加载的是 WorkBuddy 的接口 ⇒ `S` 不存在 ⇒ 报出「前端未就绪」这种**极具误导性**的错。  
   ⇒ 修法两条：① 起服**前**用裸 socket 探端口，被占就顺延到下一个空闲端口（`_ensure_free()`，  
   D1 / D2 门禁已加）；② 起服**后**断言 `srv.poll() is None` —— **连通 ≠ 是我们自己的服务**。  
   ⚠️ 别用 HTTP 判「服务是不是活着」（本机有代理，死端口返 502 假活 —— 这条更早踩过一次）。  
   ⚠️ **排错顺序：先探端口（只读）再怀疑产品**；取证脚本 `dev/d2_port8999_who.py`  
   （netstat 输出是 **GBK** 要手工解码；`wmic` 在新版 Windows 已移除 ⇒ 取命令行改走  
   `powershell -NoProfile Get-CimInstance`）。  
   **修完 D1 单独复跑 73/73（42s，端口自动顺延 8999 → 9000）。**

### 八、遗留

- **V16 只做了「出口层」**（按钮有没有名字）⇒ **①②③ 仍未做**：网格 roving tabindex  
  （与功能线 **F5** 同源）/ `Esc` 逐层关闭 / 抽屉与弹窗焦点陷阱 + 焦点归还；`focusin` 出气泡也仍留在这里。
- **V19 对比度固定项本轮未覆盖**（仍是「工具就绪、尚未变成发版前固定动作」，性质是**纪律**）。
- 本机 `.title` 扫描脚本（`dev/d2_scan_tips.py`）对含 `>` 的属性值会截断 ⇒ 分类计数对、明细会漏，  
  以后再扫要用引号感知的正则（`(?:[^>"']|"[^"]*"|'[^']*')*`）。

---

## （**已随 V2.10.9 发版**）修复：标记角标被「滞后统计快照」抹掉

> **按发版纪律只改源码、不出产物**。⚠️ **落版时把标题里的「版本号待定」改成实际版本号** ——  
> 与批次 A/B/C 当时的处理一致（它们在 V2.10.8 落地前也先挂在版本标题下，发版时统一收口）。

### 一、症状与发现路径

- **推断的用户可见表现**（无用户反馈，由代码路径推得）：标记完一张图，卡片角标先出现、被晚到的  
  旧统计快照摘掉，等下一次统计到达（≤2s）又自己回来 ⇒ 视觉上就是「闪一下不见了」。
- **发现路径不是用户反馈，而是 D1 的既有门禁回归**：`tests/v4_batch1_check.py` §② 间歇性红（`mkbTxt: null`）。  
  ⛔ 一开始被我误判成「门禁沙箱状态残留」（确实另有一份残留，见拆开的 §三），**把状态清干净后仍然复现**  
  ⇒ 才转去查产品侧。

### 二、根因

`settings.js loadStats()` 里：

```js
S.stats=j.nav||null;
if(S.stats && S.stats.mark_map) MARK_MAP=S.stats.mark_map;   // ← 整表覆盖
...
syncAllCardMarks();                                          // ← 据此摘/补卡片角标
```

`/api/stats` 的 `mark_map` 是**一次扫描的快照**，而统计是**每 2s 轮询**来的 ⇒ 一个「内容早于本次标记」  
的响应晚到，整表覆盖就把刚写入的标记抹掉，紧接着 `syncAllCardMarks()` 摘掉角标。

**不赌竞态的取证**：劫持 `api()` 注入一份「不含该路径」的 stats 响应 ⇒ `MARK_MAP` 掉键 + 角标消失；  
换回真实响应 ⇒ 角标恢复。这条已经落成门禁 `tests/mark_badge_check.py`（见 §四）。

### 三、修法

- `state.js`：新增 `MARK_LOCAL`（路径 → `{st, t}`）与 `MARK_TTL_MS = 15000`（**兜底**，不是判据）；
- `setMark()`：写入成功后记 `MARK_LOCAL.set(path,{st,t:Date.now()})`；
- `loadStats()`：整表覆盖**之后**，只要服务端快照**还没反映出**这次本地写入，就把它重新盖回去；  
  一旦快照出现了它（标记 = 同值 / 取消 = 键不在）立刻删掉本地条目（**收敛即交还，有界**）。
- ⚠️ **判据换过三次，前两版都被自己的门禁打回**（这段过程值得留着，别再退回）：
  1. **`v.t >= reqT`（请求发起时刻）** —— 只要服务端快照比请求还旧（服务端本身也可能返回缓存过的  
     扫描结果），该判据就放行覆盖 ⇒ `mark_badge_check` 的 A2/A4 仍红。
  2. **`MARK_GRACE_MS = 3000` 墙钟宽限期** —— 当时 6/6 全绿，但**保护时长由墙钟决定**：一次  
     `loadStats` 的返回时刻取决于网络与主线程，只要响应晚到超过 3s（重载、慢盘、大库扫描），  
     宽限期一过期，这份「不含该标记」的快照照样把角标抹掉。
  3. **确认收敛（现行）** —— 保护时长由「服务端何时读到这次写入」决定，**与墙钟无关**：  
     没读到就一直以本地为准，读到了就交还。`MARK_TTL_MS = 15s` 只在另一端改了同一张时兜底。
- 代价（已知、可接受）：另一客户端改动同一张图的标记，本机最多 15s 后跟随（LAN 仍为 reserved）。

### 四、验收

`tests/mark_badge_check.py` **5 / 5**：A1 标记后角标出现且内容对 · **A2 连续注入滞后快照 4.9s  
（> 3s、且始终未被确认）角标不被抹掉** · A3 真实 stats 后仍在且本地条目已交还（收敛 ⇒ 有界）·  
**A4 取消标记后「声称已标记」的滞后快照不能复活角标** · A5 收尾与页面一致。

⚠️ **A2 的写法本身踩过一次坑（写在门禁注释里）**：注入必须发生在**确认之前**。若先让一次真实  
`loadStats` 跑过（服务端已含该标记），本地覆盖会被**正当**释放；此后再注入一份「不含该标记」的快照，  
它就是**最新的**响应，与「另一端取消了标记」在数据上无法区分 —— 这种预期**任何正确实现都满足不了**。

**负控**：把 `MARK_TTL_MS` 临时改成 `1`（等价「本地覆盖立刻过期」）⇒ **A2 + A4 双双变红**（rc=1），  
证明这条断言确实抓得住「覆盖时长过短」。本脚本已进回归清单（`dev/v4bD1_regress.py`，现 **15 项**）。

### 五、⚠️ 另一件事：§② 间歇红的**真凶不是这条 BUG**（别混为一谈）

上节是产品侧的真实缺陷，但它**已经修好并确定性取证**之后，`v4_batch1_check` 在连跑里**又红过一次**。  
把 `diag` 载荷塞进断言后一次就抓到真因 —— **测试环境态，不是产品**：

```
"listView": true, "gridMkb": 0, "waited": 1500, "sync": ["publish:0->0", ...]
```

**页面从加载起就在列表视图**。列表视图下 `syncCardMarkEl()` 走 `.lv-tags` 分支、**根本不建 `.mkb`**  
⇒ §② 必红；更糟的是 §① 里 `.starcat / .crdtags .more / .badge` 全是 `display:none`（0.0×0.0），  
而「图标不溢出宿主 + 居中」对 0 尺寸**恒真** ⇒ **前提坏了照样假绿**（失败那轮 §① 全 ok、  
尺寸栏是 0.0×0.0，对比正常轮是 17×17 / 22×22 / 19×15）。

来源：`mv.view` 是**用户偏好**（`localStorage`），而门禁的浏览器 profile 是**固定路径、跨轮复用**；  
`setViewMode()` 只在真的切换时写盘 ⇒ 任何一次跑被打断在 §⑦（点了 `#viewList`、还没点回 `#viewGrid`）  
就会把 `"list"` 留给下一轮。**门禁早就强制了主题与 `--fsx`，唯独漏了视图模式。**

修法（`tests/v4_batch1_check.py`）：§① 开场**显式 `window.setViewMode('grid')`**，并把它当**前提断言**  
打出来（新增 1 条 ⇒ 84 → 85）：  
`① 前提：确实在网格视图（三个网格专属槽位都有尺寸，不是 display:none）`。  
另把 §② 的现场诊断**常驻进断言载荷**（`stats` / `sync` 前后状态 / `waited` / `elapsed` / `map` /  
`localAge` / `statsHas` / `listView`）：失败时载荷自解释，不必再写一次性探针。

取证：`dev/b1_viewleak_probe.py` —— 先往门禁 profile 里播种 `mv.view="list"`（reload 复核  
`body == "standard list-view flow"`），再跑门禁 ⇒ §① 打出 `{"mode":"grid","listView":false,"saved":"grid"}`  
且 **85 / 0 PASS**；修复前同一初始条件必红。

---

## （**已随 V2.10.9 发版**）体验批次 D1 —— 交互手感（V33 尾 / V32 / V35 / V37）

> **本批不改版本号、不出产物**（发版纪律）。范围 = **D1 收窄版**：V33 尾 → V32 → V35 → V37，纯 CSS 为主
>
> - 一处 JS 收敛。构想出处 `doc/UI优化与美化构想.md` §五 末 / §二 末；排期 `doc/构想总览.md` §四。  
>   归档 `_artifacts/reports/v4_batchD1_20260917/README.md`（含门禁四轮日志、V33 运行期基线、探针实拍、负控报告）。

### 一、四条落地（7 个源文件）

| 条目         | 改了什么                                                                                                                                                                    | 关键判据                                                                                                                                                                                                                                  |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **V33 尾**  | 新增组合令牌 `--t-int`（**5 段，刻意不含 `box-shadow` / `outline`** —— 前者留给按下遮罩做瞬时反馈），26 个选择器一组下发                                                                                    | 运行期 **9 处 0s 缺口 → 补 7**（`.card .qa`×200 / `.more`×100 / `.litem .cnt`×12 / `.dpcrumbs .crumb`×8 / `#left h4`×7 / `#hintTrig`×1 / `.dprow`×1），**2 处刻意跳过**（`#lb`、`.set-page`：`display` 切换不生效），**1 处扫描误报**（`.dpfoot` 真 base 是子元素 `.sel`） |
| **V32**    | 15 类非 button 目标共用 `box-shadow:inset 0 0 0 100px var(--prs)`                                                                                                             | 按下组 8/8 出遮罩                                                                                                                                                                                                                           |
| **V32 卡片** | **卡片内含 `<img>`，遮罩会被图片盖住** ⇒ 改用 `transform:translateY(0) scale(.985)`                                                                                                    | 实测 `matrix(0.985, …)`                                                                                                                                                                                                                 |
| **V35**    | `appearance:none` + 双前缀自绘（`::-webkit-slider-runnable-track/thumb` + `::-moz-range-track/thumb`），新增 `--rng-track`(4px) / `--rng-thumb`(13px)，居中走 `calc((track-thumb)/2)` | 像素探针 6 项：thumb 13→20px（fsx 1→1.5）、track 4→6px、thumb 色**精确等于** `--ac`                                                                                                                                                                  |
| **V37**    | `crumbSep()` + `mkCrumbs(el,segs,opts)` 统一构造器，四处改调用（filters / extras / settings / nav）                                                                                  | 四处 DOM 结构一致                                                                                                                                                                                                                           |

**顺带修一个真 BUG**：`nav.js` 面包屑段点击原写 `()=>browseTo(acc)` 直接引用外层循环变量 `acc`  
（每轮被覆盖）⇒ **点任何一段都跳到最深一级**；改 `const p=acc;` 先取值再闭包。

### 二、⚠️ 抓出 2 条产品级真问题（门禁首轮红出来的，不是设想）

1. **选中态自己占着 `box-shadow` ⇒ 「按下当前选中项」零反馈。**  
   `.litem.on` / `#tagNav .tlvl.on` / `.tlvl.ex.on` / `.segbtn.on` 用 `box-shadow` 画左侧强调条或浮起阴影，  
   与 `:active` 规则**特异性相同**（都是 `0,2,0`），而它们所在文件排在 `base.css` **之后** ⇒ 靠文件顺序常态规则赢。  
   而「点当前目录 / 点当前档位」恰恰是最常见的动作。修法：补 `.on:active` 各多一档特异性，  
   遮罩与原阴影**逗号并存**。
2. **标签树行压根不在按下组里**：V33 组有 `#tagNav .tlvl`、V32 组没有 ⇒ 补 `#tagNav .tlvl[data-t]:active`；  
   用 `[data-t]` 限定是因为树里还有一行「…还有 N 个子标签」，它是 `cursor:default` 的纯文本行 ——  
   给它按下遮罩等于**伪造可点性**。

### 三、门禁与负控

- 新增 `tests/v4_batchD1_check.py` **73 / 73**（8 阶段）。四轮：**40/58 → 49/61 → 64/73 → 73/73**。  
  首轮 18 条失败定性 = **产品 2 条**（上面 §二）+ **断言 6 类**（漏 `)`；属性数用逗号计数被 `cubic-bezier`  
  自带逗号骗过；按下与读数不是同一元素；伪元素查不到 computed；矩阵起点落在空视图；探针基准取全图众数）。
- 负控 `dev/v4bD1_negctl.py`：5 处破坏（摘 V33 规则 / `scale(1)` / 级联补丁改名 / `--rng-thumb` 13→9 /  
  nav 闭包复原）⇒ **28 条红 · rc=1**，还原后逐字节 md5 一致。

### 四、三条新纪律（本批踩出来的）

1. **伪元素查不到 computed**：`getComputedStyle(el,"::-webkit-slider-thumb")` 在 Chromium 里**返回宿主元素自身**  
   （thumb/track 在 UA 影子树内，`el.shadowRoot` 也是 `null`）⇒ 滑块类改动**只能像素探针**。  
   ⚠️ thumb 宽**不能取极值差**（圆角端头抗锯齿会把 13px 拉成 300px 假值），要取**最长连续段**。
2. **`:active` 与 `.on` 同特异性时靠「文件顺序」决胜** ⇒ 「选中态按下」必须自己多一档特异性。
3. **CDP 真按下的 click 派发在 down/up 的最近公共祖先上** ⇒ 「按下卡片 → 偏移抬起」照样派发 click 把大图页打开，  
   整页被 `#stage` 盖住，后续按下全部 `covered-by`（假红）。按下扫描必须**原地抬起**或先 `close_overlays()` 收口。

### 五、同轮回归顺手修掉的三处「门禁自身陈旧」（不是产品问题）

| 门禁                    | 症状                                                 | 处置                                                                                                                                                                                                                                                                                   |
| --------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `v2107_e2e_check`     | `EXE NOT FOUND`（**版本名写死** V2.10.7，dist 已是 V2.10.8） | 改为取 dist 下最新的 `ComfyMediaViewer V*.exe`，`VER` 从文件名反推 ⇒ **141/141**                                                                                                                                                                                                                   |
| `v4_batch1_check`     | §② 间歇性红（`mkbTxt: null`）                            | **两层，都要治**：① 门禁**沙箱状态残留**（固定 root + 固定隔离 LOCALAPPDATA ⇒ `favorites.json`/`marks.json` 跨轮泄漏）；② 产品侧真 BUG（见上一条）⇒ 已修；③ **真凶还有第三个**：门禁**继承了 profile 里的视图偏好** `mv.view="list"`（列表视图下 `syncCardMarkEl()` 不建 `.mkb`）⇒ §① 改为**显式强制** `setViewMode('grid')` 并当**前提断言**打出（84 → **85 / 0 PASS**） |
| `v31_tip_step1_check` | `FATAL 前端未就绪`（空等 200s）                             | ⚠️ **外接图库 G: 离线**（root 不存在 ⇒ 服务端 `nav.total=0`）⇒ 加**环境前检**：不存在即 SKIP 并 `exit(2)`；回归驱动把 **rc=2 记「未验证」**&#x800C;非失败                                                                                                                                                                    |

---

## V2.10.8 · 修复：左侧栏折叠卡顿（逐帧实测定位｜**已随本版发版**）

> 用户反馈「左侧栏的打开关闭有点顿挫卡顿的感觉」。**未改动任何功能**，只换折叠所用的动画属性。  
> 实测脚本 `dev/v4bL_probe.py` / `probe2.py` / `probe3.py` / `ab.py`；归档 `_artifacts/reports/left_fold_probe_20260917/`。

### 根因（逐帧采样钉死，不靠感觉）

折叠原先过渡 `width → 0`，并且在 `.collapsed` 里**同时**改 `overflow / padding / border-right` —— 三者都不在过渡列表里，于是全部堆在**第 0 帧瞬跳**：

| 现象            | 实测（1600×1000 · 真实图库 9039 项）                                                                   |
| ------------- | --------------------------------------------------------------------------------------------- |
| **第 0 帧内容弹跳** | `.collapsed` 把 `overflow` 由 `auto→hidden`，**原生滚动条瞬间消失** ⇒ `clientWidth` 249 → **260（+11px）**  |
| **左栏内部整体重排**  | 同一帧内部条目宽 225 → **236（+11px）**；整个动画里内部宽度出现过 **7～8 个不同值** —— nowrap + ellipsis 的文字每帧重算截断        |
| **底部留白瞬跳**    | `padding-bottom` 16px → 0 ⇒ `scrollHeight` 1138 → **1122（−16px）**                             |
| **时长语义用错**    | 用了 `--dur-base`(200ms)，而 `tokens.css` 明确定义「抽屉 / 面板 / 弹窗进出 —— 大块面，稍慢才不突兀」= `--dur-slow`(280ms) |
| **低端机掉帧**     | 4x CPU 降速下掉 5 帧（P95 51.9ms · max 64.3ms），`LayoutDuration` +83ms                               |

另：`transition-property` 实测解析为 `width, margin` —— **`margin` 从未被改过，是无效声明**（从别处抄来的残留）。

### 修法

折叠位移改走 **`margin-left` 负值横移**（`calc(-1 * var(--left-w))`）：

- **左栏自身宽度恒定 260px** ⇒ 内部内容零重排（滚动条占位、ellipsis 文字全都不变）；
- `overflow / padding / border` **全程不参与折叠** ⇒ 三类第 0 帧瞬跳同时消失；
- 时长改 `--dur-slow`，并把把手 `#leftTgl` 的 `left` 过渡**同步**到 280ms（否则把手与面板不同步）；
- 窄屏（≤900px）抽屉仍由 `transform` 接管：`responsive.css` 补 `margin-left:0`，避免「宽屏折叠 → 缩窗 → 开抽屉」时抽屉被负位移推出屏外。

### 验证

| 指标                                             | 改前                | 改后                          |
| ---------------------------------------------- | ----------------- | --------------------------- |
| 第 0 帧 `clientWidth` 瞬跳                         | **+11**           | **0**                       |
| 第 0 帧 `scrollHeight` 瞬跳                        | **−16**           | **0**                       |
| 第 0 帧内部条目宽度瞬跳                                  | **+11**           | **0**                       |
| 动画全程内部条目宽度不同值                                  | **7～8 个**         | **1 个**                     |
| `overflow` / `padding-bottom` / `border-right` | 折叠瞬间齐变            | **全程不变**                    |
| 收起后左栏位置                                        | `[0, 0]`（被压到 0 宽） | `[-260, 0]`（整条移出，右缘贴视口左缘）   |
| 横向滚动条                                          | 无                 | **无**（`canScrollX = False`） |

- 新增门禁 `tests/left_fold_check.py`：**42 / 42 PASS**（静态过渡属性 + 第 0 帧瞬跳 + 零重排 + 位移/占位 + 无横向溢出 + 把手同步 + 窄屏抽屉 + 3 视口 × 3 字号档 + 异常观察器）。
- 同会话交替 A/B（同一页面内注入样式切换，统一 280ms、4x CPU、3 轮取中位数）证明**新属性没有引入新卡顿**：  
  `margin-left` P95 60.7 / max 63.6 / janky 6，优于 `width` 的 P95 61.8 / max 65.1 / janky 7。
- 既有门禁回归 **13 项 0 失败**。

**改动的文件**：`frontend/css/layout.css`（`#left` 过渡与 `.collapsed` 规则、`#leftTgl` 时长）· `frontend/css/responsive.css`（窄屏清位移）。  
改动前备份在 `_artifacts/backup_before_leftfix/`。

---

## V2.10.8 · 体验批次 C（信息密度与动效 · V8/V14/V15/V28/V29｜**已随本版发版**）

> **本批不改版本号、不出产物。** 体验批次 A / B / C 三批里的**最后一批**：A 收「体系」（令牌）·  
> B 收「图标」· **C 收「信息密度与动效」** —— 把厚重的数据变可读、把瞬变换成看得懂的过渡。  
> 走完这三批，体验线只剩**批次 D**（可访问性与个性化），见 `doc/构想总览.md`。  
> 构想出处：`doc/UI优化与美化构想.md` §四 V8 · §五 V14/V15/V28 · §三 V29；排期见 `doc/构想总览.md`「体验批次 C」。

### 一、改了什么

| 面                 | 改前                                                           | 改后                                                                                                                                                                        |
| ----------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **V8** 详情面板信息分层 ⭐ | 一个 `#meta` 容器装满：一行流水元信息 + 提示词**全量铺开**（实机占面板约 **40%** 高度）     | 三层 `<section class="mcard">`：**总览** / **生成参数** / **原始数据**；元信息改 `.mdl` 两列定义列表；提示词 `metaFold()` 默认折叠 6 行 + 「展开」（阈值按 `--lh-*` 算，150% 字号下不折错行）                                |
| **V29** 时间轴竖轴与时间点 | `--tl-line` / `--tl-dot` / `--tl-ring` 定义了却**没人用** —— 实机只见组头 | `#grid::before` 贯穿竖轴（`--tl-line`）+ 组头时间点圆点（`--tl-dot` 实心 + `--tl-ring` 光晕，圆心即竖线所在 x）；新增 `--tl-rail-w` 轨道宽；组头 sticky（`--sh-tl-head`）                                       |
| **V28** 视图切换转场    | 网格 ⇄ 列表 ⇄ 时间轴**瞬变**，眼睛要重新找锚点                                 | 切视图时 `#gridwrap` 加 `.view-enter` ⇒ `#grid` 走一次 `viewEnter`（`opacity 0→1` + `translateY(4px)→0`，`--dur-base`），400ms 后自动撤类（**不叠加**）                                         |
| **V28** 缩略图渐进     | 只有 `opacity` 硬切，密排网格里「一张一张亮起来」偏平                             | `@keyframes tIn`：`opacity 0→1` + `translateY(7px)→0`（只做 transform / opacity，合成层不重排）                                                                                       |
| **V15** 加载态统一     | 列表视图「尺寸 / 模型 / 采样器」三列是 `…` / `—`，读不出「在加载」还是「没有」              | `.skel`（块式，详情面板）/ `.skl`（行式，列表三列）骨架 + **同一支** `skel` 微光动画；`prefers-reduced-motion` 下由 `base.css` 显式关停                                                                     |
| **V14** 操作微反馈     | 只有 toast + 类切换，缺「我这一下点到了」的确认感                                | ① 收藏星标 `.star.pop` 弹一下（`favPop`，只动 `transform`）；② 删除卡片 `.removing` 淡出并让位（DOM 延后 200ms，**数据仍立即从内存移除**；`PURGE_T` 兜住连点不叠加）；③ 复制按钮 `#btnCopy.copied` 短暂变 `✓`（`flashCopied()`） |

### 二、守住的兼容点（既有门禁硬要求）

`#meta .k` · `.ptxt` · `a.cp` · `#btnCopy` · `.vidinfo` 全部保留 —— `copy_prompt_check` 与  
`prompt_fix_check` 直接查这些选择器，改结构时不能顺手改名。  
所有动画只走 `--dur-*` 令牌，无裸时长；无新增裸 px（尺寸一律 `calc(Npx*var(--fsx))`）。

### 三、踩到的坑

1. **`#gridwrap` 的转场类要靠 JS 定时撤**：只在切视图那一下加 `.view-enter`，400ms 后移除 ——  
   若常驻，回到第一页会**重复播放**（构想里明确「不做整体网格入场动画」）。
2. **详情面板的三张卡片各自 `auto` 列宽会不一致**：门禁抓到「总览」与「生成参数」两卡的字段值  
   左缘差 **10.5px**（`<dl>` 的 `auto` 列按各自内容算宽）。修法是给 `.mdl` 定统一的首列宽  
   （`calc(64px*var(--fsx))`），而不是给每张卡单独调。
3. **`@keyframes cardOut` 写成了死代码**：删除淡出实际由 `.card.removing` 的 `transition` 驱动，  
   `cardOut` 全程无人引用（收尾扫出来的）。已删除该关键帧，避免后来人误以为动画走它。

### 四、验收

- 新增门禁 `tests/v4_batchC_check.py`：**57 / 57 PASS**（A–Q 共 8 个面：V8 三层结构/折叠 · V28 转场/渐进 ·  
  V15 骨架 · V29 竖轴 · V14 三处微反馈 · 批次 1/2/4 图标不回归 · 9 组多视口×字号档 · 异常/toast 观察器）。
- 既有门禁回归 **12 项 0 失败**：`static` 155 函数无重名 · `timeline` 136/136 · `u8e` 67/67 ·  
  `accent` 46/46 · `fsx` 0 遮挡 · `v4_batch1` 85/85 · `v4_batch2` 81/81 · `v4_batch3` 57/57 ·  
  `v4_batch4` 44/44 · `v4_batchC` 57/57 · `v23_batchA` 89/89 · `v2107_e2e` 141/141。
- `node --check` 12 个 js 全过；CSS 括号全配平。

---

## V2.10.8 · 体验批次 4（V4 图标 · 左栏与空状态｜**已随本版发版**）

> **本批不改版本号、不出产物。** 体验批次 B 的**收官批**：四批走完，165 处字符图标  
> 只剩「`<option>` 里放不下 svg」与「说明文案里的符号」两类豁免。  
> 构想出处：`doc/UI优化与美化构想.md` §三 V4；排期见 `doc/构想总览.md`「体验批次 B」第 4 行。

### 一、改了什么

| 面                 | 改前                    | 改后                                                           |
| ----------------- | --------------------- | ------------------------------------------------------------ |
| 左栏 7 个分区标题·折叠箭头   | CSS 伪元素 `content:"▾"` | `.secar` 槽 + `caretDown`（**伪元素塞不进 svg** ⇒ 换真实槽位，旋转仍靠 CSS）    |
| 根目录选择器·下拉箭头       | `▾`                   | `caretDown`                                                  |
| 侧栏收起/展开把手         | `◀` / `▶`             | `chevronLeft` / `chevronRight`（真实点击写回）                       |
| 左栏「标签」分区·管理按钮     | `⚙`                   | `gear`                                                       |
| 底栏·快捷键入口          | `⌨`                   | `keyboard`（本批新画，极径 5.99）                                     |
| 回到顶部              | `↑`                   | `up`                                                         |
| 左栏收藏分类            | `★` / `☆`             | `starFill(.filled)` / `star`                                 |
| 左栏标签行             | `⊘` / `▾` / `·` / `▦` | `ban`（本批新画，极径 5.23）/ `caretDown` / `dot` / `gridTable`       |
| 卡片来源摘要前缀          | `📁` / `⚑` / `🕘`     | `dir` / `flag` / `clock`（`snippet` 只留纯文本，图标名放 `it.snipIcon`） |
| 空状态 4 个内联 `<svg>` | `EMPTY_IC` 内联         | **收编进 `ICO`**（`folder/filter/search/star`）                   |

体系侧：`ICO` **59 → 61**（新增 `ban`、`keyboard`，均过极径 `<= 7.0`）。  
改后全量扫描：本批目标字符（`▾ ◀ ▶ ⚙ ⌨ ☆ ⊘ ▦ 📁`）**代码行全部清零**，剩下的只在注释里。

### 二、门禁（新增 `tests/v4_batch4_check.py`）

**44 / 44 · PASS**，11 个面：左栏 7 个分区箭头（含**收起态旋转**且图标名不变）·  
目录选择器箭头 · 侧栏把手（**真实点击**验 `chevronLeft`↔`chevronRight`）·  
标签管理 / 快捷键入口 / 回到顶部 · 收藏分类（`starFill` **带 `.filled`** / `star`）·  
左栏标签三类行首（分组头 / 子级 / 平铺圆点，且**无空槽**）· 排除态 `ban` ·  
**卡片来源摘要三种视图**（收藏夹 `dir` / 已标记 `flag` / 最近使用 `clock`）·  
空状态（`EMPTY_IC` 四个都输出 `data-i` + 真实「搜索无结果」= `search`）·  
子树字符清零 · 批次 1/2/3 不回归 · **9 组视口 × 字号档** · catch 吞异常观察器。

| 视口                | fsx         | 左栏箭头溢出 | 图标异常 |
| ----------------- | ----------- | ------ | ---- |
| 720p / 1080p / 2K | 1 / 1.5 / 2 | 0px    | 0    |

### 三、改后实测发现并修掉的问题

1. **真 bug（本批引入，当场修）**：`setupIcons` 的 map 里把 `.rs-car`（**class**）写成了  
   `#rs-car`（**id**）⇒ 根目录选择器的箭头**根本没被填充**（空槽，视觉上箭头消失）。  
   `$` 是 `querySelector`，**选择器写错不报错、静默失效** —— 只有「按图标名断言」能抓住  
   （门禁 B 返回 `None`）。⇒ **静态槽位必须逐条断言图标名**，不能只看「跑起来没报错」。
2. **真 bug（造数据踩的，会被误判成产品问题）**：`/api/fav` 是 **toggle** ——  
   门禁第二次跑会把上一次的收藏**取消**，于是「收藏分类 / 收藏夹视图」凭空消失（第二轮 2 条 FAIL）。  
   改成先查 `/api/fav_view` 里有没有该文件，再决定要不要调（tags add / mark set / recent add 是幂等的，不受影响）。
3. **断言写错两处（产品代码没错）**：
   - 探针里也把 `.rs-car` 写成 `#rs-car` —— 和产品 bug 是**同一个选择器、两边一起错**，  
     差点互相掩盖（改成一边对、另一边仍错才会暴露）。
   - 「标签行首都有图标」这条不成立：平铺标签行首本来就是 **CSS 圆点 `.tdot`**（批次 1 定的方案，不是 svg）。  
     改为按三类分别断言（分组头 `caretDown` / 子级 `dot` / 平铺 `tdot`，并加一条「没有空槽」）。  
     另外**分组头与子级默认不渲染** ⇒ 造数据必须加**嵌套标签**（`grp/sub`），否则这两个分支永远验不到。

### 四、有意不做的部分

- **`<option value="fav">★ 收藏`** · `filters.js` 的「★ 收藏」筛选 chip 文案与搜索语法里的 `★`  
  —— `<option>` 放不下 svg；文案与搜索语法是内容，不是装饰。
- **说明文案里的符号**：`⌨`（快捷键说明的历史说明）、`★`（转发提示）、`⚠`（代码注释里的警示）、  
  滑块 `title` 的 `⇄`、快捷键表里的 `↑↓`。
- **Tauri 壳页的 3 个窗口按钮 svg**（`viewBox 0 0 10 10`）—— 属壳层，须与壳页逐像素对齐，不并入 `ICO`。
- **不出产物** —— 按发版纪律，随下一版一起打包。

---

## V2.10.8 · 体验批次 3（V4 图标 · 弹窗与菜单｜**已随本版发版**）

> **本批不改版本号、不出产物。** 体验批次 B 的第 3 批：把 `ICO` 矢量库推进弹窗与菜单这一层。  
> 构想出处：`doc/UI优化与美化构想.md` §三 V4；排期见 `doc/构想总览.md`「体验批次 B」第 3 行。

### 一、改了什么

| 面                            | 改前                  | 改后                            |
| ---------------------------- | ------------------- | ----------------------------- |
| 通用大弹窗关闭键（回收站 / 目录选择器 / 标签管理） | `✕`                 | `x`                           |
| 快捷键说明·关闭                     | `✕`                 | `x`                           |
| 目录选择器·盘符 chip                | `📌 C:`             | `drive` + C:                  |
| 目录选择器·ComfyUI 出图             | `🎨`                | `palette`                     |
| 目录选择器·常用目录                   | `🔁`                | `history`                     |
| 目录选择器·返回上级                   | `↩`                 | `arrowUpLeft`                 |
| 目录选择器·目录行                    | `📁`                | `dir`                         |
| 目录选择器·选择文件夹                  | `📂`                | `dirOpen` + 文字                |
| 回收站占位（视频 / 其它文件）             | `🎬` / `📄`         | `film` / `file`（按条目类型挑）       |
| 标签管理·删除                      | `✕`                 | `x`                           |
| 大图详情·标签摘除                    | `✕`                 | `x`                           |
| 大图详情·AI 建议                   | `✨ 建议`              | `sparkle` + 建议                |
| 批量贴标签·添加                     | `＋ 添加`              | `plus` + 添加                   |
| 查重·保留                        | `✓ 保留`              | `check` + 保留                  |
| 工具菜单·查重 / 出图统计               | `◈ 查重` / `◫ 出图统计`   | `dupe` / `chart` + 文字         |
| 网格右键菜单·批量选择                  | `✦ 批量选择`            | `batch` + 批量选择                |
| 设置·自动刷新 / 重启程序               | `⟳ 自动刷新` / `⟳ 重启程序` | `refresh` + 文字（`setIcoLabel`） |
| 筛选 chip 清除键                  | `✕`                 | `x`                           |

体系侧：`ICO` **54 → 59 个** —— `palette` / `history` / `file` / `sparkle` 从 `dev/v4_icon_set.py` 同步，  
`drive`（硬盘：圆角矩形主体 + 中缝 + 底部接口）为本批新画，极径 **5.72**（阈值 7.0）。  
菜单侧统一走 `popupMenu()` 的 `{icon,label}` 槽（`gallery.js`），不再各写各的 innerHTML。  
5 个 CSS（`dialogs.css` / `settings.css` / `gallery.css` / `tags.css` / `layout.css`）各补图标槽尺寸与  
**flex 居中** —— 字符原来靠 `line-height` + `text-align` 居中，换成 svg 后必须显式居中，否则图标会偏上。

### 二、门禁（新增 `tests/v4_batch3_check.py`）

**57 / 57 · PASS**，12 个面：通用大弹窗关闭键 ×3 · 快捷键说明 · 目录选择器（chip + 目录树行首）·  
回收站占位（视频 / 其它分开断言）· 标签三处（详情摘除 / 管理删除 / 批量「添加」）·  
工具菜单与网格右键菜单 · 设置面板两个 `⟳` · 筛选 chip · 大图「建议」·  
各弹窗/菜单子树字符清零 · **catch 吞异常观察器**（无 err toast、无未捕获异常）·  
批次 1 / 2 不回归 · 9 组视口 × 字号档。

| 视口                | fsx         | 关闭键溢出 | 图标异常 |
| ----------------- | ----------- | ----- | ---- |
| 720p / 1080p / 2K | 1 / 1.5 / 2 | 0px   | 0    |

### 三、改后实测发现并修掉的问题

1. **静态扫描「预设字符集」根本靠不住（本批最大的坑）** —— 第一版扫描按上一批的字符名单去匹配，  
   结果 `⌨` `⚙` `◈` `◫` `📌` `✦` `📂` **一个都没报**；文件清单也是预设的，`nav.js` / `filters.js` 不在里面。  
   改成 **① 全字符扫描**（不预设名单，遍历 `frontend/**` 把非 ASCII/CJK/全角的字符全报出来）+  
   **② 实机多状态扫描**（逐个把设置 / 快捷键说明 / 回收站 / 目录选择器 / 标签管理 / 各菜单打开，  
   扫可见元素里的非常规字符），才把存量钉死。
2. **门禁自身 4 处 FAIL（产品代码没错，是断言/场景写错，记下来免得下次再犯）**：
   - 回收站断言写成 `all(icon=='film')`，可回收站里**同时有 `.txt` 的 file 占位** ⇒ 恒假。  
     改成**按文件名扩展名分组**再断言（视频组必须 `film`、其余必须 `file`）。
   - `#tagPanel .x` 不在标签管理弹窗里 —— 它是**大图详情面板**的标签摘除键，得先 `openLb()` 才存在。
   - `#btAddNew`（`＋ 添加`）不在标签管理里，而&#x5728;**「批量贴标签」弹窗**，得先 `batchSel.add(...)` 再 `openBatchTag()`。
   - 批量贴标签弹窗里的 chip 是**候选项**（点击 = 切换勾选），本来就没有摘除键 ⇒ 这条断言场景不成立，  
     改成「chip 内无 `✕`/`＋` 字符残留」。
3. **`sparkle` 分支原本是盲区** —— 临时图库是纯 PIL 造的图，没有 ComfyUI 元数据 ⇒ 「建议」行永远不渲染，  
   那条改动验不到。现在从真实图库挑一张 **prompt 命中建议词库**（forest/flower/garden…）的 PNG 进临时图库，  
   **真触发**；挑不到才退化成注入 `positive`（并在日志里注明是退化）。

### 四、有意不做的部分

- **`<option>` 里的 `✓` / `·`**（收藏分类下拉、标签组头）—— `<option>` 承载不了 svg，与批次 2 同口径保留。
- **注释里的历史符号**（`filters.js:204`、`settings.js:1341`、`index.html:266`）—— 是说明文案，不是界面字符。
- **`#rs-car ▾`、`#leftTgl ▶◀`、左栏收藏分类 `★/☆`、库视图 `⚑`** —— 属批次 4（左栏与空状态）。
- **不出产物** —— 按发版纪律，随下一版一起打包。

---

## V2.10.8 · 体验批次 2（V4 图标 · 大图页与对比页｜**已随本版发版**）

> **本批不改版本号、不出产物。** 体验批次 B 的第 2 批：把已有 `ICO` 矢量库推到大图页与对比页。  
> 构想出处：`doc/UI优化与美化构想.md` §三 V4；排期见 `doc/构想总览.md`「体验批次 B」第 2 行。

### 一、改了什么

| 面              | 改前                             | 改后                                                              |
| -------------- | ------------------------------ | --------------------------------------------------------------- |
| 大图顶栏·返回        | `← 返回`                         | `arrowLeft` + 返回                                                |
| 大图顶栏·收藏        | `☆ 收藏` / `★ 取消收藏`              | `star` / `starFill(.filled)` + 收藏 / 取消收藏                        |
| 大图顶栏·送 ComfyUI | `🔄 ComfyUI`                   | `refresh` + ComfyUI                                             |
| 大图顶栏·工作流       | `⬇ 工作流`                        | `download` + 工作流                                                |
| 大图顶栏·打开位置      | `📂`                           | `dirOpen`                                                       |
| 大图左右导航         | `‹` `›`                        | `chevronLeft` `chevronRight`                                    |
| 预览栏收起/展开       | `▾` `▴`                        | `caretDown` `caretUp`                                           |
| 视频条            | `▶` `⏸` `🔁` `⏮` `⏭` `🔊` `🔇` | `play` `pause` `loop` `skipBack` `skipFwd` `volume` `volumeOff` |
| 详情面板把手         | `❮` `❯`                        | `chevronLeft` `chevronRight`                                    |
| 胶片栏视频占位        | `▶`                            | `play`                                                          |
| 对比条·模式切换       | `⇄ 滑块模式` / `▦ 并排模式`            | `swap` / `gridTable` + 文案                                       |
| 对比条·退出         | `✕ 退出对比 (Esc)`                 | `x` + 退出对比 (Esc)                                                |
| 滑块对比把手         | `⇄`                            | `swap`                                                          |
| 标记下拉（5 项）      | `⚑ 无标记` …                      | **纯文字**（`<option>` 承载不了 svg ⇒ 去掉装饰字符，值不变）                       |
| 收藏分类下拉         | `＋ 新建分类…`                      | `新建分类…`                                                         |

体系侧：`ICO` **41 → 54 个**（新增 13：`arrowLeft/chevronLeft/chevronRight/caretUp/pause/
skipBack/skipFwd/volume/volumeOff/swap/gridTable/film/loop`，全部过极径 `<= 7.0`）。  
新增 `setIcoLabel(btn, name, label, cls)`（`app.js`）——「图标 + 文字」的按钮统一从这里写内容，  
收藏 / 取消收藏这类状态切换只换图标名，不会再出现「图标把文字冲掉」或「文字把图标冲掉」。

### 二、门禁（新增 `tests/v4_batch2_check.py`）

**81 / 81 · PASS**，12 个面：大图顶栏 5 槽 · 大图控件 10 槽 · **动态状态切换**（预览栏 ▾↔▴ ·  
静音 🔊↔🔇 · 收藏 ☆↔★ · 对比 ⇄↔▦，全部走真实点击）· **图形朝向量化**（从 DOM 取 `path` 的 `d`，  
算三角形顶点与底边的相对位置 ⇒ `vFrameL` 必须朝左、`vFrameR` 必须朝右）· `#lb`/`#cmp` 子树字符清零（文案符号豁免）·  
几何（纯图标按钮行内居中 Δ≤1.5px、图标+文字按钮竖直居中）· 大图顶栏不横向溢出 ·  
对比条三处 · 两个下拉 · **catch 吞异常观察器** · 批次 1 不回归 · 9 组视口 × 字号档。

| 视口                | fsx         | 顶栏溢出 | 图标异常 |
| ----------------- | ----------- | ---- | ---- |
| 720p / 1080p / 2K | 1 / 1.5 / 2 | 0px  | 0    |

### 三、改后实测发现并修掉的问题

1. **真问题（本批引入，当场修）**：`setIcoLabel` 第一次写时漏传了 `ico()` 的第 2 个参数 `cls`，  
   ⇒ `starFill` 拿不到 `.filled`，**收藏后是「空心星 + 取消收藏」**，实心效果丢了。  
   门禁的「点收藏后图标 → starFill 且带 .filled」把它抓住了（`cls="iico"` 而不是 `iico filled`）。
2. **真问题（截图肉眼发现 → 量化确认）**：视频条的 `skipBack` / `skipFwd` **图形画反了** ——  
   图标集里 `skipBack` 拿到的其实是 ⏭（三角朝右 + 竖线在右），`skipFwd` 拿到的其实是 ⏮。  
   表现&#x662F;**「上一帧」按钮朝着右边**。判据按主流图标集（Material `skip_previous` / Feather `skip-back`）：  
   **⏮ = 竖线在左 + 三角朝左；⏭ = 三角朝右 + 竖线在右**。已对调两个图形（名字不动、只换 path），  
   极径仍为 5.59（阈值 7.0）。
   > **这是「门禁只看图标名」的盲区** —— 名字对了、图形反了，断言照样绿。所以本批把  
   > **图形朝向断言**补进门禁（负控自检：把写反的旧图形喂进同一段解析逻辑 ⇒ 两条断言都变红，  
   > 证明它能真的抓住这个 bug；正控 ⇒ 都绿）。
3. **门禁自身两处写错**（产品代码没错，是断言/取数错，记下来免得下次再犯）：
   - **JS 没有 `\U0001F50A` 这种 8 位转义**，会被当成字面量 `U0001F50A` ⇒ 字符集退化成含  
     `0/1/2` 的普通字符串，卡片只要出现数字就报「残留」（实测报出一长串 0/1）。必须写 `\u{1F50A}`。
   - 大图顶栏 / 对比条的宿主选成了 `.ic` 图标槽本身，它的 `textContent` 本来就是空 ⇒  
     拿它验「按钮文字」必然失败。宿主改回按钮，svg 仍用 `querySelector` 取。
4. **归档盲区（顺手修）**：门禁自动写出的 `v4_batch2_result.txt` 原先**只收小节标题、不收断言结果**  
   —— 单看这份「结论文件」会以为「跑过了没问题」，其实里面一条 `ok`/`FAIL` 都没有。  
   已改 `chk()` 与汇总也写入归档 ⇒ 现在 `result.txt` 自带 **81 条 ok + 通过数 + VERDICT**。  
   **门禁自己生成的归档文件必须自带结论**，否则归档等于没结论。

### 四、有意不做的部分

- **`#wipeHint` / `#cmpN` 里的 `↔` `←/→` `｜`** —— 说明文案里的符号，不是图标。
- **`#filter` 的 `★ 收藏`** —— 该 `<select>` 带 `hidden`（状态载体，不出现在界面上）。
- **`#rs-car` 的 `▾`、`#leftTgl` 的 `▶/◀`、左栏库视图的 `⚑`** —— 属批次 4（左栏与空状态）。
- **回收站里的 `🎬`/`📄`、目录选择器的 `🎨/🔁/↩/📁`、快捷键说明的 `✕`** —— 属批次 3（弹窗与菜单）。
- **不出产物** —— 按发版纪律，随下一版一起打包。

---

## V2.10.8 · 体验批次 1（V4 图标 · 卡片与列表｜**已随本版发版**）

> **本批不改版本号、不出产物。** 体验线「从有体系 → 处处在体系里」的补空白第一步：  
> 把已有矢量图标库 `ICO` 推到底，先啃**最密最杂的那一层 —— 卡片与列表**。  
> 构想出处：`doc/UI优化与美化构想.md` §三 **V4**；排期见 `doc/构想总览.md`「体验批次 B」。

### 一、为什么先做卡片，而不是顶栏

第二次构想实测过：**顶栏、工具条、设置入口早已全部走 `ICO`**，剩下的字符 / emoji 图标里  
落点最密的其实是**一张卡片** —— 实机取 `textContent` 得到 `PNG▾☆ComfyUI_08556_.png⬇`，  
一张卡上 4 个字符元素（格式徽章箭头、收藏分类箭头、收藏星、下载）。  
先做这层视觉信号最强，也最能把「图标该怎么用」这套约定一次性铺开。  
**分批是硬要求**（`≤7.0` 极径 · 一批一验），本批只做第 1 批：卡片与列表 + 菜单。

### 二、改了什么

| 面          | 改前                 | 改后                                                                                  |
| ---------- | ------------------ | ----------------------------------------------------------------------------------- |
| 卡片 7 个槽位   | `▶ ⚑ ▾ ★/☆ ⬇ 📂 ⋯` | `play` · `flag` · `caretDown` · `starFill`/`star` · `download` · `dirOpen` · `more` |
| 目录卡大字（4 种） | `↰ 📁 ✖`           | `arrowUpLeft` · `dir` · `x`（含 dirgroup / dirback / backCard）                        |
| 列表视图       | 同源字符 + 标签列 `⚑`     | 全部走 `ICO`；标签列改**元素组装**（`makeLvTags` / `fillLvTags`）                                 |
| 卡片右键菜单     | 纯文字 14 行           | **14 行全部配图标**；两格栅格 `.mi`（图标槽）+ `.tx`（文字槽），槽等宽 ⇒ 文字起点对齐                              |
| 收藏分类菜单     | `✓ ＋ ✕`            | `check` · `plus` · `x`                                                              |
| 时间轴组头箭头    | `▸` / `▾`          | `caretRight` / `caretDown`                                                          |

体系侧：`ICO` **28 → 41 个**（新增 13：`caretDown/caretRight/play/star/starFill/download/dirOpen/
arrowUpLeft/x/search/tag/plus/copy`），`ico(name, cls)` 额外输出 **`data-i="<name>"`** ——  
让「换成图标了没、换成了哪个」能被断言直接读，不再靠截图目测。

### 三、门禁（新增 `tests/v4_batch1_check.py`）

**85 / 85 · PASS**。覆盖 13 个面：槽位图标名 · 视频角标 · **真实写入路径**（`setMark` / 真实点击星标后  
图标没被回写冲掉）· 四种目录卡 · 卡片字符残留 = **0** · 图标在宿主槽位内居中（≤1.5px）·  
右键菜单 14 行 · 分类菜单 · 时间轴箭头双向 · 列表视图 · 双主题 `currentColor` ·  
**9 组视口 × 字号档** · 批次 A 几何无回归（`--star-w` 26px / `.starcat` right 34px / `.fcat` top 30px）。

| 视口                | fsx         | 卡片 | 残留字符 | 几何 |
| ----------------- | ----------- | -- | ---- | -- |
| 720p / 1080p / 2K | 1 / 1.5 / 2 | 14 | 无    | OK |

**既有门禁回归（8 项全绿，改后实跑）**

| 门禁                            | 结果                          |
| ----------------------------- | --------------------------- |
| `tests/static_check.py`       | rc=0                        |
| `tests/timeline_check.py`     | **136 / 136**（含本批改过的组头箭头断言） |
| `tests/u8e_check.py`          | **67 / 67**                 |
| `tests/accent_theme_check.py` | **46 / 46**                 |
| `tests/fsx_layout_check.py`   | **0 / 14 遮挡**               |
| `tests/v23_batchA_check.py`   | **89 / 89**                 |
| `tests/v2107_e2e_check.py`    | **141 / 141**               |

### 四、顺带修掉一个既有 bug（批次 1 之前就在）

`toggleFav` 里给卡片补 `.fcat` 收藏角标写的是 `cd.insertBefore(b, cd.querySelector(".cap"))` ——  
`.cap` 后来被包进 `.cinfo` 悬浮信息层，成了**孙节点**，而 `insertBefore` 的参照节点必须是  
**直接子节点**（传后代节点抛 `NotFoundError`）。异常被同一个函数的 `catch` 吞成红色 toast，  
于是**用户侧的表现是「收藏后角标不出现 + 弹一句收藏失败」**。  
改为插在 `.cinfo` 之前（与首屏 innerHTML 的落位一致）。

> 这也是门禁本身的教训：**只看 DOM 的断言会把「被 `catch` 吞掉的失败」误判成「断言写错」**。  
> 本批给门禁加装了 **toast / 异常观察器**，并加了一条「收藏链路无被吞掉的异常」断言。

### 五、有意不做的部分

- **大图顶栏的 `★/☆`** —— 属批次 2。`toggleFav` 已为大图按钮留**文字分支**（`el.classList.contains("star")`  
  守卫），避免本批图标化把按钮上的文字整块冲掉。
- **左栏库视图的 `⚑`** —— 属批次 4。
- **不出产物** —— 按发版纪律（日常只改源码），随下一版一起打包。

---

## V2.10.8 · 体验批次 A（V23–V26 · 令牌体系收官｜**已随本版发版**）

> **本批不改版本号、不出产物。** 它是 V2.10.7 之后的一次**纯观感体系收官**：只加设计令牌 + 逐处替换，  
> **不碰任何功能逻辑**。按发版纪律（日常修复只改源码），随下一版一起打包。  
> 构想出处：`doc/UI优化与美化构想.md`（第二次构想）排出的「体验批次 A · 体系收官」，四条一次做完。

### 一、为什么做这一批

第二次构想实测出的两类缺口里，第一类是「**体系立住了，但没收回边**」——  
`z-index` 已经 100% 走刻度、尺寸已跟随 250 处、动效时长已令牌化，但**颜色 / 字重 / 字距 / 模糊 /  
品牌渐变 / 焦点环**这些维度还散着裸值。典型风险是「**下次换配色要手工同步**」：  
V2.10.7 把强调色换成「乙·钢蓝」时，品牌渐变的 3 处（含桌面壳页 1 处）就是**靠人记得**才没漏。  
本批就是把这类「靠人」全部改成「靠机制」。

### 二、四条改动

| 条目                 | 做了什么                                                | 关键令牌                                                                                                               |
| ------------------ | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| **V23** 语义色用途拆分    | 把「状态色同时当底色和当文字」拆开，与 V2.10.7 的 `--ac` / `--ac-tx` 同构 | `--ok-tx` / `--warn-tx` / `--err-tx`（深亮各一套）· `--on-err` · `--on-gold` · `--ovl-tx`                                 |
| **V24** 视觉特效令牌     | 五个还没进体系的视觉维度一次收进 `tokens.css`                       | `--blur-sm/md/lg`（2/6/8px）· `--brand-grad` · `--glow-ac` · `--fw-normal/semi/bold`（400/600/700）· `--ls-tight/wide` |
| **V25** 裸值与「半令牌」收官 | 收掉「看着用了令牌、其实偏置量写死」的写法与少量真裸值                         | `--ovl-step`（22px×fsx）· `--star-w`（26px×fsx）· `--sb-thumb` / `--sb-thumb-hover`                                    |
| **V26** 焦点环令牌化     | U8 早就定了「2px 强调色」的口径，落地却是各写各的 → 收成令牌                 | `--ring` · `--ring-in` · `--ring-edge` · `--ring-line` · `--bar-ac` · `--bar-err`                                  |

覆盖面（批量替换）：**字重 42 处**、**字距 15 处**、**模糊 5 处**、**焦点环 / 强调条 13 处**、  
**状态色当文字 17 处**、品牌渐变 2 处、裸阴影 3 处。

### 三、存量对比（`tokens.css` 之外，同一套扫描脚本改前 / 改后各跑一次）

| 维度                                 | 改前                                     | 改后                                                        |
| ---------------------------------- | -------------------------------------- | --------------------------------------------------------- |
| 裸颜色（hex / rgba 字面量）                | 67                                     | **34**                                                    |
| `font-weight` 裸值                   | 42（600×28 / 700×6 / 400×6 / **500×2**） | **0**                                                     |
| `letter-spacing` 裸值                | 11                                     | **0**                                                     |
| 裸 px                               | 54                                     | **38**（**100% 落在白名单**：壳栏同源 19 / `@media` 断点 14 / 原生滚动条 5） |
| 裸 `box-shadow`                     | 22                                     | **19**                                                    |
| 渐变 / 模糊                            | 6 / 5                                  | **5 / 5**（品牌渐变只剩 `tokens.css` 里的定义）                       |
| 裸圆角                                | 13                                     | **12**                                                    |
| 状态色 `--ok` / `--warn` / `--err` 用法 | 31（**17 处当文字** + 14 处当底色）              | **14（全部当底色 / 描边）**                                        |

> **「裸 px 40 处、重灾区是 `tags.css`」这条结论被推翻了。** 原始扫描**先剥注释再出行号**，行号对不上  
> 原文，于是把壳标题栏块里的尺寸读成了散落的裸值。改用**保留真实行号**的扫描逐处核对后确认：  
> `tags.css` 那 19 处**全部在 `#tauri-bar` 桌面壳标题栏块内**（外加 `body.is-tauri #app` 那条 32px  
> 顶部让位），它们**必须**与壳页 `tauri-app/frontend/index.html` 的窗口按钮同源、**不能跟随 `--fsx`**  
> —— 属 V6 白名单明文例外。**这 19 处若真按原口径改掉，反而会和壳页按钮错位。**

### 四、顺带修掉的两个问题

1. **一个真实的可访问性缺陷**（不在原构想里）：亮色主题下 `--on-err`（深棕黑 `#180B0A`）压在  
   `--err`（`#D13B2E`）上只有 **4.01:1**，达不到 AA —— 改成白字后 **4.80:1**。  
   同批核对了 `--ok-tx` / `--warn-tx` / `--err-tx` 压 `--panel`：深色 **9.87 / 10.30 / 6.22**、  
   亮色 **5.23 / 5.20 / 5.21**。  
   （亮色主题的状态色原值当文字是 **3.99 / 4.24 / 4.44**，**本来就不达标** —— 这正是 V23 存在的理由。）
2. **一条门禁的假失败**（`tests/v2107_e2e_check.py` 的「U1 骨架点亮」）：断言读 `::before` 的  
   computed `opacity`、期望 `1`，实测读到 `0.0023`。对 exe 实机逐帧采样证明产品规则没错 ——  
   `t+0 → 0` · `t+61 → 0.43` · `t+122 → 0.87` · `t+183 → 0.99` · **`t+244 → 1`**，读到的是  
   `transition:opacity var(--dur-base)` 的**起点**。`img` 那半边早先已用 `transition='none'` 规避，  
   `::before` 这半边漏了（伪元素写不了 inline style，只能临时插一张 `transition:none!important` 样式表）。  
   修的过程里又踩到一个更隐蔽的坑：**`getComputedStyle` 返回的是「活」对象**，撤类之后再读会读到  
   **淡出起点**（`opacity=1` / `animation=none`）—— 值必须在类还挂着时先取成原始类型。

### 五、门禁

| 门禁                                  | 结果            | 说明                                                                                      |
| ----------------------------------- | ------------- | --------------------------------------------------------------------------------------- |
| `tests/v23_batchA_check.py`（**新增**） | **89 / 89**   | 起服务 + 无头 Edge：暗 / 亮双主题令牌落地值、状态色文字对比度、焦点环 computed、模糊档、角标几何、字距随 `--fsx` 缩放、5 视口 × 双主题无回归 |
| `tests/u8e_check.py`                | **67 / 67**   | 3 条断言锚到令牌（改前基线经**还原备份 CSS** 实测 65/67，证明其中 2 条**本就红**，不是本批引入）                            |
| `tests/accent_theme_check.py`       | **46 / 46**   | 强调色双向对照                                                                                 |
| `tests/static_check.py`             | **rc=0**      | 静态门禁                                                                                    |
| `tests/fsx_layout_check.py`         | **0 / 14 遮挡** | 字号 × 视口布局                                                                               |
| `tests/v2107_e2e_check.py`          | **141 / 141** | 打包 exe 端到端                                                                              |

### 六、有意不做的部分

- **`tags.css` 那 19 处裸 px** —— 见上文，属壳栏同源尺寸白名单。
- **「`tokens.css` 之外禁止出现 px」这条静态门禁** —— 白名单的 4 类（发丝线 / `@media` 断点 /  
  原生滚动条宽 / 壳栏同源）**永远存在**，上这条断言等于写一条永假。改为**存量对比扫描**  
  （`dev/v23_scan.py`，改前 / 改后各跑一次看数字下降）。
- **V4 图标（165 处字符 / emoji）** —— 属体验批次 B，DOM 与视觉都要动，**必须分四批**，未在本批混做。

---

## V2.10.7（2026-09-16；BUG 修复 + 功能新增 + 观感调整 —— **桌面版便携目录落到 C 盘**（修复）+ **数据目录说明文案说反**（修复）+ **单图查看**（新增）+ **手动刷新按钮**（新增）+ **强调色换「乙·钢蓝」并把文字用色拆出来**（观感调整）；**桌面版已出试用包 try3，网页版 exe 与源码包已打包发版**）

用户口径（2026-09-15/16，共五条）：

- 「便携的这个迁移的程序目录怎么还是在 C 盘，而且文案写的也有问题，放在用户目录不是会受到换机和重装的影响吗」（09-15，附截图）
- 「现在的 UI 高亮的蓝色有点难看，能不能调一下，给个方案」（09-15）
- 「我希望加入一个能单独打开一张图片的功能，方便查看别人给的原图的提示词和配方，也先做方案」（09-15）
- 「此次更新合并计入 2.10.7，先出个桌面端我试用一下」（09-16）
- 「现在生成图片后有时候不会及时刷新图库，现在的设定还是 5 秒刷一次吗？能不能加个刷新的按钮，方便立刻刷新出新图」（09-16，桌面版试用第一轮反馈）

**版本号口径**：本版既有 BUG 修复，又有新功能与观感调整 —— 按版本规则本应按**功能号**计  
（V2.10.6 → V2.11.0），但**用户指定并入 V2.10.7**，故以用户指定为准：源码、壳工程、文档一律以  
**2.10.7** 落版。后两项此前曾按 V2.11.0 标注（源码注释、规范文档、测试脚本名），收到口径后已  
**全部回改为 V2.10.7** —— 否则源码里会留下一个**从未发布过的版本号**，与本文档口径矛盾。

后两条（配色与单图）都**先出方案再做**。用户选定：强调色取 **乙·钢蓝** 并**同时拆分文字用色**；  
单图入口**只做按钮**（不做拖放、不做粘贴）。  
最后一条（刷新按钮）诉求明确、范围小，**未再出方案，直接实现**。

### 一、桌面版便携目录落在 C 盘（修复）

**现象**：桌面版（Tauri 壳）里切到「程序目录（便携）」，界面显示的落点是  
`%LOCALAPPDATA%\ComfyMediaViewer\backend\cmv-data` —— 一个**系统盘**目录，  
与「便携」的语义直接冲突；用户把程序文件夹拷到 U 盘，数据并不跟着走。

**根因链**（逐环都有源码级证据）：

| # | 环节                                       | 事实                                                               |
| - | ---------------------------------------- | ---------------------------------------------------------------- |
| 1 | 应用 `server.py:_exe_dir()`                | 取 `Path(sys.executable).parent` 当「程序目录」                          |
| 2 | 桌面壳 `main.rs:ensure_backend_extracted()` | 把内嵌后端 exe **释放到** `%LOCALAPPDATA%\ComfyMediaViewer\backend\` 再运行 |
| 3 | 两者相交                                     | 后端的 `sys.executable` = **释放目录** ⇒ `_exe_dir()` = 释放目录            |
| 4 | `server.py:_resolve_data_dir()`          | 便携标记与 `cmv-data/` 都挂在 `_exe_dir()` 上 ⇒ **落 C 盘**                 |

根子在第 2 步：**壳把后端搬到了别处运行，后端就无法靠自己知道「用户把程序放哪了」**。  
壳是唯一知道答案的人（`std::env::current_exe()` 就是用户双击的那个位置），必须由它告诉后端。

**修复**：后端新增 `--app-dir` 覆盖，壳启动后端时把自己 exe 的真实所在目录传进去。

- `server.py`：新增 `_preparse_app_dir()`，在**导入期**就从 `sys.argv` 抠出 `--app-dir`。  
  之所以不能等 `argparse`：`PORTABLE_FLAG` / `DATA_DIR` 等一批模块级常量在**导入时**就算好了，  
  它们比 `main()` 跑得早 —— 这也正是这段时序容易踩空的地方。
- `_exe_dir()` 优先级：`CMV_EXE_DIR` 环境变量（验证脚本的隔离开关，最高）> `--app-dir`（桌面壳传入）> `sys.executable` 父目录（常规）。  
  把环境变量留在最高位是刻意的：门禁脚本必须能压过壳传的值，否则一次测试就会在真实程序目录留下 `portable.flag`。
- `main.rs`：新增 `app_dir()`（`current_exe()` 的父目录），`spawn_backend()` 用 `--app-dir` 传过去。
- `argparse` 也补了 `--app-dir` 声明，让 `--help` 能自解释。

**验证**（`_artifacts/reports/app_dir_probe.py`，**22 / 22**，含反证）：  
在独立子进程里按真实 argv / 环境重新导入 `server.py`（模块级常量的时序才是被测对象），  
用临时目录伪造「用户放程序的地方」与「壳的释放目录」：

- 反证：壳**不**传 `--app-dir` 时，`portable.flag` 从释放目录取、数据落 `释放目录\cmv-data`（**原 BUG 原样复现**）
- 修复：壳传 `--app-dir` 后，数据落 `程序目录\cmv-data`，与释放目录无关
- 另覆盖：`--app-dir=` 等号写法、标记内 `dir` 绝对/相对路径、标记非 JSON 的容错、`CMV_EXE_DIR` 优先级、无覆盖时的两条回归

### 二、数据目录说明文案把事实说反（修复）

**现象**（同一条反馈的后半句）：选「用户目录」时界面写  
**「默认放在用户目录，换机或重装程序都不受影响」** —— 说反了。

用户目录就是 `%LOCALAPPDATA%\ComfyMediaViewer`，**在系统盘上**，重装系统 / 换电脑**必然丢**；  
真正不受影响的是「换程序版本、把程序挪到别处」这类操作。原文把两个方向弄拧了。

**修复**：`frontend/js/settings.js` 的 `ddHint` 按**两种落点各自的真实取舍**重写，  
不再写「不受影响」这种一边倒的话：

| 位置       | 好处                     | 代价                       |
| -------- | ---------------------- | ------------------------ |
| 用户目录（默认） | 换程序版本、把程序挪到别处都不受影响     | **重装系统或换电脑会丢**，需自己备份     |
| 程序目录（便携） | 整个文件夹拷到 U 盘 / 别的电脑就能带走 | 跟着程序走，**程序被删或被挪，数据也跟着走** |

同步更新 `frontend/index.html` 两个档位按钮的 `title`，以及 `doc/使用说明.md`、  
介绍页 `ComfyMediaViewer V2.10.7 介绍.html` 的相关段落（介绍页原先也只讲便携的好处、不提代价）。

**验证**：`tests/f28v17_check.py` **35 / 35** 全绿 —— 该门禁断言说明文字含「用户目录」、  
未重启时含「重启」，新文案两条都满足；`tests/hint_fix_check.py` **5 / 5** 亦无回归。

### 三、单图查看（新增）：打开库外图片，直接看提示词与配方（新增）

**要解决的问题**：别人发来一张原图（微信 / QQ / 网盘），只想看它的**提示词和配方**。  
今天的做法是先把图拷进 ComfyUI 的 output 目录、再回来看刷新后的列表 —— 只为看一眼参数，  
先得污染一次出图目录，几次之后还会混进正常结果里。

**关键事实（决定了做法）**：解析内核早就存在 —— `png_meta()` / `parse_jpeg_meta()` /  
`parse_meta()` / `parse_comfy_prompt()` 与 `/api/meta`、`renderMeta()`、`/api/open_in_comfy`、  
`/api/export` 全都在跑。**唯一**挡住库外图片的是 `inside_root()` 这一道闸门  
（`/api/meta` / `/api/file` / `/api/thumb` 都靠它挡越权路径）。  
所以这不是「从零做一套看图」，而是**在闸门上精确开一个口子**。

| 层  | 改动                                                                           | 理由                                       |
| -- | ---------------------------------------------------------------------------- | ---------------------------------------- |
| 常量 | `SOLO_DIR = DATA_DIR / "solo"`、`SOLO_MAX_BYTES`（64 MB）、`SOLO_KEEP_MAX`（20 张） | 暂存区跟随数据目录 → 便携模式下跟着程序走                   |
| 闸门 | `inside_root()` 放行 `SOLO_DIR` 子树，并补 `STATE["root"]` 为空时的兜底                   | 放行范围**只有这一个目录**，不是「库外一律放行」               |
| 端点 | 新增 `POST /api/solo`                                                          | 收原始字节 → 按**文件头**判类型 → 按内容哈希命名落盘 → 返回绝对路径 |
| 治理 | `/api/sysinfo` 增 `solo` 占用项；`/api/cache_clear` 支持 `{"what":"solo"}`          | 会自己长大的目录必须有可见占用与出口                       |
| 前端 | 顶栏「打开图片」按钮 + 隐藏的 `<input type=file>` + `S.solo` 隔离视图                         | 见下                                       |

**为什么绕后端落盘、而不是 `URL.createObjectURL(file)` 直接喂 `<img>`**：  
提示词解析、下载、导出工作流、送 ComfyUI **全都按路径走后端**，`blob:` URL 在后端根本不存在，  
那一整条能力得重写一遍；而且刷新一次 blob 就失效。落盘换来的全部代价，只是数据目录里多一个  
**可清理的暂存区**。同一张图重复打开按内容哈希**复用同名文件**，反复看不会累积。

**前端怎么做到不误伤库内**（本次最大的风险点，专门做了反证）：

- 新增 `S.solo = {items:[单条], idx:0}` 独立视图，**全程不动 `S.view` / `S.idx`** ——  
  那两个是网格与左栏选中态的真相，一旦被临时顶掉，关掉大图后网格会跳回错的位置。
- 新增取值层 `curList() / curIdx() / curItem()`，把「对当前这一张动手」的处理器统一改读它：  
  下载 / 删除 / 打开位置 / 收藏 / 收藏分类 / 复制提示词 / 送 ComfyUI / 导出工作流 / 翻页 / 复制。
- `body.solo` 一次性关掉**只对库内条目才有意义**的控件：收藏 / 分类 / 标记 / 打开位置 / 删除 /  
  翻页 / 胶片条 / 标签面板。**提示词、配方、复制、下载、送 ComfyUI 全部保留** —— 那正是本模式的用途。
- 删除做了**双保险**：按钮既被 CSS 隐藏，处理器里也再挡一道 `if(!it || S.solo) return`  
  —— `Delete` 快捷键是直接点那个隐藏按钮的，不挡就会「看着别人的图，删掉自己库里一个文件」。
- 单图**不写「最近使用」**：临时副本会被暂存区清掉，记进去就是一条死链。

**刻意不做拖放与粘贴**：桌面壳 `dragDropEnabled` 默认为 `true`，Windows 上它会劫持 OLE 拖放，  
WebView 里的 HTML5 `drop` 事件收不到，要做拖放必须改 `main.rs` 并重编 Rust；  
粘贴在桌面壳里也拿不到跨应用剪贴板图像。两者留待下一版。

**已知边界（如实说明）**：微信 / QQ **不勾「原图」**&#x8F6C;发会重新编码图片，PNG 的 `tEXt` 块  
（提示词就存在这里）会丢 —— 这时图能正常打开，但一个字段都解析不出来，需要对方发原图。

**入口位置**（2026-09-16 试用反馈调整）：按钮原先夹在「工具⋯」与「设置」之间 —— 而「工具」是  
**下拉菜单触发器**，紧跟其后的按钮会被读成菜单项。现移到右侧功能组**第一位**：  
`[打开图片] [回收站] [工具⋯] [设置]`。  
（09-16 又加入「刷新」，序列变为 `[打开图片] [刷新] [回收站] [工具⋯] [设置]` —— 同样排在「工具」这个下拉菜单触发器**之前**，理由见下一节。）

**一个字段都解析不出来时，必须解释「为什么」**（同日补入）：截图、二次编辑、过在线压缩工具，  
以及转发时没勾「原图」，都会剥掉图片里的生成信息。单图模式下这时会弹一条**警示提示**  
「这张图没有内嵌提示词与生成参数」，展开「详情」能看到三条常见原因与「让对方发原图」的做法，  
并带一个「重新选图」的出口。**库内不弹** —— 自己下载的壁纸 / 截图本来就没有生成信息，  
每开一张弹一次会变成噪音；那里只在面板里留一句「这张图没有内嵌生成信息（提示词 / 模型 / 参数）」。

**顺带修掉一个隐藏至今的判定 BUG**：那句空态文案原本的条件是  
`!Object.keys(meta).length && !parsed`，但后端对**任何**图片都会往 `meta` 里塞 `IHDR`（尺寸），  
这个长度恒 ≥1 ⇒ 该分支**从来没有成立过**，用户点开一张没配方的图只看到「修改时间｜大小｜尺寸」，  
一句解释都没有（这正是本次反馈的由来）。现改为按「有没有**生成信息**」判定  
（`parsed` 或 `prompt` / `workflow` / `parameters`），且空态文案由 `h=` 改 `h+=` ——  
时间 / 大小 / 尺寸是任何文件都该看到的，不该被一句空态冲掉。

### 四、生成完图能立刻看到：顶栏「刷新」（新增）

用户口径（09-16 第二轮试用反馈）：「现在生成图片后有时候不会及时刷新图库，现在的设定还是  
5 秒刷一次吗？能不能加个刷新的按钮，方便立刻刷新出新图」。

**先回答「还是 5 秒吗」**：是，仍是 `setInterval(pollDir, 5000)`。但「有时候不及时」的根因  
不是间隔太大，而是轮询带**一组防打扰暂停条件**，命中任何一条就整趟跳过：

| 暂停条件              | 为什么这么设计                      |
| ----------------- | ---------------------------- |
| `!autoOn`         | 设置「行为」页可以把自动刷新关掉             |
| 收藏视图 / 批量选择       | 这两个视图有自己的列表口径，后台换源会打断正在进行的操作 |
| `document.hidden` | 切到别的窗口时不刷（省目录遍历，也避免看不见的变化）   |
| 对比视图              | 对比态有独立状态机                    |
| 提示词搜索中 / 参数筛选中    | 正在分析元数据，重排会打断                |

单看每一条都合理，合起来就是「刚生成的图没出现时**用户毫无办法**」—— 只能干等或整页刷新。  
其中**最常见**的一条是「切到 ComfyUI 生成 → 切回 CMV」：切走期间整趟跳过，  
切回来最多还要再等满一个 5 秒周期，感受上就是「没反应」。

**本次做三件事**：

1. **顶栏新增「刷新」按钮** `#btnRefresh`，位置 `[打开图片] [刷新] [回收站] [工具⋯] [设置]`  
   —— 紧接「打开图片」，仍在「工具」这个下拉菜单触发器**之前**（上一节的排位原则继续遵守）。  
   点它 = `POST /api/rescan`（清服务端**目录指纹短缓存与统计节流**）+ 重载列表 + 对齐前端指纹。  
   用 `rescan` 而不是直接重载，是因为 1.5 秒的指纹短缓存与统计节流位可能让刚写进来的图仍看不见；  
   它只丢指纹与节流，**不动提示词索引表**，比「重建索引」便宜得多。  
   与设置「数据」页原有的「强制重扫当前目录」**合并为同一份实现**（`extras.js` 的  
   `mvForceRefresh`）—— 早先那处自己写过一遍，两处逻辑迟早漂移。
2. **快捷键 `R`** 等同点按钮，并写进 `?` 速查面板。反证：光标在输入框里、弹窗开着时**不抢键**  
   （与 `/` `P` `F` `T` 同一套约定）。
3. **切回窗口立刻补查一次**（`visibilitychange` / `focus`，1.2 秒内合并去重）。  
   隐藏期间轮询整趟跳过、`lastSig` 保持离开时的值，所以这一补**必然**能比出变化 ——  
   最常见的动线从此不必等满一个周期。

**顺带修掉两个真问题**（都是查这条需求时翻出来的）：

- **静默重载会让「当前这张」漂移**（既有 BUG）：列表按 `mtime` 倒序，新图插在**最前**，  
  而 `load()` 只换 `S.items` 不动 `S.idx` —— 于是 `S.idx` 原地不动地指向**别人**。  
  大图开着时后果最重（历史上出过「Delete 删错文件」）。现统一走 `silentReload()`：  
  重载后按 **path** 复位（`keepIdxByPath`）；并把「大图态整趟跳过轮询」改成  
  「照常刷新 + 复位」，新图能进胶片条而当前这张不动。门禁里配了一条**反证**：  
  沿用刷新前的下标会指向另一张 —— 证明复位确有必要，不是摆设。
- **`refresh` 图标自身超出图标口径**：路径末段 `M13.3 2.6v3.3h-3.3` 里 (13.3, 2.6) 距中心  
  **7.57**，超出 §3.3 的「外廓半径 ≤ 7.0」。之所以一直没暴露，是因为这条图标其实是**死配置** ——  
  `settings.js` 里的映射写的是 `#btnAR .ic`，而 `#btnAR` 是文字按钮「⟳ 自动刷新」，  
  **没有 `.ic` 子元素**，`$(sel)` 取到 `null` 就跳过了。本次按口径重画  
  （r=4.5 圆弧 + 末端箭头，极径上限 **5.89**）；同时给门禁补一条「极径必须解析得出」——  
  因为 **NaN 恰好会骗过 `<= 7.0` 的比较**（这次就骗过一次，见第六节）。

**底栏为什么只报「正在刷新当前目录…」而不停在「已刷新 N 个」**：`/api/rescan` 会让提示词索引  
重建，统计扫描器随后就会播报「正在扫描生成参数…」—— 那是**后台真在跑**的状态，比「已刷新」  
更该占底栏。所以收尾改成**让位**：只在扫描器无事可报时兜一个「已刷新 · 当层 N 个媒体文件」，  
避免底栏永久挂着过程态。刷新结果本身由 toast 承担（「已刷新（当层 N 个文件）」）。

**单图模式下按钮让位**：单图看的是库外文件，刷新库目录没有意义 —— CSS 隐藏 + 处理器再守一道  
（连点它也不发请求），与「删除」同一套双保险。

### 五、强调色换「乙·钢蓝」，并把文字用色拆出来（观感调整）

**问题核查**：用户口径「高亮的蓝色有点难看」经源码核查是**真实的**，不是主观偏好：

| # | 现象                                         | 源码级依据                   |
| - | ------------------------------------------ | ----------------------- |
| 1 | 满饱和电光蓝，大面积选中态发刺                            | `--ac:#306CFC` 饱和度约 99% |
| 2 | 深 / 亮两主题**用同一个值**，浅底上更显轻浮                  | 亮色 `--ac` 也是 `#306CFC`  |
| 3 | 白字压强调色对比度 **4.49**，差一点才到 AA(4.5)           | 相对亮度 L = 0.1838         |
| 4 | 强调色**当文字**压深底只有 **3.83**，明显不达标             | 同一个值又被当文字色用             |
| 5 | 亮色主题 `--ac2` 比 `--ac` **更亮**，却被当文字色用了 10 处 | 浅底对比度仅 **2.97**         |
| 6 | 大面积 `--ac-soft` 选中底发脏                      | 派生自同一色相、面积一大就露馅         |

**根因（一条，同时解释 3 与 4）**：白字压强调色达 AA 需 L ≤ 0.1833；强调色**当文字**压深底达 AA  
需 L ≥ 0.2247 —— **两个区间不相交**，同一个色值不可能两头都达标。原值 0.1838 卡在中间，  
于是「按钮底色不够深、文字色又不够亮」，两头各差一口气。**结论：必须拆成两套令牌。**

**方案与取舍**：给出四套候选（甲·靛蓝 / **乙·钢蓝** / 丙·青蓝 / 丁·石墨蓝）并逐一实测对比度，  
用户选 **乙·钢蓝**，并采纳「**同时拆 `--ac-tx`**」—— 只换色值不拆用途的话，  
第 3、4 条只会从「两头都差」变成「一头好一头差」。

**令牌改动**（`frontend/css/tokens.css`，全站唯一颜色来源）：

| 令牌          | 用途                             | 深色（默认）                 | 亮色                    |
| ----------- | ------------------------------ | ---------------------- | --------------------- |
| `--ac`      | 底色：主按钮 / 分页选中 / 选中块            | `#3B6BE0`              | `#2F5FD0`             |
| `--ac2`     | 底色：悬停 / 按下（深色下取**更深**而非更亮）     | `#2F5FD0`              | `#254FBC`             |
| `--ac-tx`   | **文字 / 图标**：键名 / 选项卡 / 链接 / 图标 | `#7CA6F5`              | `#2F5FD0`             |
| `--ac2-tx`  | 强调色文字·次要 / 悬停态                 | `#94B8FA`              | `#254FBC`             |
| `--ac-soft` | 选中底 / 焦点光环                     | `rgba(59,107,224,.16)` | `rgba(47,95,208,.12)` |

同步改动：`--tl-dot` / `--tl-ring`（时间轴）、`--s-active` / `--s-ac*`（侧栏等固定深色区）、  
品牌方块渐变 `#558CFC→#306CFC` 改为 `#3B6BE0→#2A55C8` —— 其中**桌面壳启动遮罩那一份是独立文档**  
（`tauri-app/frontend/index.html`，读不到 `tokens.css`），必须单独同步。

**引用分流**：用 `(?<![-\w])color:var\(--(ac2?)\)` 正则，把「文字用途的 `color`」  
在 **8 个文件**里改了 **25 处**为 `--ac-tx` / `--ac2-tx`；保留的 `var(--ac)` / `var(--ac2)`  
引用经 grep 复核**全部是底色 / 边框 / 焦点环用途**。

> ⚠️ 桌面壳的品牌色是**编译期嵌入**的（壳页与 sidecar 都打进 exe），改完源码桌面版不会自动生效  
> —— 发版时必须重编 Rust。

### 六、门禁断言跟改（6 条）

这次有两条改动**正当地**打破了既有门禁里写死的期望值，不改就是假失败。按「门禁断言须跟改」处理：

| 脚本                 | 原断言                              | 改后                          | 原因                                                                                                       |
| ------------------ | -------------------------------- | --------------------------- | -------------------------------------------------------------------------------------------------------- |
| `b12_check.py`     | 底栏 busy 点 = `#558CFC`            | = `#2F5FD0`                 | busy 点取 `--ac2`，强调色换色后深色下就是 `#2F5FD0`                                                                    |
| `b12_check.py`     | 数据页占用行 = 3                       | = 4                         | 新增「单图暂存」占用行                                                                                              |
| `b12_check.py`     | 顶栏图标按钮数 = 4                      | = 5                         | 新增「打开图片」入口                                                                                               |
| `b12_check.py`     | 顶栏图标按钮数 = 5                      | = 6                         | 新增「刷新」入口（09-16 第二轮）                                                                                      |
| `solo_ui_check.py` | 顶栏首位按钮之后紧跟 = `btnTrash`          | = `btnRefresh`              | 同上，序列插入了一位                                                                                               |
| `f28v17_check.py`  | 速查面板 = 20 行 / 25 键帽 / 键帽序列起于 `/` | = 21 行 / 26 键帽 / 起于 `/` `R` | 面板「浏览」组新增 `R` 键（刷新当前目录）。**改前先静态核对** `KEY_GROUPS`（4+4+6+4+3=21 行、4+7+7+5+3=26 键帽），确认是源码真的变了再改断言，不是把断言迁就现状 |

### 七、发版产物（**全三件套已发版**：网页版 exe + 桌面版 + 源码包，附说明书与介绍页）

用户口径：09-15「先不发版」→ 09-16「先出个桌面端我试用一下」。

| 产物           | 位置                                                  | 状态                                                                                                                                                                                                                                        |
| ------------ | --------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 桌面版（Tauri 壳） | `dist-desktop\ComfyMediaViewer Desktop V2.10.7.exe` | **已重出（try3）**：壳 `26b71f767145` / 23,265,792 B，内嵌 sidecar `517c37a3ff1a` / 15,185,863 B，**含刷新按钮 + 静默重载复位**（包内已从 HTTP 验到，见第八节）。前三版分别在 `backup\desktop-v2107-20260916\`（原始）/ `desktop-v2107-try1-20260916\` / `desktop-v2107-try2-20260916\` |
| 单文件网页版 exe   | `dist\ComfyMediaViewer V2.10.7.exe`                 | **已发**（15,185,016 B）                                                                                                                                                                                                                      |
| 源码包          | 工程根 `ComfyMediaViewer V2.10.7 源码.zip`（含桌面端源码）       | **已发**                                                                                                                                                                                                                                    |
| 用户说明书        | `dist\ComfyMediaViewer V2.10.7使用说明.docx`            | **已发**                                                                                                                                                                                                                                    |
| 单页介绍页        | 工程根 `ComfyMediaViewer V2.10.7 介绍.html`              | **已发**                                                                                                                                                                                                                                    |

> 打包注意事项：⓪ 桌面版试用包**已按本批改动重出（try3）**；重打时踩到一个坑：**用户当时正开着上一版 exe，Windows 允许重命名运行中的 exe、但不允许就地覆盖**（`copy` 报 `PermissionError 13 另一个程序正在使用此文件`，而 `tasklist` 里确实有该进程）⇒ 顺序改为「**先把旧包挪出目录，再放入新壳**」（同盘 rename 瞬时完成），旧包挪到 `%TEMP%`，关闭程序后可自行删除；  
> ① **桌面版必须重编 Rust** —— 壳页启动遮罩的品牌色随本版改了，且 `--app-dir`  
> 是壳侧新增行为，两者都是**编译期嵌入**，换文件无效；② 前端 JS/HTML 有改动（单图 + 配色），  
> **网页版 exe 也要重打**；③ 源码包要重新生成（新增 `tests/solo_api_check.py` /  
> `tests/solo_ui_check.py` / `tests/v2107_shot.py`，第二轮再加 `tests/refresh_btn_check.py` / `tests/v2107_refresh_shot.py`，工程根多几个 `dev/patch_*.py`）。

### 八、验收

| 脚本                                    | 结果             | 覆盖                                                                                                                                                                                                                                                                               |
| ------------------------------------- | -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `_artifacts/reports/app_dir_probe.py` | **22 / 22**    | `--app-dir` / `CMV_EXE_DIR` 覆盖与优先级、便携落点、原 BUG 反证、4 项回归                                                                                                                                                                                                                           |
| `tests/f28v17_check.py`               | **150 / 150**  | F28 便携模式端到端（切换 / 迁移 / 重启生效 / 文案断言）+ V17 速查面板（5 组 / **21 行** / **26 键帽**，每条与 `KEY_GROUPS` 逐条对齐；3 条计数断言随本版跟改）                                                                                                                                                                      |
| `tests/solo_api_check.py`             | **31 / 31**    | 后端：上传 → 落盘字节一致 → `/api/file` 可取 → `/api/thumb` 可用 → `/api/meta` 解析出提示词；**反证**：非图片 415 / 伪装 415 / 空体 400 / 超限 413（读 body 前就拒）/ **库外真实文件仍 404**（放行范围没被写宽）/ 库内文件仍 200；限量 25 张压到 20；清除后归零且仍可用                                                                                        |
| `tests/solo_ui_check.py`              | **65 / 65**    | 前端：按钮与图标口径（解析 `d` 算极径 ≤ 7.0）、点按钮唤起选择器、CDP 真填文件打开单图、详情面板出提示词、库内控件全隐藏、**`S.idx`/`S.view` 分毫未动**、胶片条空、**单图下点删除不弹框且库内文件数不变**、Esc 关闭后控件恢复、设置「数据」页出现单图暂存行并能清除                                                                                                                          |
| `tests/refresh_btn_check.py`（新增）      | **38 / 38**    | 手动刷新端到端：**在测试进程里往库目录写一张新 PNG**（等价 ComfyUI 刚出图）→ 点按钮 → 新图真的进 `S.items`、网格卡片 +1、计数更新、toast 报数；**反证**：关掉自动刷新后等满一个轮询周期仍不出现（排除「轮询碰巧生效」）；大图开着时刷新**当前 path 与大图名分毫未动**，且「沿用刷新前下标会指向另一张」证明复位确有必要；连点 3 次只发 1 个 `/api/rescan`；`R` 键生效，且「输入框里 / 弹窗开着」两条反证不触发；单图模式下按钮 `display:none` 且点了也不发请求 |
| `tests/v2107_desktop_check.py`        | **33 / 33**    | 桌面壳（打包产物）：差异窗口**四格反证**（新壳命中新窗口 / 新壳不中旧窗口 / **旧壳命中旧窗口** 证明窗口可搜 / 旧壳不中新窗口）+ 把壳内嵌的 sidecar 跑起来从 HTTP 读 —— 版本 2.10.7、`mvForceRefresh`、`keepIdxByPath`、`visibilitychange`、`btnRefresh`、顶栏顺序 `open@2692 < refresh@3026 < trash@3279`、速查面板含 `R` 键（21 行 26 键帽）+ 单图链路回归                   |
| `tests/accent_theme_check.py`         | **46 / 46**    | 强调色：深亮双向 `getComputedStyle` 实际值 + 映射链 + 反例（`--ac ≠ --ac-tx` 证明拆分生效）+ 用实际渲染色算 WCAG                                                                                                                                                                                                |
| `tests/b12_check.py`                  | **192 / 192**  | 多视口布局 / 顶栏 / 设置面板 / 底栏状态位（3 条期望值随本版更新）                                                                                                                                                                                                                                           |
| `tests/hint_fix_check.py`             | **63 / 63**    | 设置抽屉提示相关回归                                                                                                                                                                                                                                                                       |
| `tests/static_check.py`               | 干净             | 悬空 id / 重复函数 / 静态扫描                                                                                                                                                                                                                                                              |
| `node --check frontend/js/*.js`       | 12 / 12        | 全部前端模块语法                                                                                                                                                                                                                                                                         |
| `cargo check --release`               | 通过 · 0 warning | 壳改动编译无告警                                                                                                                                                                                                                                                                         |

---

### 九、发版（2026-09-16，已打包发版）

全三件套 + 配套文档一并产出：

| 产物      | 路径                                                  | 大小 / 说明                                                  |
| ------- | --------------------------------------------------- | -------------------------------------------------------- |
| 网页版 exe | `dist\ComfyMediaViewer V2.10.7.exe`                 | 15,185,016 B（PyInstaller 单文件，前端整目录嵌入）                    |
| 桌面版     | `dist-desktop\ComfyMediaViewer Desktop V2.10.7.exe` | 23,265,792 B（壳 `26b71f767145`，内嵌 sidecar `517c37a3ff1a`） |
| 源码包     | `ComfyMediaViewer V2.10.7 源码.zip`                   | 760,365 B（61 项 / 12 桌面端源文件）                              |
| 说明书     | `dist\ComfyMediaViewer V2.10.7使用说明.docx`            | 67,422 B（由 `doc/使用说明.md` 经 `build_manual.py` 整体生成）       |
| 介绍页     | `ComfyMediaViewer V2.10.7 介绍.html`                  | 26,319 B                                                 |

> 旧版（V2.10.6 的 exe / docx / 源码 zip / 介绍页）已归档至 `backup\`。  
> 验证：网页版 `tests/v2107_e2e_check.py`、源码包 `tests/v2107_src_verify.py` 全绿。

## V2.10.6（2026-09-14/15；源码分发包修订 + 桌面端观感三修 —— **源码包开始收录桌面端（Tauri 壳）源码** + **启动动画** + **任务栏图标模糊修复** + **设置抽屉去 ✕**；已打包发版：exe + 桌面版 + 源码包）

用户口径：「以后的源码包带上桌面端的」（2026-09-14 指定）；  
「全部发版，版号保持 V2.10.6」（2026-09-15 指定 —— 即把桌面端观感三修并入本版重发，**版本号不递增**）。

本版分两批：**第一批**只改分发包内容（产品行为零变化），**第二批**只改桌面端观感（网页版 exe 的界面与后端逻辑一字未改），  
两者叠加仍不足以触发功能版号，故按 BUG 规则 **+0.0.1**（V2.10.5 → V2.10.6）。

### 一、背景

此前源码包走白名单收录（`frontend/` + `doc/` + `tools/` + 根 8 文件），  
`tauri-app/` 一直在**明确排除**清单里 —— 结果是**源码包只含网页版源码，拿到包的人无法自行编出桌面版**。  
实测复核过全部 15 个历史源码包（V1.3 → V2.10.5），桌面端文件数**均为 0**。

### 二、改动：源码包增收桌面端源码

`dev/v2106_src_pack.py` 在原白名单之上新增 **12 个桌面端源文件**（显式清单，不走递归）：

| 位置                     | 文件                          | 说明                                                               |
| ---------------------- | --------------------------- | ---------------------------------------------------------------- |
| `tauri-app/frontend/`  | `index.html`                | 壳页：窗口按钮 + `#app-frame` iframe + postMessage 桥                    |
| `tauri-app/src-tauri/` | `Cargo.toml` / `Cargo.lock` | 依赖与锁定版本（保证别人能复现同一套 crate）                                        |
|                        | `build.rs`                  | `tauri_build::build()`                                           |
|                        | `tauri.conf.json`           | 窗口配置（无边框 / 尺寸 / 图标清单）                                            |
|                        | `src/main.rs`               | 壳主逻辑：`include_bytes!` 内嵌后端 + 端口探测 + 导航 + 退出回收                    |
|                        | `capabilities/default.json` | 窗口控制权限                                                           |
|                        | `icons/` ×5                 | `32x32.png` `128x128.png` `128x128@2x.png` `icon.ico` `icon.png` |

**明确排除**（是产物不是源码，进了包会污染语义并撑大体积）：

- `tauri-app/src-tauri/binaries/*.exe` —— **15.2 MB** 内嵌后端，一进包 zip 会从 0.5 MB 涨到 ~2.8 MB；
- `tauri-app/src-tauri/target/`（GB 级构建缓存）、`gen/schemas/`（cargo 生成物）；
- `cargo_out.txt` / `tauri_shell_out.txt` / `tauri_shell_err.txt` / `tcheck.py`（调试残留）。

⇒ 源码包由 **49 项 / 500 KB** 变为 **61 项 / 约 714 KB**（净增 12 项 / 约 214 KB）。

### 三、改动（第二批）·桌面端观感三修

> 三项**只改桌面端（Tauri 壳）**。单文件网页版 exe 的前端 / 后端逻辑**一字未改**，  
> 但**桌面版 exe 必须重新编译**（壳页与 sidecar 是编译期嵌入，换文件无效），故本轮 `dist-desktop\` 产物被重出。

#### 3.1 启动动画（新增）

桌面版过去启动是「白屏 → 应用突然出现」，内嵌后端探测端口 + 解压释放的**那几秒**没有任何反馈。  
本版加一段**媒体流启动动画**：CF 方块居中 + 卡片流极坐标弥散 + 中心椭圆遮罩护住文字。

- **三段式**：入场（0~800ms）→ 保持段（**无限循环**，真正撑住等待时长）→ 收束（250ms，收到停止信号后 300ms 才摘 `.gone`）
- **落点是单文件** `tauri-app/frontend/index.html`，故 CSS / JS **全部内联**，令牌抄进壳页 `:root`（壳页零新增资源）
- **不做**进度条 / 假百分比；**不做**浅色主题联动（壳页无主题上下文，跟错色比不跟更糟）
- 零回归契约全部保留：`__bootError` 钩子（含 `.failed` 态）/ `#boot.hide` / 拖拽热区 / `mv:drag`·`mv:max`·`mv:bar-h` 桥 / `#winctrls` 不被遮

踩坑与判据（实施中实测得出，记下来避免下次重犯）：

- z 链必须严格分层：`.flow` 1 < `.glow` 2 < `.coreWrap`/`.stage`/`.brand` 3；`#boot` 5 < `#winctrls` 100（窗口按钮始终可点）
- **同一元素挂两个 `transform` 动画会互相覆盖** ⇒ 拆成 `.coreWrap`（缩放）> `.core`（呼吸）两层
- 弥散**必须走极坐标**（半径 + 角度），否则卡片会糊在中心、留不出空洞
- `#boot` 是 column flex ⇒ 直接 `top:50%` 与方块**不同心**，改用 `.stack` 锚 `top:38px` 对齐
- 文字保护罩用**椭圆**（正圆护不住第二行）
- CSS 动画别用独立的 `translate` 属性（旧 WebView2 支持不稳），并进 `@keyframes`

#### 3.2 任务栏图标模糊（修复）

**现象**：桌面版在任务栏 / Alt+Tab 里的小图标发糊。

**根因（定位到源码行）**：`tauri-codegen 2.6.3` 的 `src/image.rs:57` **固定取 ico 的第 0 个目录项**当图标帧；  
而 Pillow 保存多尺寸 ico 时**按尺寸升序**写目录项 ⇒ 首帧是 16×16，  
被 Windows 的 `WM_SETICON(Small)` 拉大到 24 / 32 / 48px 使用 ⇒ **必然糊**。

**修复**：`make_icon.py` 新增 `write_ico()`，**手工重排 ICONDIR / ICONDIRENTRY**，把帧序写成  
`[256, 128, 64, 48, 32, 16]`（Pillow 事后必重排，所以只能自己拼二进制，不能靠 `save(..., sizes=...)`）。  
`app.ico`（exe 资源）与 `tauri-app/src-tauri/icons/icon.ico`（壳窗口图标）**必须是字节同一份**，两处同步。

**验收证据**：新 exe 内 256×256 RGBA 命中、16×16 命中数变为 `-1`（旧版恰好相反）；  
图标锐度实测 41 / 48 / 48（24 / 32 / 48px 档，修复后）对 30 / 41 / 53（修复前）；  
对照原生帧基准 23 / 32 / 41。

> 说明：修复后 48px 档（32）仍略低于原生帧（41）—— 原因是 256→48 单次缩放、且 Tauri 不暴露「按 DPI 取原生帧」的入口；  
> 备用 B 方案（`main.rs` 里 `LoadImageW(..., 32512, SM_CXICON)` + `WM_SETICON`）能再补一点，但收益极小、破坏面偏大，本版**不做**。

#### 3.3 设置抽屉右上角 ✕ 与窗口按钮重叠（修复）

**现象**：桌面版里点开设置抽屉，抽屉头部右上的 ✕ 与壳层固定的三个窗口按钮叠在同一坐标。

**根因**：壳页三按钮 46×3 = 138px `fixed` 悬浮右上（z=100），设置抽屉头部照搬网页版布局也在右上角。

**修复**：删掉 `#setClose`（`tauri-app/frontend/index.html`），靠「点遮罩外部退出」+ `Esc` 退出；  
`js/settings.js` 初始焦点从 ✕ 改到 `.set-tab`（首个页签）、删掉 `bc.onclick`；  
`css/settings.css` 里相关选择器改指 `#hintClose`（应用内的另一个关闭按钮，不受影响）。

⚠️ **门禁断言随改**：`b12_check`（`setClose` 断言改 `False`、焦点断言改页签）、`hint_fix_check`（改用 `mvCloseSettings()`）。  
UI 结构改动后已按旧元素 id 全库 grep（含 `tools/` 与 CSS 注释），确认无悬空引用。

### 四、发版产物

| 产物           | 位置                                                                          |
| ------------ | --------------------------------------------------------------------------- |
| 单文件网页版 exe   | `dist\ComfyMediaViewer V2.10.6.exe`（15,171,941 B）                           |
| 桌面版（Tauri 壳） | `dist-desktop\ComfyMediaViewer Desktop V2.10.6.exe`（23,248,384 B）           |
| 源码包          | 工程根 `ComfyMediaViewer V2.10.6 源码.zip`（**含桌面端源码**，61 项 / 731,196 B ≈ 714 KB） |
| 用户说明书        | `dist\ComfyMediaViewer V2.10.6使用说明.docx`                                    |
| 单页介绍页        | 工程根 `ComfyMediaViewer V2.10.6 介绍.html`                                      |

### 五、验收

| 脚本                              | 结果            | 覆盖                                                                                                                           |
| ------------------------------- | ------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `tests/v2106_src_verify.py`     | **96 / 96**   | 逐文件 md5 与磁盘一致（无漏收 / 无多余 / 无禁止项）+ **桌面端 12 项在包内** + 包内无任何 `.exe` + 壳源码可读性（Cargo 包名版本、`include_bytes!`、无边框配置、壳页结构）+ 既有源码锚点全量回归 |
| `tests/v2105_e2e_check.py`      | **139 / 139** | exe 行为未受影响的回归确认（验的是磁盘 `dist\` 里的 exe）                                                                                        |
| `tests/v2106_docx_verify.py`    | **9 / 9**     | 用户说明书 docx 版号 / 章节 / 表格 / 无旧版整段残留                                                                                            |
| `tests/intro_multi_viewport.py` | **9 / 9**     | 介绍页 3 视口 × 3 断点无溢出、版本号三处一致                                                                                                   |
| `tests/boot_anim_check.py`      | **41 / 41**   | 启动动画静态契约：三段结构 / z 链分层 / 零新增资源 / 契约钩子（`__bootError`、`#boot.hide`、拖拽热区、桥消息）全在                                                  |
| `tests/boot_anim_e2e_check.py`  | **12 / 12**   | 真实时序：入场 → 保持段确认在循环 → 收束 250ms → 300ms 后摘 `.gone`                                                                             |
| `tests/boot_anim_shot.py`       | 出图            | 四帧拼图 `_artifacts/shots/boot_anim_sheet.png` + 保持段单帧原图 `boot_anim_t3_170s.png`                                                |
| `tests/icon_audit.py`           | 全绿            | 帧表（首帧 == 最大帧 256×256）+ PE 资源段 + 内嵌帧搜索 + `RT_MANIFEST` 不含 dpiAware                                                            |
| `tests/icon_shot.py`            | 出图            | `_artifacts/shots/icon_sharpness.png`：修复前 / 修复后 / 基准 三列 × 24/32/48px 三行，带锐度数值                                                |
| `tests/shell_setpanel_check.py` | **15 / 15**   | 壳页 + 应用**同源伺服** `/shell/` + `/app/`，多视口量窗口按钮 138×38 区内抽屉内容（带反证）                                                              |
| `tests/setpanel_zoom.py`        | 出图            | `_artifacts/shots/setpanel_corner_zoom.png`：4K 全屏图裁右上角 3× 放大 + 标注「窗口按钮三连」「抽屉头部」                                              |

> ⚠️ 上面「窗口按钮三连 138×38 区内不得有交互控件」的判据**不能用 `elementsFromPoint`** ——  
> 它返回整条祖先链，被覆盖的下层元素会误判为命中；正确做法是遍历面板内候选元素，只算交互控件 / 叶子文本。

> 说明：网页版 exe 的**运行时逻辑与 V2.10.5 完全相同**，仅版本标识随之递增；  
> 观感三修**只体现在桌面版**。若从 V2.10.5 升级桌面版，启动时的等待感与任务栏图标清晰度会有肉眼可见差异。

---

## V2.10.5（2026-09-14；功能版 —— **体系化（批次 1）+ 设置归位（批次 2）** + **F26 索引治理面板** + **F28 便携模式** + **V17 快捷键速查面板** + U8 焦点态与审计 E 组修复；已打包发版：exe + 桌面版 + 源码包）

用户口径：把此前累计的几批「已改源码 · 未发版」改动一次性收口发版；版本号由**用户指定 V2.10.5**。  
出处：`doc/构想总览.md` 第四章（**唯一排期处**）批次 1 / 批次 2、`doc/UI优化与美化构想.md`、`doc/功能构想.md`。

### 一、批次 1 · 立体系（把「约定」变成「体系」）

先把散落各处的写法收进令牌层，后面所有改动都自动受益。

| 项   | 内容       | 落地                                                                              |
| --- | -------- | ------------------------------------------------------------------------------- |
| V5  | 层级刻度     | 36 处散落的 `z-index` 收敛为 `--z-*` 刻度（**22 档**），裸 `z-index` 归零                       |
| V6  | 尺寸令牌化    | 28 处固定 px 补上 `--fsx`（字号放大时控件同步变）；不跟随的 5 类逐条写明理由                                 |
| V13 | 动效时长规范   | 补上此前缺失的「时长」一半：`--dur-fast/base/slow/loop` + 「场景 → 时长」对照；`ease` 统一为 `--ease-std` |
| V7  | 版式节奏     | 三档行高 `--lh-none/tight/body/loose` + 四档间距，全站按档取值                                 |
| V12 | Toast 分层 | 三态色条 + 图标 + 详情可展开 + 同源合并计数，为一切「危险操作」准备失败表达                                      |

### 二、批次 2 · 左栏瘦身与入口归位

| 项       | 内容                                                                                                                                                      |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **V1**  | **独立设置面板**：新增右侧抽屉，按 **外观 / 行为 / 数据 / 关于** 四页签归类；左栏由 **8 分区瘦身为 7 个纯浏览分区**，「外观与操作」整块搬入（删除去向 → 「行为」页；主题 / 密度 / 字体 / 缩略图 → 「外观」页）。**控件 id 全部保持不变**，既有绑定不受影响 |
| **V21** | **密度档位**：紧凑 140 / 舒适 200 / 宽松 250 三档预设 ⇄ 卡片大小滑块**双向同步**，落进设置「外观」页                                                                                       |
| **V2**  | **顶栏入口归位**：回收站升为**带角标的独立入口**（删完必去看，频次最高）；查重 / 出图统计留「工具」菜单；自动刷新与重启程序挪进设置「行为」页                                                                            |
| **V3**  | **底栏状态中枢**：`setBotState(kind, msg, action)` 四态 + 行动按钮；已接索引进度                                                                                            |

侧栏分组随之由「nav / org / cfg 三组」收敛为 **nav×3 + org×4 两组**（`cfg` 组随「外观与操作」搬走而消失），  
分区顺序为 **位置 / 库 / 工作流 / 收藏 / 标签 / 格式 / 筛选**。

### 三、F26 · 索引与缓存治理面板

落点为设置面板「数据」页：**索引进度条 + 数据目录 + 占用统计 + 扫描缓存状态 + 三个维护动作**  
（重建索引 / 强制重扫当前目录 / 清除缩略图缓存）。

它解决的是「索引期零反馈」—— 此前前端建索引时**没有任何反馈**，用户只能干等或重启，不知道在扫什么、还要多久。  
同时它也是后续 F23（虚拟滚动）/ F25（扫描缓存）的**安全阀**：任何缓存策略出问题，用户都能自己一键重来。  
顺带修正了设置面板的图标。

### 四、F28 · 便携模式

数据目录可在两处之间切换（设置 → 数据 → 数据目录）：**用户目录**（默认，`%LOCALAPPDATA%\ComfyMediaViewer`）  
或 **程序目录（便携）**（程序旁的 `cmv-data\`）。

- 以 `portable.flag` 标记当前形态；切换走 `POST /api/datadir`，并弹**三选一迁移窗**（复制过去 / 移过去 / 不迁移）；
- **须重启生效**，接口如实返回 `restart_required`（**不假装已生效**）；
- 用途：U 盘党 / 换机场景 —— 整个程序文件夹拷走，设置、收藏、标签、索引一起带走。

### 五、V17 · 快捷键速查面板

任意界面按 `?` 唤出分类速查面板：**5 组 20 行 25 键帽**（浏览 / 视图 / 搜索 / 操作 / 其他），  
替代原先一行装不下的 `#hintPanel` 提示条。设置 → 关于页的「查看快捷键一览」唤出的是**同一个面板**；  
关于页原先那句「完整的分类速查面板见构想 V17（后续批次）」的占位话术已清除。

### 六、U8 焦点态统一 + 审计 E 组六条

**U8 键盘焦点态三档口径**（全站统一 2px 强调色，不再各写各的）：

| 元素类型                                         | 口径                                         |
| -------------------------------------------- | ------------------------------------------ |
| 行内控件（button / a / summary / `[role=button]`） | `outline: 2px` 强调色 + `outline-offset: 1px` |
| 容器（`.card` 等）                                | `outline-offset: -2px`（内描边，不被相邻卡片切掉）       |
| 输入类（input / select / textarea）               | `border` 变色 + halo 外发光                     |
| 分区标题 `h4`                                    | 内描边替代                                      |

> 原则：任何 `outline: none` 都必须配等效替代，**不允许出现「看不见焦点」**。

**E 组六条审计遗留**（2026-09-14 修复）：

| #  | 项                    | 修法                                               |
| -- | -------------------- | ------------------------------------------------ |
| E1 | 时间轴里两处写死的黑色阴影        | 收进令牌层 `--sh-tl-head` / `--sh-drawer`，亮色主题重映射为浅投影 |
| E2 | 卡片格式角标底色写死           | 改用 `--ovl-chip-bg`（深 / 亮双值）                      |
| E3 | 骨架微光写死               | `.skel::after` 改用 `--hov`（深 / 亮双值）               |
| E4 | 批量菜单贴边上限与 CSS 不同源    | JS 侧改为与 CSS 同源 `190 × --fsx`                     |
| E5 | 网格 `minmax` 下限在超宽屏溢出 | `--card-min` 超宽时收敛为 `100%`                       |
| E6 | 弹窗尺寸未乘 `--fsx`       | `.trRow img` 72 / `.dupItem` 120 改为随 `--fsx`     |

### 七、验收

| 脚本                          | 结果                   | 覆盖                                                         |
| --------------------------- | -------------------- | ---------------------------------------------------------- |
| `tests/b12_check.py`        | **192 / 192**        | 批次 1 令牌体系 + 批次 2 设置面板 / 左栏 7 分区                            |
| `tests/f26_check.py`        | **69 / 69**          | 治理面板（进度 / 占用 / 三个动作）+ 设置图标                                 |
| `tests/f28v17_check.py`     | **150 / 150**        | 便携模式（含 `restart_required`）+ 速查面板（5 组 20 行）                 |
| `tests/u8e_check.py`        | **67 / 67**          | U8 焦点三档口径 + E 组六条                                          |
| `tests/u7_check.py`         | **106 / 106**        | 左栏 7 分区 / 两组（本版**重写**：旧版按「8 分区三组」断言 → `KeyError: dispSec`） |
| `tests/hint_fix_check.py`   | **63 / 63**          | 关于页速查面板占位话术清理                                              |
| `tests/delmode_ui_check.py` | **21 / 21** + 布局 8/8 | 「删除去向」量测点由左栏改到设置抽屉（本版**重写**，含 L0 抽屉前置断言）                   |

回归：`tests/root_fix_check.py` 86/86 · `tests/u15_check.py` 72/72 · `tests/timeline_check.py` 135/135。

### 八、顺带收口

- 侧栏改 7 分区后，清掉 `frontend/css/layout.css` 里两条**零匹配**的 `[data-grp="cfg"]` 死规则，  
  并订正 5 处过期注释（「8 个分区按语义分三组」→ 两组、条宽三档 → 两档等宽）。
- `tools/check-design.js`（**随源码包分发**）里指向已删除的 `#dispSec` 的两处断言改到  
  `#setPanel [data-page="look"]` —— 不改会给用户报假失败。
- `tests/delmode_ui_check.py` 量测目标由 `#left` / `#dispSec h4` 改为 `#setPanel` / `.set-body` / `.set-gl`，  
  并新增前置「打开设置抽屉 → 切到行为页」与断言把关。

### 发版（2026-09-14 全部三件套）

| 产物           | 位置                                                  |
| ------------ | --------------------------------------------------- |
| 单文件网页版 exe   | `dist\ComfyMediaViewer V2.10.5.exe`                 |
| 桌面版（Tauri 壳） | `dist-desktop\ComfyMediaViewer Desktop V2.10.5.exe` |
| 源码包          | 工程根 `ComfyMediaViewer V2.10.5 源码.zip`               |
| 用户说明书        | `dist\ComfyMediaViewer V2.10.5使用说明.docx`            |
| 单页介绍页        | 工程根 `ComfyMediaViewer V2.10.5 介绍.html`              |

- **exe 验收**：`v2105_e2e_check.py` **139 / 139 PASS**（隔离 `LOCALAPPDATA` + 冷端口 8881  
  起的是打包好的真实 exe）—— 版本四连 + 批次 1 令牌体系 / 批次 2 设置面板与左栏 7 分区 /  
  F26 治理面板 / F28 便携模式 / V17 速查面板锚点，以及 CDP 实测（设置抽屉开合与四页签切换、  
  数据页三个维护动作可见、速查面板 5 组 20 行 25 键帽、多视口 × 字号 0 溢出、空状态四件套）。
- **源码包验收**：`v2105_src_verify.py` **75 / 75**（逐文件 md5 与磁盘一致，无漏收、无禁止项）。  
  （注：**V2.10.6 起源码包已增收桌面端源码**，见上方 V2.10.6 段。）

---

## V2.10.0（2026-09-13；功能 + 修复版 —— **UI 质感优化**（U1–U5）+ **侧栏分区重构**（U7）+ 根目录切换修复；已打包发版：exe + 桌面版 + 源码包）

用户口径：先不升级功能，把这批 UI 优化做掉，做完随下次发版一并打包（即本版 V2.10.0）。  
出处：当时的 `doc/UI优化与美化构想.md`（P0 五项 + U7 侧栏分区节奏）。  
（该文档已于 2026-09-14 **整体重写为 V1–V22 编号体系**，本条目里的 U 编号仅作历史记录；新旧编号对照见 `doc/构想总览.md` 第七章。）

| 项  | 内容                                                                                         |
| -- | ------------------------------------------------------------------------------------------ |
| U1 | 缩略图骨架屏（`--sunken` 底 + 背景色呼吸）→ 图片 0.18s 渐显；JS 只在"未解码完"时点亮，另有 6s 兜底；JS 失效时 100% 回退现状         |
| U2 | 空状态升级为「图标 + 主文案 + 副文案 + 行动按钮」四件套，分**目录空 / 搜索无结果 / 筛选无结果**三场景，图标换成 16 网格线性 SVG              |
| U3 | 新增 `--ease-out` / `--ease-std` 缓动令牌；新增 `prefers-reduced-motion` 全局兜底（并显式关掉骨架的 infinite 动画） |
| U4 | 对比度达 WCAG AA：`--tx3` 深底 `#727A8A → #8A93A3`、亮底 `#868E9E → #767E8E`（`--s-tx3` 与固定深色区同步）     |
| U5 | 卡片悬停阴影 `--sh-1 → --sh-2`、边框升 `--border2`、顶部 32px 渐变遮罩（浅图上的格式徽章也可读）；**缩略图不缩放**              |

| U7 | 左栏 8 个分区按语义分三组（nav 定位 / org 组织 / cfg 设置）：组内发丝线 + 12px、组间 20px 留白 + 亮一档 `--border2`；标题用明度分层（`--tx`/`--tx2`/`--tx3`）；计数统一等宽（新令牌 `--num:tabular-nums lining-nums`）并定宽右对齐；长列表按 `clamp(220px×--fsx, 36vh, 520px×--fsx)` 限高（随视口收紧/放宽），超出时分区内滚动 |  
**验收**：`u15_check.py` **72/72**（冷端口 + 临时素材 + headless Edge CDP）；  
多视口 720p/900p/1080p/2K/4K × 字号 100%/150% 实测：网格与空状态横向溢出均为 0。

**实测修正过一处设计缺陷**：骨架呼吸最初写成 `@keyframes{opacity:.5→.85}`，  
动画占用 `opacity` 后会把 `.cmv-ld` 移除时的淡出挤掉 → 改为动 `background-color`。

**U7 验收**：`u7_check.py` **99/99**（同口径：冷端口 8941 + 12 张临时素材 + headless Edge CDP）；  
多视口 720p/900p/1080p/2K/4K × 字号 100%/150% 实测：侧栏与分区横向溢出均为 0、标题裁切 0；  
计数位数 1→4 宽度实测不变（34/34/34 px）。

**U7 顺带修掉一个实测暴露的真 BUG**：进目录首屏「格式」分区一直显示「暂无数据」。  
`buildFmtNav()` 只在 `applyFilter()` 里调用，而首屏那次 `applyFilter` 跑在 `/api/stats` 返回之前  
（`S.stats` 还是空）→ 渲染成「暂无数据」；统计到达后 `loadStats()` 只重建了「库 / 收藏」。  
用户必须手动点一次筛选才会补上。已改为 `loadStats()` 内补建，并加**脏检查**（只在 formats / wfk /  
索引构建标志 / 已选格式签名变化时重建，避免索引构建期每 2s 轮询把用户正在点的复选框冲掉）。

---

### 顺带修复：根目录切不到 output（三处叠加，2026-09-13）

用户反馈「根目录无法切换到 output 了」。实测定位到**三件事叠在一起**：

| # | 现象             | 根因                                                                                                                                                    | 修法                                                                       |
| - | -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| 1 | 下拉里 output 不见了 | 回归脚本以 `--root <临时目录>` 起服务时，`main()` 无条件 `add_root()` —— 每跑一次就往用户 settings.json 的「常用目录」塞一条；列表上限 8 条，攒几次就把用户真实的 `<ComfyUI>/output` 挤了出去 | `server.py` 新增 `--no-remember`（启动与 `/api/root` 都不写常用目录）；工程根 30 个验证脚本统一带上 |
| 2 | 想手动重选也没入口      | 下拉菜单 `max-height` 写死 `340px`，而 8 个目录 + 分隔 +「选择文件夹…」约 400px → 末尾两项被裁出可视区，`elementFromPoint` 实测**点不到**（并非"滚一下就有"）                                       | `max-height` 改 `min(74vh, 600px×--fsx)`，随视口放开                            |
| 3 | 「选择文件夹…」被滚出视野  | 该入口位于滚动内容末尾                                                                                                                                           | 菜单改**两段式**：`.rm-list` 自己滚动、`.rm-foot` 固定底部                               |

> 第 3 点先用 `position:sticky` 粘底，实测发现 **sticky 是浮在滚动内容之上的**：  
> 900p@150% 下第 8 条目录被判 `blocked by .rmi-pick` —— 看着在那儿，点下去却是"选文件夹"。  
> 改成 flex 两段式后遮挡消失，回归里补了「不遮挡任何目录项」断言。

**数据恢复**：用户 settings.json 里那 8 条临时目录已清除，写回 `<ComfyUI>/output`  
（依据 `recent.json` 中 186 条该目录记录）；原文件备份为 `settings.json.bak-<时间戳>`。

**验收**：`root_fix_check.py` **86/86**，含一条反例断言（不带开关起服务确实会写用户配置，  
证明开关真的在起作用而不是被忽略）。多视口 720p/900p/1080p/2K/4K × 100%/150%：  
可视区内菜单项真命中、0 被挡，「选择文件夹…」全部可见且贴底，菜单不超视口；  
点末尾 output 项 → 前端 `S.root` 与后端 root 同步切换成功。  
既有回归 `mv_rootsel_test.py` **VERDICT: PASS**（顺带修掉它把「选择文件夹…」当目录项统计的口径问题，  
以及收尾 `taskkill /IM msedge.exe` 会误杀用户正在用的 Edge 的问题）。

---

### 发版（2026-09-13 全部三件套）

| 产物           | 位置                                                  |
| ------------ | --------------------------------------------------- |
| 单文件网页版 exe   | `dist\ComfyMediaViewer V2.10.0.exe`                 |
| 桌面版（Tauri 壳） | `dist-desktop\ComfyMediaViewer Desktop V2.10.0.exe` |
| 源码包          | 工程根 `ComfyMediaViewer V2.10.0 源码.zip`               |
| 用户说明书        | `dist\ComfyMediaViewer V2.10.0使用说明.docx`            |
| 单页介绍页        | 工程根 `ComfyMediaViewer V2.10.0 介绍.html`              |

- **exe 验收**：`v210_e2e_check.py` **104/104**（隔离 `LOCALAPPDATA` + 冷端口 8879，  
  起的是打包好的真实 exe）—— 版本四连 + 本版锚点（骨架规则 / 空状态四件套 / 缓动令牌 /  
  `--tx3` 对比度 / `data-grp` / 长列表 clamp 限高 / 菜单两段式）+ 回归锚点  
  （时间轴薄条 / 审计修复 / 桥接 / CORS / 桥接状态六字段）；  
  并有 CDP 实测**跑起来的 exe 内嵌前端**：骨架点亮后 `::before` 稳定 `opacity:1` 且 `cmvSk`  
  动画在跑、缩略图压到 `0`，摘掉类后回到 `1`；空目录渲染「图标 + 主文案 + 副文案 +  
  行动按钮」；720p/900p/1080p/2K/4K × 100%/150% 网格 / 侧栏 / 页面横向溢出全为 0。
- **桌面版验收**：新 sidecar（15140733 字节）在 Rust 产物内**全部字节** `find()` 命中。
- 旧产物（V2.9.1 的 exe / 桌面版 / 源码 zip / 说明书 / 介绍页）已移入 `backup\`。

---

## V2.9.1（2026-09-13；BUG 修复版 —— 时间轴组头薄条化；已打包发版：exe + 桌面版 + 源码包）

用户实测反馈：时间轴组头（「昨天 · 9月12-13 · 48 张」）**占了三行厚块，太累赘**。  
根因是布局 BUG 而非审美问题：`.card` 基础样式为竖排（`flex-direction:column`，为缩略图卡片服务），  
`.tl-full` 只写了 `display:flex;align-items:center`、**没把方向改回 row** →  
组头里的竖轴点 / 日期 / 日期范围·张数 / 折叠箭头被**竖着堆成三行**（约 100px，3 倍设计高度）。

### 修复

- `frontend/css/timeline.css`：`.tl-full` 补 `flex-direction:row;text-align:left`（真·横排单行）。
- 顺带压薄：组头 `min-height` 30 → **24px·fsx**、上下 padding 2 → **1px·fsx**。
- 仅此一处文件改动，零后端改动、零新端点。

### 验收

- `timeline_check.py` **135/135**（多视口段新增 12 条「★ 组头单行薄条」断言：  
  flex 方向必须为 `row`、高度 ≤ 30px·fsx；720p / 900p / 1080p / 2K / 4K / 窄屏620 × 100% / 150% 字号）。  
  实测组头高度：**100% 字号 24px、150% 字号 36px**（修复前列向堆叠约 100px）。

### 用户说明书完全重构（2026-09-13）

用户反馈：`dist` 下那份 docx **开头还残留 V2.1.2 / V2.1.1 的原文段落，中间版本完全断档**。  
根因是流程问题——它从 V2.1 起就是「每版在上版 docx 上改几段」攒出来的：  
累积到 V2.9.1 时正文只剩几节、6 个表格，而 md 版已是十六节、13 个表，两边严重脱节。

**改法：md 变唯一内容源，docx 整体生成。**

- 新增 `build_manual.py`（工程根）：把 `doc/使用说明.md` 忠实转成 `dist\ComfyMediaViewer V<ver>使用说明.docx`。  
  支持 `#/##/###` 标题、`>` 引用、有序 / 无序列表、GFM 表格、代码块、行内 `**粗体**` / `*斜体*` / 反引号代码；  
  正文里的 `ComfyMediaViewer.exe` 生成时自动替换成带版本号的真实文件名。  
  用法 `python build_manual.py [V<ver>]`，版本号默认读 `server.py` 的 `APP_VERSION`。
- `doc/使用说明.md` 同步清理：删掉散在正文里的 V2.2 / V2.1.2 / V2.1.1 / V2.1 / V2.0 旧版本整段；  
  「本版亮点」收敛为 V2.9.x 四条（旧的 V2.8.2 / V2.8 亮点下沉到历史摘要）；  
  **「历史版本（摘要）」补齐为 V2.0 → V2.9.1 连续 17 行**，不再断档。
- 新 docx 实测：**170 段 / 13 个表格 / 十六节齐全**；V2.1.2、V2.1.1、V2.2 旧整段残留 **均为 0**。
- 源码包已重打（44 项，与磁盘逐文件 md5 一致）。exe 与桌面版不含文档，**无需重出**。

### 发版（2026-09-13 全部三件套）

| 产物           | 位置                                                 |
| ------------ | -------------------------------------------------- |
| 单文件网页版 exe   | `dist\ComfyMediaViewer V2.9.1.exe`                 |
| 桌面版（Tauri 壳） | `dist-desktop\ComfyMediaViewer Desktop V2.9.1.exe` |
| 源码包          | 工程根 `ComfyMediaViewer V2.9.1 源码.zip`               |
| 用户说明书        | `dist\ComfyMediaViewer V2.9.1使用说明.docx`            |
| 单页介绍页        | 工程根 `ComfyMediaViewer V2.9.1 介绍.html`              |

- **exe 验收**：`v291_e2e_check.py`（冷端口起真实 exe）—— 版本四连 + 本版锚点  
  `timeline.css` 的 `flex-direction:row` 与 `min-height:calc(24px*var(--fsx))`。
- **桌面版验收**：新 sidecar **全部字节**在 Rust 产物内 `find()` 命中，旧 sidecar 未命中。
- 旧产物（V2.9.0 的 exe / 桌面版 / 源码 zip / 说明书 / 介绍页）已移入 `backup\`。

---

## V2.9.0（2026-09-13；功能版 —— 新增**时间轴视图** + 全量审计问题集中修复；已打包发版：exe + 桌面版 + 源码包）

> 来源：`doc/代码审查与功能构想_V2.8.3.md` 第六章第 8 条「📅 时间轴视图」→ `doc/时间轴视图_设计方案.md`。  
> 用户确认口径：**① 竖向 ② 默认按「日」 ③ 范围 P1+P2 一次做完**。  
> 一句话目标：**「上周三那批图在哪」——从「翻列表找」变成「点一下就到位」。**

### 新增

**① 视图从两态变三态**：`视图` 分段控件新增**时间轴**（`#viewTime`，图标 16×16 竖轴+时间点）。  
`VIEW_MODE = grid | list | time`，`LIST_VIEW` 保持为**派生值**，所以其它 5 处读它的代码一行未改。  
切换入口：按钮 / **`T` 键**（新增全局快捷键，带「非大图 + 非输入框」守卫——大图里 `T` 早已是「聚焦标签输入」）。

**② 五档粒度**（`#tlBar` 子工具条，仅时间轴下出现）：时 / **日（默认）** / 周（周一起算）/ 月 / **批次**。  
批次按 mtime 间隔聚类（`TL_BATCH_GAP = 300s`，同一次 Queue 出的图聚成一批），顺带标出**该批耗时**  
（`end - start`：「1 分 4 秒 · 65 张」是生成者真正关心的数）。粒度选择记在 `localStorage`。

**③ 竖向分组渲染**：组头是新增的合成条目 `{type:"tlhead"}`，`grid-column:1/-1` 占满整行 +  
`position:sticky;top:0` 吸顶；点整行折叠 / 展开；单组默认最多渲染 `TL_CAP=60` 张，超出给  
「展开全部（还有 N 张）」尾巴（折叠状态只在内存，不落盘）。组头是 `TL_SYNTH`（合成条目），  
**不计入计数、不进大图翻页、不进批量选择**。

**④ 右侧日期索引栏**（P2）：只列**当前结果集里真实存在**的组 + 张数，点一下滚过去；  
滚动时按「组头是否越过内容区顶」自动高亮当前组，索引栏内自动滚到可见。  
窄屏（≤900px）收成覆盖式抽屉，由「索引」按钮开合。

**⑤ 跳转三条路**：索引栏点击 / **`[` `]` 上一组·下一组** / **「回到今天」**（结果里没有今天的图时按钮禁用并说明原因）。  
分页模式下点索引若目标不在本页，会**自动切到瀑布流**再跳（否则「点了没反应」）。

**⑥ 计数口径**：时间轴下 `#count` 改为「**5 天 · 74 项**」（其余视图仍是「N 项」）。

### 顺带修掉的 BUG

**左栏「时间范围」下拉从来没有 change 监听** —— `dateCutoff()` 一直在 `applyFilter()` 里被调用，  
但 `#dateRange` 这个 `<select>` 从头到尾**没有绑定过任何事件**，选了「今天 / 本周 / 本月」界面纹丝不动  
（搜索语法 `after:`/`before:` 一直正常，所以此前没被发现）。V2.9.0 补上 `$("#dateRange").onchange=applyFilter;`。  
时间轴的「N 天 · M 项」计数也依赖它，正好一并验到。

### 两个实测踩到的坑（都写进注释了）

| 坑                                       | 现象                                                                                           | 处理                                                                                                                                          |
| --------------------------------------- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| **sticky 的约束矩形是滚动容器的内容框**               | 实测（`tl_probe.py`）吸顶组头钉在内容区顶**下方 16px**（= `#gridwrap` 的 `padding-top`），那条 16px 缝里缩略图会从组头上面滑过去 | 时间轴下把 `#gridwrap` 的 `padding-top` 挪到 `#grid`（`body.timeline #gridwrap{padding-top:0}` + `#grid{padding-top:var(--pad-page)}`），内容框顶边 = 滚动口顶边 |
| **吸顶状态下 `rect.top` / `offsetTop` 都被改写** | 用 `scrollIntoView()` 跳组头**完全无效**（拿被钉住的 rect 算目标位置，算出来是「已经到位」）；`offsetTop` 也在吸顶时变成钉住位置        | `tlScrollTo()` 先**临时摘掉 sticky** 量一次静态位置，再滚动 + 3 次微调收敛（末组滚不到顶时被 `scrollTop` 上限自然夹住）                                                          |

### 实现要点

- **零后端改动、零新端点**：每条媒体记录早就带 `mtime`（`server.py` `_pack_media` 返回 `int(st.st_mtime)`），  
  分组纯前端算得出来。时间轴是**渲染层**特性，不是数据层特性——这是它便宜的根本原因。
- **分组必须发生在「分页切片之前」**，与 `dirgroup` 同款；否则会重演 V2.8.3 修过的  
  「每页首格被导航卡占着」——这里是每页重插日期头。
- **时区**：一律 `new Date(mtime*1000)` 取本地 `getFullYear/getMonth/getDate`，**禁用 `toISOString()`**  
  （UTC 分组会让东八区的「今天」错位到前一天）。
- **时间轴与「展开文件夹」互斥**：展开文件夹时序列按文件夹数算（`seqN`），两套分组口径叠加会打架，  
  故选中时间轴时自动收起文件夹。
- **主题令牌**：新增 `--tl-line` / `--tl-dot` / `--tl-ring` / `--tl-index-w`（`tokens.css` 深色定义 +  
  亮色段重映射），竖轴条与索引栏高亮在浅色模式下同样可见；吸顶组头走 `--panel` 实色背景。
- **尺寸**全部 `clamp()/vw/var(--fsx)`，不写死像素。
- **提示词搜索**（`promptSearch`）也接入了同一套分组（同样在切片前分组），并顺手改掉  
  「命中 N 项」在分页模式下显示成**当页条数**的口径（改为命中总数）。

### 复测反馈修掉一个 BUG：索引栏点靠后的日期跳不过去（2026-09-12）

**现象**：点右侧日期索引栏里**靠后**的日期，弹出「该分组不在当前页」，跳不过去（越靠后越必现）。

**根因**：瀑布流是**分批渲染**的（`BATCH` 每批 100 行 + 底部哨兵，滚到底才续），DOM 里始终只有前面若干行；  
而索引栏列出的是 **`TL_GROUPS` 全量分组**（由全量 `S.view` 算出）。于是「组头不在 DOM」被旧代码  
当成了「不在当前页」——其实它就在 `S.view` 里，只是**还没渲染出来**。索引栏说得到、DOM 够不着。

**修法（三层，按跨度分档）**：

| 跨度（需补渲染的行数）                | 处理                                                  |
| -------------------------- | --------------------------------------------------- |
| ≤ `TL_SYNC_MAX`（300 行）     | `renderUpTo()` 同步补齐（`DocumentFragment` 一次插入），点击即到位  |
| 300 ～ `TL_FOLD_MIN`（800 行） | `tlFillAsync()` 分帧补齐（每帧 `TL_STEP=120` 行），主线程不被长任务占住 |
| > 800 行                    | 先把**目标组之前**的组**自动折叠**（`TL_COLLAPSED`），行数从数千降到数十再跳   |

第三档是关键：网格布局要求连续渲染，不折叠就必须把中间几千张卡全造出来。  
实测 7500 张、7650 行时纯补齐要 **6.6s**；折叠后同样一跳只需 **15～42ms**。  
折叠只影响「目标组之前」的组，跳完点组标题即可展开，计数（`N 天 · M 项`）不受影响。

**另外两处顺带修正**：

- **必须补到「组头 + 一批」**：只补到组头，它下方还是空的，滚动被内容高度夹住 → 组头贴不到顶（实测差 660px）。
- **高亮口径**：组头都是 `#grid` 的直接子项且都 `sticky`，滚过的会**堆叠**在顶部（`rect` 全被改写成吸附位置），  
  「视口顶部所在组」在**末尾组**（下方内容不足、贴不到顶）会算成上一组 → 点 A 却高亮 B。  
  故 `tlScrollTo()` 末尾**显式高亮点选的那一组**，并给滚动高亮 700ms 抑制窗（`TL_SUPPRESS`），  
  避免程序化滚动立刻把高亮抢回去。

### 全量审计后一次性修掉 7 个问题（2026-09-12）

来源：`doc/代码审查报告_V2.9.0.md`（13 路分模块审查 + 静态扫描 + 实测复核，结论 P0=1 / P1=3 / P2=22）。  
本轮只动 **P0 + P1 + 三条低成本高收益的 P2**；版本仍计 V2.9.0（仍在 V2.9.0 发版周期内，不单独 +0.0.1，随本版一并发布）。

| #           | 问题                                                                                                                                                        | 修法                                                                                                                                           |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| **P0 删错文件** | 收藏 / 已标记视图下在大图里改收藏·分类·标记 → `applyFilter()` 重建 `S.view` 把当前图剔掉，而 `S.idx` 不复位、大图也不关；此时按 `Delete` 走的是 `S.view[S.idx]` —— **屏幕上看着 A，删掉的是 B**（实测：看 a03 实删 a04） | 新增 `keepIdxByPath()` / `refreshKeepCur()`（`filters.js`）：一律按 **path** 回找 `S.idx`，找不到就 `closeLb()`；`toggleFav` / `setFavCat` / `setMark` 三处改走它 |
| P1-1 坏图拖垮索引 | 畸形 PNG 的 `prompt` 里 `inputs` 不是字典 → `parse_comfy_prompt` 抛 `AttributeError`，而索引构建 per-file 只捕 `OSError` → **整批索引静默中止**（实测 3 图 1 坏 → 索引 0 条）               | 新增 `_inp()` 统一取节点 inputs（非 dict 一律 `{}`）、`parse_comfy_prompt` 入口类型校验、`parse_meta` 兜底放宽到 `Exception`、索引 per-file 改 `except Exception` 并记日志跳过  |
| P1-2 批量连选错位 | `lastBatchIdx` 存的是 `S.view` 下标，重排后指向别的文件 → Shift 连选范围错（批量删除会误删）                                                                                           | 锚点改存 **path**（`lastBatchPath`），连选时按路径回找下标                                                                                                    |
| P1-3 写盘假成功  | `save_favs` / `save_tags` / `_save_json` 失败返回 `False` 但调用方不看 → 界面照弹「已收藏」，刷新就没了                                                                            | 新增 `WriteError` + `_need()`：写盘失败直接抛，由 `do_POST` 兜底转 500，前端如实提示；三个 save 的 `except OSError` 放宽为 `Exception`                                    |
| C1 中文输入法    | 标签 / 分类输入框的 Enter 提交没有 `isComposing` 守卫 → 输入法回车确认候选词时把拼音串落盘成错误标签                                                                                          | 3 处加 `if(e.isComposing \|\| e.keyCode===229) return;`                                                                                        |
| C2 桥接卡死     | 桥接脚本取件 `fetch` 无超时 → CMV 一次挂起就让 `busy` 永久为真、心跳停摆、投递彻底卡死                                                                                                   | `AbortController` + `PULL_TIMEOUT=10s`，成败都 `clearTimeout`                                                                                    |
| C3 折叠串台     | 时间轴折叠键 `TL_COLLAPSED` 只含日期、不含目录 → 切目录后折叠状态泄漏到同名日期的组                                                                                                       | `load()` 换目录时 `TL_COLLAPSED={}; TL_SHOWN={};`                                                                                                |

**验收**（新增两个脚本，均自带起停服务、不删任何文件）：

- `fix_verify_p0.py`（真浏览器）：**12/12 PASS**。收藏视图取消收藏 → 大图关闭、`S.idx=-1`、  
  再按删除**一个文件都没删**（修复前会把隔壁那张删掉）；已标记视图取消标记同口径；  
  改排序后 Shift 连选仍覆盖 5/5（修复前只选到 1 张）；切目录后折叠状态清空。
- `fix_verify_backend.py`：**11/11 PASS**。畸形输入（inputs=list / 顶层=list / None / 空字典）解析不抛异常；  
  4 张里 2 张畸形时索引 **done=4/4**、索引表仍有 4 条（修复前整批中断）；  
  `tags_set` / `tags_add` / `tags_remove` / `toggle_fav` / `set_fav_cat` 写盘失败时全部抛 `WriteError`。
- 回归：`timeline_check.py` **123/123**（首跑 119/123 是测试数据跨午夜日界所致，  
  已把构造基准挪到当天 12:00，与被测代码无关）；`tl_jump_check.py` 全绿；`static_check.py` 无新增问题。

### 验收

- 新增 `timeline_check.py`（真浏览器 + 构造好 mtime 的 74 张真实数据）：**123/123 PASS**。  
  覆盖三态切换 / 五档粒度组数与文案 / 折叠与展开全部 / 索引栏高亮与跳转 / `[` `]` / 回到今天 /  
  `T` 键 / 时间轴 × 时间筛选叠加 / **批量全选只算媒体（74，不含组头）** / 大图翻页 30 次从不落在组头上 /  
  主题令牌随主题变化（浅深取值不同 → 证明没硬编码） / **7 视口 × 2 字号（720p/900p/1080p/2K/4K/620px 宽）× 100%/150%**  
  组头与卡片零溢出、零横向滚动、索引栏与网格零重叠、窄屏抽屉开合。
- 新增 `tl_jump_check.py`（7500 张真实量级）：**全绿**。小跨度 8/8（不折叠、同步补齐 2～29ms、  
  组头贴顶、高亮跟随）；最坏分布（「时」粒度 7650 行）首屏直接点末组 → 自动折叠 29/29（日粒度）  
  或 149/149（时粒度）组、**15～42ms 到位**，计数不变。
- 回归：`static_check.py`（无新增悬空 id、Python 语法通过）；`fsx_layout_check.py` **0/14 遮挡**；  
  `pager_flow_check.py` **18/18**。

### 复测反馈：组头薄条化（2026-09-13）

用户实测反馈时间轴组头太厚。根因是布局 BUG：`.card` 基础样式为竖排  
（`flex-direction:column`，为缩略图卡片服务），`.tl-full` 没把方向改回 row，  
组头里的竖轴点 / 日期 / 日期范围·张数 / 折叠箭头被**竖着堆成三行**（约 3 倍设计高度）。

- 修法：`.tl-full` 补 `flex-direction:row;text-align:left`；同时把组头压薄  
  （min-height 30→24px·fsx、上下 padding 2→1px·fsx）。
- 回归：`timeline_check.py` **135/135**（多视口段新增 12 条「★ 组头单行薄条」断言：  
  flex 方向必须为 row、高度 ≤ 30px·fsx——720p/900p/1080p/2K/4K/窄屏620 × 100%/150%）。  
  实测组头高度：100% 字号 24px、150% 字号 36px（修复前列向堆叠约 100px）。
- 仅改源码（`frontend/css/timeline.css`），未打包；下次发版随包带上。

### 发版（2026-09-13 全部三件套）

| 产物           | 位置                                                 | 体积      |
| ------------ | -------------------------------------------------- | ------- |
| 单文件网页版 exe   | `dist\ComfyMediaViewer V2.9.0.exe`                 | 14.4 MB |
| 桌面版（Tauri 壳） | `dist-desktop\ComfyMediaViewer Desktop V2.9.0.exe` | 21.9 MB |
| 源码包          | 工程根 `ComfyMediaViewer V2.9.0 源码.zip`               | 见下方项数   |
| 用户说明书        | `dist\ComfyMediaViewer V2.9.0使用说明.docx`            | —       |
| 单页介绍页        | 工程根 `ComfyMediaViewer V2.9.0 介绍.html`              | —       |

- **exe 验收**：新增 `v29_e2e_check.py`（隔离 `LOCALAPPDATA` + 冷端口 8878 起真实 exe）**65/65 PASS**。  
  除版本四连（Server 头 / `<title>` / 顶栏品牌 / 侧栏品牌）外，逐条断言了**只属于本版的功能锚点**——  
  `css/timeline.css` 被首页引用且含 `.tl-head`、`state.js` 的 `TL_GROUPS`/`TL_COLLAPSED`、  
  `settings.js` 的 `tlJump()`/`TL_FOLD_MIN`、`gallery.js` 的 `renderUpTo()`/`tlFillAsync()`、  
  `filters.js` 的 `keepIdxByPath()`/`refreshKeepCur()`（P0）、`batch.js` 的 `lastBatchPath`（P1-2）、  
  `tags.js`/`favorites.js` 的 `isComposing` 守卫（C1）、`server.py` 的 `WriteError`/`_need`/`_inp`、  
  桥接脚本的 `PULL_TIMEOUT` + `AbortController`（C2）；并回归了 V2.8.x 的回传拉取模式与 CORS 三连。
- **桌面版验收**：sidecar 换成新后端后 `cargo clean -p comfy-media-viewer` 重编，  
  新 sidecar **全部字节**在 Rust 产物内 `find()` 命中（offset 5816515），旧 sidecar 未命中（-1）——  
  证明内嵌的确实是 V2.9.0 后端而非旧文件。
- **源码包**：`v29_src_pack.py` 白名单收录（根目录 8 文件 + `frontend/` + `doc/` + `tools/`），  
  不含 `.venv` / `build` / `dist` / `dist-desktop` / `backup` / `tauri-app` / `__pycache__`。
- 旧产物（V2.8.3 的 exe / 桌面版 / 介绍页）已移入 `backup\`；`dist\` 只留一个 exe + 一份说明书。

---

## V2.8.4（2026-09-12；BUG 修复版 —— 字号缩放不再遮挡预览栏 · 回传桥接不再静默丢工作流。**未单独发布，随 V2.9.0 一并发布**）

> 来源：`doc/代码审查与功能构想_V2.8.3.md` 全代码审查提出的 3 条 P1。  
> 复核结论：**2 条成立、1 条为误报**（误报见文末「审查更正」）。

### 修复

**① 字号放大后大图预览栏被详情面板压住（真 BUG，已实测）**

| 项  | 内容                                                                                                                                                                                       |
| -- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 症状 | 字号调到 150% 后，大图下方缩略预览栏与右下角「收起」开关被右侧详情面板压住；面板越宽压得越多                                                                                                                                        |
| 根因 | `frontend/css/viewer.css` 里 `#filmTgl` 的 `right` 与 `#lbFilm` 的 `margin-right` 用了 `min(340px,44vw)`，**漏乘 `var(--fsx)`**；而同文件的 `#side`（面板本体）与 `#navR`（左右箭头）都乘了 —— 注释还自称「与 #navR 同规则」，实际不一致 |
| 量测 | 修复前 7 视口 × 2 字号 = 14 组里 **8 组遮挡**：1920×1080@150% 遮挡 **170px**（=340×0.5，与算式完全吻合）；760×600@100% 也有 5.6px（暴露 `44vw` 与 `58vw` 两套口径不一致）                                                        |
| 修法 | 两处统一改成 `min(340px*var(--fsx),58vw)`，与 `#side` / `#navR` 完全同源                                                                                                                             |
| 回归 | `fsx_layout_check.py` **0/14 遮挡**（修复前 8/14），760×600@150% 面板宽 440.8px 与 `58vw` 上限吻合                                                                                                       |

**② 回传桥接载入失败会静默丢失工作流（真 BUG，数据丢失类）**

| 项    | 内容                                                                                                                                                                         |
| ---- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 症状   | ComfyUI 前端没起来（自定义节点多时启动 >30s 很常见）或工作流本身有问题时，CMV 界面显示「已回传」，但 ComfyUI 那边什么都没发生，且**没有任何提示**、无从重试                                                                              |
| 根因   | 后端 `/api/pull` 是「取走即出队」，而桥接脚本 `apply()` 在**真正载入之前**就推进去重序号 `lastSeq`；`doLoad()` 的 `waitApp(30000)` 超时分支只 `console.log` 一句就返回 —— 件已被取走、又不会再取到，等于凭空消失                        |
| 后端修法 | 改**两阶段取件**：取走 → 挂起 `PULL_INFLIGHT` 等回执 → 载入成功 `ack` 才销毁 / 失败 `nack` 放回队列重投 / 页面崩了（无回执）由 `BRIDGE_ACK_TTL`(120s) 超时兜底放回；新增 `GET /api/pull/ack`、`GET /api/pull/nack`          |
| 前端修法 | 桥接脚本改为「载入成功才 ack、失败 nack 并弹 toast」；同一件最多重试 3 次，超限放弃并**明确提示**「已放弃载入（连续失败 N 次）」；去重改用 `done{}` 集合，不再用会误跳的单调 `lastSeq`                                                         |
| 防撞号  | 取件序号基数由 `0` 改为**启动时刻**（`int(time.time())`）：若每次都从 1 开始，重启后新件会与上一进程的旧序号撞号，被页面误判成「已载入」而丢弃                                                                                     |
| 验证   | 后端状态机 `bridge_ack_check.py` **25/25 PASS**（进程内起真实 HTTP 服务，含超时放回、端口隔离、CORS）；桥接脚本行为 `bridge_fe_check.py` **12/12 PASS**（假宿主页 + 真 CMV 服务：失败回队 / 3 次上限 / 明确提示 / 成功不重投 / 不重复投递） |

> ⚠️ **装过桥接脚本的用户需重装一次**：脚本内容变了（`@version` 1.1.0 → **1.2.0**），界面会提示「需重装」，按提示重装并重启 ComfyUI 生效。

### 审查更正（误报）

**「瀑布流下『跳至页码』可见但完全无效」——不成立。** 审查时只看了 JS，漏掉 `frontend/css/layout.css` 里的  
`body.flow #perPage,body.flow .pgjump{display:none}`：瀑布流态下 `.pgjump` computed `display:none`、宽高为 0，  
**根本不可见也点不到**；分页态下跳页功能实测完全正常（跳第 3 页成功，非法值 9999 / 0 均正确回弹）。  
故本版**未改动**此处。新增 `pager_flow_check.py`（**18/18 PASS**），把「两种模式下底栏三个控件的可见性 + 跳页功能」纳入常规回归。

### 发版

- 本轮**未单独发版**：改动已包含在 V2.9.0 的 exe / 桌面版 / 源码包中，于 2026-09-13 一并发布。
- 版本号已升到 V2.8.4（`APP_VERSION` 单一来源 + `frontend/index.html` 三处 + `Cargo.toml` / `tauri.conf.json`，全工程 `2.8.3` 零残留）。

---

## V2.8.3（2026-09-11；新增「删除去向」设置项 —— 应用内回收站 / Windows 回收站；已打包发版）

### 新增

| 位置             | 内容                                             |
| -------------- | ---------------------------------------------- |
| 左栏「外观与操作 → 删除」 | 新增**删除去向**下拉：`删到：应用内回收站`（默认）/ `删到：Windows 回收站` |

- **应用内回收站（默认，行为完全不变）**：文件移入 `%LOCALAPPDATA%\ComfyMediaViewer\trash`，保留 30 天；顶栏「回收站」可还原 / 彻底删除；删除后有「撤销」按钮；收藏 / 标签 / 标记随文件一起**快照**，还原时恢复。
- **Windows 回收站（本次新增）**：走系统回收站，与在资源管理器里按 Delete 一致，在资源管理器里还原；软件内「回收站」看不到这些条目。  
  此时**不动**该文件的收藏 / 标签 / 标记 —— 从系统回收站还原后路径没变，元数据照样有效，清了反而丢数据。

### 实现要点

| 事项       | 做法                                                                                                                                       |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 调系统回收站   | `ctypes` 直调 `shell32!SHFileOperationW`（`FO_DELETE` + `FOF_ALLOWUNDO`），**不引第三方依赖**，打包体积不变                                                 |
| 线程 COM   | 请求跑在 `ThreadingHTTPServer` 的子线程上，Shell API 要求线程先初始化 COM → 显式 `CoInitializeEx` / `CoUninitialize`（只反初始化本线程自己初始化的）                         |
| 双 NUL 结尾 | `SHFileOperationW` 的 `pFrom` 要求**双 NUL 结尾**的多字符串，得用 `create_unicode_buffer(path + "\0")`；少一个 NUL 会读到垃圾                                   |
| 失败回退     | 目标卷没有回收站（exFAT / 网络盘）或路径超长 → **自动退回应用内回收站**，响应回 `fallback: N` 告知用户。「点了删除却什么都没发生」比换个地方暂存更糟                                                |
| 设置存哪     | 服务端 `settings.json` 的 `delete_mode`。删除由后端执行，光记在 localStorage 里别的窗口 / 桥接脚本读不到，会各删各的                                                       |
| 接口       | `/api/info` 增加 `delete_mode`；新增 `POST /api/prefs`（已加入 `application/json` 强制名单）；`/api/delete` 响应增加 `mode` / `fallback`，并支持请求显式传 `mode` 覆盖 |
| 文案联动     | 新增全局 `DEL_MODE` 与 `delTipWhere()` / `delDoneMsg()` / `delShort()`；大图删除、批量删除、卡片右键删除、查重删除的确认框与结果提示、三个按钮的悬浮提示、回收站面板空态提示全部跟着设置走              |
| 撤销按钮     | 进系统回收站的文件应用内还原不了 → **不再显示「撤销」**（点了必然失败），改为提示「如需还原请到资源管理器」；仅当有回退（`fallback > 0`）时才保留撤销                                                    |

### 设置持久化（用户提问「重开软件会不会被重置」后的加固）

| 事项      | 做法                                                                                                                                                                                                                             |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 存哪      | `%LOCALAPPDATA%\ComfyMediaViewer\settings.json`，与 `trash` / `favorites.json` 同目录。**单文件 exe、桌面版、源码直启三者共用同一份**，换启动方式设置不会跑丢                                                                                                       |
| 重开是否保留  | 是。启动只读不写；只有用户主动改动才写盘，**没有任何「启动时写回默认值」的路径**                                                                                                                                                                                     |
| 顺手修的真问题 | `settings.json` 原本是「**读整份 → 改一个 key → 整份覆盖写**」，而它被 4 个入口调用（删除去向 / 常用目录 / 收藏预建分类 / 上次导出目录）。`ThreadingHTTPServer` 每请求一线程，两个入口同时落地就会拿各自的旧快照互相覆盖 —— 表现为「设置偶尔被重置」。已加 `SETTINGS_LOCK`（`RLock`）把读改写串行化；`save_settings` 内部用同一把锁，故取可重入锁 |
| 自查手段    | `/api/info` 新增 `version` 与 `settings_file`（设置文件绝对路径），排障时可直接定位配置文件                                                                                                                                                              |
| 版本号单一来源 | 新增模块级 `APP_VERSION`，HTTP `Server` 头与 `/api/info` 都取它，避免版本号散落多处漏改                                                                                                                                                               |

### 底栏分页条：页码个数从「写死 7 个」改为「按可用宽度自适应」

用户反馈：88 页时底栏只显示 `1 … 13 14 15 … 88` 七个槽位，**没法快速跳页**。

| 事项   | 做法                                                                                                                                      |
| ---- | --------------------------------------------------------------------------------------------------------------------------------------- |
| 根因   | `#pager` 的 CSS 给了很宽的可用空间（底栏宽 − 340px×字号），但 JS 里页码槽位**写死 7 个**。实测：底栏 3840px 时 `#pager` 宽度恒为 270px —— 约 3300px 白空着（当初写死是为了「翻页时行宽恒定、不左右抖」） |
| 槽位数  | 新增 `pagerSlots()`：底栏宽 − 两侧控件实测宽度 → 减去 ‹ › 两个箭头及间距 → 取奇数，下限 5、上限按屏宽分 **15 / 21 / 31**。数量只随「窗口宽度 / 字号缩放」变，**不随翻页变**，所以旧版「不抖」的性质保住了        |
| 关键修正 | `#pager` 是**绝对定位 + 居中**，两侧控件不参与它的排布 —— 所以能不能不压住两侧，取决于**较宽的那一侧**，而不是「两侧宽度之和」。按和算会在「右侧同时有跳页框/每页数量/快捷键」时把页码撑宽到压住它们（720p + 150% 字号实测压住跳页框）  |
| 序列算法 | 抽出 `pageSeq(cur, pages, slots)`：贴左 / 中间（双省略号）/ 贴右三个分支**总长都等于槽位数**。`slots=7` 时结果与旧版逐字一致（向后兼容）                                            |
| 跳页框  | 功能本来就有（回车直达、非法值回弹），但只有一个 46px 的小方框、没标签，用户没注意到 —— 加了「**跳至**」前缀，一眼可见                                                                      |
| 重排时机 | 窗口 resize（防抖 120ms）与改字号（`applyFs`）后重算槽位；只重排分页条，不重绘网格                                                                                    |

实测效果（**88 页**、150% 字号）：

| 视口      | 改造前 | 改造后                           |
| ------- | --- | ----------------------------- |
| 720p    | 7 个 | 9 个 `1 … 42 43 44 45 46 … 88` |
| 1080p   | 7 个 | 21 个                          |
| 2K / 4K | 7 个 | 31 个                          |

### 分页模式下「子文件夹 / 返回上级」卡霸占首格（用户反馈）

用户反馈：分页模式跳页时，网格第一格永远是「子文件夹」那张卡。

| 事项    | 做法                                                                                                                                                                     |
| ----- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 根因    | `applyFilter()` 里顺序反了 —— **先切片**（`if(!FLOW){ v=v.slice(…) }`）**后 prepend** 合成卡（`view=[{type:"dirgroup"}].concat(v)`），于是每一页都被塞一张。实测：105 张文件 6 页，聚合卡合计出现 **6 次**，页页首格都是它 |
| 修法    | 把「分的是哪个序列」与「怎么摆卡片」拆开：先定分页序列（普通浏览 = 文件，展开文件夹 = 子文件夹），再按页组装视图；合成导航卡只在**第 1 页**出现                                                                                         |
| 同类问题  | ① 搜索命中文件夹名时，命中的文件夹卡同样每页占首位 → 一律只在第 1 页；② `renderMore()` 的「返回上级」卡由 `S.shown===0` 触发，而分页每页重建都会把 `S.shown` 归零 → 也是每页都出现，一并加 `FLOW \|\| PAGE===1` 守卫                       |
| 顺带修的  | 展开文件夹（纯导航模式）的页码与左栏计数**恒按文件数算**：纯文件夹视图里点页码内容纹丝不动、计数显示「105 个文件夹」（实际只有 3 个）→ 改为按文件夹数算                                                                                     |
| 保留的行为 | 无限瀑布流不受影响（不分页，导航卡本就只在首位一张）；展开文件夹模式里「收起文件夹」卡是该模式的**唯一出口**，故常驻不隐藏                                                                                                        |

### 验收

- 分页导航卡 `folder_page_check.py` **18/18 PASS**（105 张真实图片 + 3 个子目录，CDP 实测）：
  - 修复前先跑一遍做**反证**（9 项失败）：聚合卡合计 6 张、6 页首格全是「子文件夹」、末页首格也是、搜索第 2 页文件夹卡仍在、子目录第 2 页「返回上级」仍在；
  - 修复后：第 1 页 = 1 张导航卡 + 20 张内容，第 2 页起 = 纯 20 张；翻遍 6 页聚合卡合计 **1** 张；逐页文件无重复、并集 = 105；
  - 另覆盖：瀑布流（聚合卡 1 张、整份 105 张）、搜索（第 1 页 3 个文件夹卡 / 第 2 页 0 个）、展开文件夹（`LAST_PAGER=3/1`、计数「3 个文件夹」）、无子目录目录（无聚合卡）、子目录第 2 页无「返回上级」卡。
  - 测试脚本自身的可靠性也加了断言：搜索有防抖，先断言 `QP.text` 确实生效再比对结果（否则会拿「搜索没落地」的界面去判断对错）。
- 分页条 `pager_ui_check.py` **布局 8/8 + 功能 23/23 PASS**（500 张真实图片，CDP `Emulation.setDeviceMetricsOverride`）：
  - 布局：720p/1080p/2K/4K × 字体 100%/150% 共 8 组，槽位数、底栏无溢出、分页条不与状态/跳页框/每页数量/快捷键重叠；
  - 88 页 × 150% 字号在 4 个视口下重测：不溢出、不重叠（720p 9 个 / 1080p 21 个 / 2K·4K 31 个）；
  - 功能：首页/中间/末页三种分支结构、当前页高亮、**翻页全过程槽位数恒定（不左右抖）**、窗口变宽后重算、点页码真跳页、跳页框回车直达、非法页号回弹、页数不足时不全列省略号；
  - 窄屏 620px / 480px：≤620px 时 `#pager` 走的是 flex 布局分支（不是宽屏那套绝对居中），单独验一次不越出底栏。
- 后端 `delmode_check.py` **41/41 PASS**（同进程起服务，为的是能制造「系统回收站不可用」；`LOCALAPPDATA` 指向临时目录，不碰用户真实设置）：
  - 系统模式**真机取证**：删除后文件从磁盘消失、**不进**软件回收站、**用系统 Shell 枚举回收站确认文件在里面**（回收站 `Name` 属性不带扩展名，断言按前缀比对）；
  - 回退分支：`fallback=1` 且文件进应用内回收站；
  - app 模式回归 + 还原链路（`trash_restore` 后收藏 / 标签 / 标记随文件恢复）；
  - 元数据语义：system 保留 fav / tags / mark、app 清除并写快照。
  - 测试文件会**从系统回收站还原**（按唯一前缀精确匹配，不碰用户自己的文件），残留 0。
- 前端 `delmode_ui_check.py`：**布局 8/8**（720p / 1080p / 2K / 4K × 字体 100% / 150%，CDP `Emulation.setDeviceMetricsOverride` 实测，不以截图判定）
  - **功能 20/20**（默认值同步、切换后服务端持久化、三按钮提示与确认文案切换、回收站面板提示、页面内真删的两种去向）。
- 设置持久化 `settings_persist_check.py` **19/19 PASS**：
  - **真跨进程重启**（子进程起服务 → 改设置 → 杀进程 → 再起）：切到 Windows 回收站后重开仍是 Windows 回收站，切回应用内回收站重开仍是应用内回收站（前后两个方向都验）；
  - 并发写压力 60 轮 × 8 线程：无死锁、`delete_mode` 与 `roots` 均 0 丢失；
  - **对照组**（用 `contextlib.nullcontext()` 顶掉锁，等价改动前）：同样压力下 `delete_mode` **60 轮里丢了 29 轮** —— 证明「设置被重置」不是臆想，加固确有其效；
  - 非法值 400 且不写脏值。
- 重开后的界面回显 `persist_ui_check.py` **8/8 PASS**（真浏览器 CDP）：重启后新建页面下拉框回显上次选的值、按钮悬浮提示同步、`DEL_MODE` 就位、页面版本号 V2.8.3。
- 打包后 exe 端到端 `v28_e2e_check.py` **64/64 PASS**（隔离 `LOCALAPPDATA` + 冷端口 8877 起打包产物）：  
  版本一致性四连（`Server: MediaViewer/2.8.3` 头 / `<title>` / 顶栏品牌 / 侧栏品牌）、首页版式与 V2.8.2 锚点回归、  
  **V2.8.3 功能锚点**（`pagerSlots` / `pageSeq` / `FLOW || PAGE===1` / `DEL_MODE` / `delIsSystem` / `/api/prefs` /  
  `delete_mode` 持久化 / `/api/info` 的 `version`+`delete_mode`）、回传端点与 CORS 三连、`/api/pull` 无件返回 `seq:0`、进程无残留。

### 发版

- 产物：`dist/ComfyMediaViewer V2.8.3.exe`、`dist/ComfyMediaViewer V2.8.3使用说明.docx`、  
  `dist-desktop/ComfyMediaViewer Desktop V2.8.3.exe`、工程根 `ComfyMediaViewer V2.8.3 源码.zip`（逐文件 md5 与磁盘一致）、  
  `ComfyMediaViewer V2.8.3 介绍.html`。旧版（V2.8.2 exe / docx / 桌面版 / 介绍页）归档至 `backup/V2.8.3_pre_release/`，  
  dist 收敛为「一个 exe + 一份说明书」、dist-desktop 只留本版。
- 桌面版：sidecar 换为 V2.8.3 后端（md5 与 dist exe 一致）→ `cargo clean -p comfy-media-viewer` → `cargo build --release`；  
  验证 sidecar 全部 15,119,052 字节在 Rust exe（22,930,944 字节）中 `find()` 命中，确认编译期嵌入的是新后端。
- 源码包收 `start_dev.bat` 的 `.pil-fallback` 兜底：解包后无 Python 环境时自动 `pip install --target .pil-fallback` 并挂 `PYTHONPATH`。

---

## V2.8.2（2026-09-11；BUG 修复版 —— 提示词读不出、缩略图缓存陈旧、复制提示词给出 JSON 三类用户反馈；已打包发版）

> 本版修复三项**用户实测反馈**的问题。V2.8.1 的 12 项修复从未单独发布，**内容已包含在本版中**。

### 修复清单

| 级别    | 问题                                                                                                                                                                                                                                                                                              | 修法                                                                                                                                                                                                                                                                                                                    |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 🔴 P0 | **一批图像编辑类工作流的提示词读不出**，界面只剩原始 JSON（用户反馈）。`collect_texts` 的字段名只认 `("text","t5xxl","clip_l","clip_g",side)`，而 Qwen-Image-Edit（`TextEncodeQwenImageEditPlus`）、Flux2-Klein（`Flux2KleinEditTextEncode_EditUtils`）、`CR Prompt Text` 等节点的提示词字段是 **`prompt`**；`PrimitiveStringMultiline` 则放在 **`value`** | `keys` 增加 `"prompt"`；`visit` 对 string / primitive 类节点额外认 `value`                                                                                                                                                                                                                                                      |
| 🔴 P0 | **`SamplerCustomAdvanced` 工作流（Flux / MiniMaxH3）界面上只剩「采样器」一行**，模型 / 步数 / 种子 / 提示词全读不到（用户反馈）。这类工作流没有 `positive` / `negative`，条件挂在 `guider` 上、模型在 `guider.model`、种子在 `noise.noise_seed`；旧兜底逻辑「任意带 `sampler_name` 的节点」**误中了 `KSamplerSelect`**（那只是个选择器，自身不含模型 / 步数 / 种子 / 提示词）                      | 采样器定位改**三轮分级**：`KSampler` 系 > `SamplerCustom` 系 > 兜底（兜底排除 `*Select` / `*Selector`）；新增 `cond_entry()` 支持 `guider` 链路（`CFGGuider` 双侧 / `BasicGuider` 单侧，负向不虚构），新增 `from_ref()` 取 `noise.noise_seed` / `sampler.sampler_name` / `guider.model`                                                                           |
| 🟠 P1 | **删除一张图再重新生成，主页仍显示被删掉的旧图**，F5 刷新才正常；点进大图一直是对的（用户反馈）。原因是 ComfyUI 删掉最后一张图后**输出计数器回退**，重新生成落到**同一个文件名**，缩略图 URL 完全不变 → 浏览器直接复用内存缓存里的旧位图（`performance` 里连新请求条目都没有）。大图走另一条 URL、本页首次请求，所以看着正常                                                                                                         | ① **前端 URL 版本号（决定性）**：`state.js` 新增 `mediaVer` / `itemByPath` / `fileURL` / `thumbURL`，所有媒体 URL 统一拼 `&v={mtime}-{size}`，内容一变 URL 就变；② **服务端内容校验器（保险）**：`_send_file` 加 `ETag`（纳秒级 mtime-size）+ `Last-Modified` + `Cache-Control: no-cache`，支持 `If-None-Match` / `If-Modified-Since` 回 304；带 `Range` 时不做 304（避免影响视频拖进度） |
| 🟠 P1 | **大图页蓝色「复制 prompt」按钮粘出来是整份工作流 JSON**（用户反馈）：`{"6": {"inputs": {"filename_prefix": …, "class_type": "SaveImage"}}}`。该按钮复制的是 `meta.prompt`，而它是 **PNG 内嵌的整份 API 格式工作流 JSON 字符串**（服务端自己都要 `json.loads()` 才能解析它），给人读的提示词正文在 `parsed.positive`                                                         | 待复制文本改挂**触发元素自身的 `data-cp`**（与页内 `.cp` / `.cpv` 同一套既有约定），由 `renderMeta()` 写入；无提示词时按钮隐藏。好处是**复制的永远是「此刻界面上显示的那一段」**，不会与 `S.curMeta` 这类全局状态脱节（脱节的典型表现：换图后按钮还复制上一张的内容）                                                                                                                                                    |

### 验收

- 提示词解析：全量 **8726 张图逐项隔离单变量**对比，三处改动分别验证 ——  
  `keys` 加 `prompt` **+949 正向 / +10 负向**、采样器分级 + `guider` 链路 **+4 张完整解析**、`value` 分支 **+17**；  
  **丢失 0、改写 0**。`prompt_fix_check.py` 端到端 **9/9 PASS**（两类失败样例 + 普通图回归对照 + 反例）。  
  ⚠️ 排查中抓到一次**真实回归**：最初把 `SamplerCustom` 与 `KSampler` 合成一轮找，变成「谁先出现谁当选」，  
  导致 **61 张多阶段图（先生成再高清修复）选中的采样器被换掉**；改成分级后降到 4 张且全是修好的。
- 缓存陈旧：`cache_stale_check.py` 修复前基线 **5 PASS / 1 FAIL**（「网格显示新图」恰好失败，复现用户症状），  
  修复后 **9/9 PASS**；卡片 src 变为 `…&v=1789102816-762`，`performance` 新增资源条目证明确实发了新请求。  
  服务端侧另验：缓存头齐全、未变回 304、**已变必须回 200 + 新内容**。
- 复制按钮：`copy_prompt_check.py` **25/25 PASS**（接管 `navigator.clipboard.writeText` 抓取按钮真正写入的内容）——  
  含根因对照（同图 `meta.prompt` 确实是 JSON）、`复制内容 = parsed.positive = 界面原文`、  
  不含 `class_type` / `inputs` / 不以 `{` 开头、换图后不残留上一张、反例（无提示词时按钮隐藏且点了不产出内容）。
- 回归：`v281_merge_check.py` 11/11 · `bridge_direct_check.py` 23/23 · `prompt_fix_check.py` 9/9 ·  
  `cache_stale_check.py` 9/9 · `copy_prompt_check.py` 25/25；`py_compile server.py` 与改动过的 JS 全部 `node --check` 通过。
- 打包后：`v28_e2e_check.py`（隔离 `LOCALAPPDATA` + 冷端口 8877）验版本一致性四连、首页版式与锚点、  
  回传端点与 CORS 三连、`/api/pull` 无件返回 `seq:0`、进程无残留。

### 发版

- 产物：`dist/ComfyMediaViewer V2.8.2.exe`、`dist/ComfyMediaViewer V2.8.2使用说明.docx`、  
  `dist-desktop/ComfyMediaViewer Desktop V2.8.2.exe`、工程根 `ComfyMediaViewer V2.8.2 源码.zip`（40 项，逐文件 md5 与磁盘一致）、  
  `ComfyMediaViewer V2.8.2 介绍.html`。旧版（V2.8 / V2.7 及其以前）归档至 `backup/`。
- 源码包收 `start_dev.bat` 的 `.pil-fallback` 兜底：解包后无 Python 环境时自动 `pip install --target .pil-fallback` 并挂 `PYTHONPATH`。

---

## V2.8.1（2026-09-10；BUG 修复版 —— 元数据筛选空窗期、标签视图收藏丢失等 12 项；**未单独发布，内容已并入 V2.8.2**）

> 起因：全量代码审查（`server.py` 4014 行 + 前端 12 个 JS）发现两条 P0  
> ——都与「元数据的到达时机」和「收藏状态的读取口径」有关，都属于**不影响启动、但一用就错**的类型。

### 修复清单

| 级别      | 问题                                                                                                                            | 修法                                                                                                                                                                                                      |
| ------- | ----------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 🔴 P0-1 | 元数据未就绪时，输入 `model:` / `size:` / `wf:` 语法或选「工作流类型」，网格会**整片清空且永不恢复**（`filters.js` 里第二个 `if` 因 `metaLoading` 已被上一行置 true 而成为死代码） | `applyFilter` 引入 `metaReady` 闸门：未到位时**放行**而非排除；新增 `_filterNeedsMeta()`，在加载**回调里**按当前 UI 状态决定是否补算；`state.js` 加 `metaTok`（切目录后过期回调作废）与 `metaErrAt`（真失败才冷却 10s）；`loadMetaMap` 返回 `ok/empty/err`，异常不再覆盖已有映射 |
| 🔴 P0-2 | 标签筛选视图里已收藏的图显示空心星、`fav:true` 语法失效（`tags_filter()` 把 `fav`/`favcat` 硬编码成 `False`/`None`）                                       | 循环外 `load_favs()` 后逐项填入，与 `search_index`、`fav_view` 同口径                                                                                                                                                 |
| 🟠 P1   | 没装 Pillow 时点「查重」直接 500                                                                                                        | `/api/dupes` 加 `HAS_PIL` 守卫，返回 503 + 提示文案                                                                                                                                                               |
| 🟠 P1   | 多个 ComfyUI 页面同时在线时，A 端口页面可能取走发给 B 端口的工作流                                                                                      | `bridge_take` 改为：端口严格匹配 → 无目标件 → 仅当活跃桥接页 ≤1 时兜底                                                                                                                                                         |
| 🟠 P1   | 三套全量目录扫描叠加（自动刷新 5s / 普查 20s / 索引增量 30s），大目录持续吃磁盘                                                                              | `CENSUS_TTL` 20→45s；新增 `_index_busy()`，索引构建期复用旧普查结果；`dir_signature` 加 1.5s 短缓存合并多标签页轮询                                                                                                                  |
| 🟠 P1   | 标记角标同步是 O(标记数 × 卡片数)，索引构建期每 2 秒跑一次                                                                                            | 拆出 `syncAllCardMarks()`，单次遍历卡片查 `MARK_MAP`                                                                                                                                                              |
| 🟡 P2   | `tag_rename` 合并后可能产生重复标签                                                                                                      | 目标标签已存在时只移除源标签并去重                                                                                                                                                                                       |
| 🟡 P2   | 局域网令牌用 `==` 比较                                                                                                                | 改用 `secrets.compare_digest`                                                                                                                                                                             |
| 🟡 P2   | `bigDialog` 每次开弹窗都在 document 上留一个永不移除的 keydown                                                                                | 改为具名函数并在 `close()` 内移除；新弹窗会通过 `mask._close` 清理上一个                                                                                                                                                       |
| 🟡 P2   | 提示词搜索不更新底栏分页（页码停留在上一次目录筛选，点页码会跳错）                                                                                             | `promptSearch` 补上与 `applyFilter` 同口径的分片 + `renderPager()`                                                                                                                                               |
| 🟡 P2   | 查重批量删除的失败判定未统一做路径归一化                                                                                                          | 失败集合统一存 `normPath`                                                                                                                                                                                      |
| 🟡 P2   | `#filter` 的 fav 选项不可达                                                                                                         | 加注释说明（收藏走 `favMode`，该控件仅作状态载体）                                                                                                                                                                          |

### 验收

- 后端纯函数直调 **7/7 PASS**。
- CDP headless Edge 三视口（1280×720 / 1920×1080 / 2560×1440）结果一致：`model:` 语法 3 项、  
  工作流类型 t2i 5 卡 / i2i 1 卡（反例成立）、模型下拉 4 卡、提示词搜索底栏 `‹1›` 共 1 页、连开 5 次弹窗仍只有 1 个遮罩。
- **P0-1 严格时序复现**：把 `loadMetaMap` 人为拖慢 5 秒后 ——  
  `model:sd_xl` 未就绪 4 项（放行，不再清空）→ 7 秒后自动补算为 3 项；  
  `WFK=i2i` 未就绪 5 卡 → 1 卡。修复前该场景为「立即 0 项且永不恢复」。

### 安全面复核（结论：无需改动）

路径穿越、DNS 重绑定（Host 校验）、CSRF（同源校验 + 写操作强制 `application/json`）、  
非媒体文件强制 attachment、zTXt 解压炸弹、模板名正则、trash key 正则、  
前端所有拼接用户数据的 `innerHTML` 均过 `esc()` —— 逐条核对有效。

---

## V2.8（2026-09-10；回传新增「拉取模式」——直接送进已打开的 ComfyUI 页面；已打包发版）

> 起因：原来点「🔄 ComfyUI」总会**弹出一个全新的浏览器窗口**——那是程序自己拉起的、带调试端口的  
> 独立 Edge 实例（空 profile，没有登录态也没有扩展）。  
> 结论：想送进**已经开着**的那个页面，必须换方向——从「推」改成「拉」。

### 为什么原来的做法必然弹新窗口

回传的本质是在 ComfyUI 页面里执行 `app.loadGraphData(工作流)`，而**往一个已存在的页面里塞 JS 只能走 CDP**；  
CDP 又要求浏览器带 `--remote-debugging-port` 启动，但 Chrome / Edge 自 136 起明确禁止用默认用户数据目录  
开这个开关（2025-03 官方安全公告），于是只能另起一个独立 profile 的实例——就是你看到的那个陌生窗口。  
ComfyUI 官方也不支持用 URL 参数打开指定工作流（社区 issue #9858 `?workflow=xxx.json` 至今未实现），  
连「打开带参数的链接自动载入」这条退路也没有。

### 拉取模式怎么工作

反过来让 ComfyUI 页面**主动来取**：页面里跑一份极小的脚本（它天生就有 `window.app`），  
每 1.5 秒问一次 CMV 有没有待载入的工作流，取到就 `loadGraphData`。调试端口、新窗口、浏览器参数全部不再需要。

- 后端新增（`server.py`）：
  - `GET /api/pull?port=<端口>` 取件 —— **必须走 GET**：`do_POST` 有 `_same_origin()` CSRF 校验，跨源必 403
  - `GET /api/bridge/status` 在线页面 / 队列深度 / 是否已安装（界面据此决定走哪条路）
  - `POST /api/open_in_comfy` 新增 `mode:"pull"`（入队）与 `port`（定向到某个 ComfyUI 实例）；  
    不传 `mode` 时行为与原来完全一致
  - `POST /api/bridge/install` 一键把桥接脚本写进 ComfyUI 的 `custom_nodes/`
  - 队列上限 20 件（无人取件不会堆积）；页面心跳 10 秒有效，用于判断「有没有活着的页面」
- CORS **只回环回来源**（`127.0.0.1` / `localhost` / `::1`，端口不限——ComfyUI 端口可变），不回 `*`：  
  域名来源（含公网页面）拿不到 CORS 头就读不到响应体。实测非环回 Origin 响应中确无 `Access-Control-Allow-Origin`
- 前端 `#btnOpen` 改为**智能路由**：有在线桥接页面 → 直接送进你已开着的那个页面；没有 → 照旧回落独立窗口注入，  
  并在 toast 上给一个「安装桥接脚本」的动作按钮，装机引导不额外占地方

### 桥接脚本 `frontend/bridge/comfy-cmv-bridge.js`

一份文件两种装法（UserScript 头对普通 `<script>` 只是注释，反之亦然）：  
① 界面上点「安装桥接脚本」写进 `custom_nodes/ComfyMediaViewer-Bridge/web/`，重启 ComfyUI 生效（推荐）；  
② 直接把文件拖进 Tampermonkey / Violentmonkey。

- **端口自动探测**：CMV 端口被占用会自动后移（本机 8765 就常被旧实例占着），脚本先试 8765，  
  不通再并发扫 8765~8776，并用 `/api/bridge/status` 作**能力指纹**——因此能跳过同端口上的旧版实例
- **取到即载入**：不做任何询问。早先版本按「有未保存改动就先问一声」处理，但真机实测 `loadGraphData`  
  **不会覆盖**当前工作流（ComfyUI 另开一张画布承接），该前提不成立 —— 确认环节已整体移除
- 后台标签的定时器会被浏览器降频，切回来时立刻补取一次；CMV 不在线时指数退避到 30 秒
- `window.__cmvBridge` 守卫防重复装载；地址 / 令牌 / 暂停开关可经 `localStorage` 配置

### 验证（真实环境，非模拟）

用本机真实的 ComfyUI 0.34.5（前端 1.49.6，端口 8188）+ 真实 PNG 内嵌工作流，  
CDP 注入脚本（等价于已装该扩展）实测 **38 项断言全通过**：

- 跨源安全：非环回来源无 CORS 头 / 环回来源正确回显
- 脚本自动探测到 CMV 真实端口（8765 被旧实例占用 → 找到 8767）
- 主链路：入队 → 页面取件 → 画布节点数 10 → **23，与工作流节点数一致**；队列随取随清
- 不静默覆盖：非空画布弹确认（实测 confirm 被调用 1 次），拒绝后画布原样保留 22 → 22，同意后 21 → 23  
  （*该条记录的是 V2.8 首版行为；当天二次修正已移除确认环节，改为取到即载入，见后文*）
- 一键安装：落盘脚本与源文件字节一致、`WEB_DIRECTORY` 已声明、状态端点正确报告已安装
- 队列上限、重复装载守卫、页面心跳上报

验证脚本 `bridge_e2e_check.py`（工程根，自带「起服务 → 验证 → 关服务」，可反复执行）。

### 「装了」≠「生效」（2026-09-10 追补）

桥接脚本写进 `custom_nodes/` 只是把文件放好了。ComfyUI 在**启动时**扫描一次 custom_nodes 并生成  
`/extensions` 清单（`nodes.py` 的 `EXTENSION_WEB_DIRS`），**不重启 ComfyUI 页面就拿不到脚本**。  
而界面此前只能看到「没有页面上报心跳」，分不清「没装」「装了没重启」还是「页面没开」，  
提示写成「重装脚本」更是误导——重装没有任何用，用户照做后依旧困惑。

于是把状态做精确：

- 后端新增 `bridge_active()`：`installed` 为真时只读 `GET <ComfyUI>/extensions`，判断清单里是否含  
  `/extensions/ComfyMediaViewer-Bridge/`，返回 `True`（已生效）/ `False`（写了没重启）/ `None`（ComfyUI 不可达）；  
  `/api/bridge/status` 增加 `"active"` 字段（服务端是多线程，最坏 1.5s 超时只影响该请求自身）
- 前端按三态给「下一步」：没装 → 安装；**装了但未生效 → 明确提示「必须重启 ComfyUI」**；  
  已生效但无页面 → 按钮「打开 ComfyUI」，用 `window.open` 在**用户当前浏览器**新开一页
- 安装成功提示合并为一条并强调需重启（原来两条 toast 会互相盖掉，用户只看得到一半）
- 使用说明增加「装完不生效？」排障表

实测（`bridge_live_check.py`，纯只读，15 项断言）：脚本写入并重启 ComfyUI 后，`/extensions` 清单  
由 618 项增至 619 项并出现桥接脚本 → `active === true` → headless 打开真实 ComfyUI 页面，  
**未做任何注入**即 `window.__cmvBridge === true`（脚本自动探测到 `http://127.0.0.1:8765`）→  
CMV 的 `pages` 出现 `8188`。全部 PASS。

### 覆盖确认改为页面内浮层（2026-09-10 修复）

用户反馈：画布上开着工作流时推送，会弹「是否覆盖」的确认框；点「取消」之后**再推送就毫无反应**；  
而空白画布则一直能成功推送。

实测复现（搭一个 mock ComfyUI 页面 + CDP 精确控制对话框）定位到根因：  
`window.confirm()` 是**同步阻塞**的 —— 对话框挂着的这段时间，整个页面的定时器与网络请求全部冻结  
（实测 12 秒里只发出 1 次取件），桥接脚本的取件轮询（也就是心跳）随之中断。一旦超过 CMV 的心跳  
有效期（原 10 秒），CMV 就认为「没有开着的 ComfyUI 页面」，下一次回传绕道走「另开独立窗口」的  
回落分支，于是用户在原来那个页面里**什么也看不到**。空白画布不弹确认框 → 轮询连续 → 所以一直成功。  
（原生对话框还可能被浏览器「阻止此页面创建其他对话框」策略吞掉，同样表现为「没反应」。）

修复：

- 桥接脚本改用**页面内非阻塞浮层**（`#cmv-bridge-ask`）替代 `confirm()`：显示在页面右上角，  
  带「载入 / 忽略」按钮与「以后不再询问」勾选。轮询永不被阻塞，用户想什么时候点就什么时候点
- 已取到的件改为先进 `pending` 再由用户决定：点「忽略」才丢弃，**不再在弹确认框之前就出队丢掉**
- 浮层内追加操作建议：想保留当前工作流，先在 ComfyUI 里新建一张空白画布再点「载入」
- 心跳有效期 10s → 25s（`BRIDGE_TTL`），给后台标签降频、页面短暂卡顿留缓冲
- 浮层上阻止全局事件穿透改为挂**冒泡**阶段（挂捕获阶段会在事件到达按钮之前把它截断，按钮反而点不动）
- 顺带修掉：手动指定 CMV 地址（localStorage）时 `window.__cmvBridgeUrl` 不导出，外部无法确认脚本  
  连的是哪一个 CMV

验证 `bridge_ask_check.py`（工程根，mock 环境 + CDP）：**24/24 PASS**，含「浮层出现且全程零原生  
对话框」「浮层挂着时取件轮询 5 秒内 +3 次（心跳连续）」「点忽略不载入」「**忽略之后再推送仍能收到并  
载入**」「勾选不再询问后直接载入」「空画布依旧静默直接载入」。

### 二次修正：确认环节整体移除 —— 取到即载入（2026-09-10 同日，用户实测反馈）

上一节的浮层建立在一个假设上：「载入会覆盖当前工作流，所以要先问一声」。用户真机实测  
（ComfyUI 0.34.5 / 前端 1.49.6）推翻了它 —— `loadGraphData` **不会覆盖**你正在编辑的那张，  
ComfyUI 会把新工作流**另开一张画布**承接，原工作流原样留着。

既然不会丢东西，确认浮层就是白拦一道（用户还得为此多点一次）。于是整体拆掉：

- 桥接脚本移除 `isDirty()` / `canReplaceSilently()` / 浮层（`#cmv-bridge-ask`）/ `cmv.bridge.auto`，  
  **取到件直接 `loadGraphData`**，全程只留一条「已载入」的 toast
- 桥接脚本版本 1.0.1 → **1.1.0**：装过旧版的用户会被 `bridge_stale()` 检出，界面提示重装
- CMV 侧文案同步改口：安装引导与推送提示都不再说「先建一张空白画布」，改为如实说明  
  「会自动载入成一张新画布，你当前在编辑的工作流不受影响」

上一节里那张浮层的示意说明与 `cmv.bridge.auto` 开关**已作废**，保留在本文件只为记录决策过程。

验证：

- `bridge_direct_check.py`（工程根，mock 环境 + CDP，取代 `bridge_ask_check.py`）：**23/23 PASS**  
  ——非空画布直接载入 · 页面里无任何浮层元素 · 全程零原生对话框 · 连续推送三件全部按序落地 ·  
  无件时 5 秒内取件 +3（心跳连续）· 载入传 `clean=true` · 成功 toast 到位
- `bridge_ui_check.py`（另起独立 CMV + CDP）：**23/23 PASS**，含新增的「安装引导说明会自动载入成  
  一张新画布」「已删除『先建空白画布』劝告」两条断言

### 回传体验提示（2026-09-10 同日）

- **首次引导改为大弹窗**：原来只有一条小 toast，用户很容易划过去，回头看到的还是「又弹了个新窗口」。  
  现在说清「不再另开窗口」的收益 + 三步操作（安装 → 重启 ComfyUI → 刷新页面），带「立即安装 / 以后再说」
- **装完后的大提示**：把「必须完全关闭 ComfyUI 再启动一次」放进带预警底色的段落，并显示脚本落盘路径  
  （可一键复制），装完不再需要用户自己猜下一步
- **推送提示**：送达提示写明「稍候会作为新画布自动载入，你当前在编辑的工作流不受影响」  
  （当天二次修正已移除原先「先建一张空白画布」的劝告 —— 实测不会覆盖，见上一节）
- **桥接脚本版本检测**：新增 `bridge_stale()`（比较已装脚本与当前版本的字节内容），  
  `/api/bridge/status` 增加 `"stale"` 字段；检测到更新时提示「重新安装 …（装完记得重启）」

  这条是必须的：ComfyUI 只在启动时扫描一次 `custom_nodes`，**装过的脚本不会自动跟随升级**。  
  没有这个检测，改了桥接行为用户却继续跑旧脚本，修复等于没送达。

验证 `bridge_ui_check.py`（另起独立 CMV + CDP，只验界面、不写用户环境）：**22/22 PASS**。

### 打包期修复：`/bridge/` 静态路由未放行（2026-09-10 发版前）

`frontend_file()` 的白名单正则与文档字符串都声明支持 `/bridge/`（桥接脚本，给 ComfyUI 页面取用），  
但静态路由的前缀判断 `startswith(("/css/", "/js/", "/assets/"))` 漏了这一项 ——  
于是用浏览器访问 `http://127.0.0.1:8765/bridge/comfy-cmv-bridge.js` 会 404，  
说明里「把脚本拖进 Tampermonkey」这条备选装法实际走不通。已把 `/bridge/` 补进前缀  
（`frontend_file()` 原有的目录穿越防护与文件名正则照旧生效，白名单外一律拒绝）。  
前端不受影响：一键安装走 `POST /api/bridge/install`，由服务端直接读盘写入 `custom_nodes/`。

### 验证（打包后 · exe 运行时）

`v28_e2e_check.py`（工程根）：临时 `LOCALAPPDATA` + 冷端口 8877 启动**打包好的 exe**，**45/45 PASS**。

- 版本一致性：`Server: MediaViewer/2.8`、首页 `<title>` V2.8、顶栏与侧栏品牌 V2.8、首页无 V2.7 残留
- 前端资源：`css/tokens.css` 五个新令牌 + 亮色底 `#EDF0F6`；`js/state.js` 默认瀑布流；首页零内联 `<style>`
- 回传链路：exe 内嵌的 `/bridge/comfy-cmv-bridge.js` 可取到（1.1.0、无确认浮层）；  
  `js/nav.js` 走状态端点做智能路由、带一键安装与过期检测；`/api/bridge/status` 返回六字段；  
  `/api/pull` 无件时 `seq=0` 且仍为 200（心跳语义）
- 跨源安全：环回来源正确回显 CORS，非环回来源无 CORS 头，从不回 `*`
- 真机状态：`installed` / `active` 均为真、`stale: false` —— 本机 ComfyUI 已装 1.1.0 版桥接脚本并已生效

源码侧回归：`bridge_e2e_check.py`（真实 ComfyUI 端到端）**44/44 PASS**，  
`bridge_direct_check.py` **23/23**、`bridge_ui_check.py` **23/23**。

### 发版

- **单文件 exe**：`dist\ComfyMediaViewer V2.8.exe`
- **桌面版（Tauri 壳）**：`dist-desktop\ComfyMediaViewer Desktop V2.8.exe`  
  （sidecar 换成本次新后端，`cargo clean -p comfy-media-viewer` 后重编 —— sidecar 是编译期嵌入，换文件不重编无效）
- **源码包**：`ComfyMediaViewer V2.8 源码.zip`（工程根，40 项：根 8 文件 + `frontend/` 22 + `doc/` 8 + `tools/` 2）
- 说明书 `doc\使用说明.md` 与 `dist\ComfyMediaViewer V2.8使用说明.docx` 同步到 V2.8
- 本版版本号沿用已登记的 **V2.8**（本轮几处修复都在 V2.8 范围内，不递增）

### 本版未做

- 没有把**图片字节**也送进 ComfyUI（让 `LoadImage` 真能加载到这张图）——本次只拉工作流

---

## V2.7（2026-09-10；设计令牌层 + 控件归位 + 默认无限瀑布流 + 浅色模式全界面跟随主题；已打包发版）

> 需求：把外部设计规范（深色图库系统）按本项目的实际情况落地。  
> 做法：新增一层设计令牌 `frontend/css/tokens.css`，所有组件规则改读令牌；功能一条不回退。  
> 详细对照与偏离说明见 `doc/设计规范-落地版.md`。

### 设计令牌层（新增 `frontend/css/tokens.css`）

- **颜色**：主背景 `#12141A`、卡片/模块 `#181B24`、输入框 `#0F1116`、边框 `#2A2F3C`、  
  强调色 `#306CFC`（悬停 `#558CFC`）、文本 `#E4E7EB / #A1A7B3 / #727A8A` —— 与规范一致。  
  此前项目用的是中性灰 + Lightroom 蓝（`#77a2d1`），本次统一到规范色板，侧栏强调色也一并统一。
- **字号**：H1 20 / H2 16 / Body 14 / Card 12 / Meta 10.5 / Tag 10px，全部内含 `--fsx`。
- **间距与尺寸**：4/8/12/16/20/24 间距阶、圆角 4/6/8/12px、控件 32px、  
  顶栏 64px、侧栏 260px、底栏 40px、网格 `minmax(200px,1fr)` + 16px 间距。
- **语义化标签色（规范 2.5）**：8 组柔和半透明色，`.tg-*` 只写一对局部变量，  
  圆点 / 卡片标签 / 大图标签胶囊共用；标签按名字关键词自动归类（风景→青、人物→粉、动物→紫…），  
  命中不到时按哈希兜底，同一标签全站同色。
- **主题**：深色为默认（规范口径），亮色按同一套令牌等值推导（同强调色、同色相语义色）。  
  侧栏 / 大图页在本版已改为**跟随主题**（见下文「浅色模式」）；  
  仅对比页 `#cmp` 与视频控制条 `#vidBar` 保留固定深色，令牌在其作用域内就地重映射。

### 组件按规范重做

- 按钮：默认 32px 高、4px 圆角；主按钮改强调色实心白字（原为浅蓝底深字）；新增 `.secondary` 次要按钮态
- 输入框 / 下拉：32px 高、4px 圆角；搜索框 32px 高、16px 圆角、`#0F1116` 底、左侧放大镜
- 卡片（规范 5.2）：8px 圆角、`#181B24` 底、**取消常显外边框**（悬停才出现边框 + 阴影 + 1px 上浮）；  
  缩略图贴边铺满、顶部角随卡片圆角；元信息区 `margin-top:auto` 底部对齐；文件名 12px、路径 10.5px、  
  标签 18px 高 4px 圆角 10px 粗体语义色
- 侧栏（规范 5.1）：条目 32px 高；悬停 `#1F222C`；选中 = 白字加粗 + 左侧 3px `#306CFC` 竖条
- 分页（规范 5.3 / 7）：页码改 28px 圆形、选中强调色白字；分页器在底栏**绝对居中**；  
  每页数量下拉 32px 右对齐（≤900px 分页器回文档流，避免与状态文字重叠）
- 分页箭头改为**固定**：`‹ ›` 从页码列表里拆出来成为兄弟节点（`.pgnav` / `.pgnums`），  
  页码再多也只有中间一段横向滚动，箭头始终钉在两端，不会跟着滚走、也不会紧挨「1 / 尾页」  
  被误点；箭头加了描边底以便与页码数字区分，切页后当前页自动滚进可视区
- 分页页码改为**固定 7 槽位**：旧实现按「首尾 + 当前±1 + 2/3/4」凑集合，4→5 会多出一个数字、  
  7→8 又少一个，整行宽度随之变化、居中后左右抖动。现在统一输出 7 个等宽槽位  
  （页码与省略号同为 30px）：靠近开头 `1 2 3 4 5 … 末页`、中间 `1 … 当前-1 当前 当前+1 … 末页`、  
  靠近结尾 `1 … 末页-4 … 末页`，实测 3→8 页 x 坐标与宽度波动均为 0px
- 内容区工具条：背景改画布层 `--bg`，与顶栏 `--panel` 形成层次；chips 选中态改强调色实心白字

### 顺手修掉的两处既有缺陷

- **卡片「适应/裁切」开关失效**：默认样式写的是 `object-fit:cover`，与按钮初始文案「适应」矛盾，  
  点击后视觉无变化。现把默认状态与文案对齐（默认裁切=铺满卡片，点击切到适应=完整显示整张图），  
  开关恢复作用；`body.cover` 类名与既有 CSS 语义不变。
- **`--sunken` 未定义**：`extras.js` 破图兜底背景引用了从未定义的变量（拆分前就存在），  
  现补进令牌层；`responsive.css` 里 `#viewToggle` 也不存在（实际 id 是 `#viewSeg`），一并修正。
- **≤620px 工具条纵向堆叠 / 底栏撑宽页面**：窄屏下 chips 被压成一列（每种类型占一行，工具条高达 200px），  
  页码达 3 位数时底栏还会把整页撑出横向滚动条。现在窄屏下类型 chips 单行横向滚动、  
  格式 chips 收起（与左栏重复）、分页器自己滚动，实测 390/480/620px 均无横向溢出。

### 控件归位（信息架构整理）

> 原则：顶栏管「去哪看 / 搜什么」，左栏管「看哪些」（导航 + 筛选），内容区工具条管「怎么看」，  
> 底栏管「翻到哪一页」。同一件事只保留一个入口。

- **删掉重复控件**：内容区「类型 chips」与左栏「库」重复、「格式 chips」与左栏「格式」重复、  
  「元数据筛选条 + ▤ 按钮」与左栏筛选重复、底栏「已选 N」与批量栏重复、「共 N 项」与顶栏计数重复  
  —— 全部移除，功能一个没少（都还有唯一的入口）
- **顶栏瘦身**：只留「↑ 返回上级 + 面包屑 + 搜索 + ⋯ 更多 + 计数」；  
  「▣ 选择目录」并入左栏「根目录」下拉（菜单末尾新增「📂 选择文件夹…」），  
  「⟳ 自动刷新」与「⟳ 重启程序」收进 `⋯ 更多`（自动刷新带 ✓ 状态），  
  「★ 收藏夹」菜单项删除（左栏「收藏」分区已承担）
- **左栏分区重排**：位置（路径树 + 根目录 + 含子文件夹）／库／工作流／收藏／标签／格式／筛选／外观
  - 原「显示」大杂烩拆成 **筛选**（时间范围 / 尺寸 / 模型 / 采样器，三个下拉常驻，不再需要先点开工具条）  
    与 **外观**（缩略图裁切·适应 / 卡片大小 / 字体大小 / 主题）
  - 「工作流」分区更名「工作流类型」（与「库 → 工作流」主视图区分开，首行改「全部」），  
    「工作流分类」下拉移进该分区；「收藏分类」下拉改为纯状态存储（UI 由「收藏」分区承担）
  - 缩略图按钮文案改为「缩略图：裁切 / 适应」并补上描边样式（此前像一行浮空文字）
- **内容区工具条**：只剩「视图（网格｜列表）· 排序 · 批量选择」，去掉 6→4 个控件
- 文档同步：`doc/使用说明.md` 的界面布局表与操作表、`doc/设计规范-落地版.md` 新增「控件归位」章节
- **左栏标签树重复行修复**：后端 `tag_stats()` 已把子标签计入父级链（`人物/黑发` → `人物` 也 +1），  
  但左栏把「有子标签的父级」既当成平铺标签渲染、又当成分组头渲染，于是「人物」「场景」各出现两行。  
  现在父级只在分组头出现一次，计数直接取统计值（不再把子项相加造成重复计数），  
  顶层按计数降序排列、子项紧随父级
- 网格右键菜单去掉「（彩蛋）」后缀：批量选择在 V1.1 是以「首页右键彩蛋」形式上线的隐藏功能，  
  菜单里标「（彩蛋）」是为了提示用户这是个隐藏入口；如今它已经是工具条上的「批量」按钮  
  （外加 Ctrl+点击卡片），不再隐藏，后缀只会让人以为还需要什么特殊操作，故移除

### 展示方式：分页 ⇄ 无限瀑布流

- 内容区工具条「批量」左侧新增**展示方式**分段按钮（分页 / 瀑布流），选择记忆在 `mv.flow`
  - **无限瀑布流**（**本版默认**）：保留整份筛选结果，`renderMore` 每批 100 张续载，哨兵滚到底自动续载下一批；  
    底栏的页码条与「每页数量」自动隐藏（只留就绪状态与快捷键提示）
  - **分页**：`applyFilter` 只取当前页，底栏显示页码与每页数量（想回到传统翻页时切过去，选择会被记住）
- 实现上复用了 V2.6 分页改造时保留的哨兵（`#sent` + IntersectionObserver）与分帧渲染骨架，  
  只在切片处加一个分支；切模式时重置到第 1 页并重建视图

### 配套

- 卡片密度滑块默认 176px → **200px**（正好对应规范 1.2 的 200px + 16px 间距），  
  间距公式改为 8~16px 线性跟随，选择结果记忆在 `mv.dens`
- 新增只读审计脚本 `output/design-audit.js`（括号平衡 / `var(--x)` 是否都有定义 / 核心令牌唯一来源）
- 新增浏览器验收脚本 `output/playwright/check-design.js`（逐项核对规范取值 + 多断点截图）

### 浅色模式：全界面跟随主题（本版修复）

> 此前只有内容区跟随主题，左栏与大图页被固定在深色。本版放开这两块，亮色模式下不再出现  
> 「整体浅色、局部突兀深色」的割裂感。作法三步：① 把目标移出「固定深色区域」，通用令牌自动从亮色层继承；  
> ② 作用域内写死的颜色（半透明深底、`box-shadow`）先抽成令牌；③ 只给「非通用令牌」补浅色取值。

- **左栏** `#left` / 折叠按钮 `#leftTgl` 移出固定深色组，跟随主题；滚动条在亮色下单独调色
- **大图页** `#lb`（画布底）与 `#lb-top`（顶栏）跟随主题，右侧详情面板、底部预览栏一并跟随
- 新抽令牌：`--lb-bg`（大图区底）、`--lb-top-bg`（大图顶栏底）、  
  `--stage-glow`（图片投影，亮色下改浅灰晕）、`--ovl-chip-bg`（压在图片上的胶囊底）、`--s-chip`（侧栏计数胶囊叠色）
- 保留固定深色：对比页 `#cmp`（并排看图取色准）、视频控制条 `#vidBar`（视频控件惯例）

### 验证

- 浅色 / 深色双向对照用 CDP 读 `getComputedStyle` 实测（不靠截图目视）：  
  26 项主题断言（亮色生效 + 暗色回归 + 保留项仍深色）全部通过
- 源码迁移到正式工程 `media-viewer` 后复跑：9 项内容断言 + 26 项主题断言全部通过
- 打包后的 exe 端到端复验：服务内容确为 `frontend/index.html`（含 `css/tokens.css`、`js/state.js`）

### 发版

- `ComfyMediaViewer V2.7.exe`（PyInstaller 单文件，`ComfyMediaViewer.spec`，前端以 `frontend/` 整目录嵌入）
- 桌面版 `ComfyMediaViewer Desktop V2.7.exe`（Tauri 壳）：去掉 32px 独立标题栏，  
  最小化 / 最大化 / 关闭三按钮改为悬浮在窗口右上角、落在应用顶栏同一行（三层 → 两层）；  
  应用侧让位规则 `body.in-shell #top / #lb-top / #cmpBar { padding-right: calc(var(--winctrl-w,46px)*3) }`，  
  拖拽 / 最大化经 `postMessage`（`mv:drag` / `mv:max` / `mv:bar-h`）由壳页执行
- 源码包 `ComfyMediaViewer V2.7 源码.zip`（39 项，约 0.29 MB）：`frontend/`（`index.html` + 8 CSS + 12 JS）、  
  `doc/`（8 份文档）、`tools/`（2 个验收脚本）、`server.py`、`ComfyMediaViewer.spec`、`LICENSE`、  
  `app.ico`、`make_icon.py`、`ws_client.py`、`start_dev.bat`、`start_viewer.bat`；不含 `.venv`  
  （`start_dev.bat` 会自找同目录 `.venv` / `venv` 或 PATH 上的 python，Pillow 缺失时自动装到 `.pil-fallback`）

---

## V2.6（2026-09-10；界面整体改版：照参考图重做外壳 + 卡片 + 分页；未打包）

> 需求：前端 UI 改成参考图那种样式（深色侧栏 + 浅色内容区）。改造前先整份备份  
> （`output/backup/frontend-20260910-0126/` + `server.py.bak-20260910-0126`）。  
> 全程用无头浏览器截图比对，功能一条不回退。

### 界面改版

- **混合配色**：侧栏与折叠把手固定深色（新增 `--s-*` 调色板，在 `#left` 作用域内把通用变量就地  
  重映射，侧栏既有规则自动变深色），内容区/顶栏/底栏跟随主题；**默认主题改为亮色**  
  （`显示 → 主题` 仍可切深色/跟随系统，大图页照旧始终深色）
- **顶栏**：品牌 → 目录/上级 → 面包屑 → 居中搜索框 → 右侧图标按钮（图标化，文字标签隐藏但保留  
  title 提示）→ 总数
- **内容区工具条 `#gridBar`**：类型 chips（全部/图片/视频/★收藏）+ 格式 chips（全部/PNG/JPG/MP4/…）
  - 排序下拉（最新优先…）+ 视图切换 / 元数据筛选 / 批量三个图标按钮
- **卡片信息布局**：白卡 + 圆角缩略图，左上角「格式 · 尺寸」深色胶囊角标（尺寸来自提示词索引，  
  异步补齐），下方文件名 + 标签胶囊行 + 悬停出现的下载/打开 + 常显「⋯」更多菜单（等同右键菜单）；  
  标签胶囊与左栏标签行都带**按名字哈希取色的彩色圆点**（同一标签处处同色）
- **左栏分区**：新增「工作流」（**按工作流类型**：全部 / 文生图 / 图生图 / ControlNet / 其他，带数量）与  
  「格式」（各扩展名 + 数量）两个分区，新增「分辨率」分区（尺寸下拉移到这里）；  
  「显示」分区保留时间/收藏分类/含子文件夹/卡片与字体/主题
  - 工作流类型由解析器从 API 工作流结构推断（`_wf_kind`）：出现 ControlNet 节点 → `cn`；  
    采样器 `latent_image` 上游是 `EmptyLatent*` → `t2i`、是 `VAEEncode*` → `i2i`；  
    兜底：图里有 `LoadImage` 且无 `EmptyLatent` → `i2i`。存进提示词索引（`wfk`），  
    统计走 `/api/stats` 的 `nav.wfk`，逐图判定随 `/api/meta_batch` 下发，详情面板新增「工作流」一行
  - `PARSER_VER` 9 → 10（索引需重建一次）
- **底栏分页**：客户端分页（页码 + 每页 20/40/60/100，记忆在 `mv.per`），替代原来的无限滚动；  
  底栏显示「共 N 项」，页码超出范围自动收敛，切筛选/换目录自动回到第 1 页
- **与参考图对齐（第二轮）**：
  - 品牌/logo 从顶栏移到**侧栏顶部**（吸顶，滚动时不消失）
  - 搜索框左侧加**放大镜图标**，输入区留出内边距
  - 「格式」改为**复选框多选**（不勾=全部），内容区格式 chips 同步为可多选；多选时计数与筛选联动
  - 视图切换改为**分段控件**（网格｜列表并排，带 `aria-pressed`）
  - 图标全面改为**线性矢量 SVG**（顶栏目录/上级/刷新/更多、工具条视图/筛选/批量、侧栏库各行、工作流各行、根目录行）
  - 卡片间距更宽松（gap 公式 176px → 14px，此前 10px）
  - **修复列表视图被卡片改造带坏**：`.card` 改成纵向 flex 后，列表视图只覆盖了  
    `display/align-items`、没覆盖 `flex-direction`，导致每行变成竖排、缩略图居中、  
    文件名与各列全丢。现补 `flex-direction:row` + 重置缩略图 `margin/aspect-ratio`；  
    标签行在列表视图用 `display:contents` 拆开（标签文字隐藏，悬停的下载/打开保留在「操作」列）
  - **修复列表视图列错位**：数据列（`.lv-*`）此前只有 `order` 没有宽度，按内容伸缩，  
    与固定宽度的表头对不上（越靠右偏得越多）。现给数据列补上与表头**同一组** `flex-basis`  
    （46/88/72/120/180/110/26/150/58px），「收藏」列只留星标（分类走右键）；  
    实测 11 列左边缘偏差全为 0
- **一键重启**：左栏「显示 → 界面」新增 `⟳ 重启程序`，确认后 `POST /api/restart` 起新进程接管  
  并退出旧进程（同端口、参数与工作目录原样保留），页面轮询到服务回来后自动刷新。  
  实测：确认弹窗 → 5.8 秒后页面自动重连，索引已重建完成（3148/3148）。
  - 注意：**不能用 `os.execv`**——Windows 上它不给参数加引号，本项目目录名带空格会直接把  
    参数拆断、新进程起不来（实测报 `can't open file '...\ComfyMediaViewer'`）；  
    改为 `subprocess.Popen` + 先 `server_close()` 释放端口，再 `os._exit(0)`
  - 重启时自动追加 `--no-browser`（避免又弹一个标签页），新进程脱离父进程独立运行

### 验证（无头 Chrome，实测数据）

- 分页：首页 20 张、第 2 页内容不同、40/页 → 40 张；页码条 `‹ 1 2 3 4 … 156 157 158 159 ›`
- 格式 chips：JPG → 32 张且全部 `.jpg`；类型 chips：视频 → 26 个 `<video>`
- 侧栏分区：位置/库/收藏/标签/工作流/格式/分辨率/显示 全部渲染；格式计数 PNG 3096 / JPG 32 / MP4 26；  
  分辨率下拉 188 项；**工作流类型 全部 3148 / 文生图 1974 / 图生图 106 / ControlNet 65 / 其他 1003**  
  （合计 3148 = 已索引图片数）；点「图生图」→ 106 项、点「ControlNet」→ 65 项、点「全部工作流」→ 3174 项；  
  详情面板显示「工作流：文生图」
- 回归：列表视图 11 列 + 行高 46px + 尺寸/标签列正常；大图可打开；批量选择「已选 1」；  
  820px 窄屏抽屉布局正常；亮/深两套主题计算样式与截图逐点核对（深色：body #141414 / 卡片 #1c1c1c）
- 控制台 0 报错；静态审计无重复顶层声明、无「交互元素未绑定」
- 交互复验：标签行点击 → 筛选 chip 生效（nsfw → 11 张）；标签回写走 `.tgs`（2 个胶囊 + 2 个圆点）；  工作流分区点「有完整工作流」→ `wfClass=full`、计数 1384；元数据筛选条可开、分辨率下拉在左栏（188 项）、  
  模型下拉 28 项；改排序 → 自动回第 1 页并按名称重排
- 与参考图对齐复验：品牌在侧栏（`position:sticky`）、顶栏无品牌、搜索图标可见且输入区左内边距 32px、  
  线性 SVG 图标 21 个（侧栏库 6 + 工作流 5）、格式复选框 4 行且**多选生效**  
  （单选 JPG → 全是 .jpg；JPG+PNG → 3128 项且全部命中；清空 → 3174 项）、  
  分段视图切换状态与 `aria-pressed` 正确；控制台 0 报错
- 原有 4 套测试（解析器 / 左栏收起 / 收藏导航 / 目录选择器）全部通过；解析器新增 3 个  
  工作流类型用例（文生图 / 图生图 / ControlNet 优先）

---

## V2.5（2026-09-10；交互优化 + BUG 修复；未打包）

> 用户反馈两件事：①工作流里用了自定义 LoRA 加载节点后，读出来的**正向提示词里混进了全部 LoRA**  
> （连没启用的槽位也在里面）；②**有些图片的正向和负向提示词一模一样**；  
> 另提一条交互需求：**左栏每个区块做成可收起**，不用时不占地方。

### 交互优化

- **左栏区块可收起**（位置 / 库 / 收藏 / 标签 / 显示）：点区块标题即可收起或展开，  
  折叠后只留一行标题、区块间距同步收紧（12px → 8px），标题右侧箭头指示状态；  
  标题里的按钮（标签的 AND / ⚙）不触发收起；标题支持键盘 Enter / 空格，  
  并带 `role=button` + `aria-expanded`；状态存 `localStorage`（`mv.sidecol`），刷新后保持。  
  纯前端改动，不影响 `PARSER_VER` 与索引。

### 修复

**提示词里混入 `<lora:...>` 标签（LoraManager 的 Lora Loader / Lora Stacker）**

- 根因有三层——
  1. `collect_texts()` 沿上游连线回溯时**会跟着 `clip` / `model` 连线钻进加载器管线**，  
     于是 KSampler 的正向条件 → CLIPTextEncode → `clip` 连到的 `LoraLoaderLM`，  
     其 `text` 槽位（`<lora:名字:强度>` 自动补全语法）被当成提示词追加进正向；  
     负向同理，还会把**正向提示词整段串进负向**。  
     现改为只沿条件 / 文本连线回溯，不再进 `clip` / `model` 管线。
  2. 带 LoRA 槽位的加载 / 堆叠节点（类名含 `lora`/`lyco`，且输入含 `loras`/`lora_stack`/`lora_name`）  
     的 `text` 槽位一律不当提示词——前端把「加过的 LoRA」都写在这个槽位里，  
     关掉槽位后标签仍留在文本中，正是「没启用的 LoRA 也进提示词」的来源。
  3. 提示词里残留的 `<lora:…>` / `<lyco:…>` 标签统一剥离；  
     若加载器没解析出任何 LoRA（提示词里直接写标签的 tag loader 工作流），  
     标签会回填成 LoRA 列表，信息不丢、提示词也不再带标签。

**正向与负向提示词完全相同（本机实测 3084 张里 916 张，约 30%）**

- **只有正向提示词的工作流**（865 张）：负向条件由 `ConditioningZeroOut` 把正向条件清零而来，  
  解析时却顺着 `conditioning` 连线回到正向的 CLIPTextEncode，把正向文本当成负向读出来。  
  现遇到 `ConditioningZeroOut` 就不再向上回溯——该侧本就没有提示词，负向显示为空  
  （前端空值不渲染该栏），不再复制正向。
- **正负条件同源但跨侧串味**（50 张，ControlNetApplyAdvanced → WeiLin Prompt UI 这类节点）：  
  解析不区分「这一侧」和「对面那一侧」，顺着 `positive` / `negative` 连线互相钻，  
  正向被读成了负向的 `CLIPTextEncode`。现在收集正向时不走 `negative` 连线、收集负向时不走  
  `positive` 连线，并识别节点自带的 `positive` / `negative` 字符串槽位（如 WeiLin Prompt UI），  
  正向恢复成真正的提示词。
- 修复后仍有 1 张正负相同：该工作流的 KSampler 正负**确实接在同一个条件节点上**，属真实情况。
- **收藏夹视图下左栏「库」按钮失灵**：在「全部收藏」视图里点「全部 / 图片 / 视频 / 工作流」  
  只改了筛选条件、网格仍是收藏夹那批数据，看着像按钮没反应——`setLibFilter()` 只处理了  
  「最近使用 / 已标记」两种跨目录视图，漏了收藏夹的 `favMode`。现在从收藏夹视图点「库」各行  
  会先退回目录列表再应用筛选；另外按需求**再点一次已选中的收藏分类（含「全部收藏」）即可取消  
  收藏夹视图**（与顶栏「收藏夹」按钮同一套行为），收藏分类高亮改为跟随 `favMode`，离开即熄灭。
- **「浏览目录 → 选择此目录」不生效**：`dirPicker()` 内部那个「浏览目录树」的函数也叫 `load()`，  
  把全局 `load()` 遮蔽了——`POST /api/root` 成功之后调用到的是弹窗自己的浏览函数  
  （此时弹窗已关闭，等于什么也没做），应用仍按旧 root 渲染，看起来「没把选中的目录设为根目录」。  
  现改名为 `browseTo()`，确认后调用全局 `load("")` 重新加载列表与常用目录。
- **「浏览目录」弹窗高度不合适**：面包屑路径框（`D: › AI_Tools › …`）的 `min-height` 只有 14px 且  
  不随界面字号缩放，字调大后文字几乎贴边，看起来"框太矮"；现改为随 `--fsx` 缩放的 30px 条、  
  内边距同步放宽。同时给该弹窗设固定高度（`min(88vh, 720px×fsx)`），目录树区域自适应撑满剩余空间，  
  底部「取消 / 选择此目录」始终可见；弹窗主体补 `min-height:0`，内容超高时滚动而不是被  
  `.bigBox{overflow:hidden}` 裁掉底部（此前长目录 + 小窗口下按钮会被裁掉）。
- `PARSER_VER` 7 → 9，**升级后首次启动会重建一次提示词索引**（约 3000 张 / 10 秒），属正常现象。

### 验证

- 合成用例 5 组（LoraManager 槽位节点 / tag loader / 普通工作流 / ZeroOut 只有正向 / 正负同源）  
  全部通过，用例留在 `output/test_parse_prompt.py`
- 全量 3084 张出图「修复前 vs 修复后」逐字段对比：1010 张变化，全部落在提示词字段  
  （负向 865 + 正向 145），模型 / 采样器 / 步数 / CFG / Seed / 尺寸 / LoRA 列表零变化；  
  正负相同从 916 张降到 1 张（那张确属同源），无提示词被误清空  
  （5 张正向变空的样本，修复前正向本来就是负向文本、且该节点正向槽位为空）
- 左栏收起：`output/test-side-collapse.js` 20 项断言全部通过  
  （HTML 结构 / CSS 规则 / 点击收起展开 / 标题内按钮隔离 / 键盘 Enter·空格 / 刷新后持久化）
- 收藏夹导航：`output/test-lib-nav.js` 22 项断言全部通过  
  （收藏夹视图退出、分类切换与再点取消、普通目录视图不多余重载、最近使用/已标记回归、  
  高亮跟随 favMode，并自带「旧代码必须复现该 bug」的灵敏度自检）
- 目录选择器：`output/test-dirpick.js` 18 项断言全部通过  
  （弹窗高度/面包屑高度/树区域自适应的 CSS 断言、初始浏览、单击进入子目录、地址栏回车、  
  选择此目录后 POST /api/root + 全局重载、同名遮蔽的灵敏度自检）

---

## V2.4（2026-09-09；信息架构 + 数据口径 + 移动端 + 前端模块化；未打包）

> 本版按《前端改造与功能优化指导文档》阶段二~阶段七实施：统一统计口径、补齐最近使用/已标记/工作流分类、  
> 搜索语法、列表视图字段、移动端抽屉布局，并把单文件前端拆成 `frontend/`。拆分只做移动不改写，  
> 规则顺序与执行顺序与拆分前一致。

### 新功能

**数据口径与导航**

- `/api/stats` 新增 `nav` 统一口径（全部 / 图片 / 视频 / 收藏 / 工作流 / 最近使用 / 已标记 / 标签），  
  左栏新增「库」区块，数量与筛选结果同源；目录普查带 TTL 缓存，删除/还原后自动失效
- 最近使用：`%LOCALAPPDATA%\ComfyMediaViewer\recent.json`，最多 200 条按路径去重；  
  打开大图 / 下载 / 复制提示词 / 打开 ComfyUI / 在资源管理器打开都会记录，左栏可进入视图
- 已标记：`marks.json`，四种状态（待处理 / 待发布 / 待比较 / 待删除）；  
  卡片角标、右键菜单、大图下拉、状态过滤；删除文件时随回收站快照一起保留并在还原时恢复
- 工作流分类：提示词索引新增 `wfc` 字段（PARSER_VER 6→7），前端按「有完整工作流 / 只有提示词 / 无生成参数」筛选

**搜索与筛选**

- 搜索语法：`tag:` `model:` `sampler:` `size:` `fav:` `type:` `after:` `before:` `name:` `wf:`，支持引号值
- 每条语法条件在筛选状态条上各占一个 Chip，可单独删除；未知前缀按普通文本处理；提示词模式同样生效
- `/api/search` 结果补上 `tags` 字段（否则提示词模式下 `tag:` 永远为空）

**列表视图**

- 11 列（缩略图 / 文件名 / 类型 / 尺寸 / 大小 / 修改时间 / 模型 / 采样器 / 收藏 / 标签 / 操作）
  - 吸顶表头 + 固定行高 46px；尺寸/模型/采样器来自提示词索引，未就绪时显示「…」
- 窄屏逐列收起（1280 / 1080 / 900 / 760 / 620 五档），实测 620~1440px 无横向滚动条

**移动端**

- ≤900px：左栏改覆盖式抽屉（把手开合 + 遮罩关闭 + 点导航项自动收起），顶栏只留搜索/视图/批量/更多
- ≤620px：详情面板改底部抽屉、大图操作条横向滚动、触摸目标 ≥38px
- ≤480px：只保留核心操作，低频入口走「⋯ 更多」

### 修复

- **批量栏「导出…」是死按钮**：只有禁用状态、没有任何点击处理（历史遗留）：补上导出对话框，  
  调用 `/api/batch_export` 并记住上次目标目录
- **「全部清除」在「已标记」视图下漏清条件**：此前只重置标记状态就返回，类型/时间/搜索条件残留，现已一次清空
- **跨目录视图下收藏分类下拉误显示**：收藏夹/最近使用/已标记视图里残留的类型=收藏会让 `#favcat` 显示出来，已修正
- **顶部计数与左栏「库」对不上**：`#count` 把「子文件夹聚合卡 / 收起文件夹卡」也算作条目（3175 vs 3174），  
  现改为与左栏同口径（实测 全部 3174 / 视频 26 / 工作流 2901 三处一致）
- **增量校验期间索引被清空**：后台每 30 秒的增量校验会把索引表清空再逐条重建，  
  期间提示词搜索返回 0 条、左栏「工作流」掉到 0；改为校验期间沿用旧索引、建完整体替换  
  （实测 building=true 时 indexed 仍为 3148、搜索仍命中）

**安全 / 健壮性（按第三方代码审查报告整改，见 doc/代码审查整改记录-2026-09-09.md）**

- **416 响应挂死**：越界 Range 只发 `Content-Range` 不发 `Content-Length`，keep-alive 下客户端  
  一直等响应体；补 `Content-Length: 0`（实测 26ms 返回）
- **`/api/file` 可内联渲染任意文件**：非媒体（`.html`/`.svg`/`.txt`…）一律强制  
  `Content-Disposition: attachment`，所有文件响应补 `X-Content-Type-Options: nosniff`
- **删除 `/api/launch` 死端点**：前端零引用，却能对 root 内任意文件调 `os.startfile`
- **`/api/activate` 由 GET 改为 POST**：GET 可被任意网页用 `<img>` 触发骚扰性弹窗
- **`/api/delete` 去重**：同一路径传两次会把已成功删除的文件误报为失败
- **删除失败判定按归一化路径比对**（大小写/斜杠不一致不再误报；撤销删除的回收站匹配同理）
- **LAN 模式**：token 比较改 `secrets.compare_digest`（常量时间）、cookie 补 `HttpOnly`
- **`ensure_index` 并发原子化**：检查与登记线程同锁完成，不会并发起两个索引线程
- **`_pick_port` 竞态消除**：改为按端口段直接 bind（`_make_server`），不再「先探测再绑定」
- **tags.js 标签前缀补 `esc()`**（此前仅靠服务端 `_norm_tag` 兜底）；顺手给一处  
  依赖优先级的表达式加括号

### 重构

- 前端从单文件 `index.html`（约 4300 行）拆成 `frontend/`：7 个 CSS + 12 个 JS，  
  采用经典 `<script src>` 保持原有全局作用域；`server.py` 新增 `page_file()` 与 `/css/ /js/ /assets/` 静态路由  
  （扩展名白名单 + 目录穿越校验）；`ComfyMediaViewer.spec` 改为打包 `frontend` 目录；  
  旧单文件留档 `index.html.bak-presplit-20260909`

### 工程化

- 项目文档集中到 `doc/`：README / 使用说明 / CHANGELOG / 前端改造与功能优化指导文档 / 代码审查报告
- `start_viewer.bat` / `start_dev.bat` 去掉硬编码的他人机器路径，改为  
  `%CMV_PYTHON%` → 项目内/上级便携版 python → `.venv`/`venv` → PATH 顺序探测  
  （.bat 内注释一律 ASCII：cmd 按 ANSI 解析批处理，中文注释会破坏命令解析）
- 新增 `.gitignore`（`__pycache__`/`output`/`*.bak-*`/`.mimosa` 等）；  
  源码根目录的 3 个 `.bak` 移入 `output/backup/`，删除 `__pycache__`

### 验证

- 12 个 JS 逐个 `node --check` 通过；`server.py` AST 解析通过；  
  静态审计（跨文件重复声明 / JS 引用的 #id 是否都存在 / 交互元素是否有绑定）
- Playwright 全量：回归 17 项、库导航 4 项、阶段三 12 项、列表视图 10 项、搜索语法 14 项、  
  移动端 12 项、深度功能 31 项，控制台均无报错；截图与脚本见 `output/playwright/`

---

## V2.3（2026-09-09；合并第三方分支 + BUG 修复；已打包发版）

> **合并说明**：合入第三方分支的 26 项新功能与 6 项修复，采用其**网页内置目录选择器**（新增 `/api/browse`）；同时移除系统原生目录对话框 `/api/pick_dir` 与 `pick_folder`——前端已不再调用，避免两套方案并存留下死代码。本版保留原有的单实例机制与托盘图标。

### 新功能（合并自第三方分支）

**界面**

- 字体大小滑块 85%~150%（118 处字号 + 355 处容器尺寸联动缩放），与卡片大小滑块互不干扰
- 亮色主题 / 跟随系统
- 左侧栏 6→4 区块重排；顶栏瘦身（收藏夹 / 查重 / 回收站 / 统计收进 `⋯ 更多`）

**筛选**

- 标签支持「排除（NOT）」：右键标签即排除，可组合「有 A 且不含 B」
- 时间范围筛选
- 筛选状态条：网格上方显示当前所有筛选条件，每条带 ✕，可一键全部清除
- 统计面板柱状图可点击直接筛选
- 排序新增「体积 小→大」

**卡片与批量**

- 顶栏 `☑ 批量` 入口 + `Shift` 范围连选
- 星标旁 `▾` 可直接收藏到指定分类
- 卡片完整右键菜单；悬停快捷操作（⬇ 下载 / 📂 打开位置，删除故意不放这里）
- 详情参数逐项点击复制
- 查重一键「保留最新 / 保留最大」

**防误操作**

- 删除可撤销：删除后 7 秒内点提示条上的「撤销」即可恢复（单张 / 批量 / 查重删除均支持）

**导航**

- 左栏位置树：根目录独立、逐级缩进、当前项自动滚入视野
- 网格首位「返回上级」卡片
- 展开文件夹时只显示文件夹

**快捷键**

- `/` 聚焦搜索（新增）、`Esc` 清空搜索（新增）、收起详情面板由 `Tab` 改为 `P`（原 `Tab` 会破坏键盘遍历）

### 修复（合并自第三方分支）

- **`/api/stats` 整体崩溃**：sampler 为连线数组时改为沿连线解析真实值，统计面板恢复正常
- **Image Saver 工作流认不出模型**：类名归一化 `_ct_key()` + `modelname` 等别名
- **标签筛选被其他筛选冲掉**：新增 `S.tagView` 基准列表（实测 206→196 张，混入的 10 张归零）
- **取消标签连带清空元数据筛选**：取消标签只退出标签筛选，其他条件保留；顺带修掉自动刷新 / 撤销删除也清筛选的问题
- **元数据筛选只统计前 2000 张、超出静默漏掉**：改读提示词索引，覆盖全量（实测 2386/2386，0.15s）
- **长模型名把筛选标签的 ✕ 挤出可视区**：文字独立层 + 省略号 + title 悬停看全名

### 改进（合并自第三方分支）

- 新增 `/api/browse` 接口（内置目录选择器数据源：列子目录 / 上级 / 盘符，可浏览任意合法目录）；移除 `/api/pick_dir` 接口与原生 `pick_folder` 实现

### 注意

- `PARSER_VER` 由 4 升到 6，**首次启动会重建一次提示词索引**（约 3000 张 / 10 秒），属正常现象
- 已知限制（第三方遗留）：标签筛选暂不支持「或非」混合语义；排序暂不支持按图片尺寸；`/api/delete` 批量上限 500 条；局域网 / 内网访问仍为**预留接口 · 未开通**

### 功能状态：局域网（内网）访问 —— 预留接口 · 未开通

> 移动端 / 窄屏界面尚未适配，局域网访问**暂不对外开通**。底层 `--lan` 开关保留但不建议使用，请通过本机 `127.0.0.1` 访问；待响应式与触控适配完成后再正式开通。

使用说明 §11 已整体改写为「预留接口 · 未开通」，§一 `--lan` 参数说明与 V2.0 版本概述同步加注；README 已知限制与版本表同步标注；本文件顶部保留功能状态注记。

### 新功能（本版新增）

- **常用目录：多个同名 `output` 终于能区分**（装了多个 ComfyUI 整合包时每个包下都有 `output`，此前只能盲选）：原生 `<select>` 在未展开时 hover 不显示 `title`，无法用来提示地址，故将常用目录改为**自定义下拉 listbox**
  - **鼠标移到按钮或任一菜单项上即显示完整路径**（`title` 属性）；菜单项内也直接以小字列出完整路径，不用悬停也能看全
  - **同名目录自动附加父目录名后缀**：逐项上溯、取「刚好能区分自己」的最小深度——如 `output · ComfyUI-aki-v3`、`output · 秋叶整合包\ComfyUI`，一眼可辨
  - 当前项以蓝色竖条标记；支持 `↑`/`↓`/`Home`/`End` 移动、`Enter`/`空格` 选中、`Esc` 关闭，补齐原生 select 的键盘无障碍能力
  - 浮层贴按钮下沿，超出视口自动上翻并做边界 clamp；页面滚动或窗口缩放时自动关闭

### BUG 修复（本版新增）

- **「在资源管理器中打开」弹到后台**：本程序以无控制台方式运行，属后台进程，由它启动的 `explorer` 受 Windows 前台锁限制，只会在任务栏闪烁而不弹出。现新增窗口置前机制：启动前快照可见顶层窗口 → 启动后轮询定位新出现的 `CabinetWClass` 窗口（explorer 复用已有窗口时按目录名兜底）→ 用「合成 Alt 键」解除前台锁并 `SetForegroundWindow`，失败再 `AttachThreadInput` 兜底。同一机制也用于「用默认程序打开」(`/api/launch`) 与托盘「打开数据目录」；置前在后台线程完成，接口立即返回不阻塞
- 回归脚本 `mv_reveal_test.py`（`--reuse` 测已开目录场景）

### 验证

- `server.py` `py_compile` 通过；`index.html` 内联 JS 经 `node --check` 通过
- 无控制台进程模拟（`CREATE_NO_WINDOW` 启动 server）+ `POST /api/open` 实测：浏览器在前台时点击后资源管理器窗口被带到最前（前台为 `CabinetWClass` 且标题为目录名）；`--reuse` 场景（目录已开）同样通过
- **常用目录下拉多视口实测**（`mv_rootsel_test.py`）：模拟 4 个整合包各含同名 `output`（含「父目录也叫 ComfyUI」、需上溯 2 段才能区分的冲突场景），实测按钮与菜单项 `title` 均为完整路径、4 个后缀互不相同（`ComfyUI-aki-v3` / `ComfyUI-aki-v3.1` / `秋叶整合包\ComfyUI` / `pkgs\ComfyUI`）；720p / 900p / 1080p / 2K / 4K × 字体 100% / 150% 共 10 组，菜单均无溢出；键盘 `↓` 打开、`↓↓` 移动高亮至第 3 项、`Esc` 关闭、点击第 2 项成功切换目录——全部通过
- **隔离环境端到端**（临时 `LOCALAPPDATA` + 临时根目录 + 独立端口 8801）：
  - 回收站快照/还原：收藏（默认分类）+ 标签（测试/人像）→ 删除后 `favorites.json` / `tags.json` 清空、`trash/index.json` 条目含 `fav:"默认"` 与 `tags:["测试/人像"]` → 还原后文件回原目录，收藏与标签**均按快照恢复**
  - `/api/fav_view` 分类契约：`cat=""` → [b, a]、`cat=默认` → [a]、`cat=风景` → [b]，证明切换分类重拉可拿到正确数据
  - 提示词搜索接口正常返回（测试图为无元数据纯图，0 命中属预期）

---

## V2.2（2026-09-08）

> 实用性功能更新：单实例机制 + 托盘图标（已打包发布为 `ComfyMediaViewer V2.2.exe`）。

### 新功能

- **单实例机制**：启动时探测 `args.port` 起的端口段，若发现已是本程序实例（凭 `Server: MediaViewer/x.x` 响应头识别，其他程序占用端口不会误判），则调用其 `/api/activate` 接口唤起该实例的浏览器窗口，新进程随即退出——重复双击 exe 不再多开后台进程。LAN 预留模式不参与单实例合并
- **托盘图标**（pystray）：程序常驻状态可见化。左键/双击图标=打开浏览器；右键菜单=打开浏览器 / 打开数据目录（%LOCALAPPDATA%\ComfyMediaViewer）/ 退出（干净关闭服务）。pystray 缺失或图标资源缺失时静默降级，不影响服务本身。解决 `console=False` 形态下关掉网页后后台完全隐形、无退出途径的问题

### 改进

- 顶栏徽标 "CV" 改为 "CF"（ComfyUI 缩写），避免与 "MediaViewer" 语义重复

## V2.1.2（2026-09-08）

> V2.1.1 的**第二轮全量审计整改**（共 11 项：代码 5 + 文档 6），已打包发布为 `ComfyMediaViewer V2.1.2.exe`。

### BUG 修复

- **收藏夹视图内切换分类无效**：`loadFavView()` 只在**进入**收藏视图时按所选分类拉一次并存进 `S.items`；之后顶栏分类下拉（`#favcat.onchange`）与左栏分类点击都只改下拉值再调 `applyFilter()`，而其 `favMode` 分支既不按新分类过滤也不重新请求服务端，导致切分类后界面停在旧数据。现两个入口在收藏视图内均改为调用 `loadFavView()` 重新拉取该分类
- **查重对话框删除走逐条请求 + 吞错假删**：`delPaths` / `dDelAll` 逐个发 `/api/delete {path}` 并用 `catch(e){}` 吞掉异常，随后 `purgePaths(paths)` 无条件把**含失败的**路径全部移出界面（文件还在磁盘上却显示已删）。现改为 `{paths:[...]}` 单请求批量，按服务端返回的 `failed` 保留失败项（失败项恢复为保留位以便重试），失败数并入 toast 提示
- **`search_index` 的 `playable` 硬编码 `True`**：与 `tags_filter` / `fav_view` / `api_list` 三处的 `type=="image" or ext in PLAYABLE_VIDEO` 口径不一致（当前索引只含图片故无实害）；现改为同一计算式，并引入 `_ext` / `_typ` 局部变量（避开与循环内关键词变量 `t` 同名冲突）
- **`#navR` / `#filmTgl` 右偏移硬编码**：详情面板实际宽度受 `max-width:44vw` 约束（即 `min(312px,44vw)`），但两处锚定写死 `calc(312px + …)`，仅 `#lbFilm` 用了 `min()` 写法。窄窗口（约 <709px）下会与面板错位；现统一为 `calc(min(312px,44vw) + …)`

### 改进

- **回收站还原不再丢失收藏与标签**：`/api/trash_restore` 里原本留有一段误导性死代码 `with FAV_LOCK: pass`（注释写着"还原后重新挂回收藏"却什么都没做），而删除时 `/api/delete` 会把该文件的收藏与标签记录一并清空 —— 意味着**移入回收站再还原，该图的收藏分类与标签会永久丢失**。现删除时把 `favcat` / `tags` 快照写入回收站条目（`trash/index.json` 新增 `fav` / `tags` 字段，仍是一次批量读写），新增 `_restore_meta()`，在还原成功后按快照把收藏与标签写回**实际还原路径**（重名改名时写到新路径）

### 文档订正（6 处）

- 使用说明 §13 列出的 `roots.json` **并不存在** —— 常用目录列表实际存于 `settings.json` 的 `roots` 字段
- 使用说明 §11 的局域网链接参数写作 `?t=`，实际为 `?token=`（本版该节已整体改写，见下）
- README「出图后约 **90 秒**内可搜到新图」应为 **30 秒**（`REINDEX_INTERVAL = 30`）
- README 功能列表仍写删除进「**系统回收站**」，V2.0 起已改为**应用内回收站**
- README「未做鉴权」与已实现的局域网令牌鉴权相矛盾，措辞更新
- README 引用了不存在的 `docs/screenshot.png`，已移除该破损图片链接

### 功能状态：局域网（内网）访问 —— 预留接口 · 未开通

> 移动端 / 窄屏界面尚未适配，局域网访问**暂不对外开通**。底层 `--lan` 开关保留但不建议使用，请通过本机 `127.0.0.1` 访问；待响应式与触控适配完成后再正式开通。

使用说明 §11 已整体改写为「预留接口 · 未开通」，§一 `--lan` 参数说明与 V2.0 版本概述同步加注；README 已知限制与版本表同步标注；本文件顶部保留功能状态注记。

### 验证

- `server.py` `py_compile` 通过；`index.html` 内联 JS 经 `node --check` 通过
- **隔离环境端到端**（临时 `LOCALAPPDATA` + 临时根目录 + 独立端口 8801）：
  - 回收站快照/还原：收藏（默认分类）+ 标签（测试/人像）→ 删除后 `favorites.json` / `tags.json` 清空、`trash/index.json` 条目含 `fav:"默认"` 与 `tags:["测试/人像"]` → 还原后文件回原目录，收藏与标签**均按快照恢复**
  - `/api/fav_view` 分类契约：`cat=""` → [b, a]、`cat=默认` → [a]、`cat=风景` → [b]，证明切换分类重拉可拿到正确数据
  - 提示词搜索接口正常返回（测试图为无元数据纯图，0 命中属预期）

---

## V2.1.1（2026-09-08）

> V2.1 发布后的全量审计整改，共修复 17 处（前端 10 + 后端 7），已打包发布为 `ComfyMediaViewer V2.1.1.exe`。

### BUG 修复

- **视频控制条整体失效**：`bindVidBar()` 定义了却从未被调用（`openLb` 视频分支漏调），导致倍速 / 循环 / 逐帧 / 静音按钮全部无响应，`,` `.` `L` `M` 快捷键（走按钮 `.click()`）一并失效；现打开视频即绑定。顺带在 `closeLb` 里 `pause()` + 断开 `src`，避免关闭大图后视频后台继续解码
- **`/api/thumb` 越权读取**：该接口不经 `inside_root` 校验，任意本机图片路径都能被生成缩略图读出（`/api/file`、`/api/meta` 均有校验）；现越权路径一律 403
- **搜索结果把视频当图片**：搜索索引返回 `type` 恒为 `image`，视频在搜索结果里按图片渲染、缩略图 404 回退原图显示破图；现按扩展名判定 `type`
- **写入失败静默吞异常**：`save_favs` / `save_tags` / `save_settings` / `save_trash` 的 `except OSError: pass`，磁盘满或权限不足时用户以为已保存；现记录日志并返回成败，回收站索引写失败时明确报错并打印文件去向
- **`esc()` 转义缺失（回归）**：只转义 `& < "`，缺 `>` 与 `'`（V1.3.1 修过，V2.0 合入第三方代码时丢失）；现补齐，视频不可播放提示里的扩展名也改为转义后插入
- **收藏夹视图取消收藏后卡片不消失**：`applyFilter` 的 `favMode` 分支只按文件名过滤、不看 `it.fav`；现即时移除
- **灯箱改标签不回写网格卡片**：`syncCardTags` 依赖从未赋值的 `S.grid`，恒为空操作；现改用卡片元素引用，网格重渲染后按路径回查
- **批量删除 N 次往返**：`bDel` 循环发单条 `{path}`，未用服务端 `{paths:[...]}` 批量端点；现改为单请求
- **删除文案与实际行为不符**：确认框仍写「系统回收站」，现改为「应用内回收站（保留 30 天），可在顶栏『回收站』中还原」
- **删除后 `S.idx` 未复位 / AI 建议标签串台**：删除后复位索引；标签建议的 300ms 轮询增加索引 + 路径双重校验，快速翻图时不再把上一张的建议追加到当前图

### 验证

headless Edge + CDP 逐项验证（6/6 PASS）：视频控制条 `.on` 且循环/静音/倍速/逐帧/关闭暂停全部生效；`esc("a>b'c<d\"e&f")` → `a&gt;b&#39;c&lt;d&quot;e&amp;f`；收藏夹取消收藏后视图由 1 → 0；灯箱加标签后卡片生成 `.crdtags`；`/api/thumb` 根目录内 200、`C://Windows//...` 403；批量删除单请求返回 `deleted` / `failed`

---

## V2.1（2026-09-08）

> 本版聚焦大图模式底部预览栏（胶片条）的体验重构与收藏分类修复。验证方式升级：UI 自适应类改动一律以 CDP 多视口（720p/900p/1080p/2K/4K）实测为准，不再依据截图分辨率。

### 功能改进

- **预览栏尺寸全面自适应**：栏高由写死 92px 改为 `clamp(60px, 11vh, 140px)` 随窗口高度缩放，缩略格由写死 66×66px 改为跟随栏高自动缩放（1:1），任何分辨率/DPI 下图片都能铺满预览栏（实测填充率 90%~94%，上下仅 4px 呼吸边）
- **预览栏不再延伸到详情面板下方**：详情面板展开时预览栏右缘精确截止到面板左缘（宽度与面板 `min(312px, 44vw)` 对齐），收起面板自动恢复全宽，带 0.2s 过渡跟随面板滑动动画
- **当前预览图居中显示在大图正下方**：高亮缩略图自动水平滚动到预览栏正中（与大图中轴对齐，实测偏移 ≤0.2px）；切换图片、收起/展开面板后自动重新居中；首尾两张图通过隐形占位符也能真正居中（此前首/末图因无可滚空间永远偏在边上）
- **预览栏收起/展开开关**（V2.0 当日 hotfix 补录）：舞台右下角 ▾/▴ 胶囊按钮或 `F` 键收起/展开预览栏，状态记忆（localStorage）；纵向滚轮可横向滚动预览栏，滚动条隐藏不再遮挡缩略图

### BUG 修复

- **零收藏时「新建分类」无反应**：分类下拉在无任何分类时只有「＋ 新建分类…」一个选项，会被自动选中，再次点选不触发 change 事件导致弹窗失灵；现空列表时兜底补「默认」选项，保证「新建分类」永远可触发（大图打开时的兜底选中值同步由「新建分类」改为「默认」）

---

## V2.0（2026-09-08）

> 版本号由用户指定。本版将第三方改进版源码（基于 V1.2 早期分叉的大改版）合入主线，并在其上重新落实 V1.3.1 的全部修复。

### 功能新增（合入第三方版，共 10 大类）

- **一键回传 ComfyUI**：`/api/send` 把图片内嵌 prompt 直接 POST 到 ComfyUI (127.0.0.1:8188) 重新生成；`/api/open_in_comfy` 自动启动带 CDP 调试端口的独立 Edge（9333），把工作流注入 ComfyUI 画布（只装载不执行）
- **工作流导出**：`/api/export` 按模板合成可读的工作流 JSON（提示词/模型/采样器/LoRA，A1111 采样器名自动映射）
- **标签系统**：层级标签（"/" 分隔）、多标签 AND 筛选、批量贴标签、重命名/删除、大图 chip 编辑、卡片 hover 显示
- **应用内回收站**：删除改为移入 `%LOCALAPPDATA%\ComfyMediaViewer\trash`（+index.json），30 天自动清理，支持还原/彻底删除/清空，替代系统回收站
- **重复图检测**：dhash 64 位感知哈希，汉明距离 ≤6 分组，按组勾选保留项一键清理
- **多根目录管理**：常用目录列表、跨目录收藏视图、启动时自动清理悬空收藏/标签
- **出图统计**：基于索引的模型/采样器/尺寸/每日产出统计面板
- **LAN 局域网模式**：`--lan` 监听 0.0.0.0 + URL token 鉴权（302 种 cookie）+ Host 校验防 DNS 重绑定
- **自动刷新**：`/api/dirinfo` 目录指纹轮询，出图后网格自动出现新文件（可开关）
- **其他**：缩略图 GC（512MB/30 天上限）；索引刷新 90s→30s、JPEG/WebP 纳入搜索索引；WebP 元数据抹除；批量导出（复制到目标文件夹）；视频系统播放器打开；EXIF 方向自动转正；全新 UI（顶栏 + 左侧边栏 + 侧边详情面板 + 批量模式 + 并排对比）

### 修复回填（第三方版基于 V1.2 分叉，缺失的 V1.3.1 修复已重新落实）

- **CSRF 防护**：`_same_origin` 跨站校验 + 全部写数据端点强制 `application/json`（覆盖 /api/root、/api/delete、/api/tags、/api/trash\_*、/api/send 等全部 11 个端点）——第三方版原本只剩 Host 校验
- **批量删除**：`/api/delete` 恢复 `{paths:[...]}` 单请求批量（上限 500），收藏/标签记录整个批次一次读+写——第三方版回退成逐文件请求、逐文件全量 IO
- **索引落盘写放大**：增量校验无变更不落盘（此前每 300 条无条件全量写约 19MB）
- **下载失败不再刷白页面**：改回 fetch+blob + toast（第三方版用 location.href）
- **盘符根"返回上级"边界修复**
- **删除确认弹窗 Enter 300ms 保护窗**
- **删除文案统一**：确认框"系统回收站"→"应用内回收站"（与实际行为一致）
- **UI 三处修复**（前轮已改）：切搜索模式图片外围框闪烁（data-src 懒加载回归→直接 src+原生 lazy）、侧栏误触收起后无法用 Tab 恢复（补 Tab 绑定+把手加宽）、窄窗口大图顶栏按钮被挤出视口
- **大图层遮挡修复（当日 hotfix）**：`#lb`/`#cmp` z-index 100/150 → 350——原层级低于首页工具栏(200)与左栏把手(300)，导致大图打开时顶栏删除/所在文件夹/下载等按钮整行被盖住、左栏折叠把手悬浮在大图左缘

### 已知差异（有意保留的第三方行为）

- 删除进应用内回收站（不再走系统回收站 SHFileOperation）；跨盘移动大文件为复制+删除
- `/api/launch` 用系统默认程序打开文件（root 内可执行文件会被执行，本机自用场景可接受）

---

## V1.3.1（2026-09-07）

### BUG 修复（外部代码审计整改，共 12 项）

**性能 / 写放大**

- 索引增量重建在**无任何文件变更时不再落盘**——此前每 90 秒空转也会全量写约 19MB 的 `prompt_index.json`（约 290MB/轮写放大）；现在只有新增/改动/删除时才写
- `--root` 显式指定目录时**跳过全盘探测**——此前默认值在参数解析前就求值，指定了目录也白跑约 4 秒全盘扫描（实测 3.9s → 1ms）
- 文件夹卡片计数由"每个子目录各做一次全树遍历"改为**单次遍历统一聚合**（50 个子目录 = 50 次全目录遍历 → 1 次）
- 批量删除时收藏记录由**逐文件全量读+写**改为整个批次一次读+写（500 个文件 = 500 次全量 IO → 1 次）
- 启动时清理进程被强杀后残留的 `.tmp` 临时文件（此前会持续累积，已发现 14.2MB 残留）
- 搜索输入加 200ms 防抖——提示词模式此前每敲一个字符就全量遍历一次 19MB 索引

**正确性**

- 带透明通道的 PNG（RGBA/LA/调色板透明）缩略图生成失败返回 404 回退原图——JPEG 不支持透明通道，现先铺白底合成 RGB 再缩放
- 切换目录导致索引线程提前退出时 `building` 标志未复位，界面短暂卡"索引中"
- 文件夹卡片数字口径统一：无论是否勾选"含子文件夹"，均显示**递归媒体总数**（此前两种模式数字对不上）
- 根目录为盘符根（如 `C://`）时"返回上级"按钮失效

**安全 / 体验**

- 新增 **CSRF 防护**：跨站请求（带 Origin 头且与 Host 不符）一律 403 拒绝；写数据接口强制 `Content-Type: application/json`，杜绝恶意网页借 text/plain 简单请求跨站删除文件
- 下载失败不再把整个页面刷成错误 JSON（改 fetch + blob，失败只弹 toast）
- 删除确认弹窗的 Enter 键加 300ms 保护窗——按 Delete 弹窗后连按 Enter 不会立即误删

---

## V1.3（2026-09-07）

### 功能新增

- **大图滚轮缩放**：悬停图片滚动滚轮，以鼠标位置为中心放大/缩小（1x~8x），看细节不用再来回切窗口
- **拖拽平移**：放大后按住左键拖动查看任意角落（鼠标变抓手），缩放与位移切换图片时自动复位
- **双击复位**：双击图片一键回到原始大小；缩小回 1x 时自动居中

---

## V1.2（2026-09-07）

### 功能新增

- **提示词索引自动增量刷新**：每 90 秒节流后台重建（mtime+size 校验复用未变条目），出图后无需重启即可搜到新图
- **JPEG 生成参数解析**：读取 EXIF UserComment（0x9286）里 ComfyUI 写入的 prompt JSON，大图页详情与提示词搜索均支持 JPEG
- **ComfyUI 目录自动探测增强**：从各盘符向下深度 4 层剪枝扫描（跳过 Windows / Program Files 等系统目录），各盘并行（约 5 秒）；并记住上次使用的目录（`settings.json`），探测失败自动回退，无需每次手动 --root

### BUG 修复

- 大图模式左右翻页（← → 键与两侧按钮）会翻进"文件夹占位卡"（返回上级/文件夹/收拢卡）显示空白——翻页现自动跳过非媒体卡片
- `/api/meta` 对非 PNG 文件直接传空元数据，导致 JPEG 解析链路完全不生效
- 批量删除由前端逐文件 POST 改为单请求（一次 `paths[]`，上限 500），几百张时大幅提速
- 移除 `newCatPrompt()` 死代码

---

## V1.1（2026-09-07）

### 功能新增

- **首页右键彩蛋：批量选择 + 批量删除**——网格空白处右键开启，单击勾选/取消、全选当前视图、批量移入系统回收站（可还原），Esc 退出，切换目录自动退出
- 新增 `README.md`（功能/运行/打包/数据备份/已知限制/版本表）与 MIT `LICENSE`

### BUG 修复

- 大图模式"下一张"按钮被右侧详情侧栏遮挡不可见（`right` 定位改为跟随侧栏实际宽度）
- 文件名 HTML 注入隐患：`esc()` 补 `>` 转义，卡片标题与名称插值全部转义（Windows 文件名允许 `& < >`）
- 右键彩蛋菜单弹出后被同一事件冒泡触发的关闭监听器立即移除（`stopPropagation` 修复）
- `make_icon.py` 硬编码作者机器绝对路径 → 改为相对脚本目录，任何机器可跑
- `server.py` 文档头虚构"一键回传工作流到 ComfyUI"功能描述 → 改为真实功能清单（该功能在早期版本有意砍掉）

---

## V1.0（2026-09-07，首个公开版）

### 功能新增

- **目录浏览**：自动探测 ComfyUI\output、含子文件夹递归（默认勾选）、子文件夹收拢为单卡片、面包屑导航、大目录分页渲染
- **生成参数**：PNG 元数据解析——模型、LoRA 列表（仅统计实际启用的槽位，支持 LoraManager active 过滤与 rgthree Power Lora Loader）、采样器、步数、CFG、Seed（沿连线递归解析真实种子值）、正/负提示词，一键复制
- **收藏分类**：星标收藏 + 自定义分类（可视化输入弹窗替代浏览器 prompt）、右键可视化分类菜单、只看收藏视图、按分类筛选
- **提示词搜索**：后台线程建索引、磁盘缓存（`prompt_index.json`，解析器版本号 PARSER_VER 失效重建）、搜索时显示命中片段、文件夹名一并匹配
- **下载抹元数据**：PNG（tEXt/zTXt/iTXt/eXIf/tIME）/ JPG（APP1/APP13/COM）字节级剥离，像素不变
- **删除**：单张删除移入系统回收站（大图页 `Delete` 键同样触发），收藏记录与搜索索引自动同步清理
- **其他**：视频预览（mp4/webm）、缩略图磁盘缓存、原生目录选择对话框、卡片格式角标（PNG/JPG/MP4）、程序图标内嵌、单 exe 免安装（数据存 `%LOCALAPPDATA%\ComfyMediaViewer`）

### 开发期修复（发布前迭代，一并记录备查）

- 大目录只显示几十张图
- "所在文件夹"按钮报错
- LoRA 把加载器内未启用的槽位全部计入（17→11 精确）
- Seed 显示"153,0"（KSampler seed 为连线引用未解析上游）
- 大图页收藏后首页卡片星标不同步（WeakMap 反查更新）
- 新建分类弹窗取消后无法再次打开（下拉值残留 `__new__`）
- 勾选"含子文件夹"后文件夹卡片反而消失（递归模式始终显示，计数为递归媒体数）
- 收藏/取消收藏时整行布局跳动（按钮固定最小宽度）
- G 盘回收站首次初始化返回假错误（改为以文件是否消失为最终判定）
- 子文件夹展示三轮迭代：递归隐藏 → 单卡片收拢 → 默认勾选递归
