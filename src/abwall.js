/* ======================================================================
   MUSCLE MAYHEM 2-3: SIX-PACK ATTACK
   The abdominal wall as a maze of three layers. Down slips a layer deeper, up comes back out. Each layer's paths follow its own fibres,
   seen from the front, starting on the patient's right (screen left) and heading for the middle:
     0 external oblique      down and in: ramps lead down
     1 internal oblique      up and in: ramps lead up
     2 transversus abdominis straight across
   Rectus abdominis is a straight climb. Past the linea alba (LV.midX) the obliques are mirrored: external leads up, internal leads down.
   Tiles 32+mask are solid, and 48+mask one-way, only in the layers whose bits are set (tileAt in game.html).
   ====================================================================== */
var ABV = /*__ABWALL_VOICE__*/null;                      // assets/audio/abwall_voice.json (cinematic/voice/abwall_gen.py)
var AL = [
  { n:"EXTERNAL OBLIQUE", s:"Down and in, like hands in pockets", c:"#ff9a4a", hi:"#ffc796", mid:"#d9774a", lo:"#96402f", dk:"#4a1c1e", bg:["#8a4436", "#5e2a2a"] },
  { n:"INTERNAL OBLIQUE", s:"Up and in, crossing the external", c:"#3fdccd", hi:"#a4eadd", mid:"#4a9c98", lo:"#24595f", dk:"#10323a", bg:["#2f6a6c", "#1c434c"] },
  { n:"TRANSVERSUS ABDOMINIS", s:"Straight across, like a belt", c:"#b79bff", hi:"#d6c6ff", mid:"#8a72c0", lo:"#4c3a80", dk:"#251a4a", bg:["#574784", "#332757"] }
];
var ABC = { t:0, map:{} }, ABCW = 24;                    // painted pieces of wall, 24 tiles wide, per layer
function abw(){ return LV.theme === "abwall"; }
function abTile(v){ var on = ((v & 15) >> LV.lay) & 1; return v >= 48 ? (on ? 2 : 0) : on ? 1 : 0; }
function fibY(e, x){ var m = 10, t = e.up ? clamp((x - e.x) / (e.w - m), 0, 1) : clamp((x - e.x - m) / (e.w - m), 0, 1); return e.y + e.rise * t; }

function abKit(k, N){
  function each(x, y, w, h, f){ for (var i = x; i < x + w; i++) for (var j = Math.max(0, y); j < Math.min(N, y + h); j++) f(i, j); }
  k.fill = function(x, y, w, h, v){ each(x, y, w, h, function(i, j){ lvSet(i, j, v || 39); }); };
  k.open = function(x, y, w, h, L){ each(x, y, w, h, function(i, j){ var v = LV.g[j * LV.cols + i], m = v === 1 ? 7 : v >= 32 && v < 48 ? v & 15 : 0; m = L === undefined ? 0 : m & ~(1 << L); lvSet(i, j, m ? 32 + m : 0); }); };
  // a strap of fibres from column x, row r: n rows down (or up, if minus) over w columns. hid: tunnelled through the wall
  k.fib = function(L, x, r, n, w, hid){
    var e = lvEnt("rib", x, r, { fib:true, layer:L, x:x * T, y:r * T, w:w * T, hgt:0, rise:n * T, up:n < 0, hid:!!hid, off:L !== LV.lay, flat:hid && !n }); LV.fibs.push(e);
    if (e.flat) e.off = true;
    if (hid) for (var c = 0; c < w; c++){ var a = fibY(e, (x + c) * T), b = fibY(e, (x + c + 1) * T), t = Math.floor(Math.min(a, b) / T + .001) - 3, d = Math.min(Math.ceil(Math.max(a, b) / T + .3), r + Math.max(0, n)); if (n === 0) d = r; k.open(x + c, t, 1, d - t, L); }
    return e; };
  k.room = function(x, r, w){ k.open(x, r - 4, w, 4); };
  k.pad = function(x, r, w, m){ for (var i = 0; i < w; i++) lvSet(x + i, r, m ? 48 + m : 2); };
  k.put = function(kind, x, r, o){ return lvEnt(kind, x, r - 1, o); };
  k.sign = function(x, t, s, r){ LV.signs.push({ x:x * T, y:(r === undefined ? N - k.h : r) * T, t:t, s:s }); };
}
BUILD["2-3"] = function(k){
  var N = LV.rows, x, i; LV.signs = []; LV.fibs = []; LV.lay = LV.old = 0; abKit(k, N);
  // the way in: the lesson, then the fibres cross over a cliff
  x = k.run(27, 3); k.tok(12, 15, N - 6); k.sign(20, "THREE LAYERS THICK", "Down: go deeper.  Up: come back out"); LV.zones.push({ x:23, t:"UP AND IN", s:"Internal oblique’s fibres climb towards the middle" });
  x = k.run(9, 2); k.fib(1, x, N - 3, -6, 9); k.fib(0, x, N - 9, 6, 9); k.fib(2, x, N - 6, 0, 9); for (i = 0; i < 4; i++) lvEnt("tok", x + 2 + i * 2, N - 6 - i, { y:(N - 6 - i * 1.4) * T });
  x = k.run(12, 9); k.on("cp", x + 2); LV.scan = (x + 4) * T; k.skel("ab_ra");
  // straight across
  k.zone("", "STRAIGHT ACROSS", "Transversus abdominis is the deepest of the three", k.c); x = k.gap(15); k.fib(2, x, N - 9, 0, 15); k.fib(0, x, N - 9, 5, 8); k.fdisc(x + 9, N - 4, 3); k.tok(x + 9, x + 11, N - 6); k.tok(x + 4, x + 10, N - 11);
  k.on("cp", k.run(5) + 2); k.foe("lurker", "ab_ta");
  // down and in: the first hidden tunnels
  k.zone("", "HIDDEN PASSAGES", "Look for the glimmer, and follow the fibres", k.c - 5);
  x = k.run(11, 3); k.fill(x, 0, 11, N - 3); k.fib(0, x, N - 9, 6, 9, true); k.open(x + 9, N - 7, 2, 4, 0); k.tok(x + 3, x + 7, N - 7);
  k.fib(1, x, N - 9, -4, 6, true); k.open(x + 6, N - 17, 4, 4, 1); k.put("page", x + 8, N - 13, { id:"p1" });
  x = k.run(8); k.on("cp", x + 2); k.on("crab", x + 6); k.skel("ab_eo");
  // the first maze: up, across, down
  x = k.run(46, 3); k.fill(x, 0, 46, N - 3); k.zone("", "THE MAZE", "Every layer goes its own way", x - 2);
  k.room(x, N - 3, 6); k.put("cp", x + 2, N - 3); k.fib(1, x + 6, N - 3, -6, 9, true); k.fib(2, x + 6, N - 3, 0, 9, true); k.room(x + 15, N - 3, 6); k.tok(x + 16, x + 19, N - 5); k.put("spiky", x + 18, N - 3);
  k.room(x + 15, N - 9, 6); k.put("cp", x + 17, N - 9); k.fib(2, x + 21, N - 9, 0, 9, true); k.fib(0, x + 21, N - 9, 6, 9, true); k.fib(1, x + 21, N - 9, -6, 9, true); k.room(x + 30, N - 3, 5); k.tok(x + 31, x + 33, N - 5); k.room(x + 30, N - 15, 5); k.tok(x + 31, x + 33, N - 17); k.tok(x + 23, x + 27, N - 11);
  k.room(x + 30, N - 9, 5); k.put("cp", x + 32, N - 9); k.fib(0, x + 35, N - 9, 6, 9, true); k.open(x + 44, N - 7, 2, 4, 0);
  k.on("cp", k.run(4) + 2); k.foe("sid", "ab_io"); x = k.run(9); k.on("ribguard", x + 5);
  // rectus abdominis: straight up, slipping behind the bands
  x = k.run(15, 3); k.zone("", "RECTUS ABDOMINIS", "Straight up! The bands stick to the front, so slip behind them", x - 1); k.fill(x, 0, 2, N - 6); k.fill(x + 13, N - 17, 2, 14); k.put("cp", x + 3, N - 3);
  k.fill(x + 2, N - 8, 11, 1, 33); k.fill(x + 2, N - 14, 11, 1, 33); k.pad(x + 2, N - 6, 5, 7); k.pad(x + 6, N - 9, 5, 6); k.pad(x + 2, N - 12, 5, 5); k.pad(x + 7, N - 15, 6, 3); LV.shaft = x;
  [[4, 7], [8, 10], [4, 13], [9, 16]].forEach(function(q){ k.tok(x + q[0], x + q[0] + 1, N - q[1] - 1); });
  x = k.run(18, 17); k.on("cp", x + 2); LV.midX = (x + 9) * T; k.zone("", "LINEA ALBA", "The white line, where both sides meet", x + 3); k.skel("ab_la"); k.foe("sid", "ab_ra2");
  // the other side: everything is mirrored
  x = k.run(14, 9); k.fill(x, 0, 14, N - 9); k.zone("", "MIRROR IMAGE", "On this side, internal oblique leads down", x - 4); k.fib(1, x, N - 17, 8, 12, true); k.open(x + 12, N - 13, 2, 4, 1); k.tok(x + 4, x + 9, N - 14); k.fib(0, x, N - 17, -4, 6, true); k.open(x + 6, 0, 4, 3, 0); k.tok(x + 7, x + 9, 1);
  k.on("cp", k.run(5) + 2); k.foe("lurker", "ab_eo2");
  k.zone("", "WOVEN", "Change layers as you go", k.c); x = k.gap(31); k.fib(2, x, N - 9, 0, 9); k.pad(x + 9, N - 9, 2); k.fib(0, x + 11, N - 9, -4, 7); k.pad(x + 18, N - 13, 2); k.fib(1, x + 20, N - 13, 4, 7); k.pad(x + 27, N - 9, 2);
  k.fib(0, x, N - 9, -4, 7); k.fib(1, x + 11, N - 9, 3, 6); k.fib(2, x + 20, N - 13, 0, 7); k.tok(x + 2, x + 7, N - 11); k.tok(x + 13, x + 16, N - 13); k.tok(x + 22, x + 25, N - 15);
  k.on("cp", k.run(5) + 2); k.foe("flex", "ab_io2"); x = k.run(8); k.on("bonebat", x + 5, { y:(N - 9) * T - 60 });
  // the second maze: down, across, up
  x = k.run(46, 3); k.fill(x, 0, 46, N - 3); k.zone("", "THE OTHER MAZE", "Which way do the fibres run on this side?", x - 2);
  k.room(x, N - 9, 6); k.put("cp", x + 2, N - 9); k.fib(1, x + 6, N - 9, 6, 9, true); k.fib(0, x + 6, N - 9, -6, 9, true); k.fib(2, x + 6, N - 9, 0, 9, true); k.room(x + 15, N - 15, 6); k.put("page", x + 19, N - 15, { id:"p2" }); k.room(x + 15, N - 9, 6); k.put("spiky", x + 18, N - 9); k.tok(x + 16, x + 19, N - 11);
  k.room(x + 15, N - 3, 6); k.put("cp", x + 17, N - 3); k.fib(2, x + 21, N - 3, 0, 9, true); k.tok(x + 23, x + 27, N - 5); k.room(x + 30, N - 3, 5); k.put("cp", x + 32, N - 3); k.fib(0, x + 35, N - 3, -6, 9, true); k.open(x + 44, N - 13, 2, 4, 0);
  k.h = 9; k.on("cp", k.run(4) + 2); k.foe("knot", "ab_ta2");
  // three gates, each open in one layer only
  x = k.run(36); k.on("cp", x + 1); k.zone("", "THREE GATES", "Read the sign, then pick the layer", x);
  [["ITS FIBRES RUN STRAIGHT ACROSS", 2], ["THE LAYER NEAREST THE SKIN", 0], ["THE LAYER IN THE MIDDLE", 1]].forEach(function(q, n){ k.sign(x + 6 + n * 11, "WAY THROUGH", q[0]); k.fill(x + 11 + n * 11, 0, 2, N - 9, 32 + (7 & ~(1 << q[1]))); });
  k.on("cp", k.run(4) + 2); k.foe("lurker", "ab_all"); k.run(3, 7); k.run(3, 5);
};

function fibSnap(oldB){                                          // a strap that starts at floor level lifts the feet off the floor
  for (var i = 0; i < LV.fibs.length; i++){ var e = LV.fibs[i]; if (e.off || P.x < e.x || P.x > e.x + e.w) continue; var y = fibY(e, P.x); if (y < P.y + .5 && y > P.y - 7 && oldB <= y + 7){ P.y = y; P.vy = 0; P.ground = true; P.on = e; return; } }
}
/* --- changing layer --- */
function abRamps(){ LV.fibs.forEach(function(e){ e.off = e.flat || e.layer !== LV.lay; }); }
function abSolid(L){ var o = LV.lay, hit = false, x, y; LV.lay = L; for (x = -1; x < 2; x++) for (y = 0; y < 3; y++) if (solidAt(Math.floor((P.x + x * 4.6) / T), Math.floor((P.y - 1.5 - y * (ph() - 2.5) / 2) / T))) hit = true; LV.lay = o; return hit; }
function abSwitch(d){
  var n = LV.lay + d, i; if (S.mode !== "play") return;
  if (n < 0 || n > 2){ S.lb = .3; SFX.play("clack"); if (n < 0) tipOnce("about", "AT THE SURFACE", "External oblique is the outermost layer"); else tipOnce("abin", "AS DEEP AS IT GOES", "Transversus abdominis is the deepest layer"); return; }
  if (abSolid(n)){ S.lb = .3; SFX.play("clang"); tipOnce("abblock", "MUSCLE IN THE WAY", "That layer is solid just here. Try a little further along"); return; }
  LV.old = LV.lay; LV.lay = n; S.lt = .34; abRamps(); if (P.on && P.on.off) P.on = null; SFX.play("whoosh"); for (i = 0; i < 9; i++) puff(P.x + (Math.random() - .5) * 18, P.y - Math.random() * 24, AL[n].c);
}
function abStep(dt){
  if (S.lt > 0) S.lt = Math.max(0, S.lt - dt); if (S.lb > 0) S.lb = Math.max(0, S.lb - dt);
  if (abSolid(LV.lay)) for (var i = 0; i < 3; i++) if (!abSolid(i)){ LV.old = LV.lay; LV.lay = i; abRamps(); break; }     // after a fall: never start inside a wall
  if (!ABV || S.trick || S.mode !== "play" || !P.ground) return;
  if (!LV.taught && P.x > 7 * T){ LV.taught = true; cuffTalk(["ab_1", "ab_2", "ab_3", "ab_4", "ab_5", "ab_6", "ab_7", "ab_8", "ab_9"], P.x + 46, -1, 2); }
  else if (!LV.read && P.x > LV.scan && P.x < LV.scan + 8 * T){ LV.read = true; cuffTalk(["am_1", "am_2", "am_3", "am_4"], P.x + 46, -1, 0).then(function(){ S.chart = null; }); }
  else if (!LV.mirr && P.x > LV.midX - 30 && P.x < LV.midX + 9 * T && P.y < 9 * T){ LV.mirr = true; cuffTalk(["ab_m1", "ab_m2"], P.x + 46, -1, 99); }
  else if (!LV.ended && P.x > LV.hutX - 62){ LV.ended = true; cuffTalk(["ae_1", "ae_2", "ae_3"], P.x - 34, 1, 99); }
}
function abNamed(q){ bark("aa_" + q.replace("ff_ab_", "")); }

/* --- two creatures --- */
DFOE.lurker = { name:"Layer Lurker", tip:"It charges in one layer only. Slip into another!", w:28, soft:true, end:"The Layer Lurker unravels", step:lurkStep, draw:lurkDraw };
DFOE.sid = { name:"Sit-Up Sid", tip:"He curls up and rolls. Jump over him!", w:28, soft:true, end:"Sit-Up Sid flops flat", step:sidStep, draw:sidDraw };
function lurkStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.ly = -1; e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (here && e.cd <= 0 && Math.abs(dx) < 190){ e.st = "tell"; e.u = 0; e.ly = LV.lay; SFX.play("rattle"); } }
  else if (e.st === "tell"){ if (e.u > 1.15){ e.st = "dash"; e.u = 0; e.from = e.x; e.n++; SFX.play("whoosh"); } }
  else if (e.st === "dash"){ e.x -= 215 * dt; e.dir = -1; if (LV.lay === e.ly && dfoeHit(e.x, e.y, 22, 22)) hurt(e.x); if (e.x < L + 12){ e.x = L + 12; e.st = "home"; e.u = 0; } }
  else { e.dir = 1; e.ly = -1; e.x = Math.min(e.hx, e.x + 190 * dt); if (e.x >= e.hx){ if (e.n >= 3) dfoeDizzy(e, 4.6); else { e.st = "idle"; e.cd = .3; } } }
}
function sidStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (dfoeHit(e.x, e.y, 16, 28)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 185){ e.st = "tell"; e.u = 0; SFX.play("grind"); } }
  else if (e.st === "tell"){ if (dfoeHit(e.x, e.y, 16, 20)) hurt(e.x); if (e.u > .75){ e.st = "roll"; e.u = 0; e.dir = -1; e.a = 0; SFX.play("roll"); } }
  else { e.x += e.dir * 148 * dt; e.a += e.dir * dt * 13; if (Math.random() < dt * 20) puff(e.x - e.dir * 8, e.y, "#f0c0a0"); if (dfoeHit(e.x, e.y, 15, 15)) hurt(e.x);
    if (e.dir < 0 && e.x < L + 14){ e.dir = 1; SFX.play("stomp"); S.quake = .12; } else if (e.dir > 0 && e.x >= e.hx){ e.x = e.hx; e.n++; if (e.n >= 2) dfoeDizzy(e, 4.4); else { e.st = "idle"; e.cd = .5; } } }
}
function lurkDraw(e, x, y, dz, flip, sw){
  var k = e.ly < 0 || e.ly === undefined ? 3 : e.ly, same = e.ly === LV.lay, bob = Math.sin(S.t * 5) * 1.6; shadow(x, y, 12);
  g.globalAlpha = dz || e.st === "idle" || same ? 1 : e.st === "home" ? .5 : .42; drawSpr(SPR.lurk[dz ? 4 : k], x + sw + (e.st === "tell" ? Math.sin(S.t * 45) * .8 : 0), y - (dz ? 0 : 5 + bob), e.dir > 0); g.globalAlpha = 1;
  if ((e.st === "tell" || e.st === "dash") && k < 3){ var q = AL[k], w; g.font = "700 7.4px 'Pixelify Sans', sans-serif"; g.textAlign = "center"; w = g.measureText(q.n).width + 10; g.fillStyle = "#1c1020"; g.fillRect(snap(x - w / 2 - 1), snap(y - 62), w + 2, 13); g.fillStyle = q.c; g.fillRect(snap(x - w / 2), snap(y - 61), w, 11); g.fillStyle = "#1c1020"; g.fillText(q.n, x, y - 52.6); }
  return dz ? 24 : 40;
}
function sidDraw(e, x, y, dz, flip, sw){
  if (e.st === "roll"){ shadow(x, y, 10); spinSpr(SPR.sid[2], x, y - 10, e.a); return 40; }
  shadow(x, y, 13); drawSpr(SPR.sid[dz ? 3 : e.st === "tell" ? 1 : 0], x + sw + (e.st === "tell" ? Math.sin(S.t * 50) * .7 : 0), y + .8, !flip); return dz ? 24 : 46;
}
function buildAbFoes(){
  if (SPR.lurk) return; if (!SPR.knot) buildCuffFoes();
  function eye(x, X, Y, r, px){ ell(x, X, Y, r + .8, r + .9, COL_); ell(x, X, Y, r, r * 1.08, "#fff8ea"); ell(x, X + (px || 0), Y + .2, r * .5, r * .6, "#2a1020"); ell(x, X + (px || 0) - .4, Y - .4, .5, .5, "#fff"); }
  function cross(x, X, Y, r){ strokeP(x, [[X - r, Y - r], [X + r, Y + r]], COL_, 1.3); strokeP(x, [[X + r, Y - r], [X - r, Y + r]], COL_, 1.3); }
  // Layer Lurker: a leaf of woven fibres with a tail of loose strands. One in each layer's colour, 3 undecided, 4 worn out
  SPR.lurk = [0, 1, 2, 3, 4].map(function(f){ return paint(50, 36, function(x){ x.lineCap = "round"; var q = f < 3 ? AL[f] : { c:"#e8b8a0", hi:"#f8e0cc", mid:"#c98a78", lo:"#8a4a48" }, cy = f === 4 ? 25 : 17, ry = f === 4 ? 7 : 11, i;
    for (i = 0; i < 4; i++){ [[COL_, 4], [i % 2 ? q.hi : q.mid, 2.4]].forEach(function(p){ x.strokeStyle = p[0]; x.lineWidth = p[1]; x.beginPath(); x.moveTo(32, cy - 5 + i * 3.4); x.quadraticCurveTo(40, cy - 10 + i * 6, 47 - i % 2 * 3, cy - 8 + i * 5.4); x.stroke(); }); }
    x.fillStyle = COL_; blob(x, [[2, cy + 1], [10, cy - ry - 1], [24, cy - ry - 2], [37, cy - 4], [37, cy + 5], [24, cy + ry + 1], [10, cy + ry]]); x.fillStyle = q.mid; blob(x, [[3.6, cy + 1], [10.6, cy - ry + .4], [24, cy - ry - .4], [35.4, cy - 3.6], [35.4, cy + 4.4], [24, cy + ry - .4], [10.6, cy + ry - 1.4]]);
    x.save(); x.beginPath(); x.ellipse(19, cy, 14.6, ry - 1.4, 0, 0, 7); x.clip(); for (i = -3; i < 8; i++){ strokeP(x, [[i * 6 - 4, cy - 14], [i * 6 + 10, cy + 14]], i % 2 ? q.hi : q.lo, 1.5); strokeP(x, [[i * 6 + 10, cy - 14], [i * 6 - 4, cy + 14]], i % 2 ? q.c : q.lo, 1.1); } x.restore();
    if (f === 4){ cross(x, 11, cy - 1, 2); cross(x, 19, cy - 1, 2); return; } eye(x, 10.4, cy - 2, 2.9, -.9); eye(x, 18.4, cy - 2, 2.9, -.9); strokeP(x, [[6.4, cy - 7], [12.4, cy - 4.8]], COL_, 1.8); strokeP(x, [[22.4, cy - 7], [16.4, cy - 4.8]], COL_, 1.8); x.fillStyle = COL_; blob(x, [[8, cy + 3.4], [14, cy + 4.6], [20, cy + 3.4], [14, cy + 8.4]]); poly(x, [[11, cy + 4.6], [12.4, cy + 4.8], [11.8, cy + 6.6]], "#fff"); poly(x, [[16, cy + 4.8], [17.4, cy + 4.6], [16.6, cy + 6.6]], "#fff"); }); });
  // Sit-Up Sid: six-pack, sweatband, gym shorts. 0 standing, 1 curling up, 2 a ball, 3 flat out
  SPR.sid = [0, 1, 2, 3].map(function(f){ return paint(f === 2 ? 24 : 46, f === 2 ? 24 : 46, function(x){ x.lineCap = "round"; x.lineJoin = "round"; var sk = "#d8685c", hi = "#f4a08a", i;
    function pack(X, Y, s){ x.fillStyle = COL_; x.fillRect(X - 6.6 * s, Y - 1, 13.2 * s, 15.4 * s); for (var r = 0; r < 3; r++) for (var c = 0; c < 2; c++){ x.fillStyle = hi; x.fillRect(X - 5.6 * s + c * 5.9 * s, Y + r * 4.7 * s, 5.2 * s, 4 * s); x.fillStyle = "rgba(255,240,220,.6)"; x.fillRect(X - 5 * s + c * 5.9 * s, Y + .5 + r * 4.7 * s, 2.4 * s, 1); } }
    function head(X, Y, d){ ell(x, X, Y, 7.4, 7, COL_); ell(x, X, Y, 6.4, 6, sk); x.fillStyle = "#fff4e0"; x.fillRect(X - 6.2, Y - 4.4, 12.4, 2.6); x.fillStyle = "#3fa7d8"; x.fillRect(X - 6.2, Y - 3.5, 12.4, .9); if (d){ cross(x, X - 2.6, Y + 1, 1.4); cross(x, X + 2.8, Y + 1, 1.4); } else { eye(x, X - 2.8, Y + .8, 1.7, -.5); eye(x, X + 2.6, Y + .8, 1.7, -.5); } strokeP(x, [[X - 2.6, Y + 4], [X, Y + 3.4], [X + 2.6, Y + 4]], COL_, 1.2); }
    if (f === 2){ ell(x, 12, 12, 11, 11, COL_); ell(x, 12, 12, 10, 10, sk); ell(x, 9, 7, 4, 2.6, hi); for (i = 0; i < 3; i++) strokeP(x, [[4, 9 + i * 4], [20, 11 + i * 4]], i % 2 ? hi : "#8a2f3c", 1.3); x.fillStyle = "#fff4e0"; x.fillRect(5, 3.4, 14, 2.4); x.fillStyle = "#3a56a8"; x.fillRect(6, 17.6, 12, 3); return; }
    if (f === 3){ strokeP(x, [[10, 40], [3, 43]], COL_, 5.6); strokeP(x, [[10, 40], [3, 43]], sk, 3.8); ell(x, 21, 38, 13, 6.4, COL_); ell(x, 21, 38, 12, 5.4, sk); for (i = 0; i < 3; i++){ x.fillStyle = hi; x.fillRect(14 + i * 5, 34.4, 4, 3.4); x.fillRect(14 + i * 5, 38.4, 4, 3.2); } head(37, 37, true); return; }
    var by = f ? 8 : 0; [[18, 1], [28, -1]].forEach(function(q){ strokeP(x, [[q[0], 34], [q[0] - q[1] * (f ? 5 : 1), 43]], COL_, 6); strokeP(x, [[q[0], 34], [q[0] - q[1] * (f ? 5 : 1), 42.4]], sk, 4.2); });
    x.fillStyle = COL_; blob(x, [[10, 19 + by], [23, 14 + by], [36, 19 + by], [32, 35], [23, 38], [14, 35]]); x.fillStyle = sk; blob(x, [[11.4, 19.4 + by], [23, 15.4 + by], [34.6, 19.4 + by], [31, 34.4], [23, 36.6], [15, 34.4]]); if (!f) pack(23, 19, 1); else pack(23, 25, .8); x.fillStyle = "#3a56a8"; x.fillRect(15.6, 33.6, 14.8, 4); x.fillStyle = "#ffd24a"; x.fillRect(15.6, 33.6, 14.8, 1);
    [1, -1].forEach(function(s){ var p = [[s > 0 ? 11 : 35, 20 + by], [s > 0 ? 5 : 41, 13 + by], [s > 0 ? 15 : 31, 8 + by]]; strokeP(x, p, COL_, 5.6); strokeP(x, p, sk, 3.8); ell(x, (p[0][0] + p[1][0]) / 2, 16.4 + by, 2.6, 3, hi); }); head(23, 9 + by); }); });
}

/* --- the look of it --- */
function loadAb(){
  buildAbFoes(); if (MIMG.abGo) return MIMG.abGo; var u = ASSETS.mus_ab_hl;
  MIMG.abGo = Promise.all([loadMuscles(), u ? fetchMedia(u).then(function(b){ return loadImg(URL.createObjectURL(new Blob([b], { type:"image/webp" }))); }).catch(function(){ return loadImg(u); }).then(function(i){ MIMG.ab_hl = i; }, function(){}) : null]);
  return MIMG.abGo;
}
function abAng(L, mir){ return L === 2 ? 0 : (L ? -.62 : .62) * (mir ? -1 : 1); }
function abBack(L, mir, front){                                        // the layer itself, behind everything: bundles of fibre, all one way
  var key = "ab" + (front ? "F" : "") + L + (mir ? "m" : ""), WB = 480, HB = front ? LV.rows * T : H + 60; if (BG[key]) return BG[key];
  var c = mk(WB * RS, HB * RS), x = c.getContext("2d"), q = AL[L], a = abAng(L, mir), rnd = mulberry(77 + L), i, j, o; x.scale(RS, RS); x.lineCap = "round"; x.fillStyle = lin(x, 0, 0, 0, HB, [[0, q.bg[0]], [1, q.bg[1]]]); x.fillRect(0, 0, WB, HB);
  var im = MIMG.belly, sp = L === 2 ? 25 : 48, n = L === 2 ? 12 : 10, Lp = L === 2 ? 160 : 150, fr;       // bundles of muscle packed like bricks, with pale fascia between
  x.fillStyle = mixHex(q.lo, "#e8c8b0", .3); x.fillRect(0, 0, WB, HB); x.imageSmoothingEnabled = true;
  function bundle(X, Y, w, f){ for (o = -1; o < 2; o++){ var X1 = X + o * WB; if (X1 < -130 || X1 > WB + 130) continue; x.save(); x.translate(X1, Y); x.rotate(a); if (im) x.drawImage(im, 128, f * 120 + 4, 344, 112, -Lp * .56, -w * .72, Lp * 1.12, w * 1.44); else ell(x, 0, 0, Lp * .54, w * .5, "#c0524c"); x.restore(); } }
  for (i = 0; i < n; i++) for (j = -3; j < 6; j++){ fr = Math.floor(rnd() * 4) + 1; if (L === 2) bundle(j * Lp + (i % 2) * Lp / 2, i * sp + 4, 32, fr); else { var s0 = (j + (i % 2) * .5) * Lp, sg = Math.sin(Math.abs(a)); bundle(i * sp + s0 * sg / Math.tan(a), s0 * sg + 40, 36, fr); } }
  x.save(); x.globalCompositeOperation = "color"; x.globalAlpha = front ? .92 : L ? .8 : .35; x.fillStyle = q.mid; x.fillRect(0, 0, WB, HB); x.restore(); x.save();
  if (front){ x.globalCompositeOperation = "screen"; x.fillStyle = mixHex("#000000", q.mid, .42); x.fillRect(0, 0, WB, HB); x.restore(); c.ww = WB; return BG[key] = c; } x.globalCompositeOperation = "multiply"; x.fillStyle = lin(x, 0, 0, 0, HB, [[0, "#ddd0d8"], [1, "#a090a6"]]); x.fillRect(0, 0, WB, HB); x.restore();
  x.fillStyle = "rgba(24,12,26,.2)"; x.fillRect(0, 0, WB, HB); c.ww = WB; return BG[key] = c;
}
function mixHex(a, b, k){ var A = parseInt(a.slice(1), 16), B = parseInt(b.slice(1), 16), f = function(s){ return Math.round((A >> s & 255) * (1 - k) + (B >> s & 255) * k); }; return "rgb(" + f(16) + "," + f(8) + "," + f(0) + ")"; }
function abRectus(){                                            // the two straps of rectus either side of the white line, fixed in the world
  if (LV.rect) return LV.rect; var WR = 896, HR = LV.rows * T, c = mk(WR * RS, HR * RS), x = c.getContext("2d"), m = WR / 2, s, i, j; x.scale(RS, RS); x.lineCap = "round";
  [-1, 1].forEach(function(s){ var a = m + s * 13, b = m + s * 432, w = Math.abs(b - a);
    x.save(); x.beginPath(); x.moveTo(a, 0); x.lineTo(b - s * 14, 0); x.quadraticCurveTo(b, HR * .5, b - s * 30, HR); x.lineTo(a, HR); x.closePath(); x.clip(); x.fillStyle = lin(x, a, 0, b, 0, [[0, "#6e2f2c"], [.25, "#a24d3a"], [.6, "#94442f"], [1, "#5a2426"]]); x.fillRect(Math.min(a, b), 0, w, HR);
    for (i = 0; i < w; i += 4.4){ var X = Math.min(a, b) + i, h = hash2(i | 0, s + 5) % 1; x.strokeStyle = h < .5 ? "rgba(255,206,150," + (.1 + h * .3) + ")" : "rgba(60,16,26,.26)"; x.lineWidth = 1 + h * 1.6; x.beginPath(); for (j = 0; j <= HR; j += 16) x[j ? "lineTo" : "moveTo"](X + Math.sin(j * .03 + i) * 1.6, j); x.stroke(); }
    [62, 158, 254, 350].forEach(function(Y, n){ [["rgba(50,14,26,.45)", 17], ["#8a5a50", 12], ["#d8b89c", 9.4], ["#ecd4ba", 3]].forEach(function(q){ x.strokeStyle = q[0]; x.lineWidth = q[1]; x.beginPath(); for (j = 0; j <= 28; j++) x[j ? "lineTo" : "moveTo"](a + s * w * j / 28, Y + Math.sin(j * 1.15 + n * 2) * 3.4 + Math.sin(j * .4 + n) * 2); x.stroke(); }); }); x.restore();
    x.strokeStyle = "rgba(244,224,200,.6)"; x.lineWidth = 3; x.beginPath(); x.moveTo(b - s * 14, 0); x.quadraticCurveTo(b, HR * .5, b - s * 30, HR); x.stroke(); });
  x.fillStyle = "rgba(24,12,26,.2)"; x.fillRect(12, 0, WR - 24, HR);
  x.fillStyle = lin(x, m - 13, 0, m + 13, 0, [[0, "#a88f84"], [.3, "#f2e6d6"], [.6, "#fffaf0"], [1, "#b49a8e"]]); x.fillRect(m - 13, 0, 26, HR); for (j = -20; j < HR; j += 9){ strokeP(x, [[m - 13, j], [m + 13, j + 16]], "rgba(150,116,106,.3)", 1); strokeP(x, [[m + 13, j], [m - 13, j + 16]], "rgba(150,116,106,.3)", 1); }
  return LV.rect = c;
}
function drawAbBack(cam){
  var L = LV.lay, up = LV.rows * T - H - S.camY, m = LV.midX - cam, y = snap(-60 + up * .22), f = 1 - (S.lt || 0) / .34;
  function side(l, a){ g.globalAlpha = a; [0, 1].forEach(function(mir){ var x0 = mir ? Math.max(0, m) : 0, x1 = mir ? W : Math.min(W, m); if (x1 <= x0) return; g.save(); g.beginPath(); g.rect(x0, 0, x1 - x0, H); g.clip(); tileBg(abBack(l, mir), .5, y); g.restore(); }); g.globalAlpha = 1; }
  side(f < 1 ? LV.old : L, 1); if (f < 1) side(L, f);
  if (m > -460 && m < W + 460){ g.save(); g.globalAlpha = L === 0 ? .82 : 1; g.drawImage(abRectus(), snap(m - 448), snap(-S.camY), 896, LV.rows * T); g.restore(); }
  g.fillStyle = lin(g, 0, 0, 0, H, [[0, "rgba(20,8,24,.28)"], [.3, "rgba(20,8,24,0)"], [.75, "rgba(20,8,24,0)"], [1, "rgba(20,8,24,.4)"]]); g.fillRect(0, 0, W, H);
}
function abStrap(x, e, a){                                       // one strap: x is a context in world pixels
  var q = AL[e.layer], p = [], i, n = Math.ceil(e.w / 8); for (i = 0; i <= n; i++) p.push([e.x + e.w * i / n, fibY(e, e.x + e.w * i / n)]);
  function run(dy, w, col, cap){ x.lineCap = cap || "butt"; x.lineJoin = "round"; x.strokeStyle = col; x.lineWidth = w; x.beginPath(); p.forEach(function(z, i){ x[i ? "lineTo" : "moveTo"](z[0], z[1] + dy); }); x.stroke(); }
  x.save(); if (a < 1){ x.globalAlpha = a; x.setLineDash([7, 6]); run(4, 3, q.c); x.restore(); return; }
  run(6.4, 14.6, "#2a1020"); run(6.4, 12, q.lo); run(5, 7, q.mid); run(8.6, 1.2, q.hi); run(4, 1.2, q.lo); run(6.4, .9, q.hi); run(1.3, 2.6, "#fbeedd"); var all = p; [all.slice(0, 3), all.slice(-3)].forEach(function(z, m){ p = z; run(6.4, 12, "#dcbfa4"); run(4.6, 6, "#f3dcc4"); run(8.8, 1, "#b08c78"); run(5.4, .8, "#c9a68e"); run(1.3, 2.6, "#fbeedd"); var e0 = m ? z[2] : z[0], e1 = m ? z[0] : z[2]; for (var h = 0; h < 5; h++) strokeP(x, [[e1[0], e1[1] + 2.6 + h * 2], [e1[0] + (e1[0] - e0[0]) * .5, e1[1] + (e1[1] - e0[1]) * .5 + 2.6 + h * 2]], "#f3dcc4", 1.1); }); x.restore();
}
function abPiece(L, ci){                                         // paint one piece of the wall
  var PW = ABCW * T, HT = LV.rows * T, pd = 8, x0 = ci * PW, c = mk(PW * RS, HT * RS), x = c.getContext("2d"), q = AL[L], CW = (PW + pd * 2) * RS, CH = HT * RS, i, j, tx, ty, o = LV.lay, rnd = mulberry(ci * 31 + 9); LV.lay = L;
  function val(a, b){ return a < 0 || a >= LV.cols ? 1 : b < 0 ? val(a, 0) : b >= LV.rows ? 1 : LV.g[b * LV.cols + a]; }
  function sol(a, b){ var v = val(a, b); return v === 1 || (v >= 32 && abTile(v) === 1); }
  function sheet(){ var s = mk(CW, CH), y = s.getContext("2d"); y.scale(RS, RS); y.translate(pd - x0, 0); return [s, y]; }
  var ta = ci * ABCW - 1, tb = (ci + 1) * ABCW, S0 = sheet(), y = S0[1]; y.fillStyle = "#fff"; y.beginPath();
  for (tx = ta; tx <= tb; tx++) for (ty = 0; ty < LV.rows; ty++) if (sol(tx, ty)){ var l = sol(tx - 1, ty), r = sol(tx + 1, ty), t = sol(tx, ty - 1), b = sol(tx, ty + 1), R = 5, X = tx * T - (l ? .4 : 0), Y = ty * T - (t ? .4 : 0), X1 = tx * T + T + (r ? .4 : 0), Y1 = ty * T + T + (b ? .4 : 0), a = !l && !t ? R : 0, d = !r && !t ? R : 0, u = !r && !b ? R : 0, v = !l && !b ? R : 0;
    y.moveTo(X + a, Y); y.lineTo(X1 - d, Y); y.quadraticCurveTo(X1, Y, X1, Y + d); y.lineTo(X1, Y1 - u); y.quadraticCurveTo(X1, Y1, X1 - u, Y1); y.lineTo(X + v, Y1); y.quadraticCurveTo(X, Y1, X, Y1 - v); y.lineTo(X, Y + a); y.quadraticCurveTo(X, Y, X + a, Y); y.closePath(); }
  y.fill();
  function tint(col){ var s = mk(CW, CH), z = s.getContext("2d"); z.drawImage(S0[0], 0, 0); z.globalCompositeOperation = "source-in"; z.fillStyle = col; z.fillRect(0, 0, CW, CH); return s; }
  function put(s, dx, dy){ x.drawImage(s, 0, 0, CW, CH, (-pd + dx) * RS, dy * RS, CW, CH); } x.save(); x.setTransform(1, 0, 0, 1, 0, 0);
  var dk = tint(q.dk); for (i = 0; i < 8; i++) put(dk, Math.cos(i * .785) * 1.2, Math.sin(i * .785) * 1.2); put(tint("#f6e2ca"), 0, 0);
  // the inside: neutral flesh for the ground every layer shares, this layer's own colour and fibres for its walls
  var F = sheet(), f = F[1], ang = 0; f.lineCap = "round"; f.fillStyle = "#c9806a"; f.fillRect(x0 - pd, 0, PW + pd * 2, HT);
  for (tx = ta; tx <= tb; tx++) for (ty = 0; ty < LV.rows; ty++){ var vv = val(tx, ty); if (vv >= 32 && vv < 48){ f.fillStyle = q.lo; f.fillRect(tx * T - .3, ty * T - .3, T + .6, T + .6); } else if (vv === 1){ var dep = 0; while (dep < 9 && val(tx, ty - dep - 1) === 1) dep++; f.fillStyle = ["#e6aa88", "#dc9a7c", "#d08a70", "#c27b67", "#b46d60", "#a5605a", "#965453", "#89494d", "#7d4148", "#733a44"][dep]; f.fillRect(tx * T - .3, ty * T - .3, T + .6, T + .6); } }
  f.save(); f.beginPath(); for (tx = ta; tx <= tb; tx++) for (ty = 0; ty < LV.rows; ty++) if (val(tx, ty) === 1) f.rect(tx * T, ty * T, T, T); f.clip(); for (i = 0; i < 44; i++){ f.beginPath(); for (j = x0 - pd; j <= x0 + PW + pd; j += 5) f[j > x0 - pd ? "lineTo" : "moveTo"](j, i * 9 + Math.sin(j * .031 + i * 1.7) * 3.4 + Math.sin(j * .083 + i) * 1.6); f.strokeStyle = i % 2 ? "rgba(255,232,205,.32)" : "rgba(130,52,60,.28)"; f.lineWidth = i % 3 ? 1.3 : 2.4; f.stroke(); } f.restore();
  f.save(); f.beginPath(); for (tx = ta; tx <= tb; tx++) for (ty = 0; ty < LV.rows; ty++){ vv = val(tx, ty); if (vv >= 32 && vv < 48) f.rect(tx * T - .3, ty * T - .3, T + .6, T + .6); } f.clip();
  [0, 1].forEach(function(mir){ var xa = Math.max(x0 - pd, mir ? LV.midX : 0), xb = Math.min(x0 + PW + pd, mir ? 1e9 : LV.midX); if (xb <= xa) return; f.save(); f.beginPath(); f.rect(xa, 0, xb - xa, HT); f.clip();
    var wt = abBack(L, mir, true); f.imageSmoothingEnabled = true; for (var n = Math.floor(xa / 480); n * 480 < xb; n++) f.drawImage(wt, n * 480, 0, 480, HT); f.restore(); }); f.restore();
  f.setTransform(1, 0, 0, 1, 0, 0); f.globalCompositeOperation = "destination-in"; for (i = 0; i < 8; i++) f.drawImage(S0[0], Math.cos(i * .785) * 2.2 * RS, Math.sin(i * .785) * 2.2 * RS); put(F[0], 0, 0); x.restore();
  x.scale(RS, RS); x.translate(-x0, 0); x.lineCap = "round";
  for (tx = ta; tx <= tb; tx++) for (ty = 0; ty < LV.rows; ty++){ var g0 = val(tx, ty), Xs = tx * T, Ys = ty * T, w0;
    if (sol(tx, ty) && !sol(tx, ty - 1) && ty > 0){ var rr = hash2(tx, ty + 40) % 1; x.fillStyle = g0 === 1 ? "#d8625c" : q.c; x.fillRect(Xs + 1, Ys + 2.4, T - 2 + (sol(tx + 1, ty) && !sol(tx + 1, ty - 1) ? 2 : 0), 3); x.fillStyle = "rgba(40,12,30,.3)"; for (i = 0; i < 4; i++) x.fillRect(Xs + 2 + i * 4, Ys + 2.4, 1.2, 3);
      if (rr < .42) for (i = 0; i < 4; i++){ w0 = Xs + 3 + (hash2(tx * 7 + i, ty) % 1) * 10; strokeP(x, [[w0, Ys + .6], [w0 + (i - 1.5) * 1.6, Ys - 3 - (hash2(tx + i, 7) % 1) * 5]], i % 2 ? "#f2d2b4" : q.hi, 1); } }
    if (g0 === 2 || g0 >= 48){ var on = g0 === 2 || abTile(g0) === 2; if (val(tx - 1, ty) !== g0 || tx === ta){ for (w0 = 1; val(tx + w0, ty) === g0 && w0 < 12; w0++); if (val(tx - 1, ty) === g0){ i = tx; while (val(i - 1, ty) === g0) i--; w0 += tx - i; Xs = i * T; } x.save(); if (!on){ x.globalAlpha = .38; x.setLineDash([4, 4]); x.strokeStyle = "#fff0dc"; x.lineWidth = 1.2; x.strokeRect(Xs + 1, Ys + 1, w0 * T - 2, 7); } else { padSlab(x, Xs, Ys, w0 * T); if (g0 !== 2){ x.fillStyle = q.c; x.fillRect(Xs, Ys + 2.4, w0 * T, 1.4); } } x.restore(); } } }
  LV.fibs.forEach(function(e){ if (e.flat || (e.hid && e.layer !== L) || e.x > x0 + PW + 20 || e.x + e.w < x0 - 20) return; abStrap(x, e, e.layer === L ? 1 : .4); });
  LV.signs.forEach(function(s){ if (s.x > x0 + PW + 130 || s.x < x0 - 130) return; x.font = "700 7.6px 'Pixelify Sans', sans-serif"; var w = Math.max(x.measureText(s.t).width, x.measureText(s.s).width) + 16, X = s.x, Y = s.y - 74; x.textAlign = "center"; bonePost(x, X - w * .32, Y + 6, s.y); bonePost(x, X + w * .32, Y + 6, s.y); x.fillStyle = "#2a1020"; x.fillRect(X - w / 2 - 1.4, Y - 1.4, w + 2.8, 32.8); x.fillStyle = "#f8e6cc"; x.fillRect(X - w / 2, Y, w, 30); x.fillStyle = "#1d7a70"; x.fillRect(X - w / 2, Y, w, 13); x.fillStyle = "#e8fff8"; x.fillText(s.t, X, Y + 9.2); x.fillStyle = "#3a1c28"; x.fillText(s.s, X, Y + 23.4); });
  LV.lay = o; return c;
}
function abGet(L, ci, only){ if (ci < 0 || ci * ABCW >= LV.cols) return null; var k = L + "_" + ci, e = ABC.map[k]; if (!e){ if (only) return null; e = ABC.map[k] = { c:abPiece(L, ci) }; ABC.made = true; var ks = Object.keys(ABC.map); if (ks.length > 13){ ks.sort(function(a, b){ return ABC.map[a].t - ABC.map[b].t; }); ks = ks.filter(function(q){ return q !== k; }); ABC.map[ks[0]].c.width = 1; delete ABC.map[ks[0]]; } } e.t = ++ABC.t; return e.c; }
function drawAbWall(cam, camY){
  var PW = ABCW * T, a = Math.floor(cam / PW), b = Math.floor((cam + W) / PW), f = 1 - (S.lt || 0) / .34, i, L; ABC.made = false;
  function lay(l, al, z){ if (al <= 0) return; g.save(); g.globalAlpha = al; if (z !== 1){ var X = P.x - cam, Y = P.y - 12; g.translate(X, Y); g.scale(z, z); g.translate(-X, -Y); } for (i = a; i <= b; i++){ var c = abGet(l, i); if (c) g.drawImage(c, 0, 0, c.width, c.height, snap(i * PW - cam), 0, PW, LV.rows * T); } g.restore(); }
  if (f < 1 && !REDUCED){ var d = LV.lay > LV.old; if (d){ lay(LV.lay, 1, 1); lay(LV.old, 1 - f, 1 + f * .22); } else { lay(LV.old, 1 - f, 1); lay(LV.lay, f, 1.22 - f * .22); } } else lay(LV.lay, 1, 1);
  if (!ABC.made) for (L = 0; L < 3 && !ABC.made; L++) for (i = a; i <= b + 1 && !ABC.made; i++) if (!ABC.map[L + "_" + i] && i * ABCW < LV.cols) abGet(L, i);       // get the next pieces ready, one a frame
  // a glimmer where another layer has a way through
  g.globalCompositeOperation = "lighter"; LV.fibs.forEach(function(e){ if (!e.hid || e.layer === LV.lay || e.x > cam + W + 20 || e.x + e.w < cam - 20) return; for (var n = 0; n < 7; n++){ var t = ((S.t * .16 + n / 7 + (e.x % 7) * .1) % 1), x = e.x + e.w * t, yy = fibY(e, x) - 12 - Math.sin(n * 2.4 + S.t * 1.6) * 9; glow(x - cam, yy, 5, hexA(AL[e.layer].c), .75 * Math.sin(t * Math.PI)); } }); g.globalCompositeOperation = "source-over";
}
function hexA(h){ var v = parseInt(h.slice(1), 16); return "rgba(" + (v >> 16) + "," + (v >> 8 & 255) + "," + (v & 255) + ",A)"; }
// which layer you're in, and how its fibres run
function drawAbHud(cam){
  if (S.mode !== "play" || S.chart) return; var X = 6, Y = 6, mir = P.x > LV.midX, b = S.lb > 0 ? Math.sin(S.lb * 60) * 1.6 : 0; g.save(); g.translate(b, 0); g.globalAlpha = .95; g.fillStyle = "#1c1020"; g.fillRect(X, Y, 132, 45); g.textAlign = "left";
  AL.forEach(function(q, i){ var on = i === LV.lay, y = Y + 2 + i * 14; g.fillStyle = on ? q.c : mixHex("#1c1020", q.c, .28); g.fillRect(X + 2, y, 128, 13); g.save(); g.beginPath(); g.rect(X + 3, y + 1, 18, 11); g.clip(); g.fillStyle = on ? "#1c1020" : mixHex("#1c1020", q.c, .12); g.fillRect(X + 3, y + 1, 18, 11); var k = Math.tan(abAng(i, mir)) * .9; for (var n = -3; n < 5; n++) strokeP(g, [[X + 3, y + n * 4 + 2 - (k < 0 ? 0 : k * 9)], [X + 21, y + n * 4 + 2 + k * 18 - (k < 0 ? 0 : k * 9)]], on ? q.c : mixHex("#1c1020", q.c, .5), 1.3); g.restore();
    g.font = "700 7.6px 'Pixelify Sans', sans-serif"; g.fillStyle = on ? "#1c1020" : mixHex("#1c1020", q.hi, .62); g.fillText(q.n, X + 25, y + 9.4); });
  g.restore();
}
/* --- the chart --- */
function drawAbChart(){
  var c = S.chart; if (!c) return; c.a = clamp((c.a || 0) + (c.on ? .06 : -.08), 0, 1); if (!c.a) return;
  var b = S.bark, u = b ? Math.min(1, b.t / Math.max(.1, b.d)) : 1, id = c.id, X = 48, WD = 288, Y = 8 - (1 - c.a) * 20, s = 108, i, scan = /^am/.test(id); if (id === "am_4") c.on = true;
  function said(w){ var t = ABV[id].text, n = t.indexOf(w); return n >= 0 && u >= n / t.length - .02; }
  function txt(t, x, y, z, col, w){ g.font = (w || 700) + " " + z + "px Verdana, 'DejaVu Sans', sans-serif"; g.fillStyle = col; g.fillText(t, x, y); }
  g.save(); g.globalAlpha = c.a; g.fillStyle = "#2a1404"; g.fillRect(X - 2, Y - 2, WD + 4, 118); g.fillStyle = "#c99a30"; g.fillRect(X - 1, Y - 1, WD + 2, 116); g.fillStyle = "#1c2f3a"; g.fillRect(X + 1, Y + 1, WD - 2, 112); g.fillStyle = "#121f2a"; g.fillRect(X + 3, Y + 3, s, s); var tx = X + s + 10; g.imageSmoothingEnabled = true;
  if (scan){
    var k = id === "am_3" ? "ab_ra" : id === "am_4" ? "ab_la" : "ab_eo", F = FILMS["ff_" + k], im = SPR.xr["ff_" + k], z = s / Math.max(F.w, F.h), ox = X + 3 + (s - F.w * z) / 2, oy = Y + 3 + (s - F.h * z) / 2, on = [], w = ["One", "Two", "Three"], keys = ["ab_eo", "ab_io", "ab_ta"]; if (im) g.drawImage(im, ox, oy, F.w * z, F.h * z);
    if (id === "am_2") keys.forEach(function(q, n){ if (said(w[n])) on.push([q, AL[n].c]); }); else if (id !== "am_1") on.push([k, id === "am_3" ? "#ffc21a" : "#ffffff"]);
    on.forEach(function(q){ g.beginPath(); FILMS["ff_" + q[0]].bones[q[0]][0].forEach(function(p, n){ g[n ? "lineTo" : "moveTo"](ox + p[0] * z, oy + p[1] * z); }); g.closePath(); g.strokeStyle = q[1]; g.lineWidth = 1.4; g.stroke(); g.globalAlpha = .4 * c.a; g.fillStyle = q[1]; g.fill(); g.globalAlpha = c.a; });
    txt("ON AN AXIAL CT", tx, Y + 16, 9, "#ffe08a"); txt("Front at the top, patient’s right on the left", tx, Y + 27, 6, "#9ec8d8", 600);
    if (id === "am_1" || id === "am_2"){ txt("Count inwards from the skin:", tx, Y + 42, 7, "#d8ecf4", 600); AL.forEach(function(q, n){ var o = on.length > n; g.fillStyle = o ? q.c : "#33505e"; g.fillRect(tx, Y + 49 + n * 19, 15, 15); g.textAlign = "center"; txt(String(n + 1), tx + 7.5, Y + 60 + n * 19, 10, o ? "#1c1020" : "#567382"); g.textAlign = "left"; if (o) txt(q.n.charAt(0) + q.n.slice(1).toLowerCase(), tx + 21, Y + 59.6 + n * 19, 8, "#fff"); }); }
    else if (id === "am_3"){ txt("Rectus abdominis", tx, Y + 48, 9, "#ffc21a"); txt("One flat strap each side,", tx, Y + 62, 7, "#d8ecf4", 600); txt("at the front", tx, Y + 73, 7, "#d8ecf4", 600); }
    else { txt("Linea alba", tx, Y + 48, 9, "#fff"); txt("“White line”: tendon tissue", tx, Y + 62, 7, "#d8ecf4", 600); txt("where the two sides meet", tx, Y + 73, 7, "#d8ecf4", 600); }
  } else {
    var hl = { ab_3:4, ab_4:6, ab_5:7, ab_6:2, ab_7:3, ab_8:5 }[id], im2 = MIMG.ab_hl; if (hl === undefined) hl = 5; if (im2) g.drawImage(im2, hl % 4 * 320, Math.floor(hl / 4) * 320, 320, 320, X + 3, Y + 3, s, s);
    var cx = X + 3 + s / 2, cy = Y + 62, arr = { ab_4:[[[-32, -20], [-10, 2]], [[32, -20], [10, 2]]], ab_5:[[[-30, 14], [-10, -8]], [[30, 14], [10, -8]]], ab_6:[[[-34, 6], [-12, 6]], [[30, 6], [12, 6]]], ab_7:[[[-12, 14], [-12, -26]], [[12, 14], [12, -26]]] }[id], j = Math.sin(S.t * 4) * 1.5;
    if (arr) arr.forEach(function(p){ var a = Math.atan2(p[1][1] - p[0][1], p[1][0] - p[0][0]), ex = cx + p[1][0] + Math.cos(a) * j, ey = cy + p[1][1] + Math.sin(a) * j; strokeP(g, [[cx + p[0][0], cy + p[0][1]], [ex, ey]], "#1c1020", 5); strokeP(g, [[cx + p[0][0], cy + p[0][1]], [ex, ey]], "#fff", 2.6); [["#1c1020", 8], ["#fff", 5.6]].forEach(function(q){ poly(g, [[ex + Math.cos(a) * q[1], ey + Math.sin(a) * q[1]], [ex + Math.cos(a + 2.3) * q[1], ey + Math.sin(a + 2.3) * q[1]], [ex + Math.cos(a - 2.3) * q[1], ey + Math.sin(a - 2.3) * q[1]]], q[0]); }); });
    g.textAlign = "center"; g.fillStyle = "#121f2a"; g.fillRect(X + 3, Y + s - 6, s, 9); txt("SEEN FROM THE FRONT", X + 3 + s / 2, Y + s + .6, 5.4, "#9ec8d8"); g.textAlign = "left"; txt("THE ABDOMINAL WALL", tx, Y + 14, 8.6, "#ffe08a"); var cur = { ab_4:0, ab_5:1, ab_6:2, ab_7:3 }[id], all = id === "ab_8";
    AL.concat({ n:"RECTUS ABDOMINIS", s:"Straight up and down, at the front", c:"#ffc21a" }).forEach(function(q, n){ var y = Y + 20 + n * 22.5, o = all || cur >= n; g.fillStyle = cur === n ? "rgba(255,255,255,.14)" : "rgba(255,255,255,.04)"; g.fillRect(tx - 3, y, 170, 20.5); g.fillStyle = o ? q.c : "#33505e"; g.fillRect(tx, y + 2, 15, 16); g.textAlign = "center"; txt(n < 3 ? String(n + 1) : "★", tx + 7.5, y + 13.6, 10, o ? "#1c1020" : "#567382"); g.textAlign = "left"; if (o){ txt(q.n.charAt(0) + q.n.slice(1).toLowerCase(), tx + 20, y + 8.8, 7.4, "#fff"); txt(q.s, tx + 20, y + 17.2, 6, "#b8d4de", 600); } });
  }
  g.imageSmoothingEnabled = false; g.restore();
}
function markSix(){ return paint(16, 16, function(x){ ell(x, 8, 8, 7.8, 7.8, "#2a1020"); [["#ff9a4a", 7], ["#3fdccd", 5.9], ["#b79bff", 4.9]].forEach(function(q){ ell(x, 8, 8, q[1], q[1], q[0]); }); x.fillStyle = "#4a1c2c"; x.fillRect(4.6, 3.4, 6.8, 9.2); for (var r = 0; r < 3; r++) for (var c = 0; c < 2; c++){ x.fillStyle = "#f4a08a"; x.fillRect(5.2 + c * 3, 4 + r * 2.8, 2.6, 2.3); } }); }
// questions the other enemies ask in here
var ABANK = [
  { prompt:"From the skin inwards, what order are the flank muscles in?", options:["External oblique, internal oblique, transversus abdominis", "Internal oblique, external oblique, transversus abdominis", "Transversus abdominis, internal oblique, external oblique", "External oblique, transversus abdominis, internal oblique"], answer:"External oblique, internal oblique, transversus abdominis", explain:"External is on the outside, internal is inside it, and transversus is the deepest." },
  { prompt:"Which way do external oblique’s fibres run?", options:["Down and in", "Up and in", "Straight across", "Straight up and down"], answer:"Down and in", explain:"They run like the fingers of hands pushed into front trouser pockets." },
  { prompt:"Which abdominal muscle’s fibres run straight across?", options:["Transversus abdominis", "Rectus abdominis", "External oblique", "Internal oblique"], answer:"Transversus abdominis", explain:"Transversus means lying across. It works like a belt." },
  { prompt:"Which abdominal muscle runs straight up and down?", options:["Rectus abdominis", "Transversus abdominis", "Internal oblique", "External oblique"], answer:"Rectus abdominis", explain:"Rectus means straight. It runs from the pubis up to the ribs and sternum." },
  { prompt:"What is the linea alba?", options:["A band of tendon tissue down the middle", "The lower edge of the ribs", "A muscle in the back", "A line on the pelvis"], answer:"A band of tendon tissue down the middle", explain:"The name means white line. The flat tendons of both sides meet there." },
  { prompt:"What are the bands that make a six-pack?", options:["Tendinous intersections", "Ribs", "Lymph nodes", "Folds of fat"], answer:"Tendinous intersections", explain:"They cross rectus abdominis and are fixed to the front of its sheath." },
  { prompt:"Where do rectus abdominis’s fibres start, at the bottom?", options:["Pubis", "Femur", "Sacrum", "Umbilicus"], answer:"Pubis", explain:"It runs from the pubic symphysis and crest to the xiphoid process and costal cartilages 5 to 7." },
  { prompt:"What does rectus abdominis do?", options:["Bends the trunk forwards", "Straightens the back", "Lifts the arm", "Bends the knee"], answer:"Bends the trunk forwards", explain:"That’s the movement of a sit-up. It works against the muscles beside the spine." },
  { prompt:"On T2 MRI without fat suppression, how do the wall muscles look?", options:["Dark, with bright fat between them", "Bright, with dark fat between them", "They can’t be seen", "White like bone on CT"], answer:"Dark, with bright fat between them", explain:"The thin bright lines of fat help to separate the three layers." },
  { prompt:"On CT, what helps you tell the three flank muscles apart?", options:["Thin dark lines of fat between them", "Bright lines of bone", "Bubbles of air", "Their colours"], answer:"Thin dark lines of fat between them", explain:"Fat has a lower density than muscle, so it looks darker." },
  { prompt:"Between which two layers do the nerves of the abdominal wall run?", options:["Internal oblique and transversus abdominis", "Skin and external oblique", "External and internal oblique", "Transversus abdominis and the bowel"], answer:"Internal oblique and transversus abdominis", explain:"A TAP block puts local anaesthetic into this plane, usually with ultrasound to guide it." },
  { prompt:"Which flank muscle is often the thickest?", options:["Internal oblique", "External oblique", "Transversus abdominis", "They’re always the same"], answer:"Internal oblique", explain:"On scans it’s usually the thickest of the three, and transversus is usually the thinnest." },
  { prompt:"What wraps around rectus abdominis?", options:["The rectus sheath", "The rotator cuff", "The diaphragm", "The peritoneum"], answer:"The rectus sheath", explain:"It’s made from the flat tendons (aponeuroses) of the three flank muscles." }
];
