/* ======================================================================
   FOSSIL FALLS 1-7: THE DENTAL ROSTER
   Five creatures that carry an image, as the skeletons do (kind "xskel" with a "form"). Each has one attack; once it is spent the
   creature is dizzy for a while, its film flashes, and walking up to it opens the question. Nothing passes e.bar until it's answered.
     chomper  patrols, gapes, lunges          plaque   a sticky swarm: walk and it clings, roll and it's scrubbed off
     creeper  leaps out of a hollow tooth     wrecker  an impacted wisdom tooth heaving up, flinging rubble     raider  burrows, then bursts up
   ====================================================================== */
var DFOE = {
  chomper:{ name:"Chomper", tip:"It gapes, then lunges. Jump over it!", w:22, end:"The Chomper falls to bits" },
  plaque:{ name:"Plaque Pack", tip:"Walking gets you stuck. Roll to scrub them off!", w:22, end:"The Plaque Pack is scrubbed away" },
  creeper:{ name:"Cavity Creeper", tip:"It leaps from the hollow tooth. Keep moving!", w:20, end:"The Cavity Creeper falls to bits" },
  wrecker:{ name:"Wisdom Wrecker", tip:"Dodge the rubble until it wears itself out", w:44, end:"The Wisdom Wrecker falls to bits" },
  raider:{ name:"Root Raiders", tip:"Watch the bulge in the gum, then get clear!", w:16, end:"The Root Raiders fall to bits" }
};
function dfoeReset(e){ e.st = "idle"; e.u = 0; e.x = e.hx; e.lift = 0; e.cd = .3; e.n = 0; e.k = 0; e.deb = []; e.sp = [0]; e.tt = 0; e.dir = -1; e.b = []; e.flash = 0; e.bo = null; e.wv = []; e.hitG = false; e.wh = 0;
  if (e.form === "plaque") for (var i = 0; i < 7; i++) e.b.push({ x:e.hx - 92 + i * 15, ph:i * 1.7, live:true, f:i % 3 }); }
function dfoeEdge(x){ return LV.ents.some(function(q){ return q.form && q.alive && x > q.left - 10 && x < q.bar + 40; }); }          // other enemies keep out of a fight
function dfoeHit(x, y, w, h){ return S.mode === "play" && P.inv <= 0 && Math.abs(P.x - x) < (w + P.w) / 2 && P.y > y - h && P.y - ph() < y; }
function dfoeDizzy(e, stay){ e.st = "dizzy"; e.u = 0; e.stay = stay; e.flash = FLASH; SFX.play("flash"); }
function dfoeStep(e, dt){
  var F = DFOE[e.form], L = e.left, here = S.mode === "play" && P.x > L + 6 && Math.abs(P.y - e.y) < 90, dx = P.x - e.x, i, u;
  if (e.hx === undefined){ e.hx = e.x; dfoeReset(e); }
  if (e.flash > 0) e.flash -= dt;
  if (P.x > e.bar){ P.x = e.bar; if (P.vx > 0) P.vx = 0; }
  if (P.x < L - (fora() ? 130 : 50) && e.st !== "idle") dfoeReset(e);
  if (here && e.st === "idle") tipOnce(e.form, F.name.toUpperCase(), F.tip);
  e.u += dt;
  if (e.deb.length) debStep(e, dt);
  if (e.st === "dizzy"){
    if (here && e.u > .55 && P.ground && P.roll <= 0 && Math.abs(P.x - e.x) < F.w / 2 + 13 && Math.abs(P.y - e.y) < 8){ P.vx = 0; P.slow = 0; openQuiz(PUZZLES[e.quiz], { kind:"xskel", e:e }); return; }
    if (e.u > e.stay){ e.st = e.form === "creeper" ? "back" : e.form === "raider" ? "dive" : "idle"; e.u = 0; e.cd = .9; e.n = 0; e.from = e.x; }
    return;
  }
  if (F.step){ F.step(e, dt, here, dx, L); return; }             // 1-8 (src/pelvis.js)
  if (e.form === "chomper"){
    if (e.st === "idle"){ e.cd -= dt; e.x += e.dir * 24 * dt; if (e.x < e.hx - 40){ e.x = e.hx - 40; e.dir = 1; } if (e.x > e.hx + 18){ e.x = e.hx + 18; e.dir = -1; }
      if (dfoeHit(e.x, e.y, 18, 22)) hurt(e.x); else if (here && e.cd <= 0 && Math.abs(dx) < 104){ e.st = "tell"; e.u = 0; e.dir = dx < 0 ? -1 : 1; SFX.play("rattle"); } }
    else if (e.st === "tell"){ if (e.u > .6){ e.st = "lunge"; e.u = 0; SFX.play("whoosh"); } }
    else { u = Math.min(1, e.u / .44); e.x = clamp(e.x + e.dir * 200 * dt, L + 12, e.bar - 6); e.lift = Math.sin(u * Math.PI) * 9; if (dfoeHit(e.x, e.y - e.lift, 20, 20)) hurt(e.x);
      if (u === 1){ e.lift = 0; SFX.play("stomp"); for (i = 0; i < 6; i++) puff(e.x + e.dir * 12, e.y - 8, "#ffffff"); dfoeDizzy(e, 3.6); } }
  } else if (e.form === "plaque"){
    var touch = 0, left = 0;
    if (here) e.tt += dt;
    e.b.forEach(function(b){ if (!b.live) return; var d = P.x - b.x, sp = here ? 17 + b.f * 7 : 0;
      if (Math.abs(d) > 3) b.x = clamp(b.x + (d < 0 ? -1 : 1) * sp * dt * (.5 + .5 * Math.sin(e.t * 6 + b.ph)) * 2, L + 6, e.bar + 6);
      e.b.forEach(function(q){ if (q !== b && q.live && Math.abs(q.x - b.x) < 8) b.x += (b.x < q.x || (b.x === q.x && b.ph < q.ph) ? -1 : 1) * 24 * dt; });          // they jostle for room
      if (S.mode === "play" && Math.abs(d) < 11 && P.y > e.y - 8){ if (P.roll > 0){ b.live = false; SFX.play("stomp"); for (var k = 0; k < 8; k++) puff(b.x, e.y - 4, k % 2 ? "#d8e86a" : "#8fae3a"); return; } if (P.ground){ touch++; P.slow = .3; } }
      left++; });
    if (touch > 2 && P.inv <= 0) hurt(P.x + P.face);                                                                                                  // one is a nuisance, three together bite
    if (left < 2 || e.tt > 14){ e.b.forEach(function(b){ if (b.live){ b.live = false; for (var k = 0; k < 6; k++) puff(b.x, e.y - 4, "#d8e86a"); } }); dfoeDizzy(e, 1e9); }
  } else if (e.form === "creeper"){
    if (e.st === "idle"){ e.cd -= dt; if (here && e.cd <= 0 && Math.abs(dx) < 86){ e.st = "tell"; e.u = 0; SFX.play("rattle"); } }
    else if (e.st === "tell"){ e.dir = dx < 0 ? -1 : 1; if (e.u > .65){ e.st = "leap"; e.u = 0; e.from = e.x; e.to = clamp(P.x, L + 12, e.bar - 4); SFX.play("whoosh"); for (i = 0; i < 9; i++) puff(e.x, e.y - 20, "#6a4a3a"); } }
    else if (e.st === "leap"){ u = Math.min(1, e.u / .62); e.x = e.from + (e.to - e.from) * u; e.lift = 14 * (1 - u) + Math.sin(u * Math.PI) * 34; if (dfoeHit(e.x, e.y - e.lift, 16, 18)) hurt(e.x); if (u === 1){ e.lift = 0; SFX.play("clack"); dfoeDizzy(e, 3.8); } }
    else { u = Math.min(1, e.u / .6); e.x = e.from + (e.hx - e.from) * u; e.lift = 14 * u + Math.sin(u * Math.PI) * 30; e.dir = e.hx < e.from ? -1 : 1; if (u === 1){ e.st = "idle"; e.lift = 0; } }
  } else if (e.form === "wrecker"){
    if (e.st === "idle"){ if (here && P.x > e.hx - 158){ e.st = "rise"; e.u = 0; e.n = 0; SFX.play("rumble"); } }
    else { S.quake = .1; if (Math.random() < dt * 26) puff(e.x + (Math.random() - .5) * 50, e.y, "#f0a0a8"); var from = e.n / 3;
      e.k = from + (e.u < .95 ? .03 * Math.sin(e.u * 40) : clamp((e.u - .95) / .22, 0, 1) / 3);
      if (e.u > .95 && !e.thrown){ e.thrown = true; SFX.play("stomp"); [-1, 0, 1].forEach(function(q){ e.deb.push({ a:e.x - 8, b:clamp(P.x + q * 48 + (Math.random() - .5) * 12, L + 4, e.bar), t:0, d:1.05 + q * .13, s:q + 1 }); }); }
      if (e.u > (e.n === 2 ? 2.25 : 1.75)){ e.u = 0; e.thrown = false; e.n++; if (e.n === 3){ e.k = 1; dfoeDizzy(e, 1e9); } else SFX.play("rumble"); } }
  } else {                                                      // raider
    if (e.st === "idle"){ if (here && P.x > L + 26){ e.st = "dig"; e.u = 0; e.n = 0; SFX.play("rumble"); } }
    else if (e.st === "dig"){ e.sp = e.n === 1 ? [-21, 21] : [0]; if (Math.abs(dx) > 4) e.x = clamp(e.x + (dx < 0 ? -1 : 1) * 104 * dt, L + 10, e.bar - 2); if (Math.random() < dt * 22) puff(e.x, e.y, "#f6a6ac"); if (e.u > .7 && (Math.abs(dx) < 6 || e.u > 2.4)){ e.st = "tell"; e.u = 0; } }
    else if (e.st === "tell"){ if (e.u > .52){ e.st = "pop"; e.u = 0; SFX.play("crumble"); e.sp.forEach(function(o){ for (var k = 0; k < 9; k++) puff(e.x + o, e.y - 2, k % 2 ? "#f2d9ae" : "#ee7688"); }); } }
    else if (e.st === "pop"){ u = Math.min(1, e.u / .62); e.lift = Math.sin(u * Math.PI) * 26; e.sp.forEach(function(o){ if (u < .85 && dfoeHit(e.x + o, e.y - e.lift, 11, 19)) hurt(e.x + o); }); if (u === 1){ e.lift = 0; e.n++; if (e.n === 3) dfoeDizzy(e, 4); else { e.st = "dive"; e.u = 0; } } }
    else if (e.u > .4){ e.st = "dig"; e.u = 0; }
  }
}
function debStep(e, dt){ for (var i = e.deb.length - 1; i >= 0; i--){ var q = e.deb[i]; q.t += dt; var u = q.t / q.d; q.x = q.a + (q.b - q.a) * u; q.y = e.y - 22 * (1 - u) - Math.sin(Math.min(1, u) * Math.PI) * 78;
  if (u > .55 && dfoeHit(q.x, q.y, 9, 9)){ hurt(q.x); q.t = 9; } if (u >= 1){ for (var k = 0; k < 6; k++) puff(q.x, e.y, "#f2d9ae"); if (q.t < 9) SFX.play("clack"); e.deb.splice(i, 1); } } }
function dfoeBreak(e){                                          // the right answer: it comes apart, and the film flutters down
  e.alive = false; SFX.play("crumble"); var pl = e.form === "plaque", n = pl || DFOE[e.form].soft ? 0 : e.form === "wrecker" ? 12 : 7, i;
  for (i = 0; i < n; i++){ var im = DFOE[e.form].bone ? SPR.pshard[i % 3] : SPR.shard[(e.form === "raider" ? 3 : e.form === "creeper" ? 6 : 0) + i % 3]; S.bones.push({ img:im, x:e.x + (Math.random() - .5) * DFOE[e.form].w, y:e.y - 6 - Math.random() * 20, floor:e.y - 1.8, vx:(Math.random() - .5) * 90, vy:-60 - Math.random() * 90, a:Math.random() * 3, va:(Math.random() - .5) * 14, rest:(Math.random() - .5) * .5, wait:.05 + Math.random() * .2, still:false }); }
  S.bones.push({ img:SPR.film[e.film], x:e.x + e.dir * 6, y:e.y - 18, floor:e.y - SPR.film[e.film].height / RS / 2, fl:0, vx:e.dir * 8, vy:-60, a:0, va:0, rest:0, wait:.1, still:false, flat:true });
  for (i = 0; i < 26; i++) puff(e.x + (Math.random() - .5) * DFOE[e.form].w, e.y - Math.random() * 22, pl ? (i % 2 ? "#d8e86a" : "#8fae3a") : DFOE[e.form].soft ? (e.form === "major" ? ["#7d8fa2", "#a5b6c6"] : ["#e8786e", "#f8e6d2"])[i % 2] : i % 2 ? "#ffffff" : "#dcd6d8");
}
/* --- the art --- */
var ROTTEN = ["#2e2030", "#54403e", "#7a6250", "#9c8664", "#b8a67c", "#cfc296", "#e4dcb6", "#f8f4da"], SLIME = ["#38481e", "#5a7428", "#7d9a34", "#a2bc44", "#c4d65a", "#deea80", "#f2f7b4", "#ffffee"];
function buildDentFoes(){
  function eye(x, X, Y, r, c, px, py){ ell(x, X, Y, r, r * 1.12, "#2a1830"); ell(x, X, Y, r - .55, r * 1.12 - .55, c || "#ffffff"); ell(x, X + (px === undefined ? .9 : px), Y + (py || .3), r * .44, r * .55, "#1c1024"); ell(x, X + (px === undefined ? .9 : px) - .35, Y - .3, .4, .45, "#ffffff"); }
  function brow(x, a, b, c, d, w){ x.strokeStyle = "#2a1830"; x.lineWidth = w || 1.6; x.lineCap = "round"; x.beginPath(); x.moveTo(a, b); x.lineTo(c, d); x.stroke(); }
  function cross(x, X, Y, r){ brow(x, X - r, Y - r, X + r, Y + r, 1.1); brow(x, X + r, Y - r, X - r, Y + r, 1.1); }
  function limb(x, pts, w, col){ x.lineCap = x.lineJoin = "round"; [[w + 1.6, "#3a2838"], [w, col]].forEach(function(q){ x.strokeStyle = q[1]; x.lineWidth = q[0]; x.beginPath(); pts.forEach(function(p, i){ if (i) x.lineTo(p[0], p[1]); else x.moveTo(p[0], p[1]); }); x.stroke(); }); }
  function mouth(x, X, Y, rx, ry, n){                            // gaping, with a row of points top and bottom
    ell(x, X, Y, rx + .8, ry + .8, "#2a1830"); ell(x, X, Y, rx, ry, "#6a1438"); x.save(); x.beginPath(); x.ellipse(X, Y, rx, ry, 0, 0, 7); x.clip(); ell(x, X + 1, Y + ry * .8, rx * .7, ry * .62, "#e8627e"); ell(x, X, Y + ry * .6, rx * .34, ry * .2, "#ff9cac"); for (var i = 0; i < n; i++){ var a = X - rx + rx * 2 * i / n, w = rx * 2 / n; poly(x, [[a, Y - ry - 1], [a + w, Y - ry - 1], [a + w / 2, Y - ry * .42]], "#ffffff"); poly(x, [[a, Y + ry + 1], [a + w, Y + ry + 1], [a + w / 2, Y + ry * .55]], "#e6e0ee"); } x.restore(); }
  var body = toothArt(24, 23, 0, { kind:"molar" }), rot = toothArt(21, 21, 0, { kind:"molar", ramp:ROTTEN });
  SPR.chomper = [0, 1, 2, 3, 4].map(function(f){ return paint(40, 37, function(x){                                                   // 0-1 walking, 2 gaping, 3 snapping, 4 dizzy
    var st = f === 1 ? 2 : 0, up = f === 2 ? -5 : f === 4 ? 4 : 0; limb(x, [[15, 28], [14 - st, 33]], 3, "#e8cb9f"); limb(x, [[25, 28], [26 + st - (f === 1 ? 4 : 0), 33]], 3, "#e8cb9f"); ell(x, 15 - st, 34.6, 3.6, 2, "#d64c6c"); ell(x, 27 + st - (f === 1 ? 4 : 0), 34.6, 3.6, 2, "#d64c6c");
    limb(x, [[8, 19], [4, 22 + up * .5], [3, 18 + up]], 2.2, "#f1ebdf"); limb(x, [[32, 19], [36, 22 + up * .5], [37, 18 + up]], 2.2, "#f1ebdf"); ell(x, 3, 17 + up, 2.4, 2.2, "#ffffff"); ell(x, 37, 17 + up, 2.4, 2.2, "#ffffff");
    setPx(x, body, 3, 2); if (f === 4){ cross(x, 16, 13, 1.7); cross(x, 25, 13, 1.7); ell(x, 21, 21, 3.4, 2.4, "#2a1830"); ell(x, 21, 21.6, 2.2, 1.4, "#e8627e"); return; }
    eye(x, 16.4, 12.5, 3); eye(x, 25.4, 12.5, 3); brow(x, 12.6, 8.2, 18.6, 10.6, 1.8); brow(x, 29.4, 8.2, 23.4, 10.6, 1.8);
    if (f === 2) mouth(x, 21, 21.4, 8.6, 6.2, 5); else if (f === 3){ x.fillStyle = "#2a1830"; x.fillRect(12.4, 17.6, 17.4, 6.4); x.fillStyle = "#ffffff"; for (var i = 0; i < 5; i++){ x.fillRect(13.2 + i * 3.2, 18.4, 2.7, 2.2); x.fillRect(13.2 + i * 3.2, 21, 2.7, 2.2); } } else mouth(x, 21, 20, 6.4, 3, 4); }); });
  SPR.plaque = [0, 1, 2].map(function(f){ return paint(17, 13, function(x){ setPx(x, glaze(15, 11, function(c){ blob(c, [[1, 11], [0, 7], [2 + f, 2], [6, 1 + f % 2], [10, 1], [14 - f, 3], [15, 8], [14, 11]]); c.fill(); }, { r:6, b:2, ramp:SLIME, gl:1, gn:20, line:0 }), 1, 1); eye(x, 6, 6.6, 1.9, "#ffffff", .5); if (f) eye(x, 10.8, 6.2 + f * .4, 1.5, "#ffffff", .4); brow(x, 6.6, 10, 10, 10, .9); }); });
  SPR.plaqueBig = [0, 1].map(function(f){ return paint(34, 29, function(x){ setPx(x, glaze(32, 27, function(c){ blob(c, [[1, 27], [0, 18], [4, 12], [6, 4], [12, 5], [16, 0], [21, 4], [27, 4], [28, 12], [32, 18], [31, 27]]); c.fill(); }, { r:11, b:3, ramp:SLIME, gl:1, gn:20, line:0 }), 1, 1); [[6, 21, 2], [27, 20, 2.4], [25, 9, 1.6]].forEach(function(q){ ell(x, q[0], q[1], q[2], q[2], "#7d9a34"); ell(x, q[0] - .4, q[1] - .5, q[2] * .5, q[2] * .4, "#f2f7b4"); });
    if (f){ cross(x, 13, 13, 1.8); cross(x, 21, 13, 1.8); ell(x, 17, 20, 3, 2, "#2a1830"); } else { eye(x, 13, 13, 3.1, "#ffffff", .4); eye(x, 21, 12.4, 3.6, "#ffffff", .4); eye(x, 17, 7, 1.9, "#ffffff", .3); brow(x, 9.6, 9.6, 14.4, 10.6, 1.5); mouth(x, 17, 20.6, 6, 2.8, 4); } }); });
  function pits(x, list){ list.forEach(function(q){ ell(x, q[0], q[1], q[2] + .9, q[3] + .8, "#6a4630"); ell(x, q[0], q[1], q[2], q[3], "#2a1620"); ell(x, q[0] - q[2] * .2, q[1] + q[3] * .45, q[2] * .5, q[3] * .3, "#4a2a2a"); }); }
  SPR.creeper = [0, 1, 2].map(function(f){ return paint(38, 31, function(x){                                                         // 0 crouched, 1 leaping, 2 dizzy
    var a = f === 1 ? -7 : 0; limb(x, [[9, 17], [4, 14 + a], [2, 20 + a]], 2, "#9c8664"); limb(x, [[29, 17], [34, 14 + a], [36, 20 + a]], 2, "#9c8664"); [[2, 1], [36, -1]].forEach(function(q){ for (var i = -1; i < 2; i++) brow(x, q[0], 20 + a, q[0] + i * 1.8 + q[1] * .4, 23.4 + a, 1); });
    limb(x, [[14, 24], [11, 28]], 2.4, "#9c8664"); limb(x, [[24, 24], [27, 28]], 2.4, "#9c8664"); setPx(x, rot, 3.5, 1); pits(x, [[12, 21, 2.2, 1.8], [27, 8, 1.8, 2.2], [18, 6, 2.2, 1.4]]);
    if (f === 2){ cross(x, 15, 13, 1.6); cross(x, 23.4, 13, 1.6); ell(x, 20, 20, 2.6, 1.8, "#2a1830"); return; } ell(x, 15, 13, 3.4, 3.2, "#2a1620"); ell(x, 23.6, 13, 3.4, 3.2, "#2a1620"); ell(x, 15.4, 13.2, 2, 2, "#ffb52e"); ell(x, 24, 13.2, 2, 2, "#ffb52e"); ell(x, 16, 13.2, .7, 1.5, "#2a1620"); ell(x, 24.6, 13.2, .7, 1.5, "#2a1620"); mouth(x, 20, 20.4, 5, f ? 3.6 : 2, 4); }); });
  BG.hollow = paint(54, 72, function(x){ setPx(x, toothArt(42, 46, 20, { kind:"molar", ramp:["#4e3a4c", "#7a6470", "#a08c8c", "#beaea2", "#d6cab6", "#e8dfc8", "#f4eedc", "#ffffff"] }), 1, 0); pits(x, [[12, 34, 3, 2.4], [40, 12, 3.4, 2.6], [39, 40, 2.6, 3]]); blob(x, [[16, 20], [22, 11], [32, 12], [38, 20], [36, 32], [28, 38], [19, 35], [14, 28]]); x.fillStyle = "#7a5234"; x.fill(); blob(x, [[18, 21], [23, 13.4], [31, 14], [36, 21], [34, 31], [28, 35.6], [20.6, 33], [16.4, 27.6]]); x.fillStyle = "#4a2a28"; x.fill(); blob(x, [[19.6, 22], [24, 16], [31, 16.4], [34.4, 22], [32.6, 30], [27.6, 33.6], [21.6, 31.4], [18.4, 27]]); x.fillStyle = "#1e1018"; x.fill(); strokeP(x, [[37, 20], [42, 17], [44, 21]], "#5a3c34", 1); strokeP(x, [[20, 13], [18, 8], [20, 5]], "#5a3c34", 1); strokeP(x, [[17, 32], [13, 38]], "#5a3c34", .9); });
  SPR.wrecker = [0, 1].map(function(f){ return paint(62, 68, function(x){ setPx(x, toothArt(50, 40, 20, { kind:"molar", ramp:["#4a3850", "#7a687c", "#a4949a", "#c6b8b0", "#dccfba", "#ece2ca", "#f8f1e0", "#ffffff"] }), 1, 1);
    strokeP(x, [[46, 8], [43, 14], [46, 19], [44, 24]], "#8a7480", 1); strokeP(x, [[12, 8], [15, 13], [13, 17]], "#8a7480", .9);
    if (f){ cross(x, 23, 19, 2.6); cross(x, 38, 19, 2.6); ell(x, 31, 33, 5, 3.2, "#2a1830"); ell(x, 31, 34, 3.4, 1.9, "#e8627e"); } else { eye(x, 23, 20, 4.2, "#fff6d8", -.9, .6); eye(x, 38, 20, 4.2, "#fff6d8", -.9, .6); ell(x, 23, 16.2, 5, 2.4, "#c6b8b0"); ell(x, 38, 16.2, 5, 2.4, "#c6b8b0"); ell(x, 30.5, 26, 3, 2, "#dccfba"); x.fillStyle = "#2a1830"; blob(x, [[21, 36], [24, 31], [31, 29.6], [38, 31], [41, 36], [36, 34.6], [26, 34.6]]); x.fill(); poly(x, [[25, 34.4], [28, 34.4], [26.5, 30.6]], "#ffffff"); poly(x, [[34, 34.4], [37, 34.4], [35.5, 30.6]], "#ffffff"); }
    [[15, 13.6, 28, 11 + 5], [46, 13.6, 33, 11 + 5]].forEach(function(q){ brow(x, q[0], q[1] - (f ? 2 : 0), q[2], q[3] - (f ? 4 : 0), 4.2); }); }); });
  SPR.raider = [0, 1].map(function(f){ return paint(28, 29, function(x){ limb(x, [[8, 17], [4, 14], [3, 9]], 2, "#be9466"); limb(x, [[20, 17], [24, 14], [25, 9]], 2, "#be9466"); [[3, 9], [25, 9]].forEach(function(q){ poly(x, [[q[0] - 2.6, q[1] + 1], [q[0] + 2.6, q[1] + 1], [q[0] + 2, q[1] - 3], [q[0] + .7, q[1] - 1], [q[0], q[1] - 5], [q[0] - .8, q[1] - 1], [q[0] - 2.2, q[1] - 3]], "#c8d2e4"); });
    limb(x, [[11, 24], [10, 27]], 2.4, "#be9466"); limb(x, [[17, 24], [18, 27]], 2.4, "#be9466"); setPx(x, glaze(14, 25, function(c){ c.beginPath(); c.moveTo(1, 25); c.bezierCurveTo(-1, 14, 4, 7, 7.4, 0); c.bezierCurveTo(10, 7, 15, 14, 13, 25); c.fill(); }, { r:7, b:3, ramp:DENTIN, line:0, gl:.8 }), 7, 1); x.fillStyle = "rgba(120,70,50,.55)"; x.fillRect(10, 8, 7, .8); x.fillRect(8.8, 11, 10, .8);
    if (f){ cross(x, 11.4, 16, 1.3); cross(x, 17, 16, 1.3); ell(x, 14.4, 21, 1.8, 1.3, "#2a1830"); } else { eye(x, 11.4, 16, 2.1, "#ffffff", .4); eye(x, 17, 16, 2.1, "#ffffff", .4); brow(x, 9, 12.8, 13, 14.2, 1.3); brow(x, 19.4, 12.8, 15.6, 14.2, 1.3); mouth(x, 14.3, 21, 3.4, 1.8, 3); } }); });
  SPR.shard = []; [ENAMEL, DENTIN, ROTTEN].forEach(function(r){ [[[0, 2], [5, 0], [7, 4], [3, 6]], [[1, 0], [6, 2], [4, 6], [0, 4]], [[0, 0], [4, 1], [5, 5], [2, 4]]].forEach(function(s){ SPR.shard.push(paint(8, 7, function(x){ poly(x, s, r[5]); poly(x, [s[0], s[1], [(s[1][0] + s[3][0]) / 2, (s[1][1] + s[3][1]) / 2]], r[7]); })); }); });
  SPR.debris = [0, 1, 2].map(function(i){ return paint(11, 11, function(x){ poly(x, [[[1, 3], [5, 0], [10, 3], [9, 8], [4, 10], [0, 7]], [[2, 0], [8, 1], [10, 6], [6, 10], [1, 7]], [[0, 4], [4, 1], [9, 0], [10, 7], [5, 9]]][i], i === 1 ? "#d65c76" : "#dcb688"); poly(x, [[2, 3], [5, 1.4], [7, 3], [4, 5]], i === 1 ? "#ffc4be" : "#fff3d6"); }); });
}
function gumBulge(x, y, k){ k *= 1.4; g.fillStyle = "#4a1638"; g.beginPath(); g.ellipse(x, y + 1, 14.4, 7.6 * k + 2.2, 0, Math.PI, 0); g.fill(); g.fillStyle = "#8e2c50"; g.beginPath(); g.ellipse(x, y + 1, 13, 7.6 * k + 1, 0, Math.PI, 0); g.fill(); g.fillStyle = "#eb7c8c"; g.beginPath(); g.ellipse(x, y + 1, 12, 6.8 * k + .6, 0, Math.PI, 0); g.fill(); g.fillStyle = "#ffc4be"; g.fillRect(snap(x - 6), snap(y - 5 * k), 5, 1); g.strokeStyle = "#8e2c50"; g.lineWidth = .8; g.beginPath(); g.moveTo(x + 1, y - 6 * k); g.lineTo(x + 3, y - 3 * k); g.lineTo(x + 1.5, y); g.stroke(); }
function drawDfoe(e, cam){
  if (e.hx === undefined) return; var x = e.x - cam, y = e.y, dz = e.st === "dizzy", flip = e.dir < 0, sw = dz ? Math.sin(S.t * 5) * .8 : 0, top = 34, i;
  if (DFOE[e.form].draw) top = DFOE[e.form].draw(e, x, y, dz, flip, sw);
  else if (e.form === "creeper"){ var hx = e.hx - cam, sh = e.st === "tell" ? Math.sin(S.t * 60) * 1.1 : 0; drawSpr(BG.hollow, hx + sh, y + 22 * .92); var cf = gumCuff(42); g.save(); g.beginPath(); g.rect(hx - 30, 0, 60, y + 1.5); g.clip(); g.drawImage(cf, hx - 28 + sh, y - 11); g.restore();
    if (e.st === "idle" || e.st === "tell"){ var bl = e.st === "idle" && S.t % 3 < .14, big = e.st === "tell" ? 2.6 : 1.7; if (!bl) [-4, 4].forEach(function(q){ ell(g, hx + sh + q + e.dir, y - 23, big, big, "#ffb52e"); ell(g, hx + sh + q + e.dir * 1.6, y - 23, .7, big * .75, "#2a1620"); }); return; } }
  if (DFOE[e.form].draw){} else if (e.form === "wrecker"){ var k = e.k || 0; if (e.st === "idle"){ gumBulge(x, y, .7 + Math.sin(S.t * 2) * .1); gumBulge(x + 15, y, .4); return; }
    g.save(); g.beginPath(); g.rect(x - 60, 0, 120, y + 1); g.clip(); g.translate(x + 6 + (dz ? 0 : Math.sin(S.t * 50) * .7), y - 9 + (1 - k) * 46); g.rotate(-.44 + sw * .02); drawSpr(SPR.wrecker[dz ? 1 : 0], 0, 24); g.restore();
    g.strokeStyle = "#7a1f42"; g.lineWidth = 1.3; [[-30, -48], [-16, -58], [26, 44], [18, 58]].forEach(function(q, n){ var f = clamp(k * 1.6 - n * .15, 0, 1); g.beginPath(); g.moveTo(x + q[0] * .8, y + 1); g.lineTo(x + q[0] + (q[1] - q[0]) * f * .5, y + 5); g.lineTo(x + q[0] + (q[1] - q[0]) * f, y + 3); g.stroke(); });
    for (i = 0; i < 9; i++) drawSpr(SPR.debris[i % 3], x - 30 + i * 7.6, y + 3 + (i * 7 % 3)); top = 52; }
  else if (e.form === "raider"){ if (e.st === "idle"){ gumBulge(x, y, .5 + Math.sin(S.t * 4) * .12); return; }
    e.sp.forEach(function(o){ var bx = x + o; if (e.st === "dig") gumBulge(bx, y, .75 + Math.sin(S.t * 18 + o) * .12); else if (e.st === "tell") gumBulge(bx + Math.sin(S.t * 60), y, 1 + e.u); else if (e.st === "dive"){ if (e.u < .25){ g.save(); g.beginPath(); g.rect(bx - 20, 0, 40, y + 1); g.clip(); drawSpr(SPR.raider[0], bx, y + e.u * 120, flip); g.restore(); } gumBulge(bx, y, .5); }
      else { if (!dz) gumBulge(bx, y, .5); else shadow(bx, y, 7); g.save(); g.beginPath(); g.rect(bx - 24, 0, 48, y + 1); g.clip(); drawSpr(SPR.raider[dz ? 1 : 0], bx + sw, y - e.lift + (e.st === "pop" ? 8 * (1 - Math.min(1, e.u * 8)) : 0) + .5, flip); g.restore(); } }); }
  else if (e.form === "plaque"){ shadow(x, y, 13); var pq = SPR.plaqueBig[dz ? 1 : 0], q2 = 1 + Math.sin(S.t * 3.4) * .05, pw = pq.width / RS / q2, ph2 = pq.height / RS * q2; g.drawImage(pq, x - pw / 2 + sw, y + .5 - ph2, pw, ph2);
    e.b.forEach(function(b){ if (!b.live) return; var hop = Math.max(0, Math.sin(e.t * 6 + b.ph)) * 3; g.fillStyle = "rgba(150,180,60,.45)"; g.fillRect(snap(b.x - cam - 8), y - .8, 16, 1.4); drawSpr(SPR.plaque[b.f], b.x - cam, y - hop + .5, P.x < b.x); }); }
  else if (e.form === "chomper"){ var fr = dz ? 4 : e.st === "tell" ? 2 : e.st === "lunge" ? (e.u > .3 ? 3 : 2) : Math.floor(e.t * 6) % 2; shadow(x, y, 9); drawSpr(SPR.chomper[fr], x + sw + (e.st === "tell" ? Math.sin(S.t * 50) * .8 : 0), y - e.lift + .5, flip); }
  else { shadow(x, y, 8); drawSpr(SPR.creeper[dz ? 2 : e.lift > 2 ? 1 : 0], x + sw, y - e.lift + .5, flip); top = 30; }
  if (dz){ for (i = 0; i < 3; i++){ var a = S.t * 4 + i * 2.094, X = x + Math.cos(a) * 11, Y = y - top + Math.sin(a) * 2.6; poly(g, [[X, Y - 2.8], [X + .8, Y - .8], [X + 2.8, Y], [X + .8, Y + .8], [X, Y + 2.8], [X - .8, Y + .8], [X - 2.8, Y], [X - .8, Y - .8]], "#ffe27a"); } if (e.flash > 0) drawFlash(x + e.dir * 12, y - 18, e.flash); }
  e.deb.forEach(function(q){ if (q.x === undefined) return; g.fillStyle = "rgba(120,20,60," + clamp(q.t / q.d, .15, .6) + ")"; g.beginPath(); g.ellipse(q.b - cam, y - .4, 8, 1.8, 0, 0, 7); g.fill(); g.save(); g.translate(q.x - cam, q.y - 5); g.rotate(q.t * 7); drawSpr(SPR.debris[q.s], 0, 5.5); g.restore(); });
}
