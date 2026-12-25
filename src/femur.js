/* ======================================================================
   FOSSIL FALLS 1-9 "FEMUR FALLS": a giant thigh bone lies across a ravine, and it is breaking up
   The bridge is a real femur (CT, HFValid Pat001) seen from behind and lying down: hip end on the left, outer side up.
   New here:
     k.femur / k.knee   the two ends of the bone, walkable along their true outline
     k.chase            a stretch that breaks up behind the player, three columns at a time (LV.chase, chaseStep)
     k.spur, k.low, k.bug   things to jump, to roll under, and to jump or roll through while running
     skitter            a new image carrier: the Fossil Skitter, a trilobite in a hurry
   Slopes (k.curve) come from pelvis.js.
   ====================================================================== */
var PROCK = ["#2c1c30", "#4a2a3c", "#6e3c44", "#94544a", "#b87352", "#d89a64", "#f0c488", "#ffe8b8"],
    PMESA = ["#7a5078", "#8f5c80", "#a86c84", "#c08086", "#d6988a", "#e8b292", "#f6cea2", "#ffe8c0"],
    PWALL = ["#42284a", "#5a3450", "#744354", "#905658", "#ac6e5e", "#c68a68", "#e0ac7c", "#f8d8a4"];
var FEM_OY = 64, FEM_TOP = 128, FEM_A = 440, FEM_B = 972, FEM_KNEE = 1038;                 // where the picture of the bone sits, and its columns: hip end to A, shaft (stretched) to B, knee end
function femur(){ return LV.theme === "femur"; }
function femPt(y){ return (LV.rows * T - (FEM_OY + y)) / T; }

function femurKit(k, N){
  pelvKit(k, N); LV.fem = null;
  // the hip end: the greater trochanter stands on the ravine wall, with the head and neck lodged in the rock below it
  k.femur = function(){ var h = k.c; LV.fem = { c0:h, x:h * T - 62 }; for (var x = h; x < h + 6; x++) for (var y = N - 14; y < N; y++) lvSet(x, y, 1);
    k.curve(17, [45, 40, 34, 28, 24, 21, 18, 21, 30, 41, 50, 55, 59, 62, 64, 64, 64, 64].map(function(y, i){ return [i, femPt(y)]; })); k.h = 16; k.thick = 4; LV.curves[LV.curves.length - 1].bone = true; return h; };
  k.knee = function(){ var c = k.c, f = LV.fem; f.m = c * T - f.x - (FEM_KNEE - FEM_B) - FEM_A;
    k.curve(17, [64, 64, 64, 64, 63, 62, 60, 56, 50, 33, 20, 14.5, 13, 14.5, 17, 19, 20, 22].map(function(y, i){ return [i, femPt(y)]; })); LV.curves[LV.curves.length - 1].bone = true; f.c1 = k.c; return c; };
  k.chase = function(x0, o){ LV.chase.push(Object.assign({ x0:x0 * T, x1:k.c * T, st:0, f:0, t:0, v:1, secs:null }, o)); };
  k.spur = function(x, h){ for (var j = 1; j <= (h || 1); j++) lvSet(x, N - k.h - j, 1); LV.spurs.push([x, N - k.h, h || 1]); };
  k.low = function(x, n){ var row = N - k.h - 4; for (var i = 0; i < n; i++) for (var j = 0; j < 3; j++) lvSet(x + i, row + j, 1); LV.lows.push([x, row, n]); };
  k.bug = function(x){ LV.bugs.push({ x0:x * T + 8, y0:(N - k.h) * T, x:x * T + 8, y:(N - k.h) * T, st:0, t:0 }); };
}

BUILD["1-9"] = function(k){
  var N = LV.rows, x, a; femurKit(k, N);
  k.zone("", "THE GREAT RAVINE", "A giant femur is the only way across", 7);
  x = k.run(14, 3); k.tok(7, 11, N - 6); k.skel("fm_head"); k.on("cp", k.run(4) + 2);
  x = k.run(5, 5); k.arc(x, x + 4, N - 8); x = k.run(5, 8); k.arc(x, x + 4, N - 11); k.run(2, 10); k.foe("skitter", "fm_neck"); k.on("cp", k.run(4) + 2);
  k.zone("", "THE HIP END", "Climb past the head and neck, then over the greater trochanter");
  x = k.run(7); k.plat(x + 1, N - 13, 3); k.plat(x + 4, N - 16, 3); k.tok(x + 1, x + 3, N - 14); k.tok(x + 4, x + 6, N - 17);
  a = k.femur(); k.trail(a + 2, a + 15); k.on("cp", k.run(4) + 2); k.foe("roller", "fm_greater");
  // the first run
  k.on("cp", k.run(5) + 1); k.zone("", "THE SHAFT", "It’s cracking. Don’t stop!", k.c + 1);
  a = k.run(14); k.tok(a + 5, a + 11, N - 18); x = k.gap(2); k.arc(x - 1, x + 2, N - 19); x = k.run(12); k.spur(x + 5); k.tok(x + 1, x + 3, N - 18); x = k.gap(2); k.arc(x - 1, x + 2, N - 19);
  x = k.run(12); k.bug(x + 9); k.tok(x + 2, x + 6, N - 18); x = k.gap(3); k.arc(x - 1, x + 3, N - 19); x = k.run(12); k.low(x + 5, 3); k.tok(x + 5, x + 7, N - 17); x = k.gap(2); k.run(9); k.chase(a);
  k.on("cp", k.run(5) + 2); k.foe("skitter", "fm_lesser");
  // the broken middle: pieces hanging in the wind
  k.on("cp", k.run(4) + 1); k.zone("", "THE BREAK", "Loose pieces drop soon after you land on them");
  x = k.gap(30); k.slab(x + 2, N - 16, 3); k.slab(x + 7, N - 17, 3); k.plat(x + 11, N - 19, 2); k.plat(x + 5, N - 21, 4); k.on("page", x + 6, { id:"p1", y:(N - 21) * T }); k.mover(x + 13, N - 16, 3, 6, 0, 4.6, 0); k.slab(x + 22, N - 17, 3); k.slab(x + 26, N - 16, 3);
  k.tok(x + 2, x + 4, N - 18); k.tok(x + 22, x + 24, N - 19); k.on("cp", k.run(4) + 2); k.foe("roller", "fm_shaft");
  // the second run: longer, and it starts closer
  k.on("cp", k.run(5) + 1); a = k.run(13); k.tok(a + 5, a + 10, N - 18); x = k.gap(3); k.arc(x - 1, x + 3, N - 19); x = k.run(11); k.spur(x + 4); k.bug(x + 9); x = k.gap(2); x = k.run(11); k.low(x + 5, 4); k.tok(x + 5, x + 8, N - 17); x = k.gap(3); k.arc(x - 1, x + 3, N - 19);
  x = k.run(14); k.plat(x + 5, N - 19, 4); k.on("page", x + 7, { id:"p2", y:(N - 19) * T }); k.bug(x + 11); x = k.gap(2); x = k.run(14); k.spur(x + 3); k.spur(x + 8); x = k.gap(3); k.arc(x - 1, x + 3, N - 19); k.run(9); k.chase(a, { v:1.04 });
  k.on("cp", k.run(5) + 2); k.foe("skitter", "fm_linea"); k.run(3);
  x = k.gap(15); k.slab(x + 1, N - 17, 3); k.mover(x + 5, N - 18, 3, 0, 3, 3.8, 1); k.slab(x + 10, N - 17, 3); k.on("cp", k.run(4) + 2); k.foe("roller", "fm_notch");
  k.on("cp", k.run(4) + 2); k.foe("skitter", "fm_medial"); k.on("cp", k.run(4) + 2); k.foe("roller", "fm_medepi");
  // the last run goes up and over the lateral condyle
  k.on("cp", k.run(5) + 1); k.zone("", "THE KNEE END", "Over the lateral condyle to solid ground", k.c + 1);
  a = k.run(12); k.tok(a + 4, a + 9, N - 18); x = k.gap(3); k.arc(x - 1, x + 3, N - 19); x = k.run(11); k.bug(x + 8); k.spur(x + 4); x = k.gap(2); k.run(6); x = k.knee(); k.trail(x + 2, x + 14); k.chase(a, { v:1.04 });
  k.thick = 99; x = k.run(7, 18); k.on("cp", x + 4); k.skel("fm_lateral"); x = k.curve(21, [[0, 18], [1, 18], [10, 12], [20, 3], [21, 3]]); k.trail(x + 3, x + 18);
};

/* --- the break-up --- */
function jagC(Y, k){ return (vnoise(Y * .16, k * 7.31) - .5) * 15 + (vnoise(Y * .5, k * 3.7) - .5) * 5; }           // the ragged line of a crack, x offset at height Y
function chaseSecs(q){ var c0 = Math.round(q.x0 / T), c1 = Math.round(q.x1 / T), s = []; for (var c = c0; c < c1; c += 3) s.push({ a:c, b:Math.min(c + 3, c1), st:0, t:0, first:c === c0, last:c + 3 >= c1 }); q.secs = s; }
function secBox(s){ var kn = LV.fem.c1 && s.b > LV.fem.c1 - 14; return { x:s.a * T - 12, y:30, w:(s.b - s.a) * T + 24, h:kn ? 310 : 190 }; }
function secPath(x, s, b, o){                                  // in world pixels, o wider each side
  x.beginPath(); for (var Y = b.y; Y <= b.y + b.h; Y += 3) x.lineTo(s.a * T - o + (s.first ? 0 : jagC(Y, s.a)), Y); for (; Y >= b.y; Y -= 3) x.lineTo(s.b * T + o + (s.last ? 0 : jagC(Y, s.b)), Y); x.closePath(); }
// every section is cut out of the level picture once, and drawn on its own: changing that huge picture during play is slow
function cutSecs(){
  var L = LVC.getContext("2d"), all = []; LV.chase.forEach(function(q){ all = all.concat(q.secs); });
  all.forEach(function(s){ var b = s.box = secBox(s), c = s.img = mk(b.w * RS, b.h * RS), x = c.getContext("2d"); s.g = []; x.scale(RS, RS); x.translate(-b.x, -b.y); secPath(x, s, b, .4); x.clip(); x.drawImage(LVC, b.x * RS, b.y * RS, b.w * RS, b.h * RS, b.x, b.y, b.w, b.h); });
  L.save(); L.setTransform(RS, 0, 0, RS, 0, 0); L.globalCompositeOperation = "destination-out"; all.forEach(function(s){ secPath(L, s, s.box, 0); L.fill(); }); L.restore();
}
function drawSecs(cam){ LV.chase.forEach(function(q){ if (q.x1 < cam - 20 || q.x0 > cam + W + 20) return; q.secs.forEach(function(s){ var b = s.box; if (s.st === 2 || !s.img || b.x > cam + W || b.x + b.w < cam) return; g.drawImage(s.img, snap(b.x - cam) + (s.st === 1 ? Math.sin(S.t * 60 + s.a) * .5 : 0), snap(b.y), b.w, b.h); }); }); }
function secFall(s){
  var b = s.box, i, y;
  for (i = s.a; i < s.b; i++) for (y = 0; y < LV.rows; y++){ var p = y * LV.cols + i; if (LV.g[p] === 1){ s.g.push(p); LV.g[p] = 0; } }
  LV.curves.forEach(function(e){ if (e.bone && s.b * T > e.x && s.a * T < e.x + e.w) e.cut = s.b * T; });
  s.st = 2; S.falls.push({ s:s, x:b.x, y:b.y, w:b.w, h:b.h, vy:15, a:0, va:(Math.random() - .5) * .9, t:0 });
  for (i = 0; i < 12; i++) puff((s.a + Math.random() * (s.b - s.a)) * T, FEM_TOP + Math.random() * 50, i % 2 ? "#e4d0aa" : "#a78a80"); S.quake = Math.max(S.quake || 0, .14); if (Math.random() < .6) SFX.play("crumble");
}
function chaseReset(){                                         // after a knock-out: put back every stretch the checkpoint is still in front of
  S.falls = []; LV.bugs.forEach(function(e){ e.x = e.x0; e.y = e.y0; e.st = 0; });
  LV.chase.forEach(function(q){ if (P.x > q.x1 - 20) return; q.st = 0; q.f = 0; q.t = 0;
    q.secs.forEach(function(s){ s.t = 0; if (s.st === 2){ s.g.forEach(function(p){ LV.g[p] = 1; }); s.g = []; } s.st = 0; });
    LV.curves.forEach(function(e){ if (e.bone && e.x + e.w > q.x0 && e.x < q.x1) e.cut = 0; }); });
}
function chaseStep(dt){
  var i, play = S.mode === "play"; S.run = false;
  LV.chase.forEach(function(q){
    if (q.st === 0 && play && P.x > q.x0 + 26 && P.x < q.x1){ q.st = 1; q.t = 0; q.f = q.x0 - 14; S.quake = .5; SFX.play("rumble"); banner("RUN!", "The bone is breaking up behind you"); S.bannerT = 1.8; }
    if (q.st !== 1 || !play) return; q.t += dt; S.run = P.x < q.x1; var d = P.x - q.f, v = P.x > q.x1 ? 300 : d > 230 ? 170 : d > 130 ? 104 : d > 60 ? 88 : 74; q.f += Math.min(v * q.v, 34 + q.t * 60) * dt;
    if (Math.random() < dt * 9) puff(q.f + Math.random() * 40, FEM_TOP - 2, "#cbb092"); if ((q.r = (q.r || 0) - dt) <= 0){ q.r = 1.1; S.quake = Math.max(S.quake || 0, .16); SFX.play("rumble"); }
    q.secs.forEach(function(s){ if (s.st === 0 && s.a * T < q.f + 18){ s.st = 1; s.t = 0; } if (s.st === 1){ s.t += dt; if (s.b * T - 8 < q.f) secFall(s); } });
    if (q.secs[q.secs.length - 1].st === 2) q.st = 2;
  });
  for (i = S.falls.length - 1; i >= 0; i--){ var f = S.falls[i]; f.t += dt; f.vy += 620 * dt; f.y += f.vy * dt; f.a += f.va * dt; if (f.y > LV.rows * T + 60) S.falls.splice(i, 1); }
  LV.bugs.forEach(function(e){ e.t += dt; if (e.st === 0 && play && e.x - P.x < 205 && e.x > P.x) e.st = 1; if (e.st !== 1) return;
    e.x -= 58 * dt; if (!solidAt(Math.floor((e.x - 4) / T), Math.floor((e.y + 2) / T))){ e.vy = (e.vy || 0) + 500 * dt; e.y += e.vy * dt; if (e.y > LV.rows * T) e.st = 2; } else e.vy = 0;
    if (play && Math.abs(P.x - e.x) < 11 && P.y > e.y - 9 && P.y - ph() < e.y){ if (P.roll > 0){ e.st = 2; SFX.play("crumble"); for (var j = 0; j < 14; j++) puff(e.x, e.y - 5, j % 2 ? "#e0aa6a" : "#7a4a3a"); } else if (P.inv <= 0) hurt(e.x); } });
}

/* --- the Fossil Skitter --- */
DFOE.skitter = { name:"Fossil Skitter", tip:"Jump its dash, and keep moving when it leaps", w:24, bone:true, step:skitterStep, draw:skitterDraw };
function skitterStep(e, dt, here, dx, L){
  var lo = L + 14, hi = e.bar - 4, i; if (e.st !== "leap") e.lift = 0;
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (dfoeHit(e.x, e.y, 20, 12)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 170){ e.st = "tell"; e.u = 0; e.leap = e.n % 3 === 1; SFX.play("rattle"); } }
  else if (e.st === "tell"){ if (dfoeHit(e.x, e.y, 18, 12)) hurt(e.x); if (e.u > (e.leap ? .6 : .5)){ e.fx = e.x; e.tx = clamp(P.x, lo, hi); e.st = e.leap ? "leap" : "dash"; e.u = 0; SFX.play("whoosh"); } }
  else if (e.st === "dash"){ e.x += e.dir * 188 * dt; if (Math.random() < dt * 40) puff(e.x - e.dir * 10, e.y, "#e8dcc0"); if (dfoeHit(e.x, e.y, 19, 11)) hurt(e.x);
    if ((e.dir < 0 && e.x <= lo) || (e.dir > 0 && e.x >= hi)){ e.x = clamp(e.x, lo, hi); e.n++; if (e.n >= 3){ e.x -= e.dir * 20; SFX.play("stomp"); S.quake = .12; for (i = 0; i < 8; i++) puff(e.x, e.y - 6, "#e0aa6a"); dfoeDizzy(e, 4.2); } else { e.st = "idle"; e.cd = .45; } } }
  else { var u = Math.min(1, e.u / .8); e.x = e.fx + (e.tx - e.fx) * u; e.lift = Math.sin(u * Math.PI) * 58; if (dfoeHit(e.x, e.y - e.lift, 18, 11)) hurt(e.x);
    if (u === 1){ e.lift = 0; e.n++; e.st = "idle"; e.cd = .5; SFX.play("stomp"); S.quake = .12; for (i = 0; i < 10; i++) puff(e.x + (Math.random() - .5) * 24, e.y, "#e8dcc0"); } }
}
function skitterDraw(e, x, y, dz, flip, sw){
  shadow(x, y, 12); if (dz){ drawSpr(SPR.skitter[4], x + sw, y + .5, flip); return 24; }
  if (e.lift > 0){ var up = e.u < .4 ? -.35 : .35; spinSpr(SPR.skitter[flip ? 6 : 5], x, y - e.lift - 8, up * (flip ? -1 : 1)); return 24 + e.lift; }
  var f = e.st === "dash" ? Math.floor(S.t * 26) % 2 : e.st === "tell" ? 2 : Math.floor(S.t * 5) % 2; drawSpr(SPR.skitter[f], x + sw + (e.st === "tell" ? Math.sin(S.t * 60) * .8 : 0), y + .5, flip);
  if (e.st === "dash") for (var i = 1; i < 4; i++){ g.fillStyle = "rgba(255,236,190," + (.5 - i * .13) + ")"; g.fillRect(snap(x - e.dir * (14 + i * 6) - 3), y - 3 - i * 3.4, 8, .8); } return 23;
}
function buildFemFoes(){
  var OL = "#3a2230", D = "#7a4a3a", B = "#b5764a", C = "#e0aa6a", A = "#f8dfa4";
  function leg(x, X, Y, k, up){ strokeP(x, [[X, Y], [X + k * .7, Y + (up ? -4 : 2.6)], [X + k * 1.5, Y + (up ? -7.5 : 5.6)]], OL, 2.2); strokeP(x, [[X, Y], [X + k * .7, Y + (up ? -4 : 2.6)], [X + k * 1.5, Y + (up ? -7.5 : 5.6)]], C, 1); }
  function shell(x, cx, cy, tuck){                             // a trilobite from the side, facing right: head shield, eight rings, tail
    ell(x, cx, cy, 15.4, 8.6, OL); x.save(); x.beginPath(); x.ellipse(cx, cy, 14.4, 7.6, 0, 0, 7); x.clip(); x.fillStyle = B; x.fillRect(cx - 16, cy - 9, 32, 18); ell(x, cx - 1, cy - 4, 12, 4.4, C); ell(x, cx + 1, cy - 5.6, 8, 1.8, A);
    for (var i = 0; i < 8; i++){ var X = cx - 12 + i * 2.6; x.strokeStyle = OL; x.lineWidth = .9; x.beginPath(); x.ellipse(X - 3, cy, 5.4, 9.4, 0, -1.3, 1.3); x.stroke(); x.strokeStyle = A; x.lineWidth = .5; x.beginPath(); x.ellipse(X - 2.2, cy, 5.4, 9.4, 0, -1.2, -.2); x.stroke(); }
    x.fillStyle = OL; x.beginPath(); x.ellipse(cx + 10.4, cy + 1, 8.6, 9.6, 0, 0, 7); x.fill(); x.fillStyle = B; x.beginPath(); x.ellipse(cx + 11, cy + 1, 7.8, 8.8, 0, 0, 7); x.fill(); ell(x, cx + 9.6, cy - 3, 3.6, 2.6, C); ell(x, cx + 9, cy - 4, 1.8, .9, A); x.fillStyle = D; x.fillRect(cx - 16, cy + 4.6, 34, 5); x.restore();
    [[-14, 1.6], [-13, 4]].forEach(function(q){ strokeP(x, [[cx + q[0], cy + q[1] - 1], [cx + q[0] - 5, cy + q[1] - 2.6]], OL, 2); strokeP(x, [[cx + q[0], cy + q[1] - 1], [cx + q[0] - 4.4, cy + q[1] - 2.4]], C, .9); }); }
  function eye(x, X, Y, dz){ ell(x, X, Y, 3, 3, OL); if (dz){ ell(x, X, Y, 2.2, 2.2, A); [[-1, 1], [1, -1]].forEach(function(q){ strokeP(x, [[X - 1.3, Y + 1.3 * q[0]], [X + 1.3, Y + 1.3 * q[1]]], OL, 1); }); } else { ell(x, X, Y, 2.2, 2.2, "#ffb03a"); ell(x, X + .8, Y, .9, 1.4, OL); ell(x, X - .6, Y - .9, .6, .5, "#ffffff"); } }
  function feel(x, X, Y, up){ [[7, -5], [8, -1.6]].forEach(function(q){ strokeP(x, [[X, Y], [X + q[0] * .5, Y + q[1] * (up ? 1.4 : .5)], [X + q[0], Y + q[1] * (up ? 1.9 : 1)]], OL, 1.1); }); }
  function body(f){ return function(x){ for (var i = 0; i < 6; i++) leg(x, 9 + i * 4.2, 15, ((i + f) % 2 ? 1.6 : -1.6) * (f > 2 ? 1.6 : 1)); feel(x, 35, 11, f === 2); shell(x, 20, f === 2 ? 12 : 11, 0); eye(x, 31, f === 2 ? 9.4 : 8.6); }; }
  SPR.skitter = [0, 1, 2].map(function(f){ return paint(44, 23, body(f)); });
  SPR.skitter[4] = paint(44, 23, function(x){ for (var i = 0; i < 6; i++) leg(x, 9 + i * 4.2, 10, i % 2 ? 1.4 : -1.4, true); x.save(); x.translate(0, 26); x.scale(1, -1); shell(x, 20, 11, 0); x.restore(); eye(x, 31, 16.4, true); });
  SPR.skitter[5] = SPR.skitter[1]; SPR.skitter[6] = tintFlip(SPR.skitter[1]);
  SPR.bug = [0, 1].map(function(f){ return paint(22, 13, function(x){ x.scale(.5, .5); body(f)(x); }); });
}
function tintFlip(im){ var c = mk(im.width, im.height), x = c.getContext("2d"); x.translate(im.width, 0); x.scale(-1, 1); x.drawImage(im, 0, 0); return c; }

/* --- the look of it --- */
var FSUN = [92, 84];
// flat-topped canyon walls: strata, flutes and grass, and the odd waterfall. top(X) runs on past w so that it joins up.
function mesas(w, h, o){
  var c = mk(w, h), x = c.getContext("2d"), D = x.createImageData(w, h), A = D.data, P8 = hexs(o.pal), G = hexs(o.green), WF = hexs(o.water), i, j, tp = [];
  for (i = 0; i < w; i++){ var q = clamp((wnoise(i, w, o.f, o.seed) - .22) * 1.8, 0, 1) * 4, fl = Math.floor(q), fr = clamp((q - fl - .72) / .28, 0, 1); tp[i] = h - o.base - (fl + fr * fr * (3 - 2 * fr)) / 4 * o.amp - wnoise(i, w, .12, o.seed + 3) * 5; }
  for (i = 0; i < w; i++){ var fall = 0; o.falls.forEach(function(f){ var u = Math.abs(i - f[0]) / f[1]; if (u < 1) fall = Math.max(fall, 1 - u); }); var sl = tp[(i + 4) % w] - tp[(i + w - 4) % w];
    for (j = Math.max(0, Math.floor(tp[i])); j < h; j++){ var e = j - tp[i], by = BAYER[(j & 3) * 4 + (i & 3)] / 16 - .47, C, k = (j * w + i) * 4;
      var fl2 = wnoise(i, w, .13, 7 + j * .012) - .5, st = vnoise(j * .13, 3 + o.seed) - .5, L = .52 + fl2 * .7 + st * .34 - sl * .035 - clamp(e / h, 0, 1) * .16; if (Math.sin((j + wnoise(i, w, .03, 5) * 16) / o.st) > .9) L -= .16;
      C = P8[clamp(Math.floor(L * 7.4 + by), 1, 7)]; var gm = 2 + wnoise(i, w, .3, 21) * o.moss; if (e < gm) C = G[e < 1.4 ? 0 : e < gm * .6 ? 1 : 2]; else if (e < gm + 2) C = P8[1];
      if (fall > 0 && fall > .12 + by * .1){ var s = vnoise(i * .9, j * .06) * .7 + fall * .5; C = WF[clamp(Math.floor(s * 3.4 + by * .6), 0, 3)]; }
      var hz = clamp((j - h * o.haze[0]) / (h * (1 - o.haze[0])), 0, 1); hz = Math.round((hz + by * .16) * 7) / 7; if (hz > 0) C = mix3(C, o.haze[1], Math.min(1, hz) * o.haze[2]);
      A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; } }
  x.putImageData(D, 0, 0); c.tp = tp; return c;
}
function buildFemur(){
  buildFemFoes(); if (!SPR.fmb[0]) return; var i, j;
  BG.mSky = (function(){ var c = mk(W, H), x = c.getContext("2d"), D = x.createImageData(W, H), A = D.data, S0 = hexs(["#4a4a86", "#6d5a96", "#97699a", "#c47c94", "#e8968a", "#f9b688", "#ffd696", "#fff2c4"]);
    for (j = 0; j < H; j++) for (i = 0; i < W; i++){ var by = BAYER[(j & 3) * 4 + (i & 3)] / 16 - .47, sd = Math.hypot((i - FSUN[0]) * .7, j - FSUN[1]), cl = Math.max(0, vnoise(i * .018 + 4, j * .09) - .6) * 5 * clamp(1 - Math.abs(j - 60) / 70, 0, 1), C = S0[clamp(Math.floor(j / 150 * 5.6 + Math.max(0, 1 - sd / 130) * 2.4 + cl + by), 0, 7)]; if (sd < 15) C = [255, 252, 232]; else if (sd < 19 + by * 4) C = [255, 240, 196]; var k = (j * W + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; }
    x.putImageData(D, 0, 0); return c; })();
  var wat = ["#e0a8a8", "#f2c4b4", "#ffe2c8", "#fff8e8"], hz = [250, 206, 160];
  var far = mesas(900, 300, { base:96, amp:86, f:.016, seed:2, pal:PMESA, green:["#b8a878", "#a8906e", "#98806c"], water:wat, st:4.4, moss:2, falls:[[210, 5], [655, 7]], haze:[.52, hz, .8] });
  BG.mFar = layer(900, 300, function(x){ setPx(x, far, 0, 0); var s = mk(290, 64), y = s.getContext("2d"); y.drawImage(SPR.fmb[1], 0, 0, 290, 64); setPx(x, relief(s, ["#83587c", "#946684", "#a5748a", "#b68490", "#c79494", "#d8a69a", "#e6b8a2", "#f2ccae"], { gain:.92 }), 330, 122); });   // another thigh bone, far down the ravine
  var mid = mesas(1100, 300, { base:58, amp:120, f:.02, seed:9, pal:PWALL, green:["#c8c06a", "#8a9a50", "#5c7446"], water:["#c88a90", "#e6aca4", "#ffd8bc", "#fff6e0"], st:3.6, moss:6, falls:[[318, 8], [340, 4], [860, 10]], haze:[.66, [232, 156, 130], .75] });
  BG.mMid = layer(1100, 300, function(x){ setPx(x, mid, 0, 0); var r = mulberry(5); for (var q = 0; q < 16; q++){ var X = Math.floor(20 + r() * 1050); if (Math.abs(X - 330) > 30 && Math.abs(X - 860) > 24) ivy(x, X, mid.tp[X] + 3, 14 + Math.floor(r() * 30), q); } });
  BG.mNear = layer(820, 300, function(x){ var w = 820, h = 70; setPx(x, glaze(w + 40, h, function(c){ c.beginPath(); c.moveTo(0, h); for (var q = 0; q <= w + 40; q += 2){ var X = ((q - 20) % w + w) % w; c.lineTo(q, 42 - 16 * (.5 + .5 * Math.sin(X / w * 12.566 + 1)) - wnoise(X, w, .06, 3) * 14 - Math.abs(Math.sin(X / w * Math.PI * 48)) * 7); } c.lineTo(w + 40, h); c.fill(); }, { r:16, b:3, ramp:["#241c38", "#2c2a42", "#33394a", "#3f4c4e", "#546450", "#748054", "#a0a060", "#d8c87c"], line:0, amb:.3, add:function(a, b){ var X = ((a - 20) % w + w) % w; return wnoise(X, w, .16, b * .16 + 1) * 7 + wnoise(X, w, .4, b * .4) * 2; } }), -20, 230); });
}
function drawFemBack(){
  var up = LV.rows * T - H - S.camY; g.drawImage(BG.mSky, 0, 0, W, H); if (!BG.mFar) return;
  tileBg(BG.mFar, .1, snap(-76 + up * .08)); g.globalCompositeOperation = "lighter"; glow(FSUN[0], FSUN[1], 100, "rgba(255,214,150,A)", .34); g.globalCompositeOperation = "source-over";
  tileBg(BG.mMid, .28, snap(-76 + up * .2)); drawShafts(); tileBg(BG.mNear, .5, snap(-76 + up * .34));
}
function drawFemFront(cam){                                    // the river far below, and its spray
  var y0 = LV.rows * T - 34, x, i; g.fillStyle = lin(g, 0, y0 - 40, 0, y0 + 34, [[0, "rgba(255,214,176,0)"], [.55, "rgba(255,220,186,.5)"], [1, "rgba(255,236,206,.85)"]]); g.fillRect(0, y0 - 40, W, 80);
  for (i = 0; i < 9; i++){ x = ((i * 61 + S.t * (9 + i % 3 * 5) - cam * .9) % (W + 120) + W + 120) % (W + 120) - 60; ell(g, x, y0 + 14 + Math.sin(S.t + i) * 4, 44, 11, "rgba(255,240,216,.34)"); }
}
function femPiece(n){ var k = "fpc" + n; return BG[k] || (BG[k] = sculpt(n * T + 8, 24, [{ r:8, b:2, f:function(c){ poly(c, [[1, 3], [5, 1], [n * T + 3, 1], [n * T + 7, 4], [n * T + 3, 9], [n * T + 6, 14], [n * T - 4, 16], [n * T * .72, 22], [n * T * .5, 17], [n * T * .3, 20], [6, 15], [3, 10]], "#fff"); }, add:function(a, b){ return (vnoise(a * .2, b * .5) - .5) * 3 - (Math.abs(a - n * 7 - jagC(b * 3, n)) < 1 ? 2.4 : 0); } }], { pal:PBONE, cap:function(a, b, u){ return u < 1.4 + vnoise(a * .16, n) * 3.4 && vnoise(a * .09, 2) > .4 ? MOSS[u < 1 ? 0 : u < 2 ? 1 : 2] : null; } })); }
function drawFemPiece(e, x, y){ if (e.gone > 0){ if (e.gone > .4) return; g.globalAlpha = 1 - e.gone / .4; } setPx(g, femPiece(e.n), x - 4 + (e.shake > 0 ? Math.sin(S.t * 70) * .9 : 0), y - 1); g.globalAlpha = 1; }
function drawChase(cam){
  S.falls.forEach(function(f){ if (f.x - cam > W + 60 || f.x + f.w - cam < -60) return; g.save(); g.translate(snap(f.x + f.w / 2 - cam), snap(f.y + 110)); g.rotate(f.a); g.imageSmoothingEnabled = false; g.drawImage(f.s.img, -f.w / 2, -110, f.w, f.h); g.restore(); });
  LV.chase.forEach(function(q){ if (q.st !== 1) return; q.secs.forEach(function(s){ if (s.st !== 1 || !solidAt(s.b, 8)) return; var X = s.a * T - cam; if (X > W || X < -60) return; g.strokeStyle = "rgba(255,244,214," + (.4 + .4 * Math.sin(S.t * 40)) + ")"; g.lineWidth = 1.2; g.beginPath(); for (var Y = FEM_TOP; Y < FEM_TOP + 62; Y += 3) g.lineTo(s.b * T + jagC(Y, s.b) - cam, Y); g.stroke(); }); });
  LV.bugs.forEach(function(e){ if (e.st === 2 || e.x - cam < -20 || e.x - cam > W + 20) return; shadow(e.x - cam, e.y, 7); drawSpr(SPR.bug[Math.floor(S.t * (e.st ? 20 : 4)) % 2], e.x - cam, e.y + .5, true); });
}
// the bone itself, from the CT picture: ends as they are, shaft drawn out; broken ends show the spongy inside
function femArt(x){
  var f = LV.fem, im = SPR.fmb[0], iw = im.width, ih = im.height, c0 = mk(iw, ih), y0 = c0.getContext("2d", { willReadFrequently:true }); y0.drawImage(im, 0, 0); var G = y0.getImageData(0, 0, iw, ih).data, R = hexs(PBONE), B = hexs(PMARROW), len = FEM_A + f.m + iw - FEM_B, i, j;
  var top = [], bot = []; for (i = 0; i < iw; i++){ var a = 0, b = ih - 1; while (a < ih && !G[(a * iw + i) * 4 + 3]) a++; while (b > a && !G[(b * iw + i) * 4 + 3]) b--; top[i] = a; bot[i] = b; }
  var holes = [], c = f.c0 + 17, end = f.c1 - 17; for (; c < end; c++) if (LV.g[8 * LV.cols + c] !== 1){ var h0 = c; while (c < end && LV.g[8 * LV.cols + c] !== 1) c++; holes.push([h0, c]); }
  var cr = []; LV.chase.forEach(function(q){ chaseSecs(q); q.secs.forEach(function(s){ if (!s.last) cr.push(s.b); }); });
  function px(u, v){ return u < 0 || v < 0 || u >= iw || v >= ih ? 0 : G[(v * iw + u) * 4 + 3] ? G[(v * iw + u) * 4] : 0; }
  for (var s0 = 0; s0 < len; s0 += 768){
    var sw = Math.min(768, len - s0), D = new ImageData(sw, ih + 8), A = D.data;
    for (i = 0; i < sw; i++){
      var s = s0 + i, X = f.x + s, u = s < FEM_A ? s : s < FEM_A + f.m ? FEM_A + (s - FEM_A) / f.m * (FEM_B - FEM_A) : s - FEM_A - f.m + FEM_B, ui = Math.min(iw - 1, Math.floor(u)), uf = u - ui, un = Math.min(iw - 1, ui + 1);
      var e = Math.min(clamp((s - 300) / 220, 0, 1), clamp((FEM_A + f.m + 60 - s) / 260, 0, 1)); e = e * e * (3 - 2 * e); var kf = 1 - .34 * e, tp = top[ui] + (top[un] - top[ui]) * uf, bt = bot[ui] + (bot[un] - bot[ui]) * uf, t0 = tp + (64 - tp) * clamp(e * 3, 0, 1), H1 = (bt - tp) * kf; if (bot[ui] <= top[ui]) continue;
      var near = holes.filter(function(q){ return X > q[0] * T - 40 && X < q[1] * T + 40; }), crk = cr.filter(function(q){ return Math.abs(q * T - X) < 14; });
      for (j = Math.floor(t0); j <= t0 + H1; j++){ if (j < 0 || j >= ih + 8) continue; var Y = FEM_OY + j, v = tp + (j - t0) / kf, vi = Math.floor(v), g0 = px(ui, vi), g1 = px(un, vi); if (!g0) continue; if (!g1) g1 = g0;
        var dh = 99, soft = clamp((Y - FEM_TOP) / 22, .12, 1), q, z; for (z = 0; z < near.length; z++){ q = near[z]; var l = q[0] * T + jagC(Y, q[0]) * soft, r = q[1] * T + jagC(Y, q[1]) * soft; dh = Math.min(dh, X < (l + r) / 2 ? l - X : X - r); } if (dh < 0) continue;
        var by = BAYER[(Y & 3) * 4 + (X & 3)] / 16 - .47, gr = (g0 + (g1 - g0) * uf) / 255, e1 = j - t0, e2 = t0 + H1 - j, C; gr += (vnoise(X * .035, Y * .42) - .5) * .2 + (vnoise(X * .3, Y * .3) - .5) * .08 - Math.max(0, .5 - e2 / 24) * .3;
        var ms = (vnoise(X * .035, 7) - .45) * 24 + (hash2(X, 5) - .5) * 3;
        if (e1 < 1 || e2 < 1 || dh < 1.1 || !px(ui, vi - 1) || !px(ui, vi + 1) || !px(Math.max(0, ui - 1), vi) || !px(un, vi)) C = e1 < 1 && ms > 1 ? MOSS[1] : R[0];
        else if (dh < 9 + (vnoise(Y * .3, X * .01) - .5) * 9){ var rim = Math.min(e1, e2); if (rim < 7) C = R[clamp(Math.floor(6.2 - dh * .2 + by), 3, 7)]; else { var hc = vnoise(X * .5, Y * .5), mid = clamp((rim - 12) / 14, 0, 1); C = B[clamp(Math.floor((hc > .5 ? 5.4 : 2.4) - mid * 2 + by), 0, 6)]; } }
        else if (e1 < ms) C = MOSS[e1 < 2 ? 0 : e1 < ms - 3 ? 1 : 2];
        else { C = R[clamp(1 + Math.floor((gr * 1.02 + .03) * 7 + by * .7), 1, 7)]; if (hash2(X, Y) > .996) C = R[2]; }
        for (z = 0; z < crk.length; z++){ var dc = X - crk[z] * T - jagC(Y, crk[z]); if (e1 >= 0 && Math.abs(dc) < .7 + (hash2(crk[z], Y >> 3) > .6 ? .6 : 0)) C = R[0]; else if (dc > 0 && dc < 2 && e1 > ms) C = R[6]; }
        var k = (j * sw + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; }
    }
    var o = mk(sw, ih + 8); o.getContext("2d").putImageData(D, 0, 0); setPx(x, o, f.x + s0, FEM_OY);
  }
}
// the ravine walls at each end: layered rock with grass on top
function rockArt(x, c0, c1){
  var X0 = c0 * T, w = (c1 - c0) * T, h = LV.rows * T, R = hexs(PROCK), i, j, p, a = new Uint8Array((w + 40) * (h + 40)), ww = w + 40;
  for (i = 0; i < ww; i++){ var X = clamp(X0 + i - 20, 0, LV.cols * T - 1), cv = 1e9; if (X0 + i - 20 >= X0 && X < X0 + w || c0 === 0 || c1 === LV.cols) LV.curves.forEach(function(q){ if (!q.bone && X >= q.x && X < q.x + q.w) cv = curveY(q, X); });
    for (j = 0; j < h + 40; j++){ var Y = clamp(j - 20, 0, h - 1), tx = Math.floor(X / T); a[j * ww + i] = (X0 + i - 20 >= X0 || c0 === 0) && (X0 + i - 20 < X0 + w || c1 === LV.cols) && (LV.g[Math.floor(Y / T) * LV.cols + tx] === 1 || Y >= cv) ? 1 : 0; } }
  var d = edt(a, ww, h + 40), c = mk(w, h), y = c.getContext("2d"), D = y.createImageData(w, h), A = D.data;
  function ledge(X, Y){ var q = (Y + vnoise(X * .03, 4) * 26 + vnoise(X * .12, 6) * 5) / 13, fr = q - Math.floor(q); return fr < .8 ? fr * 5 : (1 - fr) * 20; }
  for (i = 0; i < w; i++){ var top = 999; for (j = 0; j < h; j++){ p = (j + 20) * ww + i + 20; if (!a[p]){ top = 0; continue; } top++; var X1 = X0 + i, e = d[p], by = BAYER[(j & 3) * 4 + (X1 & 3)] / 16 - .47, C, le = ledge(X1, j), sl = le - ledge(X1, j + 1), fl = vnoise(X1 * .11, j * .02) - .5, band = vnoise((j + vnoise(X1 * .02, 2) * 30) * .07, 9) - .5, L = .5 + fl * .5 + band * .4 + sl * .045 + le * .012 - clamp(e / 160, 0, .26) + (e < 5 ? .12 : 0) + (vnoise(X1 * .35, j * .35) - .5) * .2, ms = (vnoise(X1 * .05, 7) - .2) * 13 + (hash2(X1, 5) - .5) * 3 + 3;
      if (e <= 1.2) C = top < 3 ? MOSS[1] : R[0]; else if (top <= ms && top < 30) C = MOSS[top < 3 ? 0 : top < ms - 4 ? 1 : top < ms - 1.4 ? 2 : 3]; else C = R[clamp(Math.floor(L * 7 + by * .8) - (top < ms + 2.5 && top < 30 ? 1 : 0), 1, 7)];
      var k = (j * w + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; } }
  y.putImageData(D, 0, 0); setPx(x, c, X0, 0);
}
function femurArt(x){
  var f = LV.fem; rockArt(x, 0, f.c0 + 6); rockArt(x, f.c1, LV.cols); femArt(x);
  LV.spurs.forEach(function(s, i){ var h = s[2] * T; setPx(x, sculpt(24, h + 10, [{ r:7, b:2, f:function(c){ poly(c, [[3, h + 9], [4, 7], [8, 1], [11, 5], [15, 0], [19, 6], [21, h + 9]], "#fff"); }, add:function(a, b){ return (vnoise(a * .5, b * .15 + i) - .5) * 4; } }], { pal:PBONE }), s[0] * T - 4, s[1] * T - h - 2); });
  LV.lows.forEach(function(s, i){ var w = s[2] * T, h = 48; setPx(x, sculpt(w + 14, h + 6, [{ r:14, b:3, f:function(c){ poly(c, [[2, 14], [9, 3], [w * .4, 5], [w * .7, 0], [w + 8, 7], [w + 13, 22], [w + 8, h - 4], [w + 1, h + 1], [w * .5, h - 1], [9, h + 2], [3, h - 8]], "#fff"); }, add:function(a, b){ return (vnoise(a * .2, b * .2 + i) - .5) * 3.4; } }], { pal:PBONE, cap:mossCap ? function(a, b, u){ return u < 2 + vnoise(a * .16, i) * 6 ? MOSS[u < 1.4 ? 0 : u < 4 ? 1 : 2] : null; } : null }), s[0] * T - 7, s[1] * T - 3);
    [[s[0] * T + 1, 0], [s[0] * T + w - 6, 1]].forEach(function(q){ poly(x, [[q[0] - 1, (s[1] + 3) * T], [q[0] + 6, (s[1] + 3) * T], [q[0] + 4, (s[1] + 4) * T], [q[0] + 1, (s[1] + 4) * T]], "rgba(51,38,58,.55)"); }); });
  var r = mulberry(23); LV.fingers.length || LV.curves.forEach(function(e){ for (var i = 24; i < e.w - 24; i += 20 + r() * 34){ var X = e.x + i, Y = curveY(e, X); for (var q = 0; q < 5; q++){ var a = -Math.PI + .3 + q * .62; ell(x, X + Math.cos(a) * 5, Y - 1 + Math.sin(a) * 4, 4.5, 1.8, q % 2 ? "#2e8a3a" : "#46a848", a); } } });
}
function markFem(){ return paint(16, 16, function(x){ x.scale(16 / 30, 16 / 30); ell(x, 15, 15, 14, 14, "#4a2a3c"); ell(x, 15, 15, 12.6, 12.6, "#f0a070"); ell(x, 15, 20, 11, 7, "#ffd696"); x.translate(15, 15); x.rotate(-.7); [["#33263a", 1.4], ["#fff6de", 0]].forEach(function(q){ x.fillStyle = q[0]; x.fillRect(-9, -2.4 - q[1], 17, 4.8 + q[1] * 2); ell(x, -9, -2.6, 3.2 + q[1], 3.2 + q[1], q[0]); ell(x, -8.4, 3.6, 3.6 + q[1], 3.6 + q[1], q[0]); ell(x, 8.6, -3, 3.8 + q[1], 3.4 + q[1], q[0]); ell(x, 8.6, 3, 3.8 + q[1], 3.4 + q[1], q[0]); }); ell(x, -9, 2.6, 1.2, 1, "#ffffff"); }); }

/* --- questions from the ordinary enemies here --- */
var FBANK = [
  { prompt:"The femur is the bone of which part of the body?", options:["Thigh", "Forearm", "Lower leg", "Upper arm"], answer:"Thigh", explain:"The femur is the thigh bone. It’s the longest and strongest bone in the body." },
  { prompt:"Which part of the femur sits in the acetabulum?", options:["Femoral head", "Greater trochanter", "Medial condyle", "Shaft"], answer:"Femoral head", explain:"The round femoral head is the ball of the hip’s ball-and-socket joint." },
  { prompt:"Which bump can you feel on the outer side of your hip?", options:["Greater trochanter", "Lesser trochanter", "Femoral head", "Medial epicondyle"], answer:"Greater trochanter", explain:"The greater trochanter is just under the skin on the outer side, so it’s a useful positioning landmark." },
  { prompt:"The femoral condyles sit on top of which bone?", options:["Tibia", "Fibula", "Patella", "Talus"], answer:"Tibia", explain:"The two rounded condyles rest on the flat top of the tibia to form the main part of the knee joint." },
  { prompt:"The lesser trochanter is on which side of the femur?", options:["Inner (medial)", "Outer (lateral)", "It’s at the knee end", "It’s on the head"], answer:"Inner (medial)", explain:"It points inwards and backwards. The iliopsoas muscle attaches there." },
  { prompt:"Which part joins the femoral head to the shaft?", options:["Femoral neck", "Linea aspera", "Intercondylar fossa", "Patella"], answer:"Femoral neck", explain:"The neck is narrow and set at an angle. It’s a common place for a fracture in older people." },
  { prompt:"Which bone glides over the front of the lower femur?", options:["Patella", "Fibula", "Ischium", "Tibia"], answer:"Patella", explain:"The patella, or kneecap, slides in a groove between the condyles as the knee bends." }
];
