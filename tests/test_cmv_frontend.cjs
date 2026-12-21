const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {test} = require("node:test");
const vm = require("node:vm");

const source = name => readFileSync(name, "utf8");
function section(text, from, to) {
  const start = text.indexOf(from);
  const end = text.indexOf(to, start + from.length);
  assert.ok(start >= 0 && end > start, from);
  return text.slice(start, end);
}

function metaViewer() {
  const meta = {innerHTML:"", querySelectorAll:()=>[]};
  const button = {style:{}, dataset:{}};
  let skin;
  const context = vm.createContext({
    meta, $:()=>button, fmtSize:String, fmtTime:String,
    document:{documentElement:{getAttribute:()=>skin}},
    bindLoraLinks:()=>{}, setIcoLabel:()=>{}, mvLbSyncCopy:()=>{},
  });
  vm.runInContext(section(source("frontend/js/viewer.js"),
    "function esc(s)", "/* ---------------- 缩放"), context);
  return {
    needSplit:context.metaNeedStageSplit,
    render:(name, parsed, IHDR)=>{
      skin = name;
      context.renderMeta({parsed, meta:{IHDR}}, {type:"image", size:10, mtime:0});
      return meta.innerHTML;
    },
  };
}

test("both skins distinguish workflow estimates, pixel dimensions and conflicts", () => {
  const {render} = metaViewer();
  const estimated = {size:"512 x 512", size_out:"256 x 256", size_out_exact:false};
  for (const skin of ["darkroom","classic"]) {
    assert.match(render(skin, estimated), />估算<\/span>/);
    assert.match(render(skin, estimated, "256×256"), />文件<\/span>/);
    for (const size_out_exact of [true,false]) {
      const html = render(skin, {...estimated, size_out_exact}, "1024×1024");
      assert.match(html, /data-cp="512 x 512 → 1024×1024"/);
      assert.match(html, />文件 · 推算 256 x 256<\/span>/);
    }
    const exact = render(skin, {...estimated, size_out_exact:true}, "256x256");
    assert.doesNotMatch(exact, /sz-est|sz-src/);
  }
});

test("sampling panel splits distinct windows, sizes and partially missing stage data", () => {
  const {needSplit, render} = metaViewer();
  const params = {sampler:"er_sde", scheduler:"normal", steps:40, cfg:4, seed:123};
  const first = {name:"base", stage:1, ...params};
  const second = {name:"refiner", stage:2, ...params};
  assert.equal(needSplit([{...first, start_at_step:0, end_at_step:20},
    {...second, start_at_step:20, end_at_step:40}]), true);
  assert.equal(needSplit([{w:1536,h:1024},{w:2304,h:1536}]), true);
  assert.equal(needSplit([first,{name:"refiner",stage:2}]), true);
  assert.equal(needSplit([{name:"base",stage:1},{name:"refiner",stage:2}]), false);
  assert.equal(needSplit([first,second]), false);
  assert.equal(needSplit([{...first, start_at_step:0, end_at_step:40},
    {...second, start_at_step:0, end_at_step:10000}]), false);
  for (const skin of ["darkroom","classic"]) {
    const html = render(skin, {...params, models:[first,{name:"refiner",stage:2}]});
    assert.match(html, /采样链路/);
    assert.match(html, />—<\//);
  }
});

test("both skins label unresolved sampling candidates without a stage count", () => {
  const {render} = metaViewer();
  const stages = [{name:"base", stage:1, steps:20, sampler:"euler", denoise:0.5},
    {name:"refiner", stage:2, steps:20, sampler:"euler", denoise:0.5}];
  for (const skin of ["darkroom","classic"]) {
    for (const models of [stages, stages.slice(0, 1)]) {
      const html = render(skin, {models, _sampler_order_ambiguous:true});
      assert.match(html, /候选采样节点/);
      assert.match(html, new RegExp(models.length + " 个"));
      assert.doesNotMatch(html, /采样链路|第\s*\d+\s*段|class="cnt">\d+ 段/);
    }
  }
});

test("both skins show partial windows and retain the original end step in a tooltip", () => {
  const {render} = metaViewer();
  const params = {sampler:"er_sde", scheduler:"normal", steps:40, cfg:4, seed:123};
  const first = {name:"base", stage:1, ...params, start_at_step:0, end_at_step:20};
  const second = {name:"refiner", stage:2, ...params, start_at_step:20, end_at_step:10000};
  for (const skin of ["darkroom","classic"]) {
    const html = render(skin, {...params, models:[first,second]});
    assert.match(html, /采样链路/);
    assert.match(html, /步段 0→20/);
    assert.match(html, /data-tip="end_at_step = 10000"[^>]*>步段 20→40/);
    assert.doesNotMatch(html, /→10000/);
    const symmetric = render(skin, {...params, models:[first,{...second,start_at_step:0}]});
    assert.match(symmetric, /步段 0→40/);
    assert.doesNotMatch(render(skin, {...params, start_at_step:0, end_at_step:40}), /步段/);
    assert.match(render(skin, {...params, start_at_step:20, end_at_step:40}), /20→40/);
    assert.match(render(skin, {...params, start_at_step:20}), /20→—/);
  }
});

test("marked status filters use both the item's state and MARK_MAP", () => {
  const code = section(source("frontend/js/filters.js"),
    '  if(libMode==="marked"){\n    const ms=', '  /* P0-8 之二');
  const items = [
    {path:"a", type:"image", mark:"review"}, {path:"b", type:"image"},
    {path:"c", type:"image", mark:"compare"}, {path:"d", type:"image", mark:"delete"},
    {path:"e", type:"image"}, {path:"folder", type:"dir"},
  ];
  const map = {b:"publish"};
  for (const [state, path] of Object.entries({review:"a", publish:"b", compare:"c", delete:"d"})) {
    const v = vm.runInNewContext(code + "\nv", {
      v:items, libMode:"marked", S:{filters:{markState:state}}, MARK_MAP:map,
    });
    assert.deepEqual(v.map(item=>item.path), [path,"folder"]);
  }
});

test("solo arrows, keyboard, swipe and filmstrip stay in the solo list", () => {
  const nav = source("frontend/js/nav.js");
  const photos = ["a","b","c"].map(path=>({path,name:path+".png",type:"image"}));
  const state = {idx:-1, view:[], solo:{idx:-1, items:photos}};
  const calls = [];
  const tile = {dataset:{i:"0"}};
  const film = {querySelectorAll:()=>[tile]};
  const openLb = (idx, solo)=>{
    assert.equal(solo, true);
    state.solo.idx = idx;
    calls.push(idx);
  };
  const context = vm.createContext({
    S:state, openLb, curList:()=>state.solo.items, curIdx:()=>state.solo.idx,
    toast:()=>{}, $:()=>film, lb:{classList:{contains:()=>true}}, isNsfw:()=>false,
    fileURL:path=>path, esc:x=>x, centerFilmOn:()=>{},
  });
  vm.runInContext(section(nav, "function step(d)", "/* 2026-11-07"), context);
  vm.runInContext("step(1); step(1); step(1); step(-1);", context);
  assert.deepEqual(calls, [0,1,2,1]);
  vm.runInContext(section(source("frontend/js/settings.js"), "function buildFilm()", "/* 8. 轻量轮询")
    + "\nbuildFilm();", context);
  tile.onclick();
  assert.equal(state.solo.idx, 0);
  assert.equal(state.solo.items.length, 3);
  assert.match(nav, /navL"\)\.onclick=\(\)=>step\(-1\)/);
  assert.match(nav, /navR"\)\.onclick=\(\)=>step\(1\)/);
  assert.match(nav, /ArrowLeft[\s\S]{0,210}step\(-1\)/);
  assert.ok(/window\.mvStep\(dx<0 \? 1 : -1\)/.test(source("frontend/js/viewer.js")));
});

test("large viewer deletion invalidates tag results, metadata, selection and badge", async () => {
  const gone = {path:"C:\\Pictures\\Gone.png", name:"Gone.png"};
  const other = {path:"C:\\Pictures\\Other.png", name:"Other.png"};
  const alternate = {path:"c:/pictures/gone.png"};
  const state = {items:[gone,other], view:[gone,other], tagView:[alternate,other],
    metaMap:{[alternate.path]:{}, [other.path]:{}}, idx:0};
  const button = {dataset:{}};
  const calls = [];
  const selected = new Set([alternate.path, other.path]);
  const context = vm.createContext({
    S:state, $:()=>button, viewGen:7, batchSel:selected, batchOn:true, updateBatchBar:()=>{},
    batchMatches:new Set(), batchPage:new Set(), cancelPromptSearch:()=>{},
    lb:{classList:{contains:()=>true}}, curList:()=>state.view, curIdx:()=>state.idx,
    curItem:()=>gone, pickSuccessorPath:()=>other.path, delTipWhere:()=>"",
    confirmDialog:(_title,_message,callback)=>callback(), api:async()=>({ok:true}),
    noteDeleteMeta:()=>{}, applyFilter:()=>{state.view=state.tagView.slice();},
    focusAfterViewRebuild:path=>calls.push(path), mvNoteLbDelete:path=>calls.push(path),
    window:{mvUpdateTrashBadge:()=>calls.push("badge")}, refreshStatsSoon:()=>{},
    delIsSystem:()=>false, delDoneMsg:()=>"", toastAction:()=>{}, toast:assert.fail,
  });
  vm.runInContext(section(source("frontend/js/viewer.js"), "let lbTok=0;", "/* V52")
    + "\nlbSession={path:curItem().path, lbTok:++lbTok};", context);
  vm.runInContext(section(source("frontend/js/batch.js"), "function deletedPathKey(", "function purgePaths("), context);
  vm.runInContext(section(source("frontend/js/nav.js"), "let _delBusy = false;", '$("#btnOpenFolder").onclick'), context);
  await button.onclick();
  await new Promise(resolve=>setImmediate(resolve));
  assert.deepEqual([...state.items], [other]);
  assert.deepEqual([...state.view], [other]);
  assert.deepEqual([...state.tagView], [other]);
  assert.deepEqual(Object.keys(state.metaMap), [other.path]);
  assert.deepEqual([...selected], [other.path]);
  assert.deepEqual(calls, ["badge", other.path, gone.path]);
  assert.equal(context.viewGen, 8);
});

const response = value => ({ok:true, json:async()=>value});
const flush = () => new Promise(resolve=>setImmediate(resolve));
function bridge({manual, fetch, app}) {
  const listeners = {};
  const timers = new Map();
  let timerId = 0;
  const window = {app};
  const values = new Map(manual ? [["cmv.bridge.cmv", manual]] : []);
  const stor = map=>({getItem:key=>map.get(key), setItem:(key,value)=>map.set(key,value)});
  vm.runInNewContext(source("frontend/bridge/comfy-cmv-bridge.js"), {
    window, fetch, AbortController, console:{log:()=>{}}, location:{port:"8188"},
    localStorage:stor(values), sessionStorage:stor(new Map()),
    document:{hidden:false, addEventListener:(name,fn)=>{listeners[name]=fn;}},
    setTimeout:(fn,ms)=>{timers.set(++timerId,{fn,ms});return timerId;},
    clearTimeout:id=>timers.delete(id),
  });
  return {cmv:()=>values.get("cmv.bridge.cmv"), url:()=>window.__cmvBridgeUrl,
    visible:()=>listeners.visibilitychange(),
    runNextTimer:()=>{
      const next=[...timers].sort((a,b)=>a[1].ms-b[1].ms)[0];
      assert.ok(next,"bridge has a scheduled timer");
      const [id, timer]=next;
      timers.delete(id);
      timer.fn();
      return timer.ms;
    },
    timerCount:()=>timers.size,
  };
}

test("bridge signals busy only while ComfyUI is loading a workflow", async () => {
  const pulls = [];
  let finish;
  const pending = new Promise(resolve=>{finish=resolve;});
  const client = bridge({
    manual:"http://127.0.0.1:8765", app:{loadGraphData:()=>pending},
    fetch:async url=>{
      const u = new URL(url);
      if (u.pathname === "/api/pull") {
        pulls.push(u);
        return response(pulls.length === 1 ? {seq:1, claim:"test", workflow:{nodes:[]}} : {seq:0});
      }
      return response({ok:true});
    },
  });
  client.visible();
  await flush();
  client.visible();
  await flush();
  finish();
  await flush();
  client.visible();
  await flush();
  assert.deepEqual(pulls.map(u=>u.searchParams.get("busy")), [null,"1",null]);
});

test("bridge preserves a manually configured URL and avoids relative pulls while probing", async () => {
  const manual = "http://192.168.1.10:8765";
  const requests = [];
  const client = bridge({
    manual, fetch:async url=>{requests.push(url); throw new Error("offline");},
  });
  for (let i=0; i<8; i++) {
    client.visible();
    await flush();
  }
  assert.equal(client.cmv(), manual);
  assert.equal(client.url(), manual);
  assert.equal(requests.length, 8);
  assert.ok(requests.every(url=>url.startsWith(manual+"/api/pull?")));

  const automatic = [];
  const probing = bridge({fetch:url=>{automatic.push(url); return new Promise(()=>{});}});
  probing.visible();
  assert.deepEqual(automatic, ["http://127.0.0.1:8765/api/bridge/status"]);
});

test("automatic bridge discovery restarts the polling timer after a port changes", async () => {
  const oldBase="http://127.0.0.1:8765", newBase="http://127.0.0.1:8766";
  const pulls=[];
  let oldProbes=0, finishProbe;
  const client=bridge({
    fetch:async url=>{
      const address=new URL(url);
      if(address.pathname==="/api/bridge/status"){
        if(address.origin!==oldBase) return response({ok:address.origin===newBase});
        if(++oldProbes===1) return response({ok:true});
        return new Promise(resolve=>{finishProbe=resolve;});
      }
      assert.equal(address.pathname, "/api/pull");
      pulls.push(address.origin);
      if(address.origin===oldBase) throw new Error("previous port offline");
      return response({seq:0});
    },
  });
  await flush();
  for(let i=0; i<6; i++){
    client.runNextTimer();
    await flush();
  }
  assert.deepEqual(pulls,Array(6).fill(oldBase));
  assert.equal(oldProbes,2);
  assert.equal(client.timerCount(),1,"only the pending probe timeout is armed");
  client.visible();
  client.visible();
  assert.equal(oldProbes,2);
  assert.equal(pulls.length,6);

  finishProbe(response({ok:false}));
  await flush();
  assert.equal(client.url(),newBase);
  assert.equal(client.timerCount(),1);
  assert.equal(client.runNextTimer(),1500);
  await flush();
  assert.equal(client.runNextTimer(),1500);
  await flush();
  assert.deepEqual(pulls.slice(6),[newBase,newBase]);
});

test("duplicate keep toggle updates both the label and selection", () => {
  const code = section(source("frontend/js/extras.js"), "        d.onclick=()=>{ it.keep=", "        imgs.appendChild(d);");
  const label = {};
  const checked = [];
  const d = {querySelector:()=>label, classList:{toggle:(key,value)=>checked.push([key,value])}};
  const it = {keep:false};
  let repaints=0, groupRepaints=0;
  vm.runInNewContext(code, {d,it,ico:()=>"✓",
    paintDel:()=>{repaints++;}, paintGroupDelete:()=>{groupRepaints++;}});
  d.onclick();
  assert.equal(label.innerHTML, "✓ 保留");
  d.onclick();
  assert.equal(label.innerHTML, "点击保留");
  assert.deepEqual(checked, [["keep",true],["keep",false]]);
  assert.equal(repaints, 2);
  assert.equal(groupRepaints, 2);
});

test("LoRA hash hints preserve full paths and require a unique short name", () => {
  let requested;
  const context = vm.createContext({api:async (_url, options)=>{
    requested=JSON.parse(options.body).items.map(item=>item.hash);
    return {items:[]};
  }});
  vm.runInContext(source("frontend/js/lora-links.js"), context);
  const bind = (names, raw) => {
    const links=names.map(name=>({isConnected:true,dataset:{name}}));
    context.bindLoraLinks({querySelectorAll:()=>links}, {"Lora hashes":raw});
    return requested;
  };
  assert.deepEqual(bind(["portraits/style", "scenes\\Style.safetensors"],
    "Portraits\\style.safetensors: aaaaaaaa, scenes/style: bbbbbbbb"), ["aaaaaaaa","bbbbbbbb"]);
  assert.deepEqual(bind(["portraits/style", "scenes/style"], "style: bbbbbbbb"), ["",""]);
  assert.deepEqual(bind(["style"], "portraits/style: aaaaaaaa, scenes/style: bbbbbbbb"), [""]);
  assert.deepEqual(bind(["portraits/style"], "scenes/style: bbbbbbbb"), [""]);
  assert.deepEqual(bind(["portraits/style"], "style: aaaaaaaa"), ["aaaaaaaa"]);
  assert.deepEqual(bind(["style"], "portraits/style.safetensors: aaaaaaaa"), ["aaaaaaaa"]);
  assert.deepEqual(bind(["portraits/style"], "portraits/style: aaaaaaaa, portraits/style: bbbbbbbb"), [""]);
});

test("restore all releases sticky progress on success, failure, and closing the dialog", async () => {
  const code = section(source("frontend/js/extras.js"),
    '  dlg.body.querySelector("#tRestoreAll").onclick', '  dlg.body.querySelector("#tPurgeAll").onclick');
  for (const [outcome, kind] of Object.entries({success:"done", failure:"warn", close:"idle"})) {
    const progress = [];
    const btn = {isConnected:true};
    const mask = {isConnected:true};
    let finish;
    vm.runInNewContext(code, {
      items:[{key:"one",name:"one"},{key:"two",name:"two"}], stat:{},
      dlg:{body:{querySelector:()=>btn},mask}, confirmDialog:(_t,_m,cb)=>{finish=cb;},
      api:async()=>{
        if(outcome==="failure") throw new Error("fixture");
        if(outcome==="close") mask.isConnected=false;
        return {};
      },
      setBotState:(state,_msg,_action,sticky)=>progress.push([state,sticky]),
      toast:()=>{},toastErr:()=>{},refresh:()=>{},load:()=>{},S:{},window:{},
    });
    btn.onclick();
    await finish();
    assert.deepEqual(progress.at(-1), [kind,false]);
  }
});

test("overlay priority follows CSS stacking order and breaks ties by DOM order", () => {
  const entries = [
    {id:"setMask", z:400, idx:0},
    {id:"lb", z:350, idx:1},
    {id:"older", z:500, idx:2},
    {id:"newer", z:500, idx:3},
  ].map(item=>({...item, classList:{contains:()=>true},
    compareDocumentPosition(other){return this.idx<other.idx ? 4 : 2;}}));
  const window = {};
  let dialogs = [];
  vm.runInNewContext(section(source("frontend/js/app.js"), "window.mvTopOverlay = function", "/* ε-2"), {
    window, Node:{DOCUMENT_POSITION_FOLLOWING:4}, getComputedStyle:e=>({zIndex:e.z}),
    document:{getElementById:id=>entries.find(e=>e.id===id), querySelectorAll:()=>dialogs},
  });
  assert.equal(window.mvTopOverlay().id, "setMask");
  dialogs = entries.slice(2);
  assert.equal(window.mvTopOverlay().id, "newer");
});

test("host controls recover through LAN status after startup reads fail and block remote writes", async () => {
  const settings=source("frontend/js/settings.js");
  const controls=new Map(), state={readonly:null};
  const retries=[], posts=[];
  let lanStatus=null, infoReads=0;
  const lookup=id=>{
    if(!controls.has(id)) controls.set(id,{
      value:"", dataset:{}, removeAttribute:()=>{},
      addEventListener(name,fn){this[name]=fn;},
    });
    return controls.get(id);
  };
  const selectors=["#delModeSel","#dlDirInp","#dlDirSave","#trashKeepDays","#nsfwThr","#nsfwModelSel"];
  const context=vm.createContext({
    S:state, $:lookup, nsfwOn:()=>true, window:{}, DEL_MODE:"app",
    document:{getElementById:id=>lookup("#"+id), body:{classList:{toggle:()=>{}}}},
    setTimeout:fn=>retries.push(fn),
    api:async (url,options)=>{
      if(url==="/api/info"){infoReads++; throw new Error("startup offline");}
      if(url==="/api/lan"){
        if(lanStatus===null) throw new Error("startup offline");
        return {on:false,readonly:lanStatus};
      }
      posts.push([url,JSON.parse(options.body)]);
      return {download_dir:"D:/export",delete_mode:"system"};
    },
    setBotState:()=>{}, toastErr:()=>{},toast:()=>{},
  });
  vm.runInContext(section(settings,"function updateHostControls()","/* 3b. 重启程序"),context);
  vm.runInContext(settings.slice(settings.indexOf("(function bindLan(){")),context);
  await flush();
  retries.splice(0).forEach(retry=>retry());
  await flush();
  assert.equal(infoReads,4);
  assert.equal(state.readonly,null);
  assert.ok(selectors.every(id=>lookup(id).disabled));

  lanStatus=true;
  await lookup("#tabData").click();
  assert.equal(state.readonly,true);
  assert.ok(selectors.every(id=>lookup(id).disabled));
  lookup("#delModeSel").value="system";
  lookup("#delModeSel").onchange();
  lookup("#dlDirInp").value="D:/export";
  await lookup("#dlDirSave").onclick();
  assert.deepEqual(posts,[]);

  lanStatus=false;
  await lookup("#tabData").click();
  assert.equal(state.readonly,false);
  assert.ok(selectors.every(id=>!lookup(id).disabled));
  await lookup("#dlDirSave").onclick();
  lookup("#delModeSel").onchange();
  await flush();
  assert.deepEqual(posts,[["/api/prefs",{download_dir:"D:/export"}],["/api/prefs",{delete_mode:"system"}]]);
});

test("solo uploads show the HTTP reason when the error body is not JSON", async () => {
  const viewer=source("frontend/js/viewer.js");
  const context=vm.createContext({
    AbortController, setTimeout, clearTimeout,
    fetch:async ()=>({ok:false,status:413,statusText:"Payload Too Large",
      json:async ()=>{throw new SyntaxError("not JSON");}}),
  });
  vm.runInContext(section(viewer,"async function soloPostOne(file)","/* 收一批文件"),context);
  await assert.rejects(context.soloPostOne({type:"image/png"}),{message:"Payload Too Large"});
});

test("an invalid drop preserves the upload already in progress", async () => {
  const state={solo:null};
  const notices=[];
  let finish;
  const context=vm.createContext({
    S:state, document:{body:{classList:{add:()=>{},toggle:()=>{}}}},
    SOLO_MAX:1024, SOLO_BATCH_MAX:20, soloKind:file=>file.name.endsWith(".png")?"image":"other",
    soloPostOne:()=>new Promise(resolve=>{finish=resolve;}),
    clearSoloView:()=>{},clearScramblePreviews:()=>{},openLb:async ()=>{},
    setBotState:()=>{},hasGenMeta:()=>false,toast:message=>notices.push(message),
  });
  const viewer=source("frontend/js/viewer.js");
  vm.runInContext(section(viewer,"let _soloGen=0;","function uploadSolo(file)"),context);
  const active=context.uploadSoloMany([{name:"valid.png",size:1}]);
  await context.uploadSoloMany([{name:"bad.txt",size:1}]);
  assert.match(notices[0],/bad\.txt/);
  finish({name:"valid.png"});
  await active;
  assert.equal(state.solo.items[0].name,"valid.png");
});

test("the latest solo upload wins when an older file completes last", async () => {
  const state = {solo:null};
  const opened = [];
  const pending = new Map();
  const body = {classList:{add:()=>{},toggle:()=>{}}};
  const context = vm.createContext({
    S:state, document:{body}, SOLO_MAX:1024, SOLO_BATCH_MAX:20, soloKind:()=>"image",
    soloPostOne:file=>new Promise(resolve=>pending.set(file.name,resolve)),
    clearSoloView:()=>{state.solo=null;}, clearScramblePreviews:()=>{},
    openLb:async (index,solo)=>opened.push([state.solo.items[index].name,solo]),
    setBotState:()=>{}, hasGenMeta:()=>false, toast:()=>{},
  });
  vm.runInContext(section(source("frontend/js/viewer.js"), "let _soloGen=0;", "function uploadSolo(file)"),context);
  const older = context.uploadSoloMany([{name:"old",size:1}]);
  const newer = context.uploadSoloMany([{name:"new",size:1}]);
  pending.get("new")({name:"new"});
  await newer;
  pending.get("old")({name:"old"});
  await older;
  assert.deepEqual(opened,[["new",true]]);
  assert.equal(state.solo.items[0].name,"new");
});

test("desktop shell keeps the trusted origin private and accepts messages from the ready frame", async () => {
  const base="http://127.0.0.1:8765";
  const events={}, classes=[], calls=[];
  const frame={
    src:"about:blank", contentWindow:{},
    classList:{add:mark=>classes.push(mark)},
    addEventListener:(name,fn)=>{events[name]=fn;},
  };
  const elements={
    "app-frame":frame,
    boot:{classList:{add:mark=>classes.push(mark)},addEventListener:()=>{}},
    winctrls:{querySelectorAll:()=>[]},
  };
  const context=vm.createContext({
    window:{__TAURI__:{
      window:{getCurrentWindow:()=>({startDragging:()=>calls.push("drag")})},
      core:{invoke:async name=>{calls.push(name);return {url:base};}},
    },addEventListener:(name,fn)=>{events[name]=fn;}},
    document:{getElementById:id=>elements[id]},location:{href:"http://tauri.localhost/"},
    URL, console:{warn:()=>{}},setTimeout:fn=>fn(),
  });
  vm.runInContext(source("tauri-app/frontend/app.js"),context);
  events.load();
  assert.deepEqual(classes,[]);
  await flush();
  assert.equal(frame.src,base+"/");
  assert.equal(vm.runInContext("typeof cmvOrigin",context),"undefined");
  events.load();
  assert.deepEqual(classes,["ready","hide","gone"]);
  events.message({origin:base,source:{},data:{mv:"drag"}});
  events.message({origin:"https://example.test",source:frame.contentWindow,data:{mv:"drag"}});
  events.message({origin:base,source:frame.contentWindow,data:{mv:"drag"}});
  assert.deepEqual(calls,["desktop_startup_state","desktop_frontend_loaded","drag"]);
});

test("tag renames keep included and excluded filters mutually exclusive", () => {
  const tags=source("frontend/js/tags.js");
  const context=vm.createContext({
    S:{}, TAG_FILTER:["old"], TAG_EXCLUDE:["new","other"],
    renderChips:()=>{},setTagFilter:()=>{},renderTagPanel:()=>{},
  });
  vm.runInContext(section(tags,"function applyTagRenameLocal(map)","/* 把「旧名→新名」的清单"),context);
  context.applyTagRenameLocal(new Map([["old","new"]]));
  assert.deepEqual([...context.TAG_FILTER],["new"]);
  assert.deepEqual([...context.TAG_EXCLUDE],["other"]);
});

// Exercise the real filter, renderMore, batch and input handlers with controllable I/O and timers.
function searchGrid(){
  const noop=()=>{}, nodes=new Map(), timers=new Map(), requests=[];
  const $=id=>{
    if(!nodes.has(id)) nodes.set(id,{value:"",dataset:{},classList:{toggle:noop}});
    return nodes.get(id);
  };
  $("#q").value="nature"; $("#qmode").value="prompt";
  const grid={
    children:[], set innerHTML(_){this.children=[];},
    appendChild(el){this.children.push(...(el.fragment || [el]));},
    addEventListener:noop, querySelectorAll:()=>[],
  };
  const photos=["one/A.png","two/A.png","C.png"].map(path=>({
    path, name:path.split("/").pop(), type:"image", mtime:100,
  }));
  const S={path:"root", view:photos, items:photos, dirs:[], idx:-1,
    filters:{type:"all",favcat:"*",markState:"*"}, metaMap:{}};
  const context=vm.createContext({
    $,S,grid,window:{},lb:{classList:{contains:()=>!!context.shown}}, viewGen:7,
    document:{createElement:()=>({appendChild:noop}),getElementById:id=>$("#"+id),
      createDocumentFragment:()=>({fragment:[],appendChild(el){this.fragment.push(el);}})},
    api:(url,{signal})=>new Promise(resolve=>requests.push({url,signal,resolve})),
    URLSearchParams,AbortController, clearTimeout:id=>timers.delete(id),
    setTimeout:(fn,ms)=>{timers.set(ms,fn);return ms;},
    curItem:()=>S.view[S.idx], closeLb:()=>{context.shown=false;run("lbSession=null");},
    tagFilterActive:false,TAG_FILTER:[],TAG_EXCLUDE:[],favMode:false,libMode:"",
    TL_COLLAPSED:{},TL_SHOWN:{},TL_ROWIDX:{},TL_GROUPS:[],TL_CAP:20,TL_GRAIN:"day",
    FMTS:new Set(),WFK:"",NSFW_MODE:"show",nsfwReady:()=>false,VIEW_MODE:"grid",
    FLOW:false,PAGE:1,PER:10,BATCH:2,innerHeight:600,POS_SIG:null,FILT_SIG:null,
    metaLoading:false,metaErrAt:0,vObs:{disconnect:noop},closeCmp:noop,
    sent:{getBoundingClientRect:()=>({top:5000})},gridSyncRoving:noop,mvCvMeasureSoon:noop,
    needBackCard:()=>false, card:i=>({dataset:{p:S.view[i].path}}), EMPTY_IC:{search:noop},
    ico:noop,esc:String,toast:noop,recountFmt:noop,announceCount:noop,renderPager:noop,renderTlUI:noop,
  });
  const run=code=>vm.runInContext(code,context);
  run(section(source("frontend/js/state.js"),"function patchMediaItem(","/* ---------- 删除去向"));
  run(source("frontend/js/filters.js"));
  run(section(source("frontend/js/viewer.js"),"let lbTok=0;","/* V52"));
  run(section(source("frontend/js/batch.js"),"let batchOn=false;",'$("#bExp").onclick='));
  run(section(source("frontend/js/gallery.js"),"function emptyState(","let _cvH ="));
  run(section(source("frontend/js/nav.js"),'$("#qmode").onchange=', 'document.addEventListener("keydown"'));
  run("batchOn=true; syncSideNavs=renderChips=()=>{};");
  const search=async(results,building=false)=>{
    const pending=context.promptSearch("nature");
    requests.at(-1).resolve({results,building,total:3,done:1});
    await pending;
  };
  const open=i=>{ S.idx=i; context.shown=true; run("lbSession={path:curItem().path,lbTok:++lbTok}"); };
  return {context,$,S,run,open,photos,search,timers,requests,grid,
    cards:()=>grid.children.map(c=>c.dataset?.p).filter(Boolean),selected:()=>[...run("batchSel")]};
}

test("index rebuild preserves incremental cards and disables all empty-page submissions", async()=>{
  const {search,$,photos,grid,cards,selected,context}=searchGrid();
  await search([],true);
  assert.match(grid.children[0].innerHTML,/索引正在重建/);
  assert.doesNotMatch($("#count").textContent,/命中 0/);
  $("#bAll").onclick();
  assert.deepEqual(selected(),[]);
  await search(photos,true);
  assert.match($("#count").textContent,/索引重建中/);
  assert.deepEqual(cards(),photos.map(x=>x.path));
  $("#bAll").onclick();
  assert.deepEqual(selected(),cards());
  const confirmation=context.batchSnapshot();
  await search([],true);
  assert.equal(context.batchHiddenCount(),3);
  assert.ok(!confirmation.current());
  for(const id of ["#bAll","#bDel","#bTag","#bExp","#bCmp"]) assert.equal($(id).disabled,true);
  await search(photos);
  assert.deepEqual(selected(),cards());
  assert.equal(context.batchHiddenCount(),0);
  assert.match($("#count").textContent,/命中 3/);
  assert.equal($("#bDel").disabled,false);
});

test("batch selects unfolded current page media, independent of virtual card mounting",async()=>{
  const {context,search,$,photos,cards,selected}=searchGrid();
  context.PER=2;
  await search(photos);
  $("#bAll").onclick();
  assert.deepEqual(selected(),["one/A.png","two/A.png"]);
  context.PAGE=2;
  await search(photos);
  assert.equal(context.batchHiddenCount(),2);
  $("#bAll").onclick();
  assert.equal(selected().length,3);
  $("#bNone").onclick();
  context.FLOW=true;
  await search(photos);
  assert.equal(cards().length,2);
  $("#bAll").onclick();
  assert.equal(selected().length,3);
  context.VIEW_MODE="time";
  await search(photos);
  context.TL_COLLAPSED[context.TL_GROUPS[0].gkey]=true;
  await search(photos);
  $("#bNone").onclick(); $("#bAll").onclick();
  assert.deepEqual(selected(),[]);
});

test("changing input rejects stale responses before debounce and cancels pending rebuild polls",async()=>{
  const {context,$,photos,requests,timers,search,cards}=searchGrid();
  const pending=context.promptSearch("nature");
  $("#q").value=""; $("#q").oninput();
  assert.equal(requests[0].signal.aborted,true);
  requests[0].resolve({results:[photos[2]]});
  await pending;
  assert.deepEqual(cards(),[]);
  timers.get(220)();
  assert.equal(cards().length,3);
  $("#q").value="nature";
  await search([photos[2]],true);
  const retry=timers.get(800);
  $("#q").value="type:image"; $("#q").oninput();
  assert.equal(timers.has(800),false);
  retry(); timers.get(220)();
  assert.equal(requests.length,2);
  assert.equal(cards().length,3);
  assert.equal(context.viewGen,7);
});

test("search follows the displayed full path at response time and ignores solo sessions",async()=>{
  const {context,photos,requests,open,S,search}=searchGrid();
  const pending=context.promptSearch("nature");
  open(0); open(1);
  requests[0].resolve({results:[photos[1],photos[2]]});
  await pending;
  assert.equal(context.lbItem().path,"two/A.png");
  assert.equal(S.idx,0);
  await search([photos[0]]);
  assert.equal(context.shown,false);
  assert.equal(S.idx,-1);
  open(0); S.solo={idx:0,items:[photos[0]]};
  await search([photos[2]]);
  assert.equal(context.shown,true);
  assert.equal(S.solo.idx,0);
});

test("prompt scope follows the library and stale metadata cannot change the new view",async()=>{
  const {context,$,photos,requests,search,S}=searchGrid();
  context.favMode=true; S.filters.favcat="picked";
  await search([photos[0]]);
  assert.deepEqual(Object.fromEntries(new URL(requests[0].url,"http://localhost").searchParams),
    {q:"nature",scope:"fav",cat:"picked"});
  context.favMode=false; context.libMode="marked"; S.filters.markState="review";
  $("#fModel").value="sample";
  const pending=context.promptSearch("nature");
  requests[1].resolve({results:[photos[2]]});
  await flush();
  assert.deepEqual(Object.fromEntries(new URL(requests[1].url,"http://localhost").searchParams),
    {q:"nature",scope:"marked",state:"review"});
  assert.equal(requests[2].url,"/api/meta_batch");
  $("#q").value=""; $("#q").oninput();
  assert.equal(requests[2].signal.aborted,true);
  requests[2].resolve({[photos[2].path]:{model:"sample"}});
  await pending;
  assert.deepEqual(S.metaMap,{});
  assert.equal(S.view[0],photos[0]);
});

test("reopening the same path invalidates delete confirmation and delayed tag events",async()=>{
  const {context,run,open,$,requests,photos}=searchGrid();
  let confirm;
  Object.assign(context,{delTipWhere:()=>"",confirmDialog:(_title,_text,cb)=>{confirm=cb;}});
  run(section(source("frontend/js/nav.js"),"let _delBusy = false;",'$("#btnOpenFolder").onclick'));
  run(source("frontend/js/tags.js"));
  const redraws=[];
  Object.assign(context,{syncCardTags:it=>redraws.push(it.path),renderTagPanel:assert.fail,
    refreshTagStats:()=>{},refreshStatsSoon:()=>{}});
  open(0);
  const old=run("lbSession");
  $("#btnDel").onclick();
  const pending=context.tagAdd(old,"old");
  context.S.items=photos.map(it=>({...it}));
  open(1); open(0);
  await confirm();
  await context.tagAdd(old,"late");
  assert.equal(requests.length,1);
  requests[0].resolve({tags:["old"]});
  await pending;
  assert.deepEqual(redraws,[photos[0].path]);
  assert.deepEqual(photos[0].tags,["old"]);
  assert.deepEqual(context.S.items[0].tags,["old"]);
  assert.equal(context.S.items[1].tags,undefined);
});

test("parseQuery and queryFilter handle lora, exclusions, empty operators and single-key dedup", () => {
  const {context, S} = searchGrid();
  const parsed = context.parseQuery('model:old model:flux lora:soft,detail -lora:bad -tag:wip -name:draft model: tag:, hero');
  assert.equal(parsed.model, "flux");
  assert.deepEqual([...parsed.lora], ["soft", "detail"]);
  assert.deepEqual([...parsed.notLora], ["bad"]);
  assert.deepEqual([...parsed.notTag], ["wip"]);
  assert.deepEqual([...parsed.notName], ["draft"]);
  assert.equal(parsed.text, "hero");
  const modelParts = parsed.parts.filter(p => p.key === "model" && !p.neg);
  assert.equal(modelParts.length, 1);
  assert.equal(modelParts[0].value, "flux");
  assert.equal(modelParts[0].raw, "model:flux");
  assert.ok(parsed.parts.every(p => p.value && p.raw !== "tag:,"));

  const items = [
    {path:"a.png", name:"hero_01.png", type:"image", tags:["keep"]},
    {path:"b.png", name:"hero_02.png", type:"image", tags:["keep"]},
    {path:"c.png", name:"draft_03.png", type:"image", tags:["keep"]},
    {path:"d.png", name:"hero_04.png", type:"image", tags:["wip"]},
  ];
  S.metaMap = {
    "a.png": {model:"flux-dev", loras:["soft_glow.safetensors", "detail_xl.safetensors"]},
    "b.png": {model:"flux-dev", loras:["soft_glow.safetensors", "detail_xl.safetensors", "bad_lora.safetensors"]},
    "c.png": {model:"flux-dev", loras:["soft_glow.safetensors", "detail_xl.safetensors"]},
    "d.png": {model:"flux-dev", loras:["soft_glow.safetensors", "detail_xl.safetensors"]},
  };
  const filtered = context.queryFilter(items, parsed);
  assert.deepEqual(filtered.map(x => x.path), ["a.png"]);
});

test("syncCardTagsInto preserves tinted .ct pill classes matching gallery cards", () => {
  const row = {innerHTML:""};
  const cardEl = {querySelector: sel => sel === ".crdtags .tgs" ? row : null};
  const ctx = vm.createContext({
    LIST_VIEW: false,
    tagClass: t => "tc-" + t.length,
    esc: s => String(s).replace(/</g, "&lt;"),
  });
  vm.runInContext(section(source("frontend/js/tags.js"),
    "function syncCardTagsInto(cardEl, it)", "/* 卡片构建时若带标签"), ctx);
  ctx.syncCardTagsInto(cardEl, {tags:["角色/八奈见", "光影", "隐藏溢出"]});
  assert.match(row.innerHTML, /class="ct tc-6">八奈见<\/span>/);
  assert.match(row.innerHTML, /class="ct tc-2">光影<\/span>/);
  assert.match(row.innerHTML, /class="ct more">\+1<\/span>/);
  assert.doesNotMatch(row.innerHTML, /class="ctd"/);
});

test("compare prompt diff highlights unique tokens and collapses shared tokens safely", () => {
  const ctx = vm.createContext({
    esc: s => String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"),
  });
  vm.runInContext(section(source("frontend/js/viewer.js"),
    "function _cmpPromptDiffHtml(texts, idx)", "async function loadCmpDiff"), ctx);
  const htmlA = ctx._cmpPromptDiffHtml(["1girl, sunlit pier, <script>", "1girl, snowy window"], 0);
  const htmlB = ctx._cmpPromptDiffHtml(["1girl, sunlit pier, <script>", "1girl, snowy window"], 1);
  assert.match(htmlA, /class="cd-tok-add">sunlit pier<\/span>/);
  assert.match(htmlA, /class="cd-tok-add">&lt;script&gt;<\/span>/);
  assert.match(htmlA, /另有 1 个相同词条/);
  assert.match(htmlB, /class="cd-tok-add">snowy window<\/span>/);
  assert.doesNotMatch(htmlB, /sunlit pier/);
});

test("bridge records drop separately from ack so failed workflow loads replay drop on redelivery", async () => {
  const reports = [];
  let pulls = 0;
  const client = bridge({
    manual: "http://127.0.0.1:8765",
    app: {loadGraphData: async () => { throw new Error("bad graph"); }},
    fetch: async (url, init) => {
      const u = new URL(url);
      if (u.pathname === "/api/pull") {
        pulls++;
        return response(pulls <= 4 ? {seq: 7, claim: "c" + pulls, workflow: {nodes: []}} : {seq: 0});
      }
      if (u.pathname === "/api/pull/ack" || u.pathname === "/api/pull/nack" || u.pathname === "/api/pull/drop") {
        reports.push([u.pathname, Number(u.searchParams.get("seq")), u.searchParams.get("claim")]);
      }
      return response({ok: true});
    },
  });
  for (let i = 0; i < 4; i++) {
    client.visible();
    await flush();
  }
  assert.deepEqual(reports.map(r => r[0]), ["/api/pull/nack", "/api/pull/nack", "/api/pull/drop", "/api/pull/drop"]);
  assert.equal(reports[3][1], 7);
  assert.equal(reports[3][2], "c4");
});

test("desktop shell handles shell-ready idempotently, listens to startup event, and allows selecting text in bootErr", async () => {
  const base = "http://127.0.0.1:8770";
  const events = {}, bootEvents = {}, tauriListeners = {}, classes = [], calls = [];
  const frame = {
    src: "about:blank", contentWindow: {},
    classList: {add: mark => classes.push(mark)},
    addEventListener: (name, fn) => { events[name] = fn; },
  };
  const elements = {
    "app-frame": frame,
    boot: {
      classList: {add: mark => classes.push(mark)},
      addEventListener: (name, fn) => { bootEvents[name] = fn; },
    },
    winctrls: {querySelectorAll: () => []},
  };
  const ctx = vm.createContext({
    window: {
      __TAURI__: {
        window: {getCurrentWindow: () => ({startDragging: () => calls.push("drag")})},
        core: {invoke: async name => { calls.push(name); return {}; }},
        event: {listen: (name, fn) => { tauriListeners[name] = fn; return Promise.resolve(); }},
      },
      addEventListener: (name, fn) => { events[name] = fn; },
    },
    document: {getElementById: id => elements[id]},
    location: {href: "http://tauri.localhost/"},
    URL, console: {warn: () => {}},
    setTimeout: (fn, ms) => { if (ms !== 250) fn(); },
  });
  vm.runInContext(source("tauri-app/frontend/app.js"), ctx);
  await flush();
  // Clicking inside #bootErr must NOT trigger window drag; outside #bootErr must trigger drag
  bootEvents.mousedown({button: 0, target: {closest: sel => sel === "#bootErr" ? {} : null}});
  bootEvents.mousedown({button: 0, target: {closest: () => null}});
  assert.deepEqual(calls.filter(c => c === "drag"), ["drag"]);
  // Event-driven startup ready immediately navigates iframe
  assert.equal(typeof tauriListeners["cmv-startup-ready"], "function");
  tauriListeners["cmv-startup-ready"]({payload: base});
  assert.equal(frame.src, base + "/");
  // Both shell-ready postMessage and iframe load fire -> desktop_frontend_loaded called only once
  events.message({origin: base, source: frame.contentWindow, data: {mv: "shell-ready"}});
  events.load();
  assert.deepEqual(classes, ["ready", "hide", "gone"]);
  assert.equal(calls.filter(c => c === "desktop_frontend_loaded").length, 1);
});

test("darkroom skin does not shadow #batchBar.on or #vidBar.on with display:none", () => {
  const css = source("frontend/css/skin-darkroom.css");
  const batchBlock = section(css, 'html[data-skin="darkroom"] #batchBar{', "}");
  const vidBlock = section(css, 'html[data-skin="darkroom"] #vidBar{', "}");
  assert.doesNotMatch(batchBlock, /display\s*:\s*none/i);
  assert.doesNotMatch(vidBlock, /display\s*:\s*none/i);
});

test("sidebar multi-select LORA_FILTER supports AND and OR matching", () => {
  const {context, S, run} = searchGrid();
  const items = [
    {path:"a.png", type:"image"},
    {path:"b.png", type:"image"},
    {path:"c.png", type:"image"},
  ];
  S.metaMap = {
    "a.png": {loras:["krea/soft.safetensors", "krea/detail.safetensors"]},
    "b.png": {loras:["krea/soft.safetensors"]},
    "c.png": {loras:["other.safetensors"]},
  };
  run('LORA_FILTER = ["krea/soft.safetensors", "krea/detail.safetensors"]; LORA_MODE = "and";');
  assert.deepEqual(context.metaFilter(items, true).map(x => x.path), ["a.png"]);
  run('LORA_MODE = "or";');
  assert.deepEqual(context.metaFilter(items, true).map(x => x.path), ["a.png", "b.png"]);
});
