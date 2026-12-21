/* ComfyMediaViewer · js/extras.js（2026-09-09 从 index.html 拆出，加载顺序与原文一致） */
"use strict";
/* ---------------- 跨目录收藏夹视图 ---------------- */
let favMode=false;
async function loadFavView(){
  /* E6-4：这是**权威视图加载**（它整片重写 S.items / S.dirs / favMode / 面包屑）
     ⇒ 开头 ++viewGen，既作废在途的目录加载、也作废在途的另一次收藏夹加载。
     不加这一句的实际后果：用户在「切目录」后立刻点收藏夹，慢的 /api/fav_view
     后到 ⇒ 刚切到的目录被收藏夹列表盖掉，而面包屑与路径框仍显示目录态
     （界面自相矛盾，看起来像「点了没反应」或「目录里显示了别的图」）。 */
  cancelPromptSearch();
  const tok=++viewGen;
  const cat=S.filters.favcat||"*";       // H2（2026-10-07）：状态来自 S.filters（原 `#favcat` 已删）
  const j=await api("/api/fav_view?cat="+encodeURIComponent(cat==="*"?"":cat))
    .catch(e=>({error:e.message}));
  if(tok!==viewGen) return;                  // 期间已切到别的视图 ⇒ 本次结果作废
  if(j.error){ toast(j.error,"err"); return; }
  favMode=true; libMode=""; S.metaMap=null; resetMetaFilters();
  $("#wfClass").style.display="none"; $("#markState").style.display="none";
  if(tagFilterActive || TAG_FILTER.length || TAG_EXCLUDE.length){   // 收藏夹视图与标签筛选不叠加
    TAG_FILTER=[]; TAG_EXCLUDE=[]; tagFilterActive=false; S.tagView=null;
    renderTagNav();
  }
  S.dirs=[];
  S.items=j.items.map(it=>{                    // 卡片下沿显示相对根目录的路径
    const rel=(S.root && it.path.startsWith(S.root))
      ? it.path.slice(S.root.length).replace(/^[\\/]/,"") : it.path;
    it.snipIcon="dir";            /* V4 批次 4：来源前缀交给图标，snippet 只留纯文本 */
    it.snippet=rel;
    return it;
  });
  if(batchOn) setBatch(false);
  applyFilter();
  mkCrumbs($("#crumbs"),                                 // 收藏夹模式：自定义面包屑（V37 统一构造）
    [{label:"收藏夹"+(cat!=="*"?" · "+cat:"")}],
    {back:{label:"返回目录",onclick:()=>load(S.path||"")}});
  toast(`收藏夹：${S.items.length} 项（切换右上分类可过滤）`,"ok");
}
/* 收藏夹入口已并入左栏「收藏」分区（全部收藏 + 分类），此处不再重复绑定 */

/* ---------------- 重复图片检测 ---------------- */
$("#btnDupes").onclick=()=>{
  /* foot:true ⇒ 底部常驻栏。「删除全部组的未勾选项」与统计文本原先是操作行最后两项，
     内容一长就随 .bbd 滚出视口 —— 用户正滚在组列表中间时，想全局删除只能先滚回顶部。
     底栏只把这两个入口摘出来；筛选（含子文件夹 / 扫描范围）与保留策略仍留在顶部操作行，
     它们本来就只在扫描时需要。 */
  let expiryTimer;
  const dlg=bigDialog("重复图片检测",{foot:true,onClose:()=>clearTimeout(expiryTimer)});
  /* 2026-11-15：扫描范围改成可选。此前后端把预算写死 3000 张，而这个库有 1.2 万张 ——
     「没有重复图」其实是「前 3000 张里没有」。全库模式靠后端 8 线程 + 哈希缓存支撑，
     首次约一两分钟、之后只对新图重算。选择记进偏好，免得每次都要重选。 */
  let _scope="3000";
  try{ _scope=localStorage.getItem("mv.dupeScope")||"3000"; }catch(_){}
  if(_scope!=="0") _scope="3000";
  dlg.body.innerHTML=
    '<div style="display:flex;gap:10px;align-items:center;margin-bottom:12px;flex-wrap:wrap">'
    +'<label style="display:flex;gap:4px;align-items:center;font-size:calc(12px*var(--fsx));color:var(--tx2)">'
    +'<input type="checkbox" id="dRec" style="width:auto"'+($("#rec").checked?" checked":"")+'>含子文件夹</label>'
    +'<label style="display:flex;gap:4px;align-items:center;font-size:calc(12px*var(--fsx));color:var(--tx2)">'
    +'扫描范围<select id="dScope" style="width:auto">'
    +'<option value="3000"'+( _scope==="3000"?" selected":"")+'>前 3000 张（快）</option>'
    +'<option value="0"'+( _scope==="0"?" selected":"")+'>全库（首次扫描较慢）</option>'
    +'</select></label>'
    +'<button class="primary" id="dGo">开始扫描</button>'
    +'<button id="dKeepNew" data-tip="每组完全重复图只保留最新的一张">保留最新</button>'
    +'<button id="dKeepBig" data-tip="每组完全重复图只保留最大的一张">保留最大</button></div>'
    +'<div id="dBody"><div style="color:var(--tx2)">完全重复的文件默认保留最新一张，'
    +'相似图片默认全部保留。点缩略图可调整保留项。查重清理仅移入应用内回收站。</div></div>';
  /* 底栏：左说明 + 右危险操作。按钮文案与禁用态由 paintDel() 按当前待删数实时改写 ——
     原来固定写「删除全部组的未勾选项」，要删几张得等确认弹窗才知道。 */
  dlg.foot.innerHTML='<span class="bfs" id="dStat"></span>'
    +'<button class="danger-solid bfx" id="dDelAll" hidden disabled></button>';
  const body=dlg.body.querySelector("#dBody");
  const stat=dlg.foot.querySelector("#dStat"), delBtn=dlg.foot.querySelector("#dDelAll");
  let groups=[], scanId="", scanRoot="", scanPath="", busy=false, expires=0;
  const go=dlg.body.querySelector("#dGo");
  const current=()=>scanId && !busy && Date.now()<expires && S.root===scanRoot
    && (S.path||S.root)===scanPath && dlg.mask.isConnected;
  const usable=g=>!g.stale && g.group_id && g.items.every(it=>it.item_id);
  const missingKeeper=g=>g.exact && !g.items.some(it=>it.keep);
  /* 相似组只能逐组确认，底栏计数只统计仍可提交的完全重复组。 */
  const pendingN=()=>{
    let n=0;
    for(const g of groups) if(g.exact && usable(g)) for(const it of g.items) if(!it.keep) n++;
    return n;
  };
  const paintDel=()=>{
    const n=pendingN(), nearN=groups.length-groups.filter(g=>g.exact).length;
    delBtn.hidden=!groups.length;
    delBtn.disabled=!current() || !n || groups.some(g=>usable(g) && missingKeeper(g));
    /* 全是近似组时不能只写「没有可删除的项」—— 那看起来像「没什么可删」，
       实际是「有组但必须逐组确认」。两种情况分开说。 */
    delBtn.textContent=n ? `删除 ${n} 张未勾选`
      : (nearN ? `${nearN} 组「相似」需逐组确认` : "没有可删除的项");
  };
  const render=()=>{
    if(!groups.length){ body.innerHTML='<div style="color:var(--tx2)">没有发现相似图片</div>'; paintDel(); return; }
    body.innerHTML="";
    for(const g of groups){
      const gd=document.createElement("div"); gd.className="dupGroup";
      const hd=document.createElement("div");
      hd.style.cssText="display:flex;align-items:center;gap:8px;margin-bottom:8px";
      const near = !g.exact;
      const tag = near
        ? `<span style="font-size:calc(11px*var(--fsx));color:var(--warn-tx);background:var(--warn-bg);`
          +`border:1px solid var(--warn-bd);border-radius:calc(4px*var(--fsx));padding:1px 6px">相似`
          +`（${g.maxdist>0?`感知哈希差异 ${g.maxdist}/64`:"文件内容有差异"}）</span>`
        : `<span style="font-size:calc(11px*var(--fsx));color:var(--tx2)">完全重复</span>`;
      hd.innerHTML=`<b style="font-size:calc(12px*var(--fsx))">${g.items.length} 张相似</b>`+tag
        +`<button class="dDel danger-solid" style="margin-left:auto;font-size:calc(12px*var(--fsx));padding:3px 10px">删除未勾选</button>`;
      gd.appendChild(hd);
      const groupDelete=hd.querySelector(".dDel");
      const paintGroupDelete=()=>{
        groupDelete.disabled=!current() || !usable(g) || missingKeeper(g) || g.items.every(it=>it.keep);
        groupDelete.textContent=(!current() || !usable(g)) ? "请重新扫描" :
          missingKeeper(g) ? "至少保留一张" : "删除未勾选";
      };
      paintGroupDelete();
      const imgs=document.createElement("div"); imgs.className="dupImgs";
      for(const it of g.items){
        const d=document.createElement("div"); d.className="dupItem"+(it.keep?" keep":"");
        const preview=thumbURL(it)+(scanId?"&dupe="+encodeURIComponent(scanId):"");
        d.innerHTML=`<img src="${preview}" `
          +`onerror="this.onerror=null;this.style.visibility='hidden';this.style.background='var(--sunken)'">`
          +`<div class="dn" data-tip="${esc(it.name)}">${esc(it.name)}</div>`
          +`<div class="dc">${it.keep?ico("check")+" 保留":"点击保留"}</div>`;
        /* 点缩略图只翻转 keep，不走 render（重建 DOM 会让缩略图重新加载）；
           但底栏的待删数必须跟着变，否则「删 N 张」会停在点击前的数字。 */
        d.inert=!current() || !usable(g);
        d.onclick=()=>{ it.keep=!it.keep; d.classList.toggle("keep",it.keep);
          const dc=d.querySelector(".dc");
          if(dc) dc.innerHTML=it.keep ? ico("check")+" 保留" : "点击保留";
          paintGroupDelete(); paintDel(); };
        imgs.appendChild(d);
      }
      gd.appendChild(imgs);
      groupDelete.onclick=()=>confirmGroups([g], !g.exact);
      body.appendChild(gd);
    }
    paintDel();
  };
  const selection=use=>use.map(g=>({group_id:g.group_id,
    keep:g.items.filter(it=>it.keep).map(it=>it.item_id),
    remove:g.items.filter(it=>!it.keep).map(it=>it.item_id)}));
  const confirmGroups=(use,similar)=>{
    if(!current() || use.some(g=>!usable(g) || missingKeeper(g))){
      toast("查重结果已失效或没有保留项，请检查并重新扫描","err"); return;
    }
    const id=scanId, selected=selection(use);
    const n=selected.reduce((sum,g)=>sum+g.remove.length,0);
    if(!n) return;
    if(n>DELETE_MAX_PATHS){ toast("超过单次删除上限，请分组清理","err"); return; }
    const text=similar ? "这些文件仅相似，内容不同。请逐张核对。"
      : `仅处理 ${use.length} 组完全重复图，跳过相似组。`;
    confirmDialog(similar?"确认清理相似图片":"确认清理完全重复图",
      text+`将把未勾选的 ${n} 张移入应用内回收站，即使首选项为系统回收站。`,()=>{
        if(!current() || id!==scanId || JSON.stringify(selected)!==JSON.stringify(selection(use))){
          toast("查重选择已变化，请重新扫描","err"); return;
        }
        const reqId = (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function")
          ? crypto.randomUUID()
          : (Date.now().toString(16) + "-" + Math.random().toString(16).slice(2) + "-" + Math.random().toString(16).slice(2));
        delPaths({scan_id:id, request_id:reqId,
          kind:similar?"reviewed_similar":"exact",groups:selected});
      });
  };
  const delPaths=async request=>{
    if(!current()) return;
    busy=true; go.disabled=true; body.inert=true; paintDel();
    body.querySelectorAll(".dDel").forEach(button=>{ button.disabled=true; });
    stat.textContent="正在逐组核实文件并移入应用内回收站…";
    try{
      const j=await api("/api/dupes/delete",{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify(request)});
      if(!j.ok || !Array.isArray(j.deleted_paths)) throw new Error("未收到完整清理回执");
      const dead=j.deleted_paths, removed=new Set(dead.map(normPath));
      const submitted=new Set(request.groups.map(g=>g.group_id));
      // 同一路径可能是相似组的代表，也出现在完全重复组中。组成员有变化就不能再用旧凭据。
      for(const g of groups){
        if(submitted.has(g.group_id) || g.items.some(it=>removed.has(normPath(it.path)))) g.stale=true;
        g.items=g.items.filter(it=>!removed.has(normPath(it.path)));
      }
      groups=groups.filter(g=>g.items.length>=2);
      const notes=[];
      if(j.skipped?.length) notes.push(`${j.skipped.length} 组文件已变化或被占用，整组未删除，请重新扫描`);
      if(j.failed?.length) notes.push(`${j.failed.length} 组清理失败：${j.failed[0].error}`);
      if(j.recovery_required?.length){
        scanId="";
        notes.push("需要手动核实恢复位置："+j.recovery_required.map(r=>r.path).join("、"));
      }
      if(dead.length){
        purgePaths(dead);
        toastAction(`已移入应用内回收站 ${dead.length} 张`, "撤销", ()=>undoDelete(dead),"ok");
      }
      noteDeleteMeta(j);
      stat.textContent=[`已移入应用内回收站 ${dead.length} 张`,...notes].join("。");
      if(notes.length) toastErr("部分查重结果需要核实",notes.join("。"));
    }catch(e){
      scanId="";
      stat.textContent="清理结果待核实，请刷新图库并检查回收站后重新扫描。"+e.message;
      toast(stat.textContent,"err");
    }finally{
      busy=false; go.disabled=false; body.inert=false; render();
    }
  };
  /* F7-P1-4（2026-10-17）：扫描防重入 + 世代令牌。此前按钮点完不 disabled、也没有令牌，
     连点 3 次就是 3 个全库感知哈希扫描（9700 张量级每次几十秒，CPU / IO 全打满），
     且 `groups` 由**最后返回**的那个响应决定 —— 慢的旧响应后到会盖掉新结果，
     界面上的分组与 `#dStat` 的「扫描 N 张」对不上。
     两道令牌各管一件事：`dupTok` 管同弹窗内的新旧顺序，`gv` 快照管「期间切过目录」。 */
  let dupTok=0;
  const invalidate=()=>{
    scanId="";
    if(!busy && groups.length){
      stat.textContent="查重结果已失效，请重新扫描";
      render();
    }
  };
  const inputs=dlg.body.querySelectorAll("#dScope,#dRec");
  inputs.forEach(input=>{ input.onchange=invalidate; });
  go.onclick=async()=>{
    if(go.disabled) return;
    const tok=++dupTok, gv=viewGen;
    clearTimeout(expiryTimer);
    inputs.forEach(input=>{ input.disabled=true; });
    go.disabled=true; scanId=""; groups=[]; body.innerHTML=""; paintDel();
    scanRoot=S.root; scanPath=S.path||S.root;
    const scope=dlg.body.querySelector("#dScope").value;
    const recursive=dlg.body.querySelector("#dRec").checked;
    try{ savePref("mv.dupeScope", scope); }catch(_){}
    stat.textContent="扫描中…（"+(scope==="0"?"全库扫描可能需要几分钟":"大目录可能几十秒")+"）";
    try{
      const j=await api("/api/dupes?path="+encodeURIComponent(S.path||S.root)
        +"&rec="+(recursive?"1":"0")
        +"&limit="+encodeURIComponent(scope));
      if(!dlg.mask.isConnected) return;
      if(tok!==dupTok || gv!==viewGen){ stat.textContent="目录已变化，请重新扫描"; return; }
      scanId=j.scan_id||""; expires=Date.now()+(j.expires_in||0)*1000;
      if(scanId) expiryTimer=setTimeout(invalidate,Math.max(0,expires-Date.now()));
      groups=j.groups.map(g=>({items:g.items.map((it,i)=>({...it,keep:g.exact!==true || i===0})),
                              group_id:g.group_id, exact:g.exact===true, maxdist:g.maxdist}));
      const notes=[];
      if(j.preview_only) notes.push("结果过多，仅供预览，请缩小目录后重新扫描");
      else if(!scanId) notes.push("仅供预览，请在本机更新服务、刷新页面后重新扫描");
      else if(groups.some(g=>!usable(g))) notes.push("身份无法核实的组仅供预览");
      if(j.scan_limited) notes.push("已达图片扫描上限");
      if(j.groups_limited) notes.push("仅显示前 100 组");
      if(j.skipped_dirs) notes.push(`跳过 ${j.skipped_dirs} 个目录`
        +(j.skipped_dir_names?.length?`（如 ${j.skipped_dir_names[0]}）`:""));
      if(j.failed) notes.push(`${j.failed} 个条目无法读取或校验`
        +(j.failed_names?.length?`（如 ${j.failed_names[0]}）`:""));
      const coverage=j.truncated || notes.length ? "（结果不完整）"
        : String(j.limit)==="0" ? (recursive?"（已覆盖全库）":"（已覆盖当前目录）") : "";
      stat.textContent=`扫描 ${j.scanned} 张，发现 ${groups.length} 组相似`+coverage
        +(notes.length?"；"+notes.join("；"):"");
      /* 显隐 / 禁用 / 文案统一由 render → paintDel 负责（同一次重绘里一起更新） */
      render();
    }catch(e){
      if(tok!==dupTok || !dlg.mask.isConnected) return;
      scanId="";
      stat.textContent="查重失败，请重新扫描"; toast("查重失败："+e.message,"err");
    }finally{
      if(tok===dupTok){
        go.disabled=false;
        inputs.forEach(input=>{ input.disabled=false; });
      }
    }
  };
  /* 保留策略仅应用于完全重复的文件。 */
  const keepBy=(key,label)=>{
    if(!current()) return;
    const exactGroups=groups.filter(g=>g.exact && usable(g));
    if(!exactGroups.length){ toast("没有完全重复的组","err"); return; }
    for(const g of exactGroups){
      let best=g.items[0];
      for(const it of g.items) if((it[key]||0)>(best[key]||0)) best=it;
      for(const it of g.items) it.keep=(it===best);
    }
    render();
    toast(`已按「${label}」为每组完全重复图保留一张`,"ok");
  };
  dlg.body.querySelector("#dKeepNew").onclick=()=>keepBy("mtime","保留最新");
  dlg.body.querySelector("#dKeepBig").onclick=()=>keepBy("size","保留最大");
  delBtn.onclick=()=>confirmGroups(groups.filter(g=>g.exact && usable(g) && g.items.some(it=>!it.keep)),false);
};

/* ---------------- 元数据筛选面板 ---------------- */
function resetMetaFilters(){
  $("#fModel").value=""; LORA_FILTER=[]; LORA_OPTIONS=[];
  if(typeof closeLoraMenu==="function") closeLoraMenu();
  if(typeof syncLoraBtn==="function") syncLoraBtn();
  $("#fSampler").value=""; $("#fDim").value="";
}
let _loraMenuClose=null;
function closeLoraMenu(){
  const m=document.getElementById("fLoraMenu"); if(m) m.remove();
  const btn=$("#fLoraBtn"); if(btn) btn.setAttribute("aria-expanded","false");
  if(_loraMenuClose){ _loraMenuClose(); _loraMenuClose=null; }
}
function openLoraMenu(){
  const existing=document.getElementById("fLoraMenu");
  if(existing){ closeLoraMenu(); return; }
  const btn=$("#fLoraBtn"); if(!btn) return;
  if(!S.metaMap && typeof loadMetaMap==="function") loadMetaMap().then(()=>{ if(document.getElementById("fLoraMenu")) _renderLoraList(); });
  const menu=document.createElement("div");
  menu.id="fLoraMenu"; menu.setAttribute("role","listbox"); menu.setAttribute("aria-multiselectable","true");
  menu.innerHTML=
    '<div class="lm-hd">'
    +'<input class="lm-q" type="search" placeholder="搜索 LoRA 名称…" autocomplete="off">'
    +'<button type="button" class="sm lm-mode" data-tip="切换多选匹配方式：同时包含(AND) / 任一满足(OR)">'+(LORA_MODE==="or"?"任一":"同时")+'</button>'
    +'<button type="button" class="sm lm-clr">清空</button>'
    +'</div><div class="lm-list"></div>';
  document.body.appendChild(menu);
  btn.setAttribute("aria-expanded","true");
  const r=btn.getBoundingClientRect();
  const mw=Math.min(340, Math.max(240, window.innerWidth-24));
  menu.style.width=mw+"px";
  menu.style.left=Math.max(8, Math.min(r.left, window.innerWidth-mw-8))+"px";
  const spaceBelow=window.innerHeight-r.bottom-12;
  if(spaceBelow>=220 || spaceBelow>=r.top){
    menu.style.top=(r.bottom+4)+"px";
  }else{
    menu.style.bottom=(window.innerHeight-r.top+4)+"px";
  }
  const qInp=menu.querySelector(".lm-q");
  const modeBtn=menu.querySelector(".lm-mode");
  const clrBtn=menu.querySelector(".lm-clr");
  const listEl=menu.querySelector(".lm-list");
  function _renderLoraList(){
    const kw=(qInp.value||"").trim().toLowerCase();
    modeBtn.textContent=LORA_MODE==="or"?"任一":"同时";
    modeBtn.classList.toggle("on", LORA_MODE==="or");
    clrBtn.disabled=!LORA_FILTER.length;
    const items = LORA_OPTIONS.filter(([nm])=>!kw || nm.toLowerCase().includes(kw));
    if(!items.length){
      listEl.innerHTML='<div class="lm-empty">'+(LORA_OPTIONS.length?"无匹配的 LoRA":"当前目录无 LoRA 记录")+'</div>';
      return;
    }
    listEl.innerHTML="";
    const frag=document.createDocumentFragment();
    for(const [nm, n] of items){
      const on=LORA_FILTER.includes(nm);
      const short=_loraShortName(nm);
      const dir=nm.length>short.length ? nm.slice(0, nm.length-short.length).replace(/[\\/]+$/,"") : "";
      const row=document.createElement("div");
      row.className="lmi"+(on?" on":"");
      row.setAttribute("role","option"); row.setAttribute("aria-selected", String(on));
      row.title=nm;
      row.innerHTML='<span class="lm-chk">'+(on?"✓":"")+'</span>'
        +'<span class="lm-tx"><span class="lm-nm">'+esc(short)+'</span>'
        +(dir?'<span class="lm-dir">'+esc(dir)+'</span>':"")+'</span>'
        +'<span class="lm-n">'+n+'</span>';
      row.onclick=()=>{
        const i=LORA_FILTER.indexOf(nm);
        if(i>=0) LORA_FILTER.splice(i,1); else LORA_FILTER.push(nm);
        syncLoraBtn();
        _renderLoraList();
        applyFilter();
      };
      frag.appendChild(row);
    }
    listEl.appendChild(frag);
  }
  qInp.oninput=_renderLoraList;
  modeBtn.onclick=()=>{
    LORA_MODE = (LORA_MODE==="or" ? "and" : "or");
    syncLoraBtn();
    _renderLoraList();
    if(LORA_FILTER.length>1) applyFilter();
  };
  clrBtn.onclick=()=>{
    if(!LORA_FILTER.length) return;
    LORA_FILTER=[];
    syncLoraBtn();
    _renderLoraList();
    applyFilter();
  };
  _renderLoraList();
  qInp.focus();
  const onDocClick=e=>{ if(!menu.contains(e.target) && !btn.contains(e.target)) closeLoraMenu(); };
  const onKey=e=>{ if(e.key==="Escape"){ e.stopPropagation(); closeLoraMenu(); btn.focus(); } };
  const onResize=()=>closeLoraMenu();
  setTimeout(()=>{
    document.addEventListener("mousedown", onDocClick);
    document.addEventListener("keydown", onKey, true);
    window.addEventListener("resize", onResize);
  }, 0);
  _loraMenuClose=()=>{
    document.removeEventListener("mousedown", onDocClick);
    document.removeEventListener("keydown", onKey, true);
    window.removeEventListener("resize", onResize);
  };
}
if($("#fLoraBtn")) $("#fLoraBtn").onclick=openLoraMenu;

async function loadMetaMap(){
  /* E6-4：这是**附属数据加载** —— 只快照 viewGen、**不 ++**。
     它没有资格作废权威视图加载（若这里也 ++，用户切目录后 load() 的结果会被
     一次元数据补算踢掉，界面永远停在旧目录）。反过来，权威视图一旦切换，
     这份映射就属于**旧目录**了 ⇒ await 回来必须丢弃，否则新目录的
     「模型 / 采样器 / 尺寸」下拉里会混进旧目录的值。 */
  const g=viewGen;
  // 基准 = 当前目录列表 ∪ 标签筛选结果（按路径去重）：下拉选项保持完整，
  // 同时保证标签结果里的子目录图也有元数据条目，不会被 metaFilter 误排除
  const seen=new Set(), pool=[];
  for(const it of S.items){ if(!seen.has(it.path)){ seen.add(it.path); pool.push(it); } }
  if(tagFilterActive && S.tagView) for(const it of S.tagView){
    if(!seen.has(it.path)){ seen.add(it.path); pool.push(it); }
  }
  const imgs=pool.filter(i=>i.type==="image"||i.type==="video");
  const paths=imgs.map(i=>i.path);                 // 覆盖图片与视频：服务端优先走提示词索引
  if(!paths.length) return "empty";
  let j;
  try{
    j=await api("/api/meta_batch",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({paths})});
  }catch(e){ return "err"; }
  if(g!==viewGen) return "stale";                  // 期间权威视图已切换 ⇒ 这份映射属于旧目录
  if(!j || typeof j!=="object" || j.error) return "err";   // 服务端异常：不覆盖已有映射
  S.metaMap=j;
  /* ε-11 §6.4：现场解析超限的截断信号（哨兵键 __meta_truncated，见 server.py meta_batch） */
  if(j.__meta_truncated) toast("有 "+j.__meta_truncated+" 个文件的元数据未解析（超出单次上限），筛选维度可能不全");
  const models={},loras={},samplers={},dims={};
  for(const k in S.metaMap){ const m=S.metaMap[k];
    if(typeof m!=="object"||!m) continue;          // ε-11：跳过哨兵键等非条目
    if(m.model) models[m.model]=(models[m.model]||0)+1;
    if(Array.isArray(m.loras)) for(const ln of m.loras) if(ln) loras[ln]=(loras[ln]||0)+1;
    if(m.sampler) samplers[m.sampler]=(samplers[m.sampler]||0)+1;
    if(m.w&&m.h){ const d=m.w+"x"+m.h; dims[d]=(dims[d]||0)+1; } }
  const clipOpt=v=>{ const s=String(v||""); return s.length>42 ? s.slice(0,18)+"…"+s.slice(-22) : s; };
  const fill=(sel,map,label)=>{
    if(!sel) return;
    const cur=sel.value;
    sel.innerHTML=`<option value="">${label}（全部）</option>`
      +Object.entries(map).sort((a,b)=>b[1]-a[1])
        .map(([v,n])=>`<option value="${esc(v)}" title="${esc(v)}">${esc(clipOpt(v))} (${n})</option>`).join("");
    if([...sel.options].some(o=>o.value===cur)) sel.value=cur;
  };
  fill($("#fModel"),models,"模型");
  LORA_OPTIONS=Object.entries(loras).sort((a,b)=>b[1]-a[1]);
  if(LORA_FILTER.length) LORA_FILTER=LORA_FILTER.filter(x=>x in loras);
  if(typeof syncLoraBtn==="function") syncLoraBtn();
  fill($("#fSampler"),samplers,"采样器"); fill($("#fDim"),dims,"尺寸");
  return "ok";
}
["#fModel","#fSampler","#fDim"].forEach(s=>{ const el=$(s); if(el) el.onchange=applyFilter; });
/* 从统计面板或大图详情栏点某一行 → 直接按模型/LoRA/采样器/尺寸筛选网格 */
async function filterByMeta(kind, value){
  if(!S.metaMap){ if(await loadMetaMap()==="stale") return; }
  if(kind==="lora"){
    if(!LORA_FILTER.includes(value)) LORA_FILTER.push(value);
    if(!LORA_OPTIONS.some(([nm])=>nm===value)) LORA_OPTIONS.unshift([value, 0]);
    if(typeof syncLoraBtn==="function") syncLoraBtn();
    applyFilter();
    toast(`已添加 LoRA 筛选：${_loraShortName(value)}`,"ok");
    return;
  }
  const sel = kind==="model"?"#fModel":kind==="sampler"?"#fSampler":"#fDim";
  const el=$(sel); if(!el) return;
  if(![...el.options].some(o=>o.value===value)){
    const o=document.createElement("option"); o.value=value; o.textContent=value; el.appendChild(o);
  }
  el.value=value; applyFilter();
  toast(`已按${kind==="model"?"模型":kind==="sampler"?"采样器":"尺寸"}筛选：${value}`,"ok");
}

/* ---------------- 应用内回收站 ---------------- */
$("#btnTrash").onclick=async()=>{
  const dlg=bigDialog("应用内回收站（删除的文件保留 30 天）");
  dlg.body.innerHTML=
    '<div style="display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap">'
    +'<button class="primary" id="tRestoreAll">全部还原</button>'
    +'<button class="danger-solid" id="tPurgeAll">清空回收站</button>'
    +'<span id="tStat" style="font-size:calc(12px*var(--fsx));color:var(--tx2);align-self:center"></span></div>'
    +'<div id="tList"><div class="skel" style="height:14px;margin-bottom:6px;width:60%"></div><div class="skel" style="height:14px;width:40%"></div></div>';
  const list=dlg.body.querySelector("#tList"), stat=dlg.body.querySelector("#tStat");
  let items=[];
  const refresh=async()=>{
    let j;
    try{ j=await api("/api/trash"); }
    catch(e){ list.innerHTML='<div class="row">读取失败：'+esc(e.message)+'</div>'; return; }
    if(!dlg.mask.isConnected) return;
    items=j.items||[];
    if(window.mvSetTrashBadge) window.mvSetTrashBadge(items.length);   // V2：面板内操作后同步顶栏角标
    stat.textContent=items.length
      ? `${items.length} 项 · ${fmtSize(items.reduce((a,b)=>a+(b.size||0),0))}` : "";
    if(!items.length){
      /* V18（D3）：原来是「一行灰字 + 说明」，换成与网格共用同一套空状态四件套
         （图标 + 主文案 + 副文案），视觉上不再是「异类」。回收站天然没有「行动按钮」
         （空的时候没东西可还原），所以只给前两件 + 可选副文案。
         ⚠️ .empty 带 grid-column:1/-1，在 dialog 的普通块级容器里会被忽略（不是 grid 子项）。 */
      const box=list.parentNode && list.parentNode.classList.contains("empty") ? list.parentNode : null;
      if(box){ box.remove(); }
      const sys=delIsSystem();
      const es=emptyState("回收站是空的",
        sys ? "普通删除移入 Windows 回收站，请到资源管理器还原。查重清理和系统回收站不可用时的删除仍会出现在这里。"
            : "删除的文件会在这里保留 30 天，可随时还原或彻底删除。",
        ico("trash"));
      es.classList.add("trash-empty");
      list.innerHTML=""; list.appendChild(es);
      return;
    }
    list.innerHTML="";
    for(const it of items){
      const row=document.createElement("div"); row.className="trRow";
      const thumb=it.type==="image"
        ? `<img src="/api/trash_thumb?key=${encodeURIComponent(it.key)}" onerror="this.style.visibility='hidden'">`
        : `<div style="width:calc(72px*var(--fsx));height:calc(72px*var(--fsx));display:flex;align-items:center;justify-content:center;flex:none" class="ph">${ico(it.type==="video"?"film":"file")}</div>`;
      row.innerHTML=thumb
        +`<div class="ti"><div class="tn" data-tip="${esc(it.name)}">${esc(it.name)}</div>`
        +`<div class="td">原位置：${esc(it.orig)}<br>${fmtTime(it.t)} · ${fmtSize(it.size)}</div></div>`
        +`<button class="tR" style="flex:none">还原</button>`
        +`<button class="tP danger-solid" style="flex:none">彻底删除</button>`;
      row.querySelector(".tR").onclick=async()=>{
        try{
          const r=await api("/api/trash_restore",{method:"POST",
            headers:{"Content-Type":"application/json"},body:JSON.stringify({key:it.key})});
          /* P1-2：文件还原成功、但它的收藏/标签/标记没写回去时不能报「已还原」就完了 ——
             用户会以为数据都回来了，下次才发现收藏没了（后端现在如实回 partial/warning）。 */
          const what=r.renamed
            ? `已还原为「${r.path.split(/[\\/]/).pop()}」（原名被占用）`
            : "已还原到原位置";
          if(r.partial) toastErr(what+"，但 "+(r.failed||[]).join("、")+"未能写回",
                                 r.warning||"这部分需要手工恢复");
          /* §6.1：索引没落盘时条目会残留 —— 不说的话，用户看到「已还原」却发现列表里还在，
             再点一次只会得到「条目不存在」，比不提示更迷惑。 */
          else if(r.idx_stale) toastErr(what, "回收站索引未能写回，列表里可能仍显示该条目");
          else toast(what,"ok");
          refresh(); load(S.path||S.root,{silent:true});
        }catch(e){ toast("还原失败："+e.message,"err"); }
      };
      row.querySelector(".tP").onclick=()=>{
        confirmDialog("彻底删除", `彻底删除「${it.name}」？此操作不可恢复。`, async()=>{
          try{
            const r=await api("/api/trash_purge",{method:"POST",
              headers:{"Content-Type":"application/json"},body:JSON.stringify({keys:[it.key]})});
            /* §6.1：后端现在把「删不掉的文件」如实带回，且条目会**保留在列表里** ——
               不解释的话，用户只会看到「点了彻底删除却还在」。 */
            if(r.failed && r.failed.length)
              toastErr("未能彻底删除", r.error||"文件可能被占用或只读");
            else toast("已彻底删除","ok");
            refresh();
          }catch(e){ toast("删除失败："+e.message,"err"); }
        });
      };
      list.appendChild(row);
    }
  };
  dlg.body.querySelector("#tRestoreAll").onclick=()=>{
    if(!items.length) return;
    confirmDialog("全部还原", `把回收站的 ${items.length} 个文件全部还原到原位置？`, async()=>{
      let ok=0; const partial=[]; const bad=[];   // partial：文件回来了元数据没写回；bad：这条直接失败
      /* F7-P2-5（2026-10-20）：服务端没有批量还原接口 ⇒ N 个条目 = N 次串行往返。
         此前期间没有任何进行中反馈（按钮不置灰、底栏不更新），几百条时用户只能干等；
         而且循环不判弹窗是否还在 —— 中途 Esc 关掉后，剩下的一次不落地继续还原，
         所有反馈都落在看不见的地方。现在：底栏 busy + 进度文字 + 关窗即停。 */
      const _raBtn = dlg.body.querySelector("#tRestoreAll");
      if(_raBtn) _raBtn.disabled = true;
      setBotState("busy", `正在还原 0/${items.length} …`, null, true);
      try{
        for(const it of items){
          if(!dlg.mask.isConnected) break;          // 用户关了弹窗 ⇒ 不再在暗处继续
          try{
            const r=await api("/api/trash_restore",{method:"POST",
              headers:{"Content-Type":"application/json"},body:JSON.stringify({key:it.key})});
            ok++;
            if(r.partial) partial.push(it.name);
          /* §6.1：原先这里是 `catch(e){}` —— 单条失败只剩一个计数，连「哪几个、为什么」都问不出来。
             批量还原本来最容易出问题（原路径被占、权限、盘满），却恰恰最没有线索。 */
          }catch(e){ bad.push(it.name+(e&&e.message?`（${e.message}）`:"")); }
          const _d = ok + bad.length;
          if(stat) stat.textContent = `正在还原 ${_d}/${items.length} …`;
          if(_d % 5 === 0 || _d === items.length)
            setBotState("busy", `正在还原 ${_d}/${items.length} …`, null, true);
        }
      }finally{
        if(_raBtn && _raBtn.isConnected) _raBtn.disabled = false;
        if(!dlg.mask.isConnected) setBotState("idle","",null,false);
        else if(bad.length || partial.length) setBotState("warn",`已还原 ${ok}/${items.length} 个`,null,false);
        else setBotState("done",`已还原 ${ok} 个`,null,false);
      }
      if(!dlg.mask.isConnected){
        window.mvUpdateTrashBadge?.();
        load(S.path||S.root,{silent:true});
        return;
      }
      if(bad.length)
        toastErr(`已还原 ${ok}/${items.length} 个`,
                 `${bad.length} 个还原失败：`+bad.slice(0,3).join("、")
                 +(bad.length>3?` 等 ${bad.length} 个`:""));
      else if(partial.length)
        toastErr(`已还原 ${ok}/${items.length} 个`,
                 `${partial.length} 个文件还原成功，但它们的收藏 / 标签 / 标记未能写回：`
                 +partial.slice(0,3).join("、")+(partial.length>3?" 等":""));
      else
        toast(`已还原 ${ok}/${items.length} 个`,"ok");
      refresh(); load(S.path||S.root,{silent:true});
    }, {okText:"还原", okClass:""});   /* B1：还原不是破坏性操作，别用红色「删除」 */
  };
  dlg.body.querySelector("#tPurgeAll").onclick=()=>{
    if(!items.length) return;
    confirmDialog("清空回收站", `彻底删除回收站全部 ${items.length} 个文件？此操作不可恢复。`, async()=>{
      try{
        /* P0-2：后端已不再把「keys 为空」当作清空全部 —— 清空必须显式 all:true。
           这样「前端漏传字段」再也不会变成不可逆的整站清空。 */
        const r=await api("/api/trash_purge",{method:"POST",
          headers:{"Content-Type":"application/json"},body:JSON.stringify({all:true,keys:[]})});
        if(r.failed && r.failed.length)
          toastErr(`已删除 ${r.purged||0} 个`,
                   r.error||`${r.failed.length} 个文件未能删除，已保留在列表中`);
        else toast(`已彻底删除 ${r.purged||0} 个文件`,"ok");
        refresh();
      }catch(e){ toast("清空失败："+e.message,"err"); }
    });
  };
  refresh();
};

/* ---------------- 出图统计 ---------------- */
$("#btnStats").onclick=()=>{
  const dlg=bigDialog("出图统计（基于提示词索引）",{wide:true});
  const render=async()=>{
    if(!dlg.mask.isConnected) return;
    dlg.body.innerHTML='<div style="color:var(--tx2)">统计中…（首次访问需建立提示词索引，大目录耗时较长）</div>';
    let j;
    try{ j=await api("/api/stats"); }
    catch(e){ dlg.body.innerHTML='<div class="row">统计失败：'+esc(e.message)+'</div>'; return; }
    if(!dlg.mask.isConnected) return;
    if(!j.count){
      dlg.body.innerHTML='<div style="color:var(--tx2)">索引为空（稍后重试）</div>';
      if(j.building) setTimeout(render, 1500);
      return;
    }
    const cards=[[String(j.count),"已索引图片"],[fmtSize(j.bytes||0),"总体积"],
      [(j.span?j.span.join(" ~ "):"-"),"时间跨度"],
      [String((j.by_day||[]).length)+" 天","有产出的天数"]];
    /* ε-11 §6.4：building=true 时渲染的是「已扫描部分」，必须常驻提示，不能看着像全量 */
    let h=(j.building
      ? '<div style="margin-bottom:calc(10px*var(--fsx));padding:calc(6px*var(--fsx)) calc(10px*var(--fsx));'
        +'border-radius:6px;color:var(--tx2);font-size:calc(12px*var(--fsx));border:1px solid var(--border)">'
        +'<span class="ico-in">'+ico("clock")+'</span>索引仍在构建（'+(j.done|0)+'/'+(j.total|0)+'）：以下为已扫描部分的结果，稍后自动刷新</div>'
      : "");
    h+='<div class="statGrid">'
      +cards.map(c=>`<div class="statCard"><div class="v">${esc(c[0])}</div><div class="l">${c[1]}</div></div>`).join("")
      +'</div>';
    const bars=(title,rows,kind)=>{
      if(!rows||!rows.length) return "";
      const max=rows[0][1]||1;
      const hint=kind?'<span style="font-weight:400;color:var(--tx3);font-size:calc(11px*var(--fsx));margin-left:8px">点一行即可筛选网格</span>':"";
      return `<div style="font-weight:600;margin:14px 0 6px">${title}${hint}</div>`
        +rows.map(([l,n])=>`<div class="brow${kind?" clickable":""}"${kind?` data-fk="${kind}" data-fv="${esc(String(l))}"`:""}>`
          +`<span class="bl" data-tip="${esc(String(l))}">${esc(String(l))}</span>`
          +`<span class="bt"><span class="bar" style="width:${Math.max(2,Math.round(100*n/max))}%"></span></span>`
          +`<span class="bn2">${n}</span></div>`).join("");
    };
    /* V11（2026-09-29）：每日产出从「条形图」升级为「日历热力图」——
       条形图给的是数字，看不出趋势；格子图（一列一周、一行一天）一眼扫过去
       就知道哪几天高产、哪段日子停更。
       数据源 by_day 有两个坑必须处理：
       ① **只含有产出的天** ⇒ 中间停更的日子要补成 0 级格子，
          否则「停更」看起来像「那天根本不存在」，趋势直接失真；
       ② 后端给的是**最近 30 个产出日**而不是 30 个自然日 —— 稀疏出图时长度是没有意义的
          参照（可能横跨好几个月），所以窗口按**周数**算、最多 12 周，
          更老的天整段截掉，绝不把图拉成一条望不到头的长带。 */
    const heat=(rows)=>{
      if(!rows||!rows.length)
        return '<div class="heatEmpty">暂无每日产出数据（图片缺少修改时间时不进时间桶，见 server.py ε-11 §6.4）</div>';
      const rd=(d)=>d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");
      const md=(s)=>{const p=s.split("-");return (+p[1])+"/"+(+p[2]);};
      const cnt=new Map(rows);
      const ds=rows.map(r=>r[0]).sort();
      const end=new Date(ds[ds.length-1]+"T00:00:00");
      const first=new Date(ds[0]+"T00:00:00");
      const weeks=Math.min(12,Math.max(4,Math.ceil((Math.round((end-first)/864e5)+1)/7)));
      const winStart=new Date(end.getTime()-(weeks*7-1)*864e5);   // 窗口起点
      /* 网格必须从「winStart 所在周的周一」起算，否则每周会从任意星期几开始，
         同一列混进不同周的日子 —— 一眼看不出周节律。 */
      const cur=new Date(winStart.getTime()-((winStart.getDay()+6)%7)*864e5);
      const max=Math.max.apply(null,rows.map(r=>r[1]))||1;
      const lv=(n)=>n<=0?0:(max<=4?n:Math.min(4,Math.ceil(n*4/max)));   // 小样本直接按张数分档
      let g="";
      for(const es=end.getTime();cur.getTime()<=es;cur.setTime(cur.getTime()+864e5)){
        const k=rd(cur);
        if(cur<winStart){ g+='<i class="pad"></i>'; continue; }   // 补首行行首空格，不占 tip
        const n=cnt.get(k)||0;
        g+=`<i class="lv${lv(n)}" data-tip="${k} · ${n?n+" 张":"无产出"}"></i>`;
      }
      return '<div class="heat">'
        +`<div class="heatHead">每日产出<span class="hsub">${esc(md(ds[0]))} ~ ${esc(md(ds[ds.length-1]))}，最近 ${weeks} 周</span></div>`
        +'<div class="heatBody">'
          +'<div class="heatDow" aria-hidden="true"><span>一</span><span>二</span><span>三</span><span>四</span><span>五</span><span>六</span><span>日</span></div>'
          +`<div class="heatGrid" role="img" aria-label="每日出图热力图：${esc(ds[0])} 至 ${esc(ds[ds.length-1])}，共 ${rows.length} 天有产出">${g}</div>`
        +'</div>'
        +'<div class="heatLegend">少<i style="background:var(--bg)"></i><i class="lv1"></i><i class="lv2"></i><i class="lv3"></i><i class="lv4"></i>多</div>'
        +'</div>';
    };
    /* V-05（2026-12-06）：三组 Top 10 从竖排改两列 —— 宽弹窗（1060px）下单列时
       `.bl` 只占 44%、条轨被拉到 ~520px，读一行要从左扫到右；两列后条轨短一半、
       同屏能看全，弹窗高度从 3 组降到 2 组。
       ⚠️ 每组必须各自包一层 `.statGrp`：`.statCols` 是 grid，直接把 bars() 的输出
       摊进去会让标题和每一条 `.brow` 都变成独立 grid item（11 个），布局碎成一条条。
       ⚠️ 空组（无数据时 bars 返回 ""）必须过滤掉，否则它会占一个格子、把后面的组挤错位。 */
    const groups = [["模型 Top 10", j.by_model, "model"],
                    ["采样器 Top 10", j.by_sampler, "sampler"],
                    ["出图尺寸 Top 10", j.by_dim, "dim"]]
      .map(([t, r, k]) => [t, bars(t, r, k)]).filter(g => g[1]);
    h += heat(j.by_day);
    if (groups.length === 1) h += groups[0][1];
    else if (groups.length > 1)
      h += '<div class="statCols">' + groups.map(g => '<div class="statGrp">' + g[1] + '</div>').join("") + '</div>';
    dlg.body.innerHTML=h;
    dlg.body.querySelectorAll(".brow[data-fk]").forEach(r=>{
      r.onclick=()=>{
        const k=r.dataset.fk, v=r.dataset.fv;
        dlg.close();                       // 关掉统计弹窗，回到网格
        filterByMeta(k,v);
      };
    });
    if(j.building) setTimeout(render, 1500);
  };
  render();
};

/* ---------------- 目录变化自动刷新 ---------------- */
/* V2.10.7 起本段承担三件事，共用一个「静默重载」内核：
     ① 5 秒轮询；② 切回窗口 / 重新聚焦时立刻补一次；③ 顶栏「刷新」与 R 键的手动入口。
   为什么非要有手动入口：轮询带一组**防打扰暂停条件**（收藏视图 / 批量 / 页面隐藏 / 对比 /
   提示词搜索中 / 参数筛选中 / 被手动关掉）—— 单看每条都合理，副作用却是「刚生成的图没出现」
   时用户毫无办法，只能干等或整页刷新。 */
let autoOn=true;
$("#btnAR").onclick=()=>{
  autoOn=!autoOn;
  setIcoLabel($("#btnAR"), "refresh", autoOn?"自动":"手动");
  $("#btnAR").style.opacity=autoOn?"":"0.5";
  if(autoOn){ lastSig=null; toast("自动刷新已开启","ok"); }
  else toast("自动刷新已关闭");
};

/* 静默重载后，统一由 filters.js 在替换列表时按正在展示的路径定位大图。 */
async function silentReload(msg){
  /* 位置保持（锚点 + 补齐渲染量）已下沉到 load() 的 silent 分支 ——
     R 键刷新 / 批量后刷新 / 回收站还原都走同一个入口，只在这里修等于只修了一条路。 */
  /* A15（2026-11-05）：**透传 load() 的成败**。load 的 catch 自己吞异常（它负责把
     失败态画进网格），所以「没抛」不等于「成功了」；下游（新图浮窗 join）必须能
     分辨这两者，否则会对着没刷新的列表报「已并入」。 */
  const ok = await load(S.path||S.root, {silent:true});
  /* 失败时不再报「已刷新」—— 那是第二条谎报（网格里已经是失败态，底栏却写 done）。 */
  if(msg && ok !== false){ toast(msg); setBotState("done", msg, null, false); }    // V3：底栏状态中枢
  return ok !== false;
}

let _pollAt=0;                     // 合并「可见性变化」与「窗口聚焦」两条同时到达的通知
async function pollDir(){
  if(!autoOn || favMode || batchOn || document.hidden || S.solo) return;
  if($("#cmp").classList.contains("on")) return;          // 对比视图另有状态，不打扰
  if($("#qmode").value==="prompt" && $("#q").value.trim()) return;   // 搜索中不打扰
  if($("#fModel").value||LORA_FILTER.length||$("#fSampler").value||$("#fDim").value) return;   // 筛选分析中不打扰
  const t=Date.now(); if(t-_pollAt<1200) return; _pollAt=t;
  /* 审计 F1-P1-2：轮询是「附属加载」，没有作废别人的权力（state.js 定下 viewGen 单向权威）。
     但**必须**在 await 之后确认「这次问的还是现在这个目录」—— 否则慢盘上往返一次
     跨越了用户切目录的瞬间，旧目录的签名会覆盖新基线，接着判定「变了」并触发一次
     多余的全量重载（连令牌都救不了：那次 load 是被旧签名骗出来的）。
     所以这里取快照、回来比对，只丢弃、不 ++。 */
  const g=viewGen, p=S.path||S.root;
  try{
    const j=await api("/api/dirinfo?path="+encodeURIComponent(p)
      +"&rec="+($("#rec").checked?"1":"0"));
    if(g!==viewGen || p!==(S.path||S.root)) return;   // 期间切了目录 / 有新加载 ⇒ 本次作废
    if(!lastSig){ lastSig=j.sig; return; }         // 首次只立基线，不刷
    if(j.sig===lastSig) return;
    lastSig=j.sig;
    /* 2026-11-04：先问「新图通道」要不要接管。
       深处收到纯新增时它会收进左下角浮窗并返回 true —— 主网格一点都不动；
       返回 false（删除 / 改名 / 替换 / 人在顶部 / 拉取失败）才回到全量刷新。 */
    if(typeof nfOnDirChange==="function"){
      let handled=false;
      try{ handled=await nfOnDirChange(p); }catch(_){ handled=false; }
      if(handled || g!==viewGen || p!==(S.path||S.root)) return;
    }
    await silentReload("检测到目录变化，已刷新");
  }catch(e){}
}
/* 常驻轮询（故意不 clear）：每 5s 探一次目录签名（/api/dirinfo），签名变了才静默刷新。
   页面隐藏时 pollDir 内部整条跳过，生命期就是整个页面 ⇒ 没有清理点。
   批次 F 门禁 perf_timerbudget_check.py A6 要求这类裸调用显式写明「常驻」。 */
setInterval(pollDir, 5000);
/* 切回窗口立刻补一次：生成完图切回来是最常见的动线，等满一个 5 秒周期会显得「没反应」。
   （隐藏期间轮询整条跳过、lastSig 保持离开时的值 —— 所以这一补必然比得出变化。）
   注：大图态**不再整条跳过** —— 改为照常刷新 + 按 path 复位，让新图进胶片条而不动当前这张。 */
document.addEventListener("visibilitychange", ()=>{ if(!document.hidden) pollDir(); });
window.addEventListener("focus", ()=>pollDir());

/* ---- 手动刷新：顶栏按钮 / R 键 / 设置页「强制重扫当前目录」共用这一份 ----
   用 /api/rescan 而不是直接 load()：它会清掉服务端的**目录指纹短缓存与统计节流**，
   否则刚写进来的图可能仍被缓存挡住（「重扫」这个接口正是为此存在）。
   代价只丢指纹与节流，不动提示词索引表 —— 比「重建索引」便宜得多。 */
let refreshing=false;
async function mvForceRefresh(opts={}){
  if(refreshing) return null;                  // 连点防抖：一次重扫只发一个请求
  if(S.solo) return null;                      // 单图模式看的是库外文件，刷新库没有意义
  /* F7-P1-3（2026-10-17）：批量选择期间不刷新。`load()` 里有 `if(batchOn) setBatch(false);`
     ⇒ 手滑点一下刷新（或按 R）会把批量模式连同几十上百个勾选一起清空，且**全程无提示**。
     同文件的 pollDir 早就写了 `if(!autoOn || favMode || batchOn …) return;`，
     手动刷新这条路漏了同一个保护 —— 两处口径必须一致。 */
  if(batchOn){ toast("批量选择中：请先退出批量（Esc）再刷新","err"); return null; }
  refreshing=true;
  const btn=$("#btnRefresh");
  if(btn){ btn.classList.add("spin"); btn.setAttribute("aria-busy","true"); }
  setBotState("busy","正在刷新当前目录…",null,true);
  try{
    const rc=$("#rec");
    const j=await api("/api/rescan?rec="+((rc && rc.checked)?"1":"0"), {method:"POST"})
      .catch(e=>({error:e.message}));
    if(j.error){
      toastErr("刷新失败", j.error);
      setBotState("err","刷新失败",null,false);
      return null;
    }
    lastSig=j.sig; _pollAt=Date.now();          // 前端指纹一并对齐，免得轮询紧接着再刷一遍
    await load(S.path||S.root, {silent:true});
    const n=(typeof j.files==="number") ? j.files : (S.items||[]).length;
    if(typeof loadStats==="function") loadStats();      // 节流位已归零，统计会触发一次增量校验
    /* F3-P2-6（2026-10-19）：这里原来写 `typeof syncSysinfo==="function"` —— 而
       `syncSysinfo` 是 settings.js 里 IIFE 内部的函数声明，既不挂 window 也不会被
       `typeof` 看见 ⇒ 这行**每次刷新都必然空转**（写它的人以为已经同步了设置页数字）。
       现在走显式导出的入口。 */
    if(typeof window.mvSyncSysinfo==="function") window.mvSyncSysinfo();
    if(!opts.quiet) toast("已刷新（当层 "+n+" 个文件）","ok");
    /* 底栏让位给统计扫描器：重扫会让提示词索引重建，那边会报「正在扫描生成参数…」——
       那是**更重要**的状态（后台真在跑），抢回来只会让用户看不到索引进度。
       只在它无事可报时兜一个收尾，否则底栏会永久挂着「正在刷新当前目录…」。 */
    setTimeout(function(){
      const el=document.getElementById("botMsg");
      if(el && el.textContent.indexOf("正在刷新当前目录")>=0)
        setBotState("done","已刷新 · 当层 "+n+" 个媒体文件",null,false);
    }, 600);
    return j;
  } finally {
    refreshing=false;
    if(btn){ btn.classList.remove("spin"); btn.removeAttribute("aria-busy"); }
  }
}
window.mvForceRefresh=mvForceRefresh;
if($("#btnRefresh")) $("#btnRefresh").onclick=()=>mvForceRefresh();
/* R：立即刷新。单字母键的既有约定同 / 与 P / F / T —— 输入框里、弹窗里不抢键。 */
document.addEventListener("keydown",e=>{
  if(e.key!=="r" && e.key!=="R") return;
  if(e.ctrlKey||e.metaKey||e.altKey) return;
  const el=e.target, tg=(el.tagName||"").toUpperCase();
  if(tg==="INPUT"||tg==="TEXTAREA"||tg==="SELECT"||el.isContentEditable) return;
  if(document.querySelector(".bigMask")||document.getElementById("catInputMask")) return;
  e.preventDefault(); mvForceRefresh();
});

/* ---------------- lightbox 视频控制条 ---------------- */
function bindVidBar(v){
  const play=$("#vPlay"), speed=$("#vSpeed"), loop=$("#vLoop"), mute=$("#vMute");
  $("#vidBar").classList.add("on");
  if(window.mvSyncToastLift) window.mvSyncToastLift();   // 视频条出现 ⇒ 提示条让位
  speed.value="1"; v.playbackRate=1;
  loop.classList.remove("on"); v.loop=false;
  mute.innerHTML=ico("volume"); v.muted=false;
  const sync=()=>{ play.innerHTML=ico(v.paused?"play":"pause"); };
  v.onplay=sync; v.onpause=sync; sync();
  /* B1（2026-10-08）：这条按钮恢复为**对称切换** —— 暂停就播、播放就停。
     M1 曾把它收窄成「只负责开始」，导致播放中点它完全没反应（用户报障「暂停按钮失效」）：
     index.html 上 #vPlay 的 data-tip 一直写着「播放/暂停（空格）」，契约本就是切换，
     是实现在 M1 被单方面改小。三条入口（本处 / 空格 / 中央按钮）语义必须一致，谁也别
     各持一套。切换判断只读 v.paused 这一个真相来源。 */
  play.onclick=()=>{ if(v.paused) v.play(); else v.pause(); };
  speed.onchange=()=>{ v.playbackRate=+speed.value; };
  loop.onclick=()=>{ v.loop=!v.loop; loop.classList.toggle("on",v.loop); };
  mute.onclick=()=>{ v.muted=!v.muted; mute.innerHTML=ico(v.muted?"volumeOff":"volume"); syncVol(); };
  $("#vFrameL").onclick=()=>{ v.pause(); v.currentTime=Math.max(0,v.currentTime-1/30); };
  $("#vFrameR").onclick=()=>{ v.pause(); v.currentTime=Math.min((v.duration||1e9)-0.01,v.currentTime+1/30); };
  /* V46（批次 G3）：原生 controls 撤掉后补自绘 进度条 + 时间 + 音量。
     样式不用另写 —— V35 的 input[type=range] 全局自绘（base.css:104-123）自动生效，
     与设置抽屉里的滑条同一套令牌；vtime 用 tabular-nums 防时间跳动抖布局。 */
  const seek=$("#vSeek"), vol=$("#vVol"), tEl=$("#vTime");
  const fmtT=s=>{ if(!isFinite(s)) return "0:00"; s=Math.max(0,Math.round(s));
    return Math.floor(s/60)+":"+String(s%60).padStart(2,"0"); };
  let dragging=false;
  const syncT=()=>{ tEl.textContent=fmtT(v.currentTime)+" / "+fmtT(v.duration);
    if(!dragging) seek.value=Math.round((v.currentTime/(v.duration||1))*1000)||0; };
  v.ontimeupdate=syncT; v.onloadedmetadata=syncT; syncT();
  seek.oninput=()=>{ dragging=true; };
  seek.onchange=()=>{ v.currentTime=(+seek.value/1000)*(v.duration||0); dragging=false; };
  vol.oninput=()=>{ v.volume=+vol.value/100; v.muted=+vol.value===0;
    mute.innerHTML=ico(v.muted?"volumeOff":"volume"); };
  function syncVol(){ vol.value=v.muted?0:Math.round((v.volume||1)*100); }
  syncVol();
}

refreshFavCats();
api("/api/info").then(j=>{ if(j.last_export_dir) S.lastExportDir=j.last_export_dir; }).catch(()=>{});

