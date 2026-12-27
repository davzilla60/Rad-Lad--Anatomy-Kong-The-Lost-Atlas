/* ======================================================================
   FOSSIL FALLS 1-8 "PELVIC PERIL": the basin of the giant's pelvis
   Up the iliac crest, down the fossa, across the basin and through the obturator foramina to the sacrum.
   New here:
     curve   a smooth slope of solid bone (a "rib" entity with e.pts), k.curve
     hub     a ball-and-socket joint: a femoral head in its cup, with walkways on long arms. It turns a quarter at a time,
             from a lever, or by itself when someone stands on the end of an arm. k.joint, k.lever
     roll    loose stones that come down the crest
   and three image carriers (kind "xskel" with a form, like the dental ones): roller, rattle, carpal.
   ====================================================================== */
var PBONE = ["#33263a", "#55425a", "#7d6470", "#a78a80", "#cbb092", "#e4d0aa", "#f6ebcc", "#fffbef"],
    PMARROW = ["#4c3548", "#5e4350", "#725456", "#896a5e", "#a18369", "#b99c7a", "#d2b993", "#ecd9b4"],
    PFAR = ["#5f97a6", "#6da5ae", "#7fb3b4", "#94c1ba", "#aacfc0", "#c1dcc8", "#d8e9d2", "#f0f6e0"],
    PNEAR = ["#2b5c68", "#38707a", "#4a8588", "#639b94", "#82b1a0", "#a4c7ae", "#c8dcc0", "#ecf2d8"],
    PBACK = ["#241c34", "#32293f", "#43384c", "#574a58", "#6d5e64", "#857470", "#a08d7e", "#bca98e"];
function pelvis(){ return LV.theme === "pelvis"; }

/* --- the kit --- */
function pelvKit(k, N){
  // a smooth slope: pts are [tiles along, height in tiles], flat for the first and last tile
  k.curve = function(n, pts){ var x0 = k.c, e = lvEnt("rib", x0, N, { x:x0 * T, y:N * T, w:n * T, hgt:0, pts:pts.map(function(p){ return [p[0] * T, (N - p[1]) * T]; }) }); k.c += n; k.h = pts[pts.length - 1][1]; LV.curves.push(e); return x0; };
  k.trail = function(x0, x1, step){ for (var x = x0; x <= x1; x += step || 2) lvEnt("tok", x, 0, { y:curveY(LV.curves[LV.curves.length - 1], x * T + 8) - 14 }); };
  // a joint over the ground level at column cx (may be a fraction): L arm length, n walkway tiles, arms in degrees, mode "lever" or "ride"
  k.joint = function(cx, up, o){
    var h = lvEnt("hub", cx, 0, Object.assign({ x:cx * T, y:(N - k.h - up) * T + 10, L:54, n:4, arms:[90, 270], a:0, from:0, to:0, u:1, dir:1, mode:"lever", stand:0 }, o));
    lvEnt("rib", cx, 0, { x:h.x - 21, y:h.y - 10, w:42, hgt:11, ball:h });
    h.pl = h.arms.map(function(q){ return lvEnt("mover", 0, 0, { hub:h, ang:q, n:h.n, x:0, y:0 }); }); hubPlace(h); return h; };
  k.lever = function(x, hubs){ k.on("lever", x, { hubs:hubs, k:0 }); };
  // a tunnel through the bone: n long, its floor at height s, r tiles high
  k.foramen = function(n, s, r){ var x0 = k.c; k.h = s; for (var x = x0; x < x0 + n; x++) for (var y = 0; y < N; y++) if (y >= N - s || y < N - s - r) lvSet(x, y, 1); LV.foram.push([x0, N - s - r, n, r]); k.c += n; return x0; };
  k.stones = function(e){ LV.stones.push({ c:e, t:1.2 }); };
}
function curveY(e, x){ var p = e.pts, u = clamp(x - e.x, 0, e.w), i = 1; while (i < p.length - 1 && u > p[i][0]) i++; var a = p[i - 1], b = p[i], t = clamp((u - a[0]) / (b[0] - a[0]), 0, 1); return a[1] + (b[1] - a[1]) * (t * .35 + t * t * (3 - 2 * t) * .65); }

BUILD["1-8"] = function(k){
  var N = LV.rows, x, a, b, c; pelvKit(k, N);
  k.zone("", "THE ILIAC CREST", "The long, curved top edge of the pelvis", 7);
  x = k.run(14, 3); k.tok(7, 11, N - 6); k.skel("pv_crest"); k.on("cp", k.run(4) + 2);
  x = k.curve(34, [[0, 3], [1, 3], [9, 8], [14, 8], [23, 14], [32, 16], [33, 16], [34, 16]]); k.trail(x + 3, x + 30); k.stones(LV.curves[0]);
  k.on("cp", k.run(5) + 2); k.foe("roller", "pv_asis");
  k.zone("", "THE ILIAC FOSSA", "The smooth hollow inside the wing of the ilium");
  x = k.curve(22, [[0, 16], [1, 16], [8, 13], [15, 7], [21, 5], [22, 5]]); k.trail(x + 3, x + 19); lvEnt("bat", x + 13, N - 14, { x0:(x + 9) * T, x1:(x + 18) * T });
  k.on("cp", k.run(4) + 1); k.foe("rattle", "pv_ilium");
  // a lever and a bridge
  k.zone("", "BALL AND SOCKET", "Pull the levers to turn the giant hip joints", k.c - 1);
  x = k.run(6); var g1 = k.gap(11); a = k.joint(g1 + 5.5, 0, {}); k.lever(x + 3, [a]); k.arc(g1 + 1, g1 + 9, N - 9); x = k.run(6); k.lever(x + 1, [a]); k.on("cp", x + 4); k.foe("carpal", "pv_acetabulum");
  // the first wheel to ride: over the top, for a page
  x = k.gap(15); k.joint(x + 7.5, 0, { L:80, mode:"ride", arms:[0, 180] }); k.tok(x + 6, x + 8, N - 13); k.plat(x + 11, N - 12, 4); k.on("page", x + 13, { id:"p1", y:(N - 12) * T });
  k.on("cp", k.run(4) + 2); k.foe("roller", "pv_ischium");
  // a wheel up to the first opening
  k.zone("", "OBTURATOR FORAMEN", "The great opening between the ischium and the pubis", k.c + 6);
  x = k.run(6); k.plat(x, N - 13, 3); k.tok(x, x + 2, N - 14); x = k.gap(9); k.joint(x + 2, 5, { L:80, n:3, mode:"ride", dir:-1, arms:[0, 90, 180, 270] });
  x = k.foramen(10, 10, 6); k.tok(x + 3, x + 6, N - 12); k.on("bonebat", x + 6, { y:(N - 16) * T + 14 });
  k.on("cp", k.run(4) + 2); k.foe("carpal", "pv_obturator");
  // two joints on one lever: one opens as the other shuts
  x = k.run(5); var g2 = k.gap(11); a = k.joint(g2 + 5.5, 0, {}); c = k.run(6); var g3 = k.gap(11); b = k.joint(g3 + 5.5, 0, { arms:[0, 180] });
  k.lever(x + 2, [a, b]); k.lever(c + 3, [a, b]); k.arc(g2 + 1, g2 + 9, N - 14); k.arc(g3 + 1, g3 + 9, N - 14); x = k.run(5); k.lever(x + 1, [a, b]); k.on("cp", x + 3); k.foe("rattle", "pv_spine");
  x = k.curve(15, [[0, 10], [1, 10], [7, 8], [14, 4], [15, 4]]); k.trail(x + 3, x + 12); k.on("cp", k.run(3) + 1); k.foe("roller", "pv_pubis");
  // over the lagoon: loose slabs, then a wheel
  x = k.gap(19); k.slab(x + 1, N - 5, 2); k.joint(x + 11.5, 0, { L:80, mode:"ride", arms:[0, 180] }); k.arc(x + 1, x + 6, N - 8); k.tok(x + 10, x + 12, N - 12); k.on("cp", k.run(4) + 2); k.foe("rattle", "pv_tuberosity");
  // the second opening, off a springy disc, with a page above the way in
  k.run(3); x = k.gap(8); k.fdisc(x + 1, N - 4, 3); k.fdisc(x + 5, N - 5, 3); k.plat(x + 1, N - 10, 3); k.on("page", x + 2, { id:"p2", y:(N - 10) * T }); k.tok(x + 5, x + 6, N - 10);
  x = k.foramen(9, 8, 6); k.tok(x + 3, x + 5, N - 10);
  k.zone("", "THE SACRUM", "Five vertebrae fused into one, wedged between the ilia");
  x = k.curve(16, [[0, 8], [1, 8], [8, 10], [15, 13], [16, 13]]); k.trail(x + 3, x + 13); k.on("cp", k.run(3) + 1); k.skel("pv_sacrum");
  x = k.curve(18, [[0, 13], [1, 13], [8, 10], [17, 3], [18, 3]]); k.trail(x + 3, x + 15);
};

/* --- the joints --- */
function hubPlace(h){ h.pl.forEach(function(m){ var t = (m.ang + h.a) * Math.PI / 180; m.x = h.x + Math.cos(t) * h.L - m.n * T / 2; m.y = h.y + Math.sin(t) * h.L - 10; }); }
function hubTurn(h){ if (h.u < 1) return false; h.from = h.a; h.to = h.a + 90 * h.dir; h.u = 0; h.stand = 0; SFX.play("grind"); return true; }
function hubStep(h, dt){
  if (h.u < 1){ h.u = Math.min(1, h.u + dt / 1.15); h.a = h.from + (h.to - h.from) * ease(h.u); if (h.u === 1){ h.a = h.to = ((h.to % 360) + 360) % 360; SFX.play("clack"); for (var i = 0; i < 8; i++) puff(h.x + (Math.random() - .5) * 34, h.y + 6, "#e8dcc0"); } }
  else { var on = P.ground && P.on && P.on.hub === h ? P.on : null, t = on ? (((on.ang + h.a) % 360) + 360) % 360 : -1;
    if (on && (h.mode === "ride" || t === 90 || t === 270)){ h.stand += dt; tipOnce("ride", "ROUND SHE GOES!", "Stand on the end of an arm and the joint turns"); if (h.stand > .65) hubTurn(h); } else h.stand = 0; }
}
function hubCarry(m){ if (m.hub.limb) return armCarry(m); var h = m.hub, ox = m.x, oy = m.y, t = (m.ang + h.a) * Math.PI / 180; m.x = h.x + Math.cos(t) * h.L - m.n * T / 2; m.y = h.y + Math.sin(t) * h.L - 10; if (P.on === m && P.ground){ P.x += m.x - ox; P.y = m.y; } }
function nearLever(){ for (var i = 0; i < LV.ents.length; i++){ var e = LV.ents[i]; if (e.kind === "lever" && Math.abs(P.x - e.x) < 15 && Math.abs(P.y - e.y) < 6 && P.ground) return e; } return null; }
function pullLever(){ if (cuff()) return pullTendon(); if (armlv()) return pullLimb(); if (qdlv()) return pullKnee(); if (cflv()) return pullFootLever(); if (citlv()) return pullCit(); var e = nearLever(); if (!e || S.mode !== "play") return false; if (e.hubs.some(function(h){ return h.u < 1; })) return true;
  e.hubs.forEach(hubTurn); LV.ents.forEach(function(q){ if (q.kind === "lever" && q.hubs[0] === e.hubs[0]){ q.k = q.k ? 0 : 1; } }); SFX.play("clack"); return true; }
function stoneStep(dt){                                        // stones roll down the crest while someone is climbing it
  LV.stones.forEach(function(s){ var c = s.c, on = P.x > c.x + 30 && P.x < c.x + c.w - 90 && S.mode === "play"; s.t -= dt; if (!on) s.t = Math.max(s.t, .5); if (s.t <= 0){ s.t = 2.9; S.rolls.push({ c:c, x:c.x + c.w - 26, v:30, a:0 }); tipOnce("stones", "LOOK OUT ABOVE!", "Jump the rolling stones"); SFX.play("rumble"); } });
  for (var i = S.rolls.length - 1; i >= 0; i--){ var q = S.rolls[i], sl = curveY(q.c, q.x + 4) - curveY(q.c, q.x - 4); q.v = clamp(q.v + (-sl * 34 + 22) * dt, 45, 118); q.x -= q.v * dt; q.a -= q.v * dt / 8; q.y = curveY(q.c, q.x);
    if (S.mode === "play" && P.inv <= 0 && Math.abs(P.x - q.x) < 11 && P.y > q.y - 13 && P.y - ph() < q.y){ hurt(q.x); q.x = 0; }
    if (q.x < q.c.x + 10){ for (var k = 0; k < 9; k++) puff(Math.max(q.x, q.c.x + 10), q.y || P.y, "#cbb092"); S.rolls.splice(i, 1); } }
}

/* --- three creatures of bone --- */
DFOE.roller = { name:"Osteo-Roller", tip:"It curls up and charges. Jump over it!", w:24, bone:true, step:rollerStep, draw:rollerDraw };
DFOE.rattle = { name:"Rattlebones", tip:"Jump its bone going out, roll under it coming back", w:18, bone:true, step:rattleStep, draw:rattleDraw };
DFOE.carpal = { name:"Crawling Carpals", tip:"Jump the shockwave when the hand slaps down", w:26, bone:true, step:carpalStep, draw:carpalDraw };
function rollerStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (dfoeHit(e.x, e.y, 20, 18)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 150){ e.st = "tell"; e.u = 0; SFX.play("rattle"); } }
  else if (e.st === "tell"){ if (dfoeHit(e.x, e.y, 16, 16)) hurt(e.x); if (e.u > .7){ e.st = "roll"; e.u = 0; e.n = 0; e.v = 120; SFX.play("whoosh"); } }
  else { e.v = Math.min(172, e.v + 60 * dt); e.x += e.dir * e.v * dt; e.a = (e.a || 0) + e.dir * e.v * dt / 10; if (Math.random() < dt * 30) puff(e.x - e.dir * 8, e.y, "#e8dcc0"); if (dfoeHit(e.x, e.y, 15, 15)) hurt(e.x);
    var lo = L + 14, hi = e.bar - 4; if ((e.dir < 0 && e.x <= lo) || (e.dir > 0 && e.x >= hi)){ e.x = clamp(e.x, lo, hi); e.dir *= -1; e.n++; e.v = 128; SFX.play("stomp"); S.quake = .12; for (var i = 0; i < 6; i++) puff(e.x, e.y - 8, "#e8dcc0"); if (e.n >= 3){ e.x += e.dir * 22; dfoeDizzy(e, 3.8); } } }
}
function rattleStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (dfoeHit(e.x, e.y, 12, 26)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 165){ e.st = "tell"; e.u = 0; SFX.play("rattle"); } }
  else if (e.st === "tell"){ if (dfoeHit(e.x, e.y, 12, 26)) hurt(e.x); if (e.u > .65){ e.st = "throw"; e.u = 0; e.n++; e.fx = e.x + e.dir * 10; e.to = e.dir < 0 ? Math.max(L + 2, e.x - 178) : Math.min(e.bar + 8, e.x + 178); SFX.play("whoosh"); } }
  else { var u = e.u / 1.05, back = u > 1, v = back ? Math.min(1, u - 1) : u, s = back ? 1 - v * v * (3 - 2 * v) : 1 - (1 - v) * (1 - v); e.bo = { x:e.fx + (e.to - e.fx) * s, y:e.y - (back ? 6 + 13 * Math.min(1, v * 4) : 6), a:e.u * 16 };
    if (dfoeHit(e.x, e.y, 12, 26)) hurt(e.x); if (dfoeHit(e.bo.x, e.bo.y + 4, 9, 7)) hurt(e.bo.x);
    if (back && e.wh !== e.n){ e.wh = e.n; SFX.play("whoosh"); }
    if (u >= 2){ e.bo = null; if (e.n >= 2){ e.wh = 0; SFX.play("crumble"); for (var i = 0; i < 10; i++) puff(e.x, e.y - 14, BONE); dfoeDizzy(e, 4.2); } else { e.st = "idle"; e.cd = .55; } } }
}
function carpalStep(e, dt, here, dx, L){
  if (!e.wv) e.wv = [];
  for (var i = e.wv.length - 1; i >= 0; i--){ var w = e.wv[i]; w.x += w.d * 128 * dt; w.l -= dt; if (dfoeHit(w.x, e.y, 9, 11)) hurt(w.x); if (w.l <= 0 || w.x < L - 10 || w.x > e.bar + 20) e.wv.splice(i, 1); }
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (here && Math.abs(dx) > 34) e.x = clamp(e.x + e.dir * 36 * dt, L + 22, e.bar - 2); if (dfoeHit(e.x, e.y, 24, 14)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 112){ e.st = "tell"; e.u = 0; SFX.play("rattle"); } }
  else if (e.st === "tell"){ e.lift = 15 * Math.sin(Math.min(1, e.u / .55) * Math.PI / 2); if (dfoeHit(e.x, e.y, 22, 12)) hurt(e.x); if (e.u > .72){ e.st = "slam"; e.u = 0; } }
  else { e.lift = Math.max(0, 15 * (1 - e.u / .09)); if (!e.hitG && e.lift === 0){ e.hitG = true; SFX.play("stomp"); S.quake = .18; [-1, 1].forEach(function(d){ e.wv.push({ x:e.x + d * 16, d:d, l:1.35 }); }); for (var k = 0; k < 10; k++) puff(e.x + (Math.random() - .5) * 30, e.y, "#e8dcc0"); }
    if (dfoeHit(e.x, e.y, 24, 13)) hurt(e.x); if (e.u > .5){ e.hitG = false; e.n++; if (e.n >= 3){ SFX.play("crumble"); dfoeDizzy(e, 4.2); } else { e.st = "idle"; e.cd = .5; } } }
}
function buildPelvFoes(){
  var OL = "#33263a", A = "#fff6de", B = "#ecdcb8", C = "#cbb08a", D = "#96795f";
  function eye(x, X, Y, r, col){ ell(x, X, Y, r + .8, r + .9, OL); ell(x, X, Y, r * .62, r * .62, col || "#7ff0d0"); ell(x, X - r * .2, Y - r * .3, r * .22, r * .22, "#ffffff"); }
  function cross(x, X, Y, r){ [[-1, 1], [1, -1]].forEach(function(q){ strokeP(x, [[X - r, Y + r * q[0]], [X + r, Y + r * q[1]]], OL, 1.2); }); }
  function long(x, x0, y0, x1, y1, w){ x.lineCap = "round"; [[OL, w + 1.6, 1.5], [C, w, .9], [B, w * .62, .5]].forEach(function(q){ strokeP(x, [[x0, y0], [x1, y1]], q[0], q[1]); [[x0, y0], [x1, y1]].forEach(function(p){ ell(x, p[0], p[1], w * .72 + q[2] * .6, w * .72 + q[2] * .6, q[0]); }); }); }
  function plate(x, X, Y, w, h, rot){ x.save(); x.translate(X, Y); x.rotate(rot || 0); blobAt(x, w, h, .9, OL); blobAt(x, w, h, 0, C); x.translate(-.5, -.7); blobAt(x, w * .82, h * .76, 0, B); ell(x, -w * .14, -h * .18, w * .2, h * .12, A); x.restore(); }
  function blobAt(x, w, h, o, col){ x.fillStyle = col; var a = w / 2 + o, b = h / 2 + o; blob(x, [[-a, -b * .5], [-a * .5, -b * 1.08], [a * .4, -b * 1.02], [a, -b * .4], [a * .92, b * .6], [a * .3, b * 1.06], [-a * .6, b], [-a * 1.02, b * .4]]); }
  // Osteo-Roller: an armadillo of vertebral plates. 0-1 walking, 2 tucking in, 3 dizzy; the ball is on its own, to spin
  SPR.roller = [0, 1, 2, 3].map(function(f){ return paint(40, 27, function(x){ var s = f === 1 ? 1.6 : 0;
    if (f < 2 || f === 3){ [[13, s], [19, -s], [26, s]].forEach(function(q){ long(x, q[0], 19, q[0] + q[1], 24, 2.4); }); long(x, 31, 17, 36, 20 - s * .4, 1.8); }
    var hx = f === 2 ? 12 : 8, hy = f === 2 ? 17 : 16; ell(x, 21, 13.4, 12.6, 9.6, OL);
    for (var i = 0; i < 5; i++){ var u = -1.25 + i * .62; plate(x, 21 + Math.sin(u) * 9.6, 14.5 - Math.cos(u) * 5.6, 8.4, 11.6, u * .75); poly(x, [[21 + Math.sin(u) * 11.6 - 1.7, 11 - Math.cos(u) * 8], [21 + Math.sin(u) * 13.6, 7.4 - Math.cos(u) * 8.2], [21 + Math.sin(u) * 11.6 + 1.9, 11 - Math.cos(u) * 8]], OL); poly(x, [[21 + Math.sin(u) * 11.6 - .8, 11 - Math.cos(u) * 8], [21 + Math.sin(u) * 13.2, 8.6 - Math.cos(u) * 8.2], [21 + Math.sin(u) * 11.6 + 1, 11 - Math.cos(u) * 8]], A); }
    ell(x, hx, hy, 6, 5.2, OL); ell(x, hx, hy, 5.1, 4.3, B); ell(x, hx - 3.6, hy + 1.6, 3.4, 2.7, OL); ell(x, hx - 3.6, hy + 1.4, 2.6, 2, B); ell(x, hx - .6, hy - 1.8, 2.6, 1.2, A); ell(x, hx - 5.4, hy + .8, .7, .6, OL);
    if (f === 3){ cross(x, hx, hy - .4, 1.4); } else { eye(x, hx, hy - .4, 1.6, "#ffb54a"); strokeP(x, [[hx - 2.6, hy - 3.4], [hx + 1.6, hy - 2.2]], OL, 1.3); } }); });
  SPR.rollBall = paint(24, 24, function(x){ ell(x, 12, 12, 11, 11, OL); ell(x, 12, 12, 9.8, 9.8, D); for (var i = 0; i < 7; i++){ var u = i * .8976; plate(x, 12 + Math.cos(u) * 6.4, 12 + Math.sin(u) * 6.4, 5.6, 7.4, u + 1.57); } ell(x, 12, 12, 3.6, 3.6, OL); ell(x, 12, 12, 2.7, 2.7, C); ell(x, 11.4, 11.4, 1.3, 1.3, A); });
  // Rattlebones: a loose-jointed skeleton; it is drawn in pieces so they can shake apart
  SPR.rtSkull = [0, 1].map(function(f){ return paint(17, 17, function(x){ ell(x, 8.5, 7.4, 7.2, 6.6, OL); ell(x, 8.5, 7.4, 6.2, 5.6, B); ell(x, 7.4, 5.4, 4, 2.6, A); x.fillStyle = OL; x.beginPath(); x.roundRect(4, 10.6, 9, 5.2, 1.6); x.fill(); x.fillStyle = B; x.beginPath(); x.roundRect(4.9, 10.6, 7.2, 4.2, 1.2); x.fill(); x.fillStyle = OL; [6.4, 8.4, 10.4].forEach(function(q){ x.fillRect(q, 12.2, .7, 2.6); });
    if (f){ cross(x, 5.8, 7.8, 1.4); cross(x, 11.2, 7.8, 1.4); } else { eye(x, 5.8, 7.8, 1.7); eye(x, 11.2, 7.8, 1.7); } poly(x, [[8.5, 9], [7.7, 10.6], [9.3, 10.6]], OL); }); });
  SPR.rtRibs = paint(17, 15, function(x){ long(x, 8.5, 1.8, 8.5, 13, 2); for (var i = 0; i < 3; i++){ [[OL, 3], [i ? B : A, 1.6]].forEach(function(q){ x.strokeStyle = q[0]; x.lineWidth = q[1]; x.lineCap = "round"; x.beginPath(); x.ellipse(8.5, 3 + i * 3.6, 6.4 - i * .7, 2.6, 0, .2, Math.PI - .2); x.stroke(); }); } });
  SPR.rtPelv = paint(17, 11, function(x){ x.fillStyle = OL; blob(x, [[0, 1], [5, 0], [8.5, 3], [12, 0], [17, 1], [16, 7], [12, 10.6], [8.5, 8.6], [5, 10.6], [1, 7]]); x.fillStyle = B; blob(x, [[1.4, 2], [5, 1.2], [8.5, 4.2], [12, 1.2], [15.6, 2], [14.8, 6.6], [11.6, 9.4], [8.5, 7.4], [5.4, 9.4], [2.2, 6.6]]); ell(x, 5.2, 6.8, 1.2, 1.3, OL); ell(x, 11.8, 6.8, 1.2, 1.3, OL); ell(x, 4, 2.8, 1.8, .7, A); });
  SPR.rtLimb = [9, 7].map(function(L){ return paint(6, L + 5, function(x){ long(x, 3, 2.6, 3, L + 2.4, 1.7); }); });
  SPR.rtFem = paint(22, 9, function(x){ long(x, 4, 4.5, 18, 4.5, 2.4); ell(x, 3.4, 3, 2.2, 2, OL); ell(x, 3.4, 3, 1.5, 1.3, A); ell(x, 18.6, 3.2, 1.9, 1.8, OL); ell(x, 18.6, 3.2, 1.2, 1.1, A); ell(x, 18.6, 6, 1.9, 1.8, OL); ell(x, 18.6, 6, 1.2, 1.1, B); });
  // Crawling Carpals: eight wrist bones in two rows for a body, five fingers for legs
  SPR.carpal = [0, 1, 2, 3].map(function(f){ return paint(48, 27, function(x){ var up = f === 2;                                        // 0-1 crawling, 2 reared up, 3 in a heap
    if (f === 3){ [[8, 21, 8, 7, .3], [16, 22, 8, 6, -.4], [24, 21, 9, 8, .2], [33, 22, 8, 6, .5], [41, 22, 7, 6, 0], [13, 15.6, 8, 7, -.2], [28, 14.6, 9, 7, .4], [36, 16, 7, 6, -.3]].forEach(function(q){ plate(x, q[0], q[1], q[2], q[3], q[4]); }); long(x, 3, 24.6, 11, 24.4, 1.8); long(x, 36, 25, 45, 24, 1.8); cross(x, 21.6, 15, 1.5); cross(x, 27, 15, 1.5); return; }
    [[8, 0, -7], [14, 1, -4], [24, 0, 0], [33, 1, 4], [40, 0, 7]].forEach(function(q, i){ var st = (i + f) % 2 ? 1.6 : -1.6, kx = q[0] + q[2] * .7, ky = up ? 9 : 11 + (i === 2 ? 4 : 0), fx = q[0] + q[2] * 1.05 + (up ? 0 : st), fy = up ? 4 + Math.abs(q[2]) : 25; long(x, 24 + (q[0] - 24) * .62, 14, clamp(kx, 3, 45), ky, 2.2); long(x, clamp(kx, 3, 45), ky, clamp(fx, 2.6, 45.4), fy, 1.7); });
    [[13, 17.6, 8, 7, .2], [20, 19, 8, 7, 0], [28, 19, 8.4, 7, .1], [35.4, 17.6, 7.6, 6.6, -.2], [14.4, 11, 8, 7.4, -.2], [21.4, 9.8, 8.6, 8, .1], [29, 10, 8.2, 7.8, 0], [35.6, 11.4, 6.6, 6.4, .3]].forEach(function(q){ plate(x, q[0], q[1], q[2], q[3], q[4]); });
    eye(x, 20.4, 13.4, 2.3, "#ff8a5a"); eye(x, 28.4, 13.4, 2.3, "#ff8a5a"); strokeP(x, [[17, 9.6], [22.4, 11.4]], OL, 1.7); strokeP(x, [[31.8, 9.6], [26.4, 11.4]], OL, 1.7); }); });
  SPR.pshard = [[[0, 2], [5, 0], [7, 4], [3, 6]], [[1, 0], [6, 2], [4, 6], [0, 4]], [[0, 0], [4, 1], [5, 5], [2, 4]]].map(function(s, i){ return paint(9, 8, function(x){ x.translate(.8, .8); plate(x, 3.6, 3.2, 6 + i % 2, 5, i); }); });
  SPR.stone = paint(20, 20, function(x){ ell(x, 10, 10, 9.4, 9.2, OL); ell(x, 10, 10, 8.4, 8.2, D); ell(x, 9.2, 9, 7.2, 7, C); ell(x, 8, 7.4, 4.8, 4.4, B); ell(x, 7, 6.2, 2, 1.5, A); ell(x, 13.4, 13, 2.4, 2, OL); ell(x, 13.6, 13.4, 1.6, 1.2, D); strokeP(x, [[4, 12.6], [7, 13.6], [8.4, 16.4]], OL, .8); strokeP(x, [[13, 4], [14.4, 7], [17, 8]], OL, .8); });
}
function spinSpr(im, x, y, a){ var w = im.width / RS, h = im.height / RS; g.save(); g.translate(snap(x), snap(y)); g.rotate(a); g.drawImage(im, -w / 2, -h / 2, w, h); g.restore(); }
function rollerDraw(e, x, y, dz, flip, sw){
  shadow(x, y, 11); if (e.st === "roll"){ spinSpr(SPR.rollBall, x, y - 11.4, e.a || 0); for (var i = 1; i < 4; i++){ g.fillStyle = "rgba(255,250,230," + (.5 - i * .13) + ")"; g.fillRect(snap(x - e.dir * (10 + i * 6)), y - 5 - i * 4, 7, .8); } return 26; }
  if (e.st === "tell" && e.u > .4){ spinSpr(SPR.rollBall, x + Math.sin(S.t * 60) * .8, y - 11.4, -e.dir * (e.u - .4) * 9); return 26; }
  drawSpr(SPR.roller[dz ? 3 : e.st === "tell" ? 2 : 0], x + sw + (e.st === "tell" ? Math.sin(S.t * 55) * .8 : 0), y + .5, !flip); return 25;
}
function rattleDraw(e, x, y, dz, flip, sw){
  var sh = e.st === "tell" ? 1.5 : .35, d = e.dir, t = S.t; function j(i){ return Math.sin(t * (e.st === "tell" ? 46 : 5) + i * 2.1) * sh; }
  shadow(x, y, 9);
  if (dz){ [[-11, 2, 1.5], [9, 2, 1.3], [-4, 2, 1.8], [13, 3, .4]].forEach(function(q, i){ spinSpr(SPR.rtLimb[i % 2], x + q[0], y - q[1], q[2]); }); spinSpr(SPR.rtPelv, x + 7, y - 4.5, .3); spinSpr(SPR.rtRibs, x - 6, y - 5.5, -.35); spinSpr(SPR.rtSkull[1], x + 1 + sw, y - 14 + Math.sin(t * 5) * .4, Math.sin(t * 3) * .12); return 30; }
  [[-4, 0], [4, 1]].forEach(function(q){ spinSpr(SPR.rtLimb[0], x + q[0] + j(q[1]), y - 10.6, 0); spinSpr(SPR.rtLimb[1], x + q[0] * 1.25 + j(q[1] + 3), y - 4.4, 0); });
  spinSpr(SPR.rtPelv, x + j(5), y - 17, j(5) * .06); spinSpr(SPR.rtRibs, x + j(6), y - 26.5, j(6) * .05);
  var up = e.st === "tell" ? Math.min(1, e.u / .4) : 0; spinSpr(SPR.rtLimb[0], x - d * 7 + j(7), y - 24, d * .5); spinSpr(SPR.rtLimb[1], x - d * 10 + j(8), y - 17, d * .2);
  spinSpr(SPR.rtLimb[0], x + d * 8 + j(9), y - 26 - up * 4, -d * (1 + up)); spinSpr(SPR.rtLimb[1], x + d * 13 + j(10), y - 26 - up * 9, -d * (1.3 + up * 1.4));
  if (!e.bo) spinSpr(SPR.rtFem, x + d * 15 + j(11), y - 27 - up * 12, -d * (1 + up * .9)); spinSpr(SPR.rtSkull[0], x + j(12), y - 38 + Math.sin(t * 4) * .5, j(12) * .08);
  if (e.bo){ g.fillStyle = "rgba(40,20,40,.3)"; g.fillRect(snap(x + e.bo.x - e.x - 7), y - .6, 14, 1.2); spinSpr(SPR.rtFem, x + e.bo.x - e.x, e.bo.y, e.bo.a); } return 46;
}
function carpalDraw(e, x, y, dz, flip, sw){
  shadow(x, y, 17); var up = e.st === "tell"; drawSpr(SPR.carpal[dz ? 3 : up || e.lift > 1 ? 2 : Math.floor(e.t * 7) % 2], x + sw + (up && e.u > .5 ? Math.sin(S.t * 60) * .8 : 0), y - e.lift + .5, flip);
  (e.wv || []).forEach(function(w){ var X = x + w.x - e.x, a = clamp(w.l * 2, 0, 1), i; g.globalAlpha = a; for (i = 0; i < 4; i++){ var h = 11 - i * 2.6 + Math.sin(S.t * 30 + i) * 1.2; poly(g, [[X - w.d * i * 5 - 3.4, y], [X - w.d * i * 5 + w.d * 1.6, y - h - 1.2], [X - w.d * i * 5 + 3.4, y]], "#33263a"); poly(g, [[X - w.d * i * 5 - 2.2, y], [X - w.d * i * 5 + w.d * 1.2, y - h + .6], [X - w.d * i * 5 + 2.2, y]], i ? "#e4d0aa" : "#fffbef"); } g.globalAlpha = 1; });
  return 32;
}

/* --- the look of it --- */
// colour a grey relief picture in a few tones, dithered; fade mixes the foot of it into the haze
function relief(im, pal, o){
  o = o || {}; var w = im.width, h = im.height, c = mk(w, h), x = c.getContext("2d", { willReadFrequently:true }); if (o.flip){ x.translate(w, 0); x.scale(-1, 1); } x.drawImage(im, 0, 0); var D = x.getImageData(0, 0, w, h), A = D.data, P8 = hexs(pal), n = P8.length - 1, i, j;
  function al(i, j){ return i >= 0 && j >= 0 && i < w && j < h && A0[(j * w + i) * 4 + 3] > 120; } var A0 = new Uint8ClampedArray(A);
  for (j = 0; j < h; j++) for (i = 0; i < w; i++){ var k = (j * w + i) * 4; if (A0[k + 3] <= 120){ A[k + 3] = 0; continue; } var by = BAYER[(j & 3) * 4 + (i & 3)] / 16 - .47, v = A0[k] / 255 * (o.gain || 1.12) + (vnoise(i * .11, j * .11) - .5) * .12, C = P8[clamp(1 + Math.floor(v * n + by * .7), 1, n)];
    if (!al(i - 1, j) || !al(i + 1, j) || !al(i, j - 1) || !al(i, j + 1)) C = al(i, j - 1) ? P8[0] : P8[n - 1];
    var m = o.moss ? (vnoise(i * .07, 9) - .42) * 26 * o.moss : 0, up = 0; while (m > 0 && up < m && al(i, j - up - 1)) up++; if (m > 0 && up < m) C = mix3(hexs(["#5cb040", "#3f8f46", "#2f7a4a"])[up < 2 ? 0 : up < m - 2 ? 1 : 2], P8[4], o.fog || .3);
    if (o.haze){ var hz = clamp((j - h * o.haze[0]) / (h * (1 - o.haze[0])), 0, 1); hz = Math.round((hz + by * .16) * 7) / 7; if (hz > 0) C = mix3(C, o.haze[1], Math.min(1, hz) * .85); }
    A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; }
  x.setTransform(1, 0, 0, 1, 0, 0); x.putImageData(D, 0, 0); return c;
}
var PSUN = [286, 58];
function buildPelvis(){
  var i, j, inn = SPR.pvb[0], out = SPR.pvb[1], sac = SPR.pvb[2]; buildPelvFoes(); if (!inn || !out || !sac) return;
  BG.pvSky = (function(){ var c = mk(W, H), x = c.getContext("2d"), D = x.createImageData(W, H), A = D.data, S0 = hexs(["#3f9fb4", "#56b1bd", "#72c2c4", "#93d1c9", "#b6dfcd", "#d8ead0", "#f4f0cf", "#fff6da"]);
    for (j = 0; j < H; j++) for (i = 0; i < W; i++){ var by = BAYER[(j & 3) * 4 + (i & 3)] / 16 - .47, sd = Math.hypot((i - PSUN[0]) * .8, j - PSUN[1]), C = S0[clamp(Math.floor(j / 176 * 5.4 + Math.max(0, 1 - sd / 120) * 2.6 + by), 0, 7)]; if (sd < 13) C = [255, 255, 244]; else if (sd < 17 + by * 4) C = [255, 250, 222]; var k = (j * W + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; }
    x.putImageData(D, 0, 0); return c; })();
  function trees(w, h, base, amp, ramp, seed, r){ return function(x){ setPx(x, glaze(w + 40, h, function(c){ c.beginPath(); c.moveTo(0, h); for (var q = 0; q <= w + 40; q += 2){ var X = ((q - 20) % w + w) % w; c.lineTo(q, base - amp * (.5 + .5 * Math.sin(X / w * 12.566 + seed)) - wnoise(X, w, .06, seed) * 13 - Math.abs(Math.sin(X / w * Math.PI * Math.round(w / 15))) * r); } c.lineTo(w + 40, h); c.fill(); }, { r:16, b:3, ramp:ramp, line:0, amb:.3, add:function(a, b){ var X = ((a - 20) % w + w) % w; return wnoise(X, w, .16, b * .16 + seed) * 7 + wnoise(X, w, .4, b * .4) * 2; } }), -20, 300 - h); }; }
  function hung(c, X, Y, n, seed){ var r = mulberry(seed); for (var q = 0; q < n; q++) ivy(c, X + (r() - .5) * 60, Y + r() * 12, 14 + Math.floor(r() * 34), seed + q); }
  // far away, across the basin: the wings of the pelvis standing in the haze
  BG.pvFar = layer(820, 300, function(x){ var hz = [214, 236, 214]; setPx(x, relief(inn, PFAR, { haze:[.45, hz], flip:true }), 30, 34); setPx(x, relief(sac, PFAR, { haze:[.5, hz] }), 268, 70); setPx(x, relief(inn, PFAR, { haze:[.45, hz] }), 440, 34);
    trees(820, 96, 44, 18, ["#7fb8a8", "#86bfac", "#8fc6b0", "#9accb4", "#a9d4bb", "#bcdec6", "#d2e9d4", "#ecf5e2"], 2, 6)(x); });
  // nearer: the outer face of a hip bone, socket and all, with jungle at its foot
  BG.pvMid = layer(980, 300, function(x){ var hz = [150, 200, 176]; setPx(x, relief(out, PNEAR, { haze:[.62, hz], moss:.6 }), 110, 38); setPx(x, relief(out, PNEAR, { haze:[.62, hz], flip:true, moss:.6 }), 600, 48); hung(x, 200, 60, 5, 3); hung(x, 690, 70, 5, 8);
    trees(980, 92, 50, 22, ["#2f6a5a", "#38785f", "#438765", "#53966c", "#69a878", "#86ba88", "#a8cd9e", "#d0e4bc"], 5, 7)(x); });
  BG.pvNear = layer(760, 300, function(x){ trees(760, 74, 50, 24, ["#1c4a3c", "#235742", "#2c6648", "#38774f", "#4a8a58", "#649f66", "#86b87c", "#b8d89c"], 1, 9)(x); });
  BG.pvBall = sculpt(50, 50, [{ r:23, b:4, f:function(c){ c.beginPath(); c.arc(25, 25, 22.4, 0, 7); c.fill(); }, add:function(a, b){ return -3.4 * Math.exp(-(Math.pow(a - 31, 2) + Math.pow(b - 31, 2)) / 14); } }], { pal:PBONE });
  BG.pvCup = sculpt(78, 74, [{ r:9, b:3, f:function(c){ c.beginPath(); c.arc(39, 37, 35, Math.PI * .82, Math.PI * 2.18); c.arc(39, 37, 24, Math.PI * 2.18, Math.PI * .82, true); c.fill(); } }], { pal:PBACK });
}
function pvArm(L, w){ var k = "arm" + L; return BG[k] || (BG[k] = sculpt(26, L, [{ r:8, cyl:.3, up:true, b:3, f:function(c){ blob(c, [[13, -8], [20, 0], [18, L * .3], [17, L * .6], [22, L - 8], [20, L], [13, L - 3], [6, L], [4, L - 8], [9, L * .6], [8, L * .3], [6, 0]]); } }], { pal:PBONE })); }
function pvWalk(n){ var k = "walk" + n; return BG[k] || (BG[k] = sculpt(n * T + 6, 15, [{ r:6, b:2, f:function(c){ blob(c, [[0, 2], [6, 0], [n * T * .5, 0], [n * T, 0], [n * T + 6, 2], [n * T + 5, 8], [n * T * .72, 10], [n * T * .5 + 3, 14], [n * T * .28, 10], [1, 8]]); } }], { pal:PBONE, cap:function(a, b, u){ return u < 3 + vnoise(a * .16, 4) * 3 ? MOSS[u < 1 ? 0 : u < 2 ? 1 : 2] : null; } })); }
function drawPelvBack(){
  var up = LV.rows * T - H - S.camY; g.drawImage(BG.pvSky, 0, 0, W, H); if (!BG.pvFar) return;
  tileBg(BG.pvFar, .1, snap(-76 + up * .1)); g.globalCompositeOperation = "lighter"; glow(PSUN[0], PSUN[1], 90, "rgba(255,240,190,A)", .3); g.globalCompositeOperation = "source-over";
  tileBg(BG.pvMid, .28, snap(-76 + up * .22)); drawShafts(); tileBg(BG.pvNear, .55, snap(-76 + up * .42));
  var y = H - 14 + up * .6; if (y < H){ g.fillStyle = "#3f9fa4"; g.fillRect(0, y, W, H - y); }
}
// behind the bones: the lagoon at the bottom of the basin, and the inner wall of each foramen
function drawPelvFront(cam){
  var y0 = LV.rows * T - 26; g.fillStyle = lin(g, 0, y0, 0, y0 + 26, [[0, "#7fe0d0"], [.25, "#3fb6b8"], [1, "#1c6a80"]]); g.beginPath(); g.moveTo(0, y0 + 30); for (var x = 0; x <= W; x += 4) g.lineTo(x, y0 + Math.sin((x + cam) / 9 + S.t * 2) * 1.2); g.lineTo(W, y0 + 30); g.fill();
  g.fillStyle = "rgba(240,255,246,.75)"; for (x = -((cam) % 23); x < W; x += 23) g.fillRect(snap(x + Math.sin(S.t * 1.3 + x + cam) * 3), snap(y0 + 3 + ((x + cam) * 7 % 11)), 8, .8);
  LV.ents.forEach(function(h){ if (h.kind === "hub" && h.x - cam > -140 && h.x - cam < W + 140) drawHubBack(h, h.x - cam); });
}
function drawHubBack(h, x){                                    // the socket, on a pillar that goes down into the water
  var y = h.y, b = LV.rows * T, k = "pil" + Math.round(b - y), p = BG[k] || (BG[k] = sculpt(60, Math.max(20, b - y - 6), [{ r:14, cyl:.4, up:true, b:4, f:function(c){ var q = b - y; blob(c, [[4, -10], [56, -10], [44, q * .3], [40, q * .6], [46, q + 20], [14, q + 20], [20, q * .6], [16, q * .3]]); } }], { pal:PBACK, cap:function(a, c, u){ return null; } }));
  setPx(g, p, snap(x) - 30, snap(y) + 14); setPx(g, BG.pvCup, snap(x) - 39, snap(y) - 37);
}
function drawHub(h, x){
  var y = h.y; h.pl.forEach(function(m){ var t = (m.ang + h.a) * Math.PI / 180, im = pvArm(h.L - 8); g.save(); g.translate(x, y); g.rotate(t - Math.PI / 2); g.drawImage(im, -13, 12, 26, h.L - 8); g.restore(); });
  g.save(); g.translate(x, y); g.rotate(h.a * Math.PI / 180 * .0); setPx(g, BG.pvBall, -25, -25); g.rotate(h.a * Math.PI / 180); ell(g, 9, 9, 2.8, 2.6, "#33263a"); ell(g, 9.4, 9.5, 1.8, 1.5, "#7d6470"); g.restore();          // the pit on the ball (fovea) shows it turning
  if (h.u >= 1 && h.mode === "ride"){ var a = .35 + .25 * Math.sin(S.t * 3); g.strokeStyle = "rgba(255,232,150," + a + ")"; g.lineWidth = 1.4; g.beginPath(); g.arc(x, y, 14, -1.2, 1.2); g.stroke(); poly(g, h.dir > 0 ? [[x + 1.4, y + 13], [x + 8.4, y + 9.6], [x + 8, y + 16]] : [[x + 1.4, y - 13], [x + 8.4, y - 9.6], [x + 8, y - 16]], "rgba(255,232,150," + a + ")"); }
}
function drawPelvEnt(e, cam){                                  // hub, lever
  var x = e.x - cam; if (e.kind === "hub"){ if (x > -140 && x < W + 140) drawHub(e, x); return; }
  if (x < -30 || x > W + 30) return; var y = e.y, s = (e.k ? 1 : -1) * .55, near = nearLever() === e;
  if (near || Math.sin(S.t * 3) > 0){ g.globalCompositeOperation = "lighter"; glow(x + Math.sin(s) * 18, y - 5 - Math.cos(s) * 18, near ? 15 : 9, "rgba(120,240,210,A)", near ? .5 : .25); g.globalCompositeOperation = "source-over"; }
  g.save(); g.translate(x, y - 5); g.rotate(s); g.fillStyle = "#33263a"; g.fillRect(-2.2, -18, 4.4, 18); g.fillStyle = "#e4d0aa"; g.fillRect(-1.3, -18, 2.6, 18); g.fillStyle = "#fffbef"; g.fillRect(-1.3, -18, .9, 18); ell(g, 0, -19, 4.4, 4.2, "#33263a"); ell(g, 0, -19, 3.5, 3.3, "#3fc8a8"); ell(g, -1, -20.2, 1.3, 1, "#e0fff4"); g.restore();
  poly(g, [[x - 9, y + .5], [x - 7, y - 6], [x + 7, y - 6], [x + 9, y + .5]], "#33263a"); poly(g, [[x - 7.6, y - .4], [x - 6.2, y - 5], [x + 6.2, y - 5], [x + 7.6, y - .4]], "#a78a80"); g.fillStyle = "#e4d0aa"; g.fillRect(x - 6.2, y - 5, 12.4, 1.2); ell(g, x, y - 2.6, 1.4, 1.2, "#33263a");
}
function drawPelvWalk(e, cam){ setPx(g, pvWalk(e.n), snap(e.x - cam) - 3, snap(e.y) - 1); }
function drawStones(cam){ S.rolls.forEach(function(q){ if (q.y === undefined) return; shadow(q.x - cam, q.y, 7); spinSpr(SPR.stone, q.x - cam, q.y - 8, q.a); }); }

// solid bone, cut across: moss and a hard, lit rind on the outside, then the honeycomb inside. Curves and tiles are one shape, with its corners rounded.
function pelvGround(x, pb, pm, ms0, deep){                         // 1-10 brings its own colours
  var MOSS0 = hexs(ms0 || MOSS);
  var w = LV.cols * T, h = LV.rows * T, B = hexs(pm || PMARROW), R = hexs(pb || PBONE), i, j;
  for (var x0 = 0; x0 < w; x0 += 768){
    var sw = Math.min(768, w - x0), ex = 30, ey = 30, ww = sw + ex * 2, hh = h + ey * 2, a = new Uint8Array(ww * hh), Z = new Float32Array(ww * hh), F = new Float32Array(ww * hh), p, X, Y, e;
    for (i = 0; i < ww; i++){ X = clamp(x0 - ex + i, 0, w - 1); var tx = Math.floor(X / T), cv = 1e9; LV.curves.forEach(function(q){ if (X >= q.x && X < q.x + q.w) cv = curveY(q, X); });
      for (j = 0; j < hh; j++){ Y = clamp(j - ey, 0, h - 1); a[j * ww + i] = LV.g[Math.floor(Y / T) * LV.cols + tx] === 1 || Y >= cv ? 1 : 0; } }
    // round the corners: blur, then keep what is more than half full
    var r = 5, t = new Float32Array(ww * hh), s, m = new Float32Array(ww * hh);
    for (j = 0; j < hh; j++){ s = 0; for (i = -r; i < ww; i++){ if (i + r < ww) s += a[j * ww + i + r]; if (i - r - 1 >= 0) s -= a[j * ww + i - r - 1]; if (i >= 0) t[j * ww + i] = s / (2 * r + 1); } }
    for (i = 0; i < ww; i++){ s = 0; for (j = -r; j < hh; j++){ if (j + r < hh) s += t[(j + r) * ww + i]; if (j - r - 1 >= 0) s -= t[(j - r - 1) * ww + i]; if (j >= 0) m[j * ww + i] = s / (2 * r + 1); } }
    for (p = 0; p < a.length; p++) if (a[p] && m[p] < .42) a[p] = 0;
    var d = edt(a, ww, hh);
    for (j = 0; j < hh; j++) for (i = 0; i < ww; i++){ p = j * ww + i; if (!a[p]) continue; X = x0 - ex + i; Y = j - ey; e = d[p]; var rind = 13 + vnoise(X * .04, Y * .04) * 6, u = 1 - Math.min(1, e / 12); Z[p] = 12 * Math.sqrt(1 - u * u) + (vnoise(X * .05, Y * .06) - .5) * 7 + (vnoise(X * .3, Y * .3) - .5) * .8 - clamp((e - rind + 3) / 5, 0, 1) * 4; m[p] = rind;
      if (e > rind && !(e > rind + deep)){ var gx = X / 15 + vnoise(X * .04, Y * .04) * 1.8, gy = Y / 12, f1 = 9, f2 = 9; for (var q1 = -1; q1 < 2; q1++) for (var q2 = -1; q2 < 2; q2++){ var cx = Math.floor(gx) + q1, cy = Math.floor(gy) + q2, z = Math.hypot(cx + .15 + hash2(cx, cy) * .7 - gx, cy + .15 + hash2(cy + 9, cx) * .7 - gy); if (z < f1){ f2 = f1; f1 = z; } else if (z < f2) f2 = z; } F[p] = 1 - clamp((f2 - f1) / .26, 0, 1); } }
    var c = mk(sw, h), y = c.getContext("2d"), D = y.createImageData(sw, h), A = D.data;
    for (i = 0; i < sw; i++){ var top = 999; for (j = 0; j < h; j++){ p = (j + ey) * ww + i + ex; if (!a[p]){ top = 0; continue; } top++; X = x0 + i; Y = j; e = d[p]; var by = BAYER[(Y & 3) * 4 + (X & 3)] / 16 - .47, C, below = e - m[p], nx = (Z[p - 1] - Z[p + 1]) * .5, ny = (Z[p - ww] - Z[p + ww]) * .5, q = 1 / Math.sqrt(nx * nx + ny * ny + 1), L = .2 + .82 * Math.max(0, (nx * -.42 + ny * -.7 + .57) * q);
      var ms = (vnoise(X * .05, 7) - .3) * 17 + (hash2(X, 5) - .5) * 3 + 3;
      if (e <= 1.2) C = top < 3 && ms > 1 ? MOSS0[1] : R[0];
      else if (top <= ms && top < 40) C = MOSS0[top < 3 ? 0 : top < ms - 4 ? 1 : top < ms - 1.4 ? 2 : 3];
      else if (below < 0){ if (top < ms + 2.4 && top < 40) L -= .16; C = R[clamp(1 + Math.floor(L * 7 + by * .6), 1, 7)]; if (hash2(X, Y) > .994) C = R[2]; }
      else if (below < 1.6) C = B[1];
      else { var f = F[p], sl = f - F[p + ww + 1], dk = clamp(below / 95, 0, 1); C = B[clamp(Math.floor((f > .3 ? .62 + f * .16 - sl * .6 - dk * .42 : .3 + (.3 - f) * .3 - dk * .2) * 8 + by * .7), 0, 6)]; }
      var k = (j * sw + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; } }
    y.putImageData(D, 0, 0); setPx(x, c, x0, 0); }
}
// a foramen: the far wall of the bone with its great oval window onto the basin
function foramArt(x, q){
  var w = q[2] * T, h = q[3] * T, X = q[0] * T, Y = q[1] * T, cx = w / 2 + 16, cy = h / 2 + 14, c = sculpt(w + 32, h + 28, [{ r:13, b:4, f:function(o){ o.beginPath(); o.rect(0, 0, w + 32, h + 28); o.save(); o.translate(cx, cy); o.rotate(-.16); o.moveTo(w * .4, 2); o.bezierCurveTo(w * .41, h * .3, w * .1, h * .42, -w * .2, h * .37); o.bezierCurveTo(-w * .47, h * .28, -w * .42, -h * .25, -w * .2, -h * .36); o.bezierCurveTo(w * .05, -h * .46, w * .38, -h * .3, w * .4, 2); o.restore(); o.fill("evenodd"); } }], { pal:PBACK, ox:X, oy:Y });
  x.save(); x.beginPath(); x.roundRect(X + 5, Y - 14, w - 10, h + 28, 10); x.clip(); setPx(x, c, X - 16, Y - 14); x.restore();
}
function pelvArt(x){
  LV.foram.forEach(function(q){ foramArt(x, q); }); pelvGround(x);
  var r = mulberry(19); LV.foram.forEach(function(q){ for (var i = 0; i < 7; i++) ivy(x, q[0] * T + 10 + r() * (q[2] * T - 20), (q[1]) * T - 2, 10 + Math.floor(r() * 22), 40 + i); });
  LV.curves.forEach(function(e){ for (var i = 24; i < e.w - 24; i += 15 + r() * 26){ var X = e.x + i, Y = curveY(e, X), z = r(); if (z < .45) for (var f = 0; f < 5; f++){ var a = -Math.PI + .3 + f * .62; ell(x, X + Math.cos(a) * 5, Y - 1 + Math.sin(a) * 4, 4.5, 1.8, f % 2 ? "#2e8a3a" : "#46a848", a); } else if (z < .7){ strokeP(x, [[X, Y + 1], [X, Y - 6]], "#2e7a26", .8); for (var p = 0; p < 5; p++) ell(x, X + Math.cos(p * 1.256) * 1.8, Y - 7 + Math.sin(p * 1.256) * 1.8, 1.4, 1.4, z < .57 ? "#ffd84a" : "#ff8ac0"); ell(x, X, Y - 7, 1, 1, "#fff6d0"); } } });
}
function markHip(){ return paint(16, 16, function(x){ x.scale(16 / 30, 16 / 30); ell(x, 15, 15, 14, 14, "#1c4a54"); ell(x, 15, 15, 12.6, 12.6, "#4fb8b0"); ell(x, 15, 18, 11, 8, "#8fdcc8"); x.fillStyle = "#33263a"; blob(x, [[3, 8], [8, 4], [13, 8], [15, 10], [17, 8], [22, 4], [27, 8], [25, 15], [22, 20], [19, 25], [15, 22], [11, 25], [8, 20], [5, 15]]); x.fillStyle = "#fff6de"; blob(x, [[4.6, 8.8], [8.2, 5.6], [12.6, 9.4], [15, 11.4], [17.4, 9.4], [21.8, 5.6], [25.4, 8.8], [23.6, 14.6], [20.8, 19.4], [18.6, 23.2], [15, 20.4], [11.4, 23.2], [9.2, 19.4], [6.4, 14.6]]); ell(x, 15, 14.6, 3.6, 3, "#33263a"); ell(x, 11, 19, 1.7, 1.9, "#33263a"); ell(x, 19, 19, 1.7, 1.9, "#33263a"); ell(x, 8.4, 9, 2, 1.2, "#ffffff"); }); }

/* --- questions from the ordinary enemies here --- */
var PBANK = [
  { prompt:"Which three bones fuse to make each hip bone?", options:["Ilium, ischium and pubis", "Ilium, sacrum and coccyx", "Femur, pubis and sacrum", "Ischium, tibia and pubis"], answer:"Ilium, ischium and pubis", explain:"The ilium, ischium and pubis are separate in children. They meet in the acetabulum and are fused by the end of the teens." },
  { prompt:"Which part of the pelvis do you sit on?", options:["Ischial tuberosities", "Iliac crests", "Pubic rami", "Sacral foramina"], answer:"Ischial tuberosities", explain:"The ischial tuberosities, often called the sit bones, take your weight when you sit." },
  { prompt:"What kind of joint is the hip?", options:["Ball and socket", "Hinge", "Pivot", "Saddle"], answer:"Ball and socket", explain:"The round femoral head turns in the cup of the acetabulum, so the thigh can move in every direction." },
  { prompt:"How many vertebrae fuse to form the sacrum?", options:["Five", "Three", "Seven", "Twelve"], answer:"Five", explain:"Five sacral vertebrae join into one bone, usually by the mid-twenties." },
  { prompt:"Which is the largest of the three parts of the hip bone?", options:["Ilium", "Ischium", "Pubis", "Coccyx"], answer:"Ilium", explain:"The ilium is the broad wing at the top. You can feel its crest when you put your hands on your hips." },
  { prompt:"The two pubic bones meet at which joint?", options:["Pubic symphysis", "Sacroiliac joint", "Hip joint", "Lumbosacral joint"], answer:"Pubic symphysis", explain:"The pubic symphysis is at the front, in the midline. A pad of fibrocartilage joins the two bones." },
  { prompt:"The sacrum meets each ilium at which joint?", options:["Sacroiliac joint", "Pubic symphysis", "Hip joint", "Facet joint"], answer:"Sacroiliac joint", explain:"The sacroiliac joints pass the weight of the body from the spine to the pelvis." }
];
