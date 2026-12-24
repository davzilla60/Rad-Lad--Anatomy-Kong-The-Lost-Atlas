// Plays the World 2 tutorial by itself, for checking. In the preview (_preview.html#editor), with the menu showing, run
//   await (await import("./cinematic/muscles/playtest.js")).default(wrongFirst)
// It steps the game's own clock with held keys, so ten questions take seconds. Reload the page afterwards.
export default async function(wrongFirst, shots){
  const G = window, W_ = G.eval;                              // the game's own top-level names
  const get = n => W_(n), S = get("S"), out = { log:[], heard:[], falls:0 }, REAL = get("update"), $ = i => document.getElementById(i);
  W_("update = function(){}"); const ob = get("bark"); G.__b = (id, o) => { out.heard.push(id); return ob(id, o); }; W_("bark = window.__b");
  const tick = async n => { for (let i = 0; i < n; i++){ REAL(1 / 60); await null; await null; await null; await null; } };
  const P = () => get("P"), LV = get("LV"), K = o => { G.__k = o; W_("KEY = window.__k"); }, press = k => { get("PRESS")[k] = true; };
  const snap = n => { if (!shots) return; get("render")(); const c = document.createElement("canvas"); c.width = 576; c.height = 336; c.getContext("2d").drawImage($("cv"), 0, 0, 576, 336); shots[n] = c; };
  const solid = get("solidAt"), top = get("topAt");
  const floor = x => { const p = P(), tx = Math.floor(x / 16), ty = Math.floor((p.y + 2) / 16); return solid(tx, ty) || top(tx, ty) || LV.ents.some(e => e.kind === "mover" && !(e.gone > 0) && x >= e.x && x <= e.x + e.n * 16 && Math.abs(e.y - p.y) < 10); };
  async function run(toX, secs){ let stuck = 0, last = -1, was = S.mode; const key = { right:true }; K(key);
    for (let f = 0; f < secs * 60; f++){ const p = P(), c = p.x / 16; if (c >= toX) return "x"; if (S.mode === "quiz") return "quiz"; if (S.mode !== "play" && S.mode !== "ko") return S.mode;
      if (S.mode === "ko" && was !== "ko") { out.falls++; out.log.push("fell " + c.toFixed(1)); } was = S.mode;
      const k = key; k.right = true; k.up = false;
      if (c >= 78.6 && c < 84 && p.ground && p.roll <= 0 && !get("lowRoof")()) press("roll");
      if (c > 177 && c < 182.2 && (p.climb || (c < 181.4 && p.y > 6.2 * 16))){ if (p.climb){ k.right = false; k.up = true; if (p.y < 5.2 * 16){ k.up = false; k.right = true; press("jump"); k.jump = true; } } else if (c > 179.5 && p.ground){ press("jump"); k.jump = true; } }
      else if (LV.disp.rf.done && c >= 122.5 && c < 126 && p.y > 4.6 * 16){ k.right = p.x < 124.3 * 16; if (p.y > 11.5 * 16){ press("jump"); k.jump = true; } }
      else { stuck = p.ground && Math.abs(p.x - last) < .02 ? stuck + 1 : 0; if ((p.ground && !(p.roll > 0) && c > 58 && !floor(p.x + 9)) || stuck > 6){ press("jump"); k.jump = true; stuck = 0; } else if (p.vy >= 0) k.jump = false; }
      last = p.x; await tick(1); }
    return "stuck at " + (P().x / 16).toFixed(1) + "," + (P().y / 16).toFixed(1); }
  [...document.querySelectorAll("#edLevels button")].find(b => /^World 2 tutorial/.test(b.textContent)).click();
  for (let i = 0; i < 400 && S.mode !== "play"; i++){ await tick(2); await new Promise(r => setTimeout(r, 10)); }
  for (const s of get("MX").st){ const r = await run(s.disp + 6, 60); if (r !== "quiz"){ out.log.push(s.q + ": " + r); break; }
    await tick(wrongFirst === "wait" ? 60 * 45 : 30); const q = get("QZ").q, ans = q.pick ? q.pick[0] : q.n, B = () => [...$("qOpts").children];
    if (wrongFirst) for (const b of B().filter(b => b.dataset.o !== ans)){ b.click(); await tick(20); if (S.mode !== "quiz") out.log.push("closed on a wrong answer"); }
    B().find(b => b.dataset.o === ans).click(); await tick(120); $("qGo").click(); await tick(120); if (get("QZ").view !== "scan") out.log.push(s.q + ": no scan"); $("qGo").click(); await tick(50); snap(s.q); await tick(60); }
  const r = await run(329, 60); if (r !== "x") out.log.push("overlook: " + r); snap("overlook");
  for (let i = 0; i < 60 * 90 && !(S.mode === "play" && out.heard.includes("me_10")); i++){ await tick(1); if (!i) K({}); if (get("P").x / 16 < 328.2 && S.mode === "play") K({ right:true }); if (out.heard.includes("me_5") && !out.tw){ out.tw = 1; await tick(80); snap("tower"); } }
  snap("goodbye"); const e = await run(346, 20); await tick(240); snap("end");
  Object.assign(out, { last:e, mode:S.mode, card:$("end").classList.contains("on"), stats:$("eStats").innerText.replace(/\n/g, " "), hearts:S.hearts, marker:!!S.unlocked.muscle }); return out;
}
