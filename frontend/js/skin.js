/* ComfyMediaViewer · js/skin.js
 *
 * 皮肤开关（2026-12-03）。
 *
 * 为什么单独一个文件、而且放在 <head> 里**不加 defer**：
 *   皮肤的样式是靠 <html data-skin="…"> 这个属性选中的，属性落得比样式表晚，
 *   暗房皮肤就会先闪一帧经典版（FOUC）。所以这个小脚本必须是同步阻塞的，
 *   而且在任何样式表之前执行完 —— 它只读一次 localStorage、写一个属性，代价极小。
 *
 * 约定：
 *   · classic（默认）= 仓库里原有 CSS 的原样效果，一条覆盖规则都不命中；
 *   · darkroom        = css/skin-darkroom.css 覆盖层（新皮肤）。
 *   新增皮肤时只改 KNOWN 与本文件，不要往这里塞具体样式。
 */
(function () {
  "use strict";

  var KEY = "mv.skin";
  var DEFAULT = "classic";
  var KNOWN = { classic: 1, darkroom: 1 };

  function normalize(name) {
    return Object.prototype.hasOwnProperty.call(KNOWN, name) ? name : DEFAULT;
  }

  function saved() {
    try {
      return normalize(localStorage.getItem(KEY) || DEFAULT);
    } catch (e) {
      return DEFAULT;             // 隐私模式 / 存储被禁：退回默认皮肤，不抛错
    }
  }

  function apply(name) {
    var n = normalize(name);
    document.documentElement.setAttribute("data-skin", n);
    return n;
  }

  /* 记住并应用。返回实际生效的皮肤名（非法值会被规范化成 classic）。 */
  function set(name) {
    var n = apply(name);
    try { localStorage.setItem(KEY, n); } catch (e) { /* 存不住也不影响本次会话 */ }
    return n;
  }

  apply(saved());

  window.mvSkin = function () {
    return document.documentElement.getAttribute("data-skin") || DEFAULT;
  };
  window.mvSetSkin = set;
})();
