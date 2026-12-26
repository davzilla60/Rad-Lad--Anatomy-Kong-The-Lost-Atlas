/* ======================================================================
   THE ACORN OF REVELATION: the prize for beating the Wild Warden (src/warden.js).
   Throw it in any level: the enemy it hits is stunned and has to show its image. It does nothing in a boss fight.
   ====================================================================== */
S.acorn = load("acorn", false);
var AC = { cd:0, fly:null, hint:false }, ACD = 2.6;          // seconds before it is back in her hand
function acornOk(){ return S.acorn && !S.boss && !S.tut && LV.id !== "vault" && LV.id !== "mm" && LV.id !== "tut" && LV.theme !== "boss"; }
function acornHud(){ var on = acornOk(); $("hAcorn").hidden = !on; $("padC").hidden = !on; }
function acornStep(dt){
  var want = pressed("throw"), f = AC.fly; if (!acornOk()){ AC.fly = null; return; }
  if (AC.cd > 0){ AC.cd -= dt; if (AC.cd <= 0) SFX.play("token"); } var c = $("hAcornI"), k = Math.round(clamp(1 - AC.cd / ACD, 0, 1) * 20) / 20; if (c._k !== k){ c._k = k; c.style.opacity = k < 1 ? .25 + .45 * k : 1; }
  if (want && AC.cd <= 0 && !f && !P.climb){ AC.cd = ACD; AC.fly = f = { x:P.x + P.face * 6, y:P.y - 17, vx:P.face * 215 + P.vx * .35, vy:-105, t:0, tr:[] }; SFX.play("whoosh"); }
  if (!f) return;
  f.t += dt; f.vy += 430 * dt; f.x += f.vx * dt; f.y += f.vy * dt; f.tr.unshift([f.x, f.y]); if (f.tr.length > 14) f.tr.pop();
  var hit = null; LV.ents.forEach(function(e){ if (hit || !e.alive || e.dead) return; var b = acornBox(e); if (b && Math.abs(f.x - e.x) < b[0] && f.y < e.y + 4 && f.y > e.y - b[1]) hit = e; });
  if (hit){ acornHit(hit); AC.fly = null; return; }
  if (solidAt(Math.floor(f.x / T), Math.floor(f.y / T)) || f.vy > 0 && topAt(Math.floor(f.x / T), Math.floor(f.y / T)) && f.y % T < 6 || f.y > LV.rows * T + 20 || f.t > 2.5){ for (var i = 0; i < 7; i++) puff(f.x, f.y, i % 2 ? "#ffcf3a" : "#8a5a28"); SFX.play("clack"); AC.fly = null; }
}
// half width and height of what can be hit; null: the acorn goes through
function acornBox(e){
  switch (e.kind){
    case "crab": case "spiky": return [11, 15]; case "bat": case "bonebat": return [12, 16]; case "marksman": return [11, 30]; case "ribguard": return [12, 30];
    case "xskel": if (e.form) return e.hx === undefined || P.x > e.bar || P.x < e.left - 90 ? null : [DFOE[e.form].w / 2 + 7, 44 + (e.lift || 0)];
      return e.lv && P.x < e.x ? [12, 38] : null;
  }
  return null;
}
function acornHit(e){
  SFX.play("flash"); SFX.play("magic"); for (var i = 0; i < 16; i++) spark(e.x, e.y - 14); S.arrows = S.arrows.filter(function(a){ return Math.abs(a.x - e.x) > 60; });
  if (!AC.hint){ AC.hint = true; banner("REVEALED!", "Stunned: touch it to see its image"); }
  if (e.kind === "xskel" && e.form){                         // stop whatever it was doing, wherever it was
    e.lift = 0; e.bo = null; e.wv = []; e.deb = []; e.hitG = false; e.wh = 0; e.sp = [0]; e.thrown = false; (e.b || []).forEach(function(b){ b.live = false; }); if (e.form === "wrecker") e.k = 1;
    dfoeDizzy(e, e.form === "wrecker" || e.form === "plaque" ? 1e9 : 8); return;
  }
  if (e.kind === "xskel"){ e.up = 1; e.walking = false; e.wait = 1; e.ready = true; e.flash = FLASH; e.stars = S.t + 8; return; }
  e.stun = 8; e.aim = 0; e.flash = FLASH; e.turn = 0; if (e.kind === "bat" || e.kind === "bonebat") { e.homeY = e.kind === "bat" ? e.home0 === undefined ? e.y : e.home0 : e.hy === undefined ? e.y : e.hy; e.fv = 0; }
}
// a stunned enemy stands still; touching it brings up its image. True: nothing else for it to do this step
function acornHeld(e, dt){
  if (!(e.stun > 0)) return false;
  e.stun -= dt; if (e.flash > 0) e.flash -= dt;
  if (e.homeY !== undefined){                              // a bat drops to the ground, then flies back up
    if (e.stun < 1) e.y += (e.homeY - e.y) * Math.min(1, dt * 6); else { e.fv = Math.min(260, (e.fv || 0) + 700 * dt); var c = Math.floor(e.x / T), y2 = e.y + e.fv * dt, r = Math.floor(y2 / T); if (solidAt(c, r) || topAt(c, r) && e.y <= r * T + 1){ e.y = r * T; e.fv = 0; } else if (y2 < LV.rows * T - 6) e.y = y2; }
    if (e.stun <= 0){ e.y = e.homeY; e.homeY = undefined; if (e.kind === "bonebat" && e.hx !== undefined){ e.st = 2; e.u = 0; e.tx = e.x - e.hx; } }
  }
  if (S.mode === "play" && P.inv <= 0 && overlap(e, 16, e.kind === "marksman" || e.kind === "ribguard" ? 26 : 13)){ e.shown = true; challenge(e); }
  return true;
}
// one of this level's own images, those already named first
function acornQ(){
  var all = LV.ents.filter(function(e){ return e.kind === "xskel" && e.quiz; }).map(function(e){ return { q:PUZZLES[e.quiz], old:!e.alive }; }).filter(function(o){ return o.q && o.q.film && o.q.options && !o.q.steps && !o.q.pick && !o.q.mus; });
  var old = all.filter(function(o){ return o.old; }), a = (old.length ? old : all); if (!a.length) return nextQuestion(); var q = a[Math.floor(Math.random() * a.length)].q;
  return Object.assign({}, q, { explain:Array.isArray(q.explain) ? q.explain.join(" ") : q.explain, nudge:null });
}
function drawAcorn(cam){
  LV.ents.forEach(function(e){ if (!e.alive || !(e.stun > 0 || e.stars > S.t)) return; var x = e.x - cam; if (x < -30 || x > W + 30) return; wwStars(x, e.y - (e.kind === "marksman" || e.kind === "ribguard" || e.kind === "xskel" ? 36 : 21)); if (e.stun > 0 && e.flash > 0) drawFlash(x, e.y - 12, e.flash); if (e.stun > 0) add_(function(){ glow(x, e.y - 9, 20, "rgba(255,200,80,A)", .22 + .08 * Math.sin(S.t * 6)); }); });
  var f = AC.fly; if (!f) return; add_(function(){ f.tr.forEach(function(q, i){ glow(q[0] - cam, q[1], 7 - i * .4, "rgba(255,195,70,A)", .45 - i * .03); }); }); wwNut(f.x - cam, f.y, f.t * 13, .95, true);
}
