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
    lb:{classList:{contains:()=>true}}, curList:()=>state.view, curIdx:()=>state.idx,
    curItem:()=>gone, pickSuccessorPath:()=>other.path, delTipWhere:()=>"",
    confirmDialog:(_title,_message,callback)=>callback(), api:async()=>({ok:true}),
    noteDeleteMeta:()=>{}, applyFilter:()=>{state.view=state.tagView.slice();},
    focusAfterViewRebuild:path=>calls.push(path), mvNoteLbDelete:path=>calls.push(path),
    window:{mvUpdateTrashBadge:()=>calls.push("badge")}, refreshStatsSoon:()=>{},
    delIsSystem:()=>false, delDoneMsg:()=>"", toastAction:()=>{}, toast:assert.fail,
  });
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

/* 2026-12-11 主人报障：升级到 test04 后搜 tifa 显示 0 个，过一会儿又出来了。
   真因是解析器版本变更触发重扫，重建期 /api/search 只能回空集 —— 但界面当时
   只把 #count 写成「索引中 N/M · 命中 0」，网格空白，读起来就是搜索坏了。
   这条钉住：建索引期间必须给「索引正在重建」空状态，且不许说「命中 0」。 */
test("prompt search explains an ongoing index rebuild instead of reporting zero hits", () => {
  const text = source("frontend/js/filters.js");
  // ① 空状态必须排在 renderMore() 之后：它在没结果时会 grid.innerHTML="" 并画
  //    「当前筛选条件下没有内容」，放前面会被抹掉。
  assert.match(text, /renderMore\(\);\s*\/\* 2026-12-11（主人报障/);
  // ② 建索引分支：先清空（盖掉 renderMore 那句误导文案），再放自己的空状态。
  assert.match(text, /if\(j\.building\)\{\s*grid\.innerHTML="";\s*grid\.appendChild\(emptyState\(\s*"索引正在重建"/);
  // ③ #count 在建索引期间改口径，不能再出现「命中」。
  //    只看三元表达式的 **true 分支**（到 `: (_tlOn` 为止）—— 后面的正常分支
  //    本来就该写「命中 N 项」。
  const at = text.indexOf('$("#count").textContent=j.building');
  assert.ok(at > 0, "#count 的 building 分支不见了");
  const seg = text.slice(at, text.indexOf('_tlOn', at));
  assert.match(seg, /索引重建中/, "#count 应直说「索引重建中」");
  assert.ok(!/命中/.test(seg), "建索引期间 #count 不得出现「命中」（那是空集，不是没匹配）");
});
