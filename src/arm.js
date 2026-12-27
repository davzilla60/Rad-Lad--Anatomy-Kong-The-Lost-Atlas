/* ======================================================================
   MUSCLE MAYHEM 2-2: BICEPS BOULEVARD
   Giant right arms, seen from the outside, that the player bends and straightens by pulling one muscle of an opposing pair.
     elbow   biceps brachii and brachialis bend it, triceps brachii straightens it: a bridge when it is level, or a lift for the hand
     roll    the forearm turns over: supinator brings the palm up, pronator teres brings it down (the radius crosses the ulna)
     wrist   the hand as a stair: extensors lift it, flexors drop it
   The second half (LV.fore onward) is the forearm at night, with stacks of MRI slices on the billboards.
   ====================================================================== */
var ARMV = /*__ARM_VOICE__*/null;                        // assets/audio/arm_voice.json (cinematic/voice/arm_gen.py)
Object.assign(CM, {
  bic:{ l:"B", n:"BICEPS BRACHII", c:"#ffb02a", d:"#7a4a00" }, bra:{ l:"B", n:"BRACHIALIS", c:"#3fe0cc", d:"#0b5a52" }, tri:{ l:"T", n:"TRICEPS BRACHII", c:"#b99aff", d:"#40207a" },
  sup:{ l:"S", n:"SUPINATOR", c:"#ffb02a", d:"#7a4a00" }, pro:{ l:"P", n:"PRONATOR TERES", c:"#3fe0cc", d:"#0b5a52" }, wfl:{ l:"F", n:"WRIST FLEXORS", c:"#ff9ac0", d:"#7a1f48" }, wex:{ l:"E", n:"WRIST EXTENSORS", c:"#a9e070", d:"#2f5a10" }
});
var ARMC = { map:{} }, ARMW = 24;                        // painted pieces of ground, 24 tiles wide
function armlv(){ return LV.theme === "arm"; }
function armEra(x){ return LV.fore ? clamp((x - LV.fore + 260) / 420, 0, 1) : 0; }            // 0 upper arm, evening; 1 forearm, night

/* --- the giant arms --- */
function armKit(k, N){
  function top(){ return (N - k.h) * T; }
  function hub(type, x, y, o){ var h = lvEnt("hub", 0, 0, Object.assign({ limb:type, x:x, y:y, d:1, st:0, pos:[0, 90, 150], u:1, dur:1, z:1, ph:0, hot:"", pl:[] }, o)); h.a = h.from = h.to = h.pos[h.st]; return h; }
  function pad(h, L, n, o){ var m = lvEnt("mover", 0, 0, Object.assign({ hub:h, L:L, n:n, x:0, y:0 }, o)); h.pl.push(m); armPlace(m); return m; }
  // the forearm is a bridge when the elbow is at a right angle. st: 0 hanging straight, 2 bent right up. d -1: the arm is on the far side
  k.span = function(g, n, d, st, x0){ var h = hub("elbow", d > 0 ? x0 * T + 14 : (x0 + g) * T - 14, top() + 10, { d:d, st:st }); pad(h, n * T / 2 - 14, n); return h; };
  k.bridge = function(st, d){ var x0 = k.gap(13); return k.span(13, 13, d || 1, st, x0); };
  k.meet = function(){ var x0 = k.gap(23), a = k.span(23, 11, 1, 0, x0), b = k.span(23, 11, -1, 2, x0); return [a, b]; };
  // hands that lift themselves up and down, one after another
  k.curls = function(n){ var x0 = k.gap(6 * n + 1), i; for (i = 0; i < n; i++) pad(hub("elbow", x0 * T - 32 + i * 97, top() - 2, { auto:true, ph:i * 2.1, pos:[100] }), 96, 3, { on:true }); return x0; };
  // a hand level with the ground that lifts the player to a ledge five tiles higher
  k.handlift = function(){ var low = top(), x0 = k.gap(9); k.h += 5; var h = hub("elbow", x0 * T + 134, low + 10, { d:-1, pos:[90, 150], lift:true }); pad(h, 96, 4, { on:true }); return h; };
  k.roll = function(side, d){ var x0 = k.gap(13), h = hub("roll", (d > 0 ? x0 : x0 + 13) * T, top() + 10, { d:d, pos:[0, 1], st:1 - side, side:side }); pad(h, 104, 13); return h; };
  k.rollers = function(){ var x0 = k.gap(33); for (var i = 0; i < 3; i++){ var h = hub("roll", (x0 + i * 12) * T, top() + 10, { auto:true, ph:i * 2.9, pos:[0, 1], side:i % 2, z:.69 }); pad(h, 72, 9); if (i < 2) k.plat(x0 + 9 + i * 12, N - k.h, 3); k.tok(x0 + 2 + i * 12, x0 + 6 + i * 12, N - k.h - 3); } return x0; };
  k.wrist = function(){ var x0 = k.gap(10), h = hub("wrist", x0 * T, top() + 10, { pos:[-35, 0, 35], st:1, step:true }); [28, 60, 92, 124].forEach(function(L){ pad(h, L, 2, { on:true }); }); k.h += 5; return h; };
  k.pull = function(x, h, m, d){ return k.on("lever", x, { hub2:h, hubs:[h], m:m, d:d, k:0, y:h.y - 10 }); };
  k.pullPad = function(q, f, h, m, d){ return lvEnt("lever", 0, 0, { hub2:h, hubs:[h], m:m, d:d, k:0, pad:q, f:f, x:q.x + f * q.n * T, y:q.y }); };
  k.gate = function(h){ return h.palm = hub("palm", h.x, h.y, { pos:[0, 1] }); };                 // no footing on this hand until the palm is up
  k.bundle = function(x, y, n, dy, per, ph){ k.mover(x, y, n, 0, dy, per, ph); LV.ents[LV.ents.length - 1].belly = true; };
  k.sign = function(x, t, s){ LV.signs.push({ x:x * T, y:top(), t:t, s:s }); };
}
BUILD["2-2"] = function(k){
  var N = LV.rows, x, h, q; LV.signs = []; LV.fore = 0; armKit(k, N);
  x = k.run(20, 3); k.tok(13, 17, N - 6); k.skel("bb_bic");
  // one: bend it
  x = k.run(5, 5); k.arc(x, x + 4, N - 8); x = k.run(21, 7); k.on("cp", x + 1); k.zone("", "BEND THE ELBOW", "Which muscle is at the front?", x); k.sign(x + 6, "SEEN FROM THE SIDE", "Bend the elbow to make a bridge");
  h = k.bridge(0); k.pull(x + 13, h, "tri", -1); k.pull(x + 18, h, "bic", 1); k.tok(k.c - 9, k.c - 3, N - 10); k.run(5); k.foe("wrest", "bb_tri");
  // bundles of muscle that shorten and lengthen
  x = k.gap(15); k.bundle(x + 1, N - 7, 3, -3, 4.4, 0); k.bundle(x + 6, N - 6, 3, -5, 4.4, 2.2); k.bundle(x + 11, N - 7, 3, -3, 4.4, 0); k.arc(x + 1, x + 13, N - 11); k.on("cp", k.run(5) + 1); x = k.run(9); k.on("crab", x + 5);
  // two: straighten it
  x = k.run(21); k.zone("", "STRAIGHTEN THE ELBOW", "This one is bent right up. Which muscle is at the back?", x); k.on("cp", x + 1); k.sign(x + 6, "SEEN FROM THE SIDE", "Straighten the elbow to lower the bridge");
  h = k.bridge(2); k.pull(x + 13, h, "bic", 1); k.pull(x + 18, h, "tri", -1); k.tok(k.c - 9, k.c - 3, N - 10); k.run(5); k.foe("barney", "bb_brach");
  // up over the top, with the first page
  x = k.run(6, 9); k.on("spiky", x + 4); x = k.run(9, 11); k.plat(x + 2, N - 14, 3); k.plat(x + 5, N - 17, 4); k.tok(x + 2, x + 4, N - 15); k.on("page", x + 7, { id:"p1", y:(N - 17) * T }); k.on("cp", k.run(6, 9) + 2);
  k.zone("", "CURL CLUB", "Hop from hand to hand as the elbows bend and straighten", k.c - 3); x = k.curls(3); k.arc(x + 1, x + 6, N - 14); k.arc(x + 7, x + 12, N - 14); k.arc(x + 13, x + 18, N - 14);
  k.on("cp", k.run(5) + 2); k.skel("bb_bic2");
  // three: ride the hand
  x = k.run(5, 6); k.on("crab", x + 3); x = k.run(21, 3); k.zone("", "RIDE THE HAND", "Bend the elbow, and the hand comes up", x); k.on("cp", x + 1); k.sign(x + 7, "GOING UP", "Stand on the hand, then bend the elbow");
  h = k.handlift(); k.pull(x + 16, h, "tri", -1); k.pullPad(h.pl[0], .5, h, "bra", 1); k.on("cp", k.run(5) + 2); k.foe("slap", "bb_tri2");
  // four: two arms that have to meet
  x = k.run(8, 6); k.on("ribguard", x + 4); x = k.run(21); k.zone("", "MEET IN THE MIDDLE", "One arm hangs straight. The other is bent right up.", x); k.on("cp", x + 1); k.sign(x + 6, "TWO ARMS", "Bend one, then straighten the other");
  q = k.meet(); k.pull(x + 13, q[0], "tri", -1); k.pull(x + 18, q[0], "bic", 1); k.pullPad(q[0].pl[0], .32, q[1], "bic", 1); k.pullPad(q[0].pl[0], .8, q[1], "tri", -1); k.on("cp", k.run(6) + 2);
  x = k.run(6, 4); k.on("spiky", x + 3);
  // the forearm
  x = k.run(25, 5); LV.fore = (x + 5) * T; k.zone("", "THE FOREARM", "Past the elbow, and there are far more muscles", x + 3); k.on("cp", x + 2); k.tok(x + 16, x + 21, N - 8); k.skel("bf_brr");
  x = k.run(21); k.zone("", "PALM DOWN", "Which muscle turns the palm down?", x); k.on("cp", x + 1); k.sign(x + 6, "TURN THE PALM DOWN", "The path is on the back of the hand");
  h = k.roll(0, 1); k.pull(x + 13, h, "sup", 1); k.pull(x + 18, h, "pro", -1); k.run(5); k.foe("wrest", "bf_pt");
  x = k.run(21, 7); k.zone("", "PALM UP", "Now which muscle turns it back?", x); k.on("cp", x + 1); k.sign(x + 6, "TURN THE PALM UP", "The path is on the palm this time");
  h = k.roll(1, -1); k.pull(x + 13, h, "pro", -1); k.pull(x + 18, h, "sup", 1); k.run(5); k.foe("slap", "bf_sup");
  x = k.run(8); k.on("cp", x + 2); k.zone("", "ROLLING ROAD", "Palm up, palm down. Wait for your moment!", x + 3); k.rollers(); k.on("cp", k.run(5) + 2); k.skel("bf_anc");
  // the hand as a stair, up to the way on or down to a page
  x = k.run(8, 9); k.on("bonebat", x + 4, { y:(N - 10) * T - 90 }); x = k.run(21); k.zone("", "BEND THE WRIST", "The extensors lift the hand. The flexors bend it down.", x); k.on("cp", x + 1); k.sign(x + 6, "THE WRIST", "Up to go on. Is there something down below?");
  h = k.wrist(); k.pull(x + 13, h, "wfl", 1); k.pull(x + 18, h, "wex", -1); k.pullPad(h.pl[3], .5, h, "wex", -1); var row = N - k.h, y0 = k.run(9), i, j; for (i = 0; i < 6; i++) for (j = 6; j < 10; j++) lvSet(y0 + i, row + j, 0); k.plat(y0 - 2, row + 10, 2); k.on("page", y0 + 4, { id:"p2", y:(row + 10) * T }); k.tok(y0 + 1, y0 + 2, row + 9); k.on("cp", y0 + 2); k.foe("barney", "bf_fdp");
  x = k.gap(13); k.fdisc(x + 2, N - 13, 2); k.fdisc(x + 6, N - 14, 2); k.fdisc(x + 9, N - 13, 3); k.arc(x + 2, x + 7, N - 19); k.arc(x + 6, x + 11, N - 19); k.run(5, 13); k.run(5, 10); x = k.run(6, 7); k.on("ribguard", x + 3);
  // all of it: palm up, then bend
  x = k.run(29, 3); k.zone("", "PUT IT ALL TOGETHER", "Palm up, then bend the elbow", x); k.on("cp", x + 1); k.sign(x + 7, "ONE LAST LIFT", "You can’t stand on this hand yet. Why not?");
  h = k.handlift(); q = k.gate(h); k.pull(x + 14, q, "pro", -1); k.pull(x + 19.5, q, "sup", 1); k.pull(x + 25, h, "tri", -1); k.pullPad(h.pl[0], .5, h, "bic", 1); k.on("cp", k.run(5) + 2); k.foe("flex", "bf_pq"); k.run(6, 5);
};
function armTh(h){ return (90 - h.a) * Math.PI / 180; }                                                  // the forearm's angle: 90 hanging, 0 level
function armPlace(m){ var h = m.hub, cx, y = h.y - 10;
  if (h.limb === "elbow"){ var t = armTh(h); cx = h.x + h.d * Math.cos(t) * m.L; y += Math.sin(t) * m.L; }
  else if (h.limb === "wrist"){ var w = h.a * Math.PI / 180; cx = h.x + h.d * Math.cos(w) * m.L; y += Math.sin(w) * m.L; }
  else cx = h.x + h.d * m.L;
  m.x = cx - m.n * T / 2; m.y = y;
  m.off = m.on ? !!(h.palm && h.palm.a < 1) : h.limb === "roll" ? Math.abs(h.a - h.side) > .04 : !(h.u >= 1 && h.a === 90); }
function armCarry(m){ if (m.hub.limb === "foot") return footCarry(m); if (m.hub.limb === "knee") return kneeCarry(m); var ox = m.x, oy = m.y; armPlace(m); if (P.on === m && P.ground){ P.x += m.x - ox; P.y = m.y; } }
function armHub(h, dt){ if (h.limb === "foot") return footHub(h, dt); if (h.limb === "knee") return kneeHub(h, dt);
  if (h.auto){ h.c = (h.c === undefined ? h.ph : h.c) + dt;
    if (h.limb === "elbow") h.a = 96 + 34 * Math.sin(h.c * 1.1);
    else { var H_ = 2.3, U = .8, p = h.c % ((H_ + U) * 2), v = p < H_ ? 0 : p < H_ + U ? ease((p - H_) / U) : p < H_ * 2 + U ? 1 : 1 - ease((p - H_ * 2 - U) / U); h.a = v; h.warn = (p > H_ - .6 && p < H_) || p > H_ * 2 + U - .6 && p < H_ * 2 + U; }
    return; }
  if (h.u < 1){ h.u = Math.min(1, h.u + dt / h.dur); h.a = h.from + (h.to - h.from) * ease(h.u); if (h.u === 1){ h.a = h.to; SFX.play("stomp"); S.quake = .14; var x = h.x + h.d * 60; for (var i = 0; i < 10; i++) puff(x + (Math.random() - .5) * 90, h.y, "#f6e4c8"); } }
}
function pullLimb(){
  var e = nearLever(); if (!e || S.mode !== "play") return false; var h = e.hub2; if (h.u < 1) return true; e.pt = 1; SFX.play("clack"); var to = h.st + e.d;
  if (to < 0 || to >= h.pos.length){ banner(CM[e.m].n, "It’s pulled as far as it goes"); S.bannerT = 2.2; SFX.play("clang"); if (!S.tips.bx){ S.tips.bx = true; bark("bx_1", true); } return true; }
  h.st = to; h.from = h.a; h.to = h.pos[to]; h.u = 0; h.dur = h.pos[1] === 1 ? 1 : .45 + Math.abs(h.to - h.from) / 95; h.hot = e.m; SFX.play("grind");
  if (h.limb === "roll" || h.limb === "palm") tipOnce("roll" + to, to ? "PALM UP" : "PALM DOWN", to ? "Supinated: like holding a bowl of soup" : "Pronated: the radius crosses over the ulna");
  return true;
}
function armStep(dt){
  LV.ents.forEach(function(e){ if (e.kind !== "lever") return; if (e.pt > 0) e.pt = Math.max(0, e.pt - dt / .8); if (e.pad){ e.x = e.pad.x + e.f * e.pad.n * T; e.y = e.pad.off ? -999 : e.pad.y; } });
  if (!ARMV || S.trick || S.mode !== "play" || !P.ground) return;
  if (!LV.taught && P.x > 7 * T){ LV.taught = true; cuffTalk(["bl_1", "bl_2", "bl_3", "bl_4", "bl_5", "bl_6", "bl_7", "bl_8", "bl_9"], P.x + 46, -1, 2); }
  else if (!LV.foreT && P.x > LV.fore && P.x < LV.fore + 12 * T){ LV.foreT = true; cuffTalk(["bf_1", "bf_2", "bf_3", "bf_4", "bf_5", "bf_6", "bf_7", "bf_8"], P.x + 46, -1, 2); }
  else if (!LV.ended && P.x > LV.hutX - 62){ LV.ended = true; cuffTalk(["be_1", "be_2", "be_3"], P.x - 34, 1, 99); }
}
function armNamed(q){ bark("bn_" + q.replace(/^ff_b[bf]_/, "")); }

/* --- drawing an arm --- */
function armBone(sx, sy, w, h, dx, dy){ var im = MIMG.arm_b; if (im) g.drawImage(im, sx * 3, sy * 3, w * 3, h * 3, dx, dy, w, h); }
function armFore(h){                                            // the radius, ulna and hand, along +x from the elbow
  if (h.palm){ var f = Math.round((1 - h.palm.a) * 8); armBone(0, 190 + f * 100, 240, 100, -20, -55); } else { armBone(60, 0, 150, 50, -20, -25); armBone(60, 50, 110, 70, 105.5, -45); } }
function armElbow(h, x, y, far){                                // far: one of the ones in the haze, with no path along it
  var d = h.d, t = armTh(h), ux = Math.cos(t), uy = Math.sin(t), nx = uy, ny = -ux, b = clamp(h.a / 150, 0, 1), m = h.pl[0], hot = h.u < 1;
  g.save(); g.translate(x, y); g.scale(d, 1); g.imageSmoothingEnabled = true;
  if (!far){ g.fillStyle = "#3a1c3c"; g.fillRect(-9, -620, 18, 478); g.fillStyle = lin(g, -8, 0, 8, 0, [[0, "#fdf0d6"], [.5, "#e6cba8"], [1, "#9c7566"]]); g.fillRect(-8, -620, 16, 478); g.fillStyle = "rgba(90,50,60,.4)"; for (var i = 0; i < 12; i++) g.fillRect(-8, -600 + i * 40, 16, 1.6); }
  ell(g, 0, -139, 19, 17, "#4a2440"); ell(g, 0, -140, 17.6, 15.6, "#d9b896"); ell(g, -3, -144, 11, 8, "#f6e2c4");                      // the socket it hangs from
  if (hot){ g.globalCompositeOperation = "lighter"; glow(h.hot === "tri" ? -14 : 16, -74, 46, "rgba(255,200,120,A)", .5 * Math.sin(Math.PI * h.u)); g.globalCompositeOperation = "source-over"; }
  var tx = -13 * ux - 7 * nx, ty = -13 * uy - 7 * ny; drawBelly(g, -9, -138, tx, ty, 34, 1 - b); strokeP(g, [[tx + (-9 - tx) * .1, ty + (-138 - ty) * .1], [tx, ty]], CM.tri.c, 5);
  g.save(); g.rotate(t); armFore(h); g.restore(); armBone(0, 0, 60, 190, -30, -168);
  var ax = 20 * ux + 5 * nx, ay = 20 * uy + 5 * ny; drawBelly(g, 5, -78, ax, ay, 25, b); strokeP(g, [[ax + (5 - ax) * .1, ay + (-78 - ay) * .1], [ax, ay]], CM.bra.c, 4.4);
  var bx = 33 * ux + 5 * nx, by = 33 * uy + 5 * ny; drawBelly(g, -3, -144, bx - 2, by, 22, b); drawBelly(g, 13, -140, bx, by, 34, b); strokeP(g, [[bx + (13 - bx) * .1, by + (-140 - by) * .1], [bx, by]], CM.bic.c, 5);
  if (m && !m.on && !far){ g.save(); g.rotate(t); if (m.off) g.globalAlpha = .9; padSlab(g, -14, -10, m.n * T); g.restore(); }
  g.restore(); g.imageSmoothingEnabled = false;
  if (far) return;
  badge(x - d * 14, y - 88, "tri"); badge(x + d * (13 + (bx - 13) * .4), y - 140 + (by + 140) * .4, "bic"); badge(x + d * (5 + (ax - 5) * .62), y - 78 + (ay + 78) * .62, "bra", 5);
  if (m && m.on){ var px = snap(m.x - S.cam), w = m.n * T; if (m.off){ g.save(); g.globalAlpha = .4; g.strokeStyle = "#fff0c8"; g.lineWidth = 1; g.setLineDash([4, 4]); g.strokeRect(px, m.y, w, 8); g.restore(); } else { g.fillStyle = "#4a2440"; g.fillRect(px + w / 2 - 12, m.y + 6, 24, 7); g.fillStyle = "#e2c4a0"; g.fillRect(px + w / 2 - 11, m.y + 6, 22, 6); padSlab(g, px, snap(m.y), w); } }
}
function armRoll(h, x, y){
  var a = h.a, z = h.z, f = Math.round((1 - a) * 8), sh = h.warn ? Math.sin(S.t * 60) * 1.1 : 0, m = h.pl[0], w = m.n * T, on = 1 - Math.abs(a - h.side), c = -Math.cos(on * Math.PI);
  g.save(); g.translate(x, y + 7 + sh); g.scale(h.d * z, z); g.imageSmoothingEnabled = true;
  if (h.u < 1){ g.globalCompositeOperation = "lighter"; glow(50, 0, 44, "rgba(255,200,120,A)", .5 * Math.sin(Math.PI * h.u)); g.globalCompositeOperation = "source-over"; }
  if (c < 0) slab(); armBone(0, 190 + f * 100, 240, 100, -20, -55);
  drawBelly(g, -4, 9, 52, 2 - 6 * a, 17, a); strokeP(g, [[47, 2.6 - 5.4 * a], [52, 2 - 6 * a]], CM.sup.c, 4); drawBelly(g, -6, -12, 68, 1 - 5 * a, 16, 1 - a); strokeP(g, [[62, 0 - 4.6 * a], [68, 1 - 5 * a]], CM.pro.c, 4); drawBelly(g, 100, -13, 110, 13, 13, 1 - a);
  if (c >= 0) slab(); g.restore(); g.imageSmoothingEnabled = false;
  function slab(){ var k = Math.abs(c), W_ = w / z, yy = -17 / z * (c < 0 ? -.85 : 1) * Math.max(.25, k); g.save(); g.translate(0, yy); g.scale(1, Math.max(.16, k) / z); if (c >= 0) padSlab(g, 0, 0, W_); else { g.fillStyle = "#4a2440"; g.fillRect(-.7, -.7, W_ + 1.4, 9); g.fillStyle = "#8f5a6a"; g.fillRect(0, 0, W_, 7.6); g.fillStyle = "#b07a80"; g.fillRect(0, 0, W_, 1.6); } g.restore(); }
  if (!h.auto){ badge(x + h.d * 26, y + 14, "sup", 5); badge(x + h.d * 34, y - 1, "pro", 5); }
  // which way the palm faces
  var ix = x + h.d * w * .5, iy = y + 34; g.font = "700 7px 'Pixelify Sans', sans-serif"; g.textAlign = "center"; g.fillStyle = "#1c1030"; g.fillRect(ix - 31, iy - 8, 62, 12); g.fillStyle = on > .96 ? "#9cf0a8" : "#ffd28a"; g.fillText(a > .96 ? "PALM UP" : a < .04 ? "PALM DOWN" : "TURNING", ix, iy + .8);
}
function armWrist(h, x, y, back){
  var w = h.a * Math.PI / 180, z = 1.62, up = clamp((35 - h.a) / 70, 0, 1); g.save(); g.translate(x, y + 5); g.scale(h.d, 1); g.imageSmoothingEnabled = true;
  if (back){ g.save(); g.scale(z, -z); armBone(60, 0, 150, 50, -137.5, -25); g.restore(); drawBelly(g, -170, -14, -2, -9, 26, up); drawBelly(g, -170, 20, -2, 11, 28, 1 - up); g.restore(); g.imageSmoothingEnabled = false; return; }
  g.save(); g.rotate(w - .24); g.scale(z, -z); armBone(60, 50, 110, 70, -12, -45); g.restore();
  [["wex", -9, up], ["wfl", 11, 1 - up]].forEach(function(q){ var ex = Math.cos(w) * 44 - Math.sin(w) * q[1], ey = Math.sin(w) * 44 + Math.cos(w) * q[1]; tendon(g, [[-6, q[1]], [ex, ey]], 2.6); strokeP(g, [[ex * .8, q[1] + (ey - q[1]) * .8], [ex, ey]], CM[q[0]].c, 4); });
  g.restore(); g.imageSmoothingEnabled = false;
  h.pl.forEach(function(m){ var X = snap(m.x - S.cam), Y = snap(m.y); g.fillStyle = "#4a2440"; g.fillRect(X + 11, Y + 6, 10, 8); g.fillStyle = "#e2c4a0"; g.fillRect(X + 12, Y + 6, 8, 7); padSlab(g, X, Y, m.n * T); });
}
function drawArmFront(cam){ LV.ents.forEach(function(h){ if (h.kind === "hub" && h.limb === "wrist" && Math.abs(h.x - cam - W / 2) < 460) armWrist(h, h.x - cam, h.y, true); }); }
function drawArmEnt(e, cam){ var x = e.x - cam; if (e.kind === "lever"){ if (e.y > 0) drawTendon(e, cam); return; } if (x < -300 || x > W + 300) return; if (e.limb === "elbow") armElbow(e, x, e.y); else if (e.limb === "roll") armRoll(e, x, e.y); else if (e.limb === "wrist") armWrist(e, x, e.y); }
function drawBundle(e, cam){ var x = e.x - cam, w = e.n * T, cx = x + w / 2, k = clamp((e.by - e.y) / Math.abs(e.my), 0, 1), y0 = e.by - 190; bonePost(g, x - 7, y0 - 420, e.by + 60); bonePost(g, x + w + 7, y0 - 420, e.by + 60); g.fillStyle = "#4a2440"; g.fillRect(x - 13, y0 - 7, w + 26, 8); g.fillStyle = "#f2dfc0"; g.fillRect(x - 12, y0 - 6, w + 24, 6);
  drawBelly(g, cx - 7, y0, cx - 2, e.y - 7, 22, k); drawBelly(g, cx + 7, y0, cx + 2, e.y - 7, 22, k * .9); tendon(g, [[cx, e.y - 10], [x + 3, e.y + 1]], 1.8); tendon(g, [[cx, e.y - 10], [x + w - 3, e.y + 1]], 1.8); padSlab(g, snap(x), snap(e.y), w); }

/* --- the look of it --- */
var ARMT = ["brr", "sup", "pt", "fdp", "anc", "pq"];
function loadArm(){
  buildArmFoes(); if (MIMG.armGo) return MIMG.armGo;
  function one(k, put){ var u = ASSETS["mus_" + k]; if (!u) return null; return fetchMedia(u).then(function(b){ return loadImg(URL.createObjectURL(new Blob([b], { type:"image/webp" }))); }).catch(function(){ return loadImg(u); }).then(put, function(){}); }
  ARMT.forEach(function(k){ one("arm_t_" + k, function(i){ FIM["am_" + k] = { b:i }; }); });                                 // the turning models come in while the player walks
  return MIMG.armGo = Promise.all([loadMuscles(), one("arm_b", function(i){ MIMG.arm_b = i; }), one("arm_big", function(i){ MIMG.arm_big = i; }), one("arm_hl", function(i){ MIMG.arm_hl = i; }), one("arm_mri", function(i){ MIMG.arm_mri = i; })]);
}
if (FORD) ARMT.forEach(function(k){ FORD["am_" + k] = { n:24, mid:12 }; FNERVE["am_" + k] = ""; });
function armShapes(){
  if (BG.arTown) return;
  // a skyline of raised fists: each tower is a forearm
  BG.arTown = layer(640, H, function(x){ var rnd = mulberry(2202), i, j;
    for (var row = 0; row < 2; row++) for (i = 0; i < 9; i++){ var w = 22 + rnd() * 16, X = i * 71 + row * 34 + rnd() * 14, top = (row ? 104 : 66) + rnd() * 40, c = row ? ["#8c4f86", "#6a3a74", "#4c2a60"] : ["#b77aa0", "#9a6394", "#7c4f86"];
      x.fillStyle = lin(x, X - w / 2, 0, X + w / 2, 0, [[0, c[0]], [1, c[1]]]); x.beginPath(); x.moveTo(X - w * .62, H); x.quadraticCurveTo(X - w * .8, top + 84, X - w * .3, top + 26); x.lineTo(X + w * .3, top + 26); x.quadraticCurveTo(X + w * .84, top + 80, X + w * .62, H); x.fill();
      x.strokeStyle = "rgba(255,220,200,.13)"; x.lineWidth = 1; for (j = -2; j < 3; j++){ x.beginPath(); x.moveTo(X + j * w * .1, top + 28); x.quadraticCurveTo(X + j * w * .3, top + 84, X + j * w * .22, H); x.stroke(); }
      x.fillStyle = c[0]; x.beginPath(); x.roundRect(X - w * .5, top, w, 27, 7); x.fill(); x.fillStyle = c[1]; x.beginPath(); x.roundRect(X - w * .5, top + 12, w * .72, 9, 4.5); x.fill(); x.strokeStyle = c[2]; x.lineWidth = 1; for (j = 1; j < 4; j++){ x.beginPath(); x.moveTo(X - w * .5 + j * w / 4, top + 1); x.lineTo(X - w * .5 + j * w / 4, top + 11); x.stroke(); }
      if (row) for (j = 0; j < 7; j++) if (rnd() < .6){ x.fillStyle = "rgba(255,214,120,.75)"; x.fillRect(X - 6 + (j % 3) * 5, top + 46 + j * 11, 2.2, 3.4); } } });
  // the avenue's own hedge of fibres and palms, near the path
  BG.arHill = layer(512, H, function(x){ var rnd = mulberry(77), i, j; x.beginPath(); x.moveTo(0, H); for (i = 0; i <= 512; i += 4) x.lineTo(i, 186 + Math.sin(i / 512 * 6.283 * 2) * 8 + Math.sin(i / 512 * 6.283 * 5) * 3); x.lineTo(512, H); x.fillStyle = lin(x, 0, 176, 0, H, [[0, "#a8486a"], [1, "#5c2450"]]); x.fill(); x.save(); x.clip();
    for (j = 0; j < 10; j++){ x.beginPath(); for (i = 0; i <= 512; i += 6) x[i ? "lineTo" : "moveTo"](i, 189 + j * 6 + Math.sin(i / 512 * 6.283 * 2) * (8 - j * .4) + Math.sin(i / 512 * 6.283 * 5) * 3); x.strokeStyle = j % 2 ? "rgba(255,190,190,.16)" : "rgba(60,14,50,.25)"; x.lineWidth = 1.6; x.stroke(); } x.restore();
    for (i = 0; i < 5; i++) armPalm(x, 40 + i * 104 + rnd() * 30, 192, 58 + rnd() * 26, rnd, "#4a1e48", ["#7a2c5c", "#9a3e66"]); });
}
function armPalm(x, X, Y, h, rnd, trunk, leaf){ var bend = (rnd() - .5) * 16, i, j, tx = X + bend, ty = Y - h; x.strokeStyle = trunk; x.lineCap = "round"; for (i = 0; i < 8; i++){ var u = i / 8, v = (i + 1) / 8; x.lineWidth = 5.4 - i * .35; x.beginPath(); x.moveTo(X + bend * u * u, Y - h * u); x.lineTo(X + bend * v * v, Y - h * v); x.stroke(); }
  for (i = 0; i < 8; i++){ var a = -Math.PI * (i + .5) / 8, L = 17 + rnd() * 8, ex = tx + Math.cos(a) * L * 1.15, ey = ty + Math.sin(a) * L * .6 + 9; x.strokeStyle = leaf[i % 2]; x.lineWidth = 3.4; x.beginPath(); x.moveTo(tx, ty); x.quadraticCurveTo(tx + Math.cos(a) * L * .7, ty + Math.sin(a) * L - 3, ex, ey); x.stroke(); x.lineWidth = .9; for (j = 1; j < 5; j++){ var px = tx + (ex - tx) * j / 5, py = ty + (ey - ty) * j / 5 + Math.sin(a) * L * .5 * (1 - j / 5); x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * 2, py + 7); x.stroke(); } } }
function drawArmBack(cam){
  armShapes(); var f = armEra(S.cam + W / 2), up = LV.rows * T - H - S.camY, i, t = S.t;
  function sky(st, al){ g.globalAlpha = al; g.fillStyle = lin(g, 0, 0, 0, H, st); g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
  if (f < 1) sky([[0, "#3a2a72"], [.34, "#8c3f84"], [.62, "#f0745e"], [.86, "#ffc27a"], [1, "#ffe0a0"]], 1); if (f > 0) sky([[0, "#0a1030"], [.4, "#1a2c62"], [.75, "#2c6384"], [1, "#4a9a9c"]], f);
  for (i = 0; i < 46; i++){ var sx = hash2(i, 3) * W, sy = hash2(i, 4) * 96; g.fillStyle = "rgba(255,246,220," + (.15 + .75 * f) * (.5 + .5 * Math.sin(t * 1.4 + i * 2)) + ")"; g.fillRect(snap(sx), snap(sy), i % 5 ? 1 : 1.6, i % 5 ? 1 : 1.6); }
  var sy_ = 128 + up * .05 + f * 90; g.globalCompositeOperation = "lighter"; glow(262, sy_, 92, "rgba(255,190,110,A)", .55 * (1 - f)); glow(296, 40, 46, "rgba(170,220,255,A)", .4 * f); g.globalCompositeOperation = "source-over"; g.globalAlpha = 1 - f; ell(g, 262, sy_, 29, 29, "#ffe9b0"); ell(g, 262, sy_, 25, 25, "#fff6d6"); g.globalAlpha = f; ell(g, 296, 40, 15, 15, "#e8f4ff"); ell(g, 291, 36, 3.4, 3, "#c6d8ec"); ell(g, 300, 45, 2.4, 2, "#c6d8ec"); g.globalAlpha = 1;
  g.imageSmoothingEnabled = true; var big = MIMG.arm_big; if (big){ var sp = 430, off = S.cam * .12; for (i = Math.floor(off / sp) - 1; i * sp < off + W; i++){ var hf = i * sp - off + 160 > W / 2 ? f : f, n = hf > .5 ? 1 : 0; g.globalAlpha = .5; g.drawImage(big, n * 620, 0, 620, 620, i * sp - off + 40, -34 + up * .06, 286, 286); g.globalAlpha = 1; } }       // whole arms standing in the haze
  g.imageSmoothingEnabled = false; tileBg(BG.arTown, .2, snap(up * .12)); g.fillStyle = f < .5 ? "rgba(255,190,140," + .2 * (1 - f * 2) + ")" : "rgba(40,90,130," + .5 * (f - .5) * 2 + ")"; g.fillRect(0, 0, W, H);
  var span = 330, o2 = S.cam * .42; for (i = Math.floor(o2 / span) - 1; i * span < o2 + W + span; i++){ var X = i * span - o2 + 120 + 40 * (hash2(i, 9) - .5), Y = 176 + up * .3;
    if (armEra(S.cam + X * 1.0) > .5) armBoard(X, Y, i); else { var F = { limb:"elbow", d:i % 2 ? 1 : -1, a:75 + 62 * Math.sin(t * .9 + i * 2), pl:[], u:1 }; g.save(); g.globalAlpha = .72; g.translate(X, Y - 34); g.scale(.82, .82); armElbow(F, 0, 0, true); g.restore(); } }
  g.fillStyle = lin(g, 0, 60, 0, H, f < .5 ? [[0, "rgba(255,160,130,0)"], [1, "rgba(255,176,130,.5)"]] : [[0, "rgba(40,110,140,0)"], [1, "rgba(40,120,140,.5)"]]); g.fillRect(0, 60, W, H - 60);
  tileBg(BG.arHill, .62, snap(up * .4)); var fy = H + up * .4; if (up > 0 && fy < H + 90){ g.fillStyle = "#5c2450"; g.fillRect(0, fy - 1, W, H); } if (f > 0){ g.fillStyle = "rgba(18,40,90," + .38 * f + ")"; g.fillRect(0, 150, W, H); }
}
function armSlice(i){ return Math.round(11.5 - 11.5 * Math.cos(S.t * .55 + i)); }
function armBoard(x, y, i){                                      // a billboard that travels through a real MRI stack
  var n = armSlice(i), w = 104, h = 88, X = x - w / 2, Y = y - 142; bonePost(g, x - 30, Y + h, y + 60); bonePost(g, x + 30, Y + h, y + 60); g.fillStyle = "#12142e"; g.fillRect(X - 4, Y - 4, w + 8, h + 8); g.fillStyle = "#3fe0cc"; g.fillRect(X - 3, Y - 3, w + 6, h + 6); g.fillStyle = "#05080e"; g.fillRect(X - 1, Y - 1, w + 2, h + 2);
  if (MIMG.arm_mri){ g.imageSmoothingEnabled = true; g.drawImage(MIMG.arm_mri, n % 5 * 240, Math.floor(n / 5) * 240 + 22, 240, 195, X, Y, w, h - 3); g.imageSmoothingEnabled = false; } g.fillStyle = "rgba(63,224,204,.18)"; g.fillRect(X, Y + (S.t * 26 + i * 30) % h, w, 1.4); g.fillStyle = "#12142e"; g.fillRect(X, Y + h - 9, w, 9); g.fillStyle = "#9ff5ea"; g.font = "700 6.6px 'Pixelify Sans', sans-serif"; g.textAlign = "center"; g.fillText("MRI  ELBOW  SLICE " + (n + 1) + "/24", x, Y + h - 2.4); }

function armPiece(ci){                                          // paint one piece of the boulevard
  var PW = ARMW * T, HT = LV.rows * T, x0 = ci * PW, c = mk(PW * RS, HT * RS), x = c.getContext("2d"), R = LV.rows, ta = ci * ARMW - 6, tb = (ci + 1) * ARMW + 6, tx, ty, i, j; x.scale(RS, RS); x.translate(-x0, 0); x.lineCap = "round"; x.lineJoin = "round";
  function st(a, b){ a = clamp(a, 0, LV.cols - 1); return b >= R ? true : b >= 0 && LV.g[b * LV.cols + a] === 1; }
  function top(a){ for (var b = 0; b < R; b++) if (st(a, b)) return b; return R; }
  function mix(a, b, k){ return mixHex(a, b, k); }
  var nt = armEra((ci + .5) * PW); if (!LV.busy){ LV.busy = {}; LV.ents.forEach(function(e){ if (/lever|xskel|cp|page|hut/.test(e.kind) && !e.pad) for (var q = -2; q < 3; q++) LV.busy[Math.floor(e.x / T) + q] = true; }); LV.signs.forEach(function(s){ for (var q = -5; q < 6; q++) LV.busy[Math.floor(s.x / T) + q] = true; }); for (i = 0; i < 9; i++) LV.busy[Math.floor(LV.hutX / T) - 3 + i] = true; }
  LV.pits.forEach(function(q){ x.fillStyle = lin(x, 0, (R - 6) * T, 0, R * T, [[0, "rgba(50,16,60,0)"], [1, "rgba(34,10,50,.92)"]]); x.fillRect(q[0] * T, (R - 6) * T, (q[1] - q[0]) * T, 6 * T); });
  // under the paving: great bundles of muscle, wrapped in pale fascia
  x.save(); x.beginPath(); for (tx = ta; tx < tb; tx++) for (ty = 0; ty < R; ty++) if (st(tx, ty)) x.rect(tx * T - .2, ty * T, T + .4, T); x.clip();
  for (tx = ta; tx < tb; tx++){ var y0 = top(tx) * T, e = armEra(tx * T); x.fillStyle = lin(x, 0, y0, 0, y0 + 150, [[0, mix("#8e3350", "#2f5a7c", e)], [.5, mix("#6c2348", "#1f3f68", e)], [1, mix("#3c1440", "#131f48", e)]]); x.fillRect(tx * T, y0, T + .5, R * T - y0); }
  for (i = 0; i < 9; i++){ var yb = i * 46 + 8; for (var s = Math.floor(ta / 9) - 1; s * 9 < tb; s++){ var r = hash2(s, i + 20), sx = s * 9 * T + (i % 2) * 72 + r * 20, hh = 17 + r * 5, e2 = armEra(sx); x.save(); x.beginPath(); x.ellipse(sx + 70, yb + Math.sin(sx * .01) * 8, 78, hh, 0, 0, 7); x.fillStyle = mix("#f0c8b4", "#8fc4d4", e2); x.fill(); x.beginPath(); x.ellipse(sx + 70, yb + Math.sin(sx * .01) * 8, 76.4, hh - 1.6, 0, 0, 7); x.fillStyle = lin(x, 0, yb - hh, 0, yb + hh, [[0, mix("#cf5a5e", "#4a94b0", e2)], [.6, mix("#a43a50", "#2f6a92", e2)], [1, mix("#762a48", "#1f4470", e2)]]); x.fill(); x.clip();
    for (j = -4; j < 5; j++){ x.beginPath(); x.moveTo(sx - 8, yb + j * 1.2); x.quadraticCurveTo(sx + 70, yb + j * hh * .34, sx + 148, yb + j * 1.2); x.strokeStyle = j % 2 ? "rgba(255,220,205,.26)" : "rgba(50,10,40,.26)"; x.lineWidth = j % 2 ? 1 : 1.7; x.stroke(); } x.restore(); } }
  for (tx = ta; tx < tb; tx++) if (hash2(tx, 41) < .07){ var t0 = top(tx), by = t0 * T + 46 + hash2(tx, 42) * 60, bx = tx * T; if (t0 < R - 4){ ell(x, bx, by, 13, 11, "#4a2440"); ell(x, bx, by, 11.8, 9.8, "#f4e2c2"); ell(x, bx, by, 8.4, 6.8, "#d8a878"); for (i = 0; i < 9; i++) ell(x, bx + (hash2(tx, i + 50) - .5) * 12, by + (hash2(tx, i + 60) - .5) * 9, 1.1, .9, "#a8704c"); } }        // a bone cut across, as on an axial scan
  x.restore();
  for (tx = ta; tx < tb; tx++) for (ty = 0; ty < R; ty++){
    var X = tx * T, Y = ty * T, v = tx < 0 || tx >= LV.cols ? (st(tx, ty) ? 1 : 0) : LV.g[ty * LV.cols + tx];
    if (v === 1){
      if (!st(tx - 1, ty)){ x.fillStyle = "#3a1438"; x.fillRect(X, Y, 1.2, T); x.fillStyle = "rgba(255,236,214,.65)"; x.fillRect(X + 1.2, Y, 1.4, T); }
      if (!st(tx + 1, ty)){ x.fillStyle = "#3a1438"; x.fillRect(X + T - 1.2, Y, 1.2, T); x.fillStyle = "rgba(30,8,40,.4)"; x.fillRect(X + T - 3.6, Y, 2.4, T); }
      if (ty + 1 < R && !st(tx, ty + 1)){ x.fillStyle = "#3a1438"; x.fillRect(X, Y + T - 1.2, T, 1.2); x.fillStyle = "#e8c8ac"; x.fillRect(X, Y + T - 3.4, T, 2.2); }
      if (ty > 0 && !st(tx, ty - 1)){                             // bone paving with a kerb
        x.fillStyle = "#fff8e6"; x.fillRect(X, Y, T, 1.6); x.fillStyle = tx % 2 ? "#f2dfc0" : "#e9d2b0"; x.fillRect(X, Y + 1.6, T, 5); x.fillStyle = "rgba(255,255,255,.4)"; x.fillRect(X + 1.4, Y + 2.4, T - 4, 1); x.fillStyle = "#a87f6c"; x.fillRect(X + T - .9, Y + .6, .9, 6); if (hash2(tx, 5) < .3) strokeP(x, [[X + 5, Y + 2], [X + 7, Y + 4.4], [X + 6, Y + 6]], "rgba(140,96,84,.6)", .6);
        x.fillStyle = "#c79f84"; x.fillRect(X, Y + 6.6, T, 2.4); x.fillStyle = "#3a1438"; x.fillRect(X, Y + 9, T, 1); x.fillStyle = "rgba(30,8,40,.3)"; x.fillRect(X, Y + 10, T, 3); if (!st(tx - 1, ty)){ x.fillStyle = "#3a1438"; x.fillRect(X, Y, 1, 9); } if (!st(tx + 1, ty)){ x.fillStyle = "#3a1438"; x.fillRect(X + T - 1, Y, 1, 9); } }
    } else if (v === 2){ padSlab(x, X, Y, T); if (LV.g[ty * LV.cols + tx - 1] !== 2) drawBelly(x, X + 5, Y - 44, X + 5, Y + 2, 9, .4); if (LV.g[ty * LV.cols + tx + 1] !== 2) drawBelly(x, X + 11, Y - 44, X + 11, Y + 2, 9, .4); }
  }
  // along the pavement: lamps, palms, weights and tubs
  for (tx = ta; tx < tb; tx++){ var g0 = top(tx), G = g0 * T, C = tx * T + 8, rn = hash2(tx, 11); if (g0 >= R || LV.busy[tx] || top(tx - 1) !== g0 || top(tx + 1) !== g0) continue;
    if (tx % 11 === 4){ e = armEra(tx * T); var gl = e > .5 ? "#7ff5ff" : "#ffd36a"; bonePost(x, C, G - 58, G); x.fillStyle = "#4a2440"; x.fillRect(C - 6, G - 3, 12, 3); ell(x, C, G - 66, 9.4, 9.4, "#4a2440"); ell(x, C, G - 66, 8.2, 8.2, gl); ell(x, C - 2, G - 69, 3.6, 3, "#ffffff"); var gr = x.createRadialGradient(C, G - 66, 6, C, G - 66, 40); gr.addColorStop(0, e > .5 ? "rgba(127,245,255,.4)" : "rgba(255,211,106,.42)"); gr.addColorStop(1, "rgba(255,211,106,0)"); x.fillStyle = gr; x.fillRect(C - 40, G - 106, 80, 80); }
    else if (tx % 11 === 9 && rn < .75) armPalm(x, C, G, 66 + rn * 30, mulberry(tx), "#c9957a", armEra(tx * T) > .5 ? ["#2f9aa0", "#58c4b4"] : ["#d8465c", "#f0806a"]);
    else if (rn < .055){ [-9, 9].forEach(function(q){ x.fillStyle = "#1c1a38"; x.fillRect(C + q - 4, G - 13, 8, 13); x.fillStyle = "#4a5a8c"; x.fillRect(C + q - 3, G - 12, 6, 11); x.fillStyle = "#8fa4d8"; x.fillRect(C + q - 3, G - 12, 2, 11); }); x.fillStyle = "#1c1a38"; x.fillRect(C - 6, G - 8.6, 12, 4); x.fillStyle = "#c8d4ee"; x.fillRect(C - 5, G - 7.8, 10, 2.2); }
    else if (rn < .1){ ell(x, C, G - 6, 7, 6.4, "#1c1a38"); ell(x, C, G - 6, 6, 5.4, "#b04a78"); ell(x, C - 2, G - 8, 2, 1.6, "#f0a0b8"); x.strokeStyle = "#1c1a38"; x.lineWidth = 2.6; x.beginPath(); x.arc(C, G - 12, 4, Math.PI, 0); x.stroke(); }
    else if (rn < .3) for (i = 0; i < 6; i++){ var gx = C - 7 + i * 2.6; strokeP(x, [[gx, G + .4], [gx + (hash2(tx, i) - .5) * 5, G - 4 - hash2(tx, i + 7) * 6]], armEra(tx * T) > .5 ? "#58c4b4" : i % 2 ? "#e06a6a" : "#f0a070", 1.1); }
  }
  LV.signs.forEach(function(s){ x.font = "700 7.6px 'Pixelify Sans', sans-serif"; var w = Math.max(x.measureText(s.t).width, x.measureText(s.s).width) + 16, X = s.x, Y = s.y - 74; if (X + w < x0 || X - w > x0 + PW) return; x.textAlign = "center"; bonePost(x, X - w * .32, Y + 6, s.y); bonePost(x, X + w * .32, Y + 6, s.y); x.fillStyle = "#2a1436"; x.fillRect(X - w / 2 - 1.4, Y - 1.4, w + 2.8, 32.8); x.fillStyle = "#f8ecd2"; x.fillRect(X - w / 2, Y, w, 30); x.fillStyle = "#2c4f9e"; x.fillRect(X - w / 2, Y, w, 13); x.fillStyle = "#f2f8ff"; x.fillText(s.t, X, Y + 9.2); x.fillStyle = "#2a1436"; x.fillText(s.s, X, Y + 23); });
  return c;
}
function armGet(ci){ if (ci < 0 || ci * ARMW >= LV.cols) return null; var e = ARMC.map[ci]; if (!e){ e = ARMC.map[ci] = { c:armPiece(ci) }; ARMC.made = true; var ks = Object.keys(ARMC.map); if (ks.length > 7){ ks.sort(function(a, b){ return Math.abs(b - ci) - Math.abs(a - ci); }); delete ARMC.map[ks[0]]; } } return e.c; }
function drawArmWall(cam){ var PW = ARMW * T, a = Math.floor(cam / PW), b = Math.floor((cam + W) / PW), i; ARMC.made = false; for (i = a; i <= b; i++){ var c = armGet(i); if (c) g.drawImage(c, 0, 0, c.width, c.height, snap(i * PW - cam), 0, PW, LV.rows * T); } if (!ARMC.made) for (i of [b + 1, a - 1]) if (!ARMC.made) armGet(i); }

/* --- three creatures of the boulevard --- */
DFOE.wrest = { name:"Arm Wrestler", tip:"Jump the low punches, roll under the high ones", w:24, soft:true, end:"The Arm Wrestler gives in", step:wrestStep, draw:wrestDraw };
DFOE.barney = { name:"Barbell Barney", tip:"Jump the rolling weights, run under the bouncing ones", w:26, soft:true, end:"Barbell Barney drops his weights", step:barneyStep, draw:barneyDraw };
DFOE.slap = { name:"Slap Jack", tip:"Watch his shadow, and keep moving!", w:28, bone:true, end:"Slap Jack falls to bits", step:slapStep, draw:slapDraw };
function wrestStep(e, dt, here, dx, L){                         // bends (biceps), then straightens (triceps) into a long punch
  if (e.st === "idle"){ e.cd -= dt; e.k = 0; e.dir = dx < 0 ? -1 : 1; if (here && e.cd <= 0 && Math.abs(dx) < 150){ e.st = "tell"; e.u = 0; e.hi = e.n % 2; SFX.play("grind"); } }
  else if (e.st === "tell"){ e.k = -Math.min(1, e.u / .5); if (e.u > .75){ e.st = "punch"; e.u = 0; e.n++; SFX.play("whoosh"); } }
  else { var u = e.u; e.k = u < .16 ? u / .16 : u < .5 ? 1 : Math.max(0, 1 - (u - .5) / .4); var fx = e.x + e.dir * (16 + 86 * e.k); if (e.k > .25 && (dfoeHit(fx, e.y - (e.hi ? 17 : 0), 17, 13) || dfoeHit(e.x + e.dir * (10 + 43 * e.k), e.y - (e.hi ? 19 : 2), 70 * e.k, 7))) hurt(e.x);
    if (u >= .9){ if (e.n >= 3) dfoeDizzy(e, 4.4); else { e.st = "idle"; e.cd = .4; } } }
  if (e.st !== "dizzy" && dfoeHit(e.x, e.y, 18, 26)) hurt(e.x);
}
function wrestDraw(e, x, y, dz, flip, sw){
  shadow(x, y, 13); var d = e.dir, k = dz ? 0 : e.k || 0, hi = e.hi ? 17 : 0, sx = x + d * 5, sy = y - 17, fx, fy, ex, ey;
  if (dz){ fx = x + d * 17; fy = y - 5; ex = x + d * 14; ey = y - 12; } else if (k <= 0){ fx = x + d * (13 + 3 * k); fy = y - 27 - 7 * -k; ex = x + d * (19 + 2 * k); ey = y - 13; } else { fx = x + d * (16 + 86 * k); fy = y - 7 - hi * k - (1 - k) * 12; ex = sx + (fx - sx) * .5; ey = sy + (fy - sy) * .5 + 6 * (1 - k); }
  g.lineCap = "round"; g.lineJoin = "round"; [["#4a1c2c", 10.4], ["#c24a54", 8], ["#ee8a7a", 3.4]].forEach(function(q){ g.strokeStyle = q[0]; g.lineWidth = q[1] * (k > 0 ? 1 - .35 * k : 1); g.beginPath(); g.moveTo(sx, sy); g.lineTo(ex, ey); g.lineTo(fx, fy); g.stroke(); });
  if (k > .1) strokeP(g, [[sx, sy], [fx, fy]], "#f8e6d2", 1.6); if (k <= 0 && !dz) ell(g, sx + (ex - sx) * .5, sy + (ey - sy) * .5 - 3, 5.4 - 1.6 * k, 4.4 - 2 * k, "#e8786e");
  drawSpr(SPR.wrest[dz ? 2 : e.st === "tell" ? 1 : 0], x + sw, y + .8, flip); g.save(); g.translate(fx, fy); g.scale(d, 1); g.drawImage(SPR.fistR, -8, -7.5, 17, 15); g.restore(); return dz ? 30 : 38;
}
function barneyStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (here && e.cd <= 0 && Math.abs(dx) < 185){ e.st = "tell"; e.u = 0; SFX.play("clank"); } }
  else if (e.st === "tell"){ if (e.u > .7){ e.st = "throw"; e.u = 0; e.n++; e.wv = e.wv || []; e.wv.push({ x:e.x + e.dir * 14, d:e.dir, hi:e.n % 2 === 0, t:0, a:0 }); SFX.play("whoosh"); SFX.play("clang"); } }
  else if (e.u > .9 && !(e.wv || []).length){ if (e.n >= 4) dfoeDizzy(e, 4.4); else { e.st = "idle"; e.cd = .15; } }
  if (e.st !== "dizzy" && dfoeHit(e.x, e.y, 18, 26)) hurt(e.x);
  e.wv = (e.wv || []).filter(function(w){ w.t += dt; w.x += w.d * (w.hi ? 104 : 138) * dt; w.a += w.d * dt * 14; w.y = w.hi ? Math.abs(Math.cos(w.t * 4.1)) * 48 : 0; if (w.hi && w.y < 5 && !w.h){ w.h = true; SFX.play("clank"); puff(w.x, e.y, "#cfd6ee"); } if (w.y > 12) w.h = false; if (dfoeHit(w.x, e.y - w.y, 11, 14)) hurt(w.x); return w.x > L - 8 && w.x < e.bar + 34; });
}
function barneyDraw(e, x, y, dz, flip, sw){
  shadow(x, y, 13); var th = e.st === "throw" && e.u < .5, up = e.st === "tell" ? Math.min(1, e.u / .35) : 0, by = dz ? y - 4 : y - 21 - up * 13, a = dz ? .08 : Math.sin(S.t * 3) * .03;
  drawSpr(SPR.barney[dz ? 2 : up || th ? 1 : 0], x + sw + (up ? Math.sin(S.t * 46) * .5 : 0), y + .8, !flip);
  if (!th){ g.save(); g.translate(x, by); g.rotate(a); g.fillStyle = "#1c1a38"; g.fillRect(-21, -2.2, 42, 4.4); g.fillStyle = "#c8d4ee"; g.fillRect(-20, -1.2, 40, 2); [-18, 18].forEach(function(q){ g.fillStyle = "#1c1a38"; g.fillRect(q - 4.4, -9.4, 8.8, 18.8); g.fillStyle = "#4a6ab0"; g.fillRect(q - 3.4, -8.4, 6.8, 16.8); g.fillStyle = "#9ab4ec"; g.fillRect(q - 3.4, -8.4, 2, 16.8); }); g.restore(); }
  (e.wv || []).forEach(function(w){ var X = x + w.x - e.x, Y = y - w.y - 8; shadow(X, y, 6); g.save(); g.translate(X, Y); g.rotate(w.a); g.drawImage(SPR.plate, -8.5, -8.5, 17, 17); g.restore(); }); return dz ? 32 : 46;
}
function slapStep(e, dt, here, dx, L){                          // follows overhead, then slaps down
  if (e.lift === undefined) e.lift = 70;
  if (e.st === "idle"){ e.cd -= dt; e.lift = Math.min(70, e.lift + 150 * dt); if (here){ e.x = clamp(e.x + clamp(dx, -96 * dt, 96 * dt), L + 14, e.bar - 4); if (e.cd <= 0 && e.lift >= 70 && (Math.abs(dx) < 7 || e.cd < -1.6)){ e.st = "tell"; e.u = 0; SFX.play("rattle"); } } }
  else if (e.st === "tell"){ e.lift = 70 + 8 * Math.sin(Math.min(1, e.u / .5) * 1.57); if (e.u > .5){ e.st = "slam"; e.u = 0; e.hitG = false; SFX.play("whoosh"); } }
  else { e.lift = Math.max(0, 78 * (1 - e.u / .17)); if (e.lift > 0 || e.u < .3){ if (dfoeHit(e.x, e.y - e.lift, 27, 13)) hurt(e.x); } else if (dfoeHit(e.x, e.y, 20, 9)) hurt(e.x);
    if (!e.hitG && e.lift === 0){ e.hitG = true; e.n++; SFX.play("stomp"); S.quake = .2; for (var i = 0; i < 12; i++) puff(e.x + (Math.random() - .5) * 38, e.y, "#f2dfc0"); } if (e.u > .75){ if (e.n >= 3) dfoeDizzy(e, 4.6); else { e.st = "idle"; e.cd = .5; } } }
}
function slapDraw(e, x, y, dz, flip, sw){
  var l = dz ? 0 : e.lift === undefined ? 70 : e.lift, Y = y - l, s = 1 - l / 130; shadow(x, y, 17 * s + 3); if (e.st === "tell"){ g.fillStyle = "rgba(255,110,90,.4)"; g.fillRect(x - 14, y - 1.4, 28, 1.8); }
  if (dz){ drawSpr(SPR.slap[1], x + sw, y + 1, flip); return 26; }
  var sh = e.st === "tell" ? Math.sin(S.t * 60) : 0; [["#4a2440", 9.4], ["#c24a54", 7], ["#ee8a7a", 2.6]].forEach(function(q){ g.strokeStyle = q[0]; g.lineWidth = q[1]; g.beginPath(); g.moveTo(x, Y - 24); g.quadraticCurveTo(x + Math.sin(S.t * 2) * 4, Y - 70, x + sh, y - 230); g.stroke(); }); drawSpr(SPR.slap[0], x + sh, Y + 1, flip); return l + 34;
}
function buildArmFoes(){
  if (SPR.wrest) return; if (!SPR.knot) buildCuffFoes(); var OL = "#4a1c2c";
  function eye(x, X, Y, r, px){ ell(x, X, Y, r + .8, r + .9, OL); ell(x, X, Y, r, r * 1.08, "#fff8ea"); ell(x, X + (px || 0), Y + .2, r * .46, r * .58, "#2a1020"); ell(x, X + (px || 0) - .4, Y - .4, .45, .5, "#fff"); }
  function cross(x, X, Y, r){ strokeP(x, [[X - r, Y - r], [X + r, Y + r]], OL, 1.3); strokeP(x, [[X + r, Y - r], [X - r, Y + r]], OL, 1.3); }
  function fib(x, X, Y, rx, ry, n){ x.save(); x.beginPath(); x.ellipse(X, Y, rx, ry, 0, 0, 7); x.clip(); for (var i = -n; i <= n; i++){ x.strokeStyle = i % 2 ? "rgba(255,200,180,.55)" : "rgba(110,24,44,.35)"; x.lineWidth = 1.2; x.beginPath(); x.moveTo(X + i * 1.2, Y - ry); x.quadraticCurveTo(X + i * rx / n * 1.1, Y, X + i * 1.2, Y + ry); x.stroke(); } x.restore(); }
  // Arm Wrestler: a deltoid of a fellow with a headband
  SPR.wrest = [0, 1, 2].map(function(f){ return paint(30, 31, function(x){ var c = f === 2 ? 20 : 17, ry = f === 2 ? 9 : 11.6; [[9, 27], [20, 27]].forEach(function(q){ ell(x, q[0], q[1], 5, 3.4, OL); ell(x, q[0], q[1], 4, 2.5, "#3f6ac0"); }); ell(x, 14.6, c, 12.6, ry + 1, OL); ell(x, 14.6, c, 11.6, ry, "#cf5058"); fib(x, 14.6, c, 11.6, ry, 5); x.save(); x.beginPath(); x.ellipse(14.6, c, 11.6, ry, 0, 0, 7); x.clip(); x.fillStyle = "#ffd23a"; x.fillRect(0, c - ry * .72, 30, 4); x.fillStyle = "#c98a10"; x.fillRect(0, c - ry * .72 + 3, 30, 1); x.restore();
    if (f === 2){ cross(x, 13, c, 1.8); cross(x, 20.6, c, 1.8); ell(x, 17, c + 4.6, 2.2, 1.3, OL); return; } eye(x, 13.4, c - 1, 2.7, .9); eye(x, 20.8, c - 1, 2.7, .9); strokeP(x, [[10, c - 4.6], [15.4, c - 2.8]], OL, 1.7); strokeP(x, [[24, c - 4.6], [19, c - 2.8]], OL, 1.7); if (f){ x.fillStyle = OL; x.fillRect(13, c + 3.4, 8, 3.4); x.fillStyle = "#fff8ea"; for (var i = 0; i < 3; i++) x.fillRect(13.8 + i * 2.4, c + 4, 1.9, 2.1); } else strokeP(x, [[14, c + 5], [17, c + 4], [20.4, c + 5]], OL, 1.5); }); });
  SPR.fistR = paint(17, 15, function(x){ x.fillStyle = OL; x.beginPath(); x.roundRect(.6, .6, 15.8, 13.8, 5); x.fill(); x.fillStyle = "#e8786e"; x.beginPath(); x.roundRect(1.6, 1.6, 13.8, 11.8, 4.2); x.fill(); [3.4, 6.4, 9.4].forEach(function(q){ strokeP(x, [[10, q + .8], [15, q + .8]], OL, .9); }); x.fillStyle = "#f4a890"; x.beginPath(); x.roundRect(3, 2.6, 8, 3, 1.4); x.fill(); x.fillStyle = OL; x.beginPath(); x.roundRect(4, 8, 8.6, 4.8, 2.2); x.fill(); x.fillStyle = "#ee8a7a"; x.beginPath(); x.roundRect(4.8, 8.7, 7, 3.3, 1.6); x.fill(); });
  // Barbell Barney: all chest, tiny legs
  SPR.barney = [0, 1, 2].map(function(f){ return paint(34, 36, function(x){ var c = f === 2 ? 24 : 20, a = f === 1 ? -9 : 0; [[12, 33], [22, 33]].forEach(function(q){ x.fillStyle = OL; x.fillRect(q[0] - 2.4, 26, 4.8, 8); x.fillStyle = "#b8444e"; x.fillRect(q[0] - 1.4, 26, 2.8, 7); ell(x, q[0], q[1] + .6, 4, 2.2, OL); ell(x, q[0], q[1] + .4, 3, 1.4, "#fff0d8"); });
    [-1, 1].forEach(function(d){ x.lineCap = "round"; [[OL, 7], ["#d8605e", 4.8]].forEach(function(q){ strokeP(x, f === 2 ? [[17 + d * 9, 20], [17 + d * 14, 27], [17 + d * 12, 32]] : [[17 + d * 8, 17], [17 + d * 13.6, 15 + a * .3], [17 + d * 12, 10 + a]], q[0], q[1]); }); });
    x.fillStyle = OL; blob(x, [[4, c - 6], [17, c - 9], [30, c - 6], [27, c + 6], [17, c + 9], [7, c + 6]]); x.fillStyle = "#cf5058"; blob(x, [[5.4, c - 5], [17, c - 7.6], [28.6, c - 5], [25.8, c + 5], [17, c + 7.6], [8.2, c + 5]]); x.fillStyle = "#3f6ac0"; blob(x, [[9, c + 2], [17, c + 1], [25, c + 2], [24, c + 5.6], [17, c + 7.6], [10, c + 5.6]]); ell(x, 12.6, c - 3, 3.6, 1.7, "#f29a88");
    var hy = c - 11; ell(x, 17, hy, 6.6, 6, OL); ell(x, 17, hy, 5.6, 5, "#ee8a7a"); if (f === 2){ cross(x, 14.8, hy, 1.4); cross(x, 19.4, hy, 1.4); } else { eye(x, 14.7, hy - .4, 1.7, -.4); eye(x, 19.3, hy - .4, 1.7, -.4); strokeP(x, [[12.6, hy - 2.8], [16, hy - 1.8]], OL, 1.2); strokeP(x, [[21.4, hy - 2.8], [18, hy - 1.8]], OL, 1.2); } x.fillStyle = "#4a2a20"; blob(x, [[12.4, hy + 3], [15, hy + 1.6], [17, hy + 2.6], [19, hy + 1.6], [21.6, hy + 3], [18.4, hy + 3.8], [17, hy + 3.2], [15.6, hy + 3.8]]); }); });
  SPR.plate = paint(17, 17, function(x){ ell(x, 8.5, 8.5, 8.2, 8.2, "#1c1a38"); ell(x, 8.5, 8.5, 7.2, 7.2, "#4a6ab0"); ell(x, 7.6, 7.4, 5, 4.6, "#7a9ae0"); ell(x, 8.5, 8.5, 5, 5, "#4a6ab0"); ell(x, 8.5, 8.5, 2.4, 2.4, "#1c1a38"); ell(x, 8.5, 8.5, 1.3, 1.3, "#c8d4ee"); [[8.5, 2.6], [8.5, 14.4], [2.6, 8.5], [14.4, 8.5]].forEach(function(q){ ell(x, q[0], q[1], .9, .9, "#c8d4ee"); }); });
  // Slap Jack: a great bony hand, fingers down; and flat on his back, palm up
  SPR.slap = [0, 1].map(function(f){ return paint(40, 34, function(x){ function long(a, b, c, d, w){ x.lineCap = "round"; [["#33263a", w + 1.7], ["#cbb08a", w], ["#f4e4c4", w * .56]].forEach(function(q){ strokeP(x, [[a, b], [c, d]], q[0], q[1]); }); }
    if (!f){ [[7, 20, 4, 31], [14, 22, 13, 32.4], [21, 22, 21, 32.6], [28, 21, 29, 32]].forEach(function(q){ var mx = (q[0] + q[2]) / 2, my = (q[1] + q[3]) / 2; long(q[0], q[1], mx, my, 4.6); long(mx, my, q[2], q[3] - 1.4, 4); }); long(31, 15, 36.6, 22, 4.6); long(36.6, 22, 36, 28, 3.8); x.fillStyle = "#33263a"; blob(x, [[5, 8], [12, 3], [24, 3], [33, 8], [33, 20], [24, 24.6], [12, 24.6], [4, 20]]); x.fillStyle = "#e2caa2"; blob(x, [[6.4, 9], [12.6, 4.4], [23.6, 4.4], [31.6, 9], [31.6, 19], [23.4, 23], [12.6, 23], [5.6, 19]]); ell(x, 14, 8, 6, 2.6, "#fbf0d8"); eye(x, 13.6, 13.4, 3.4, 0); eye(x, 23.4, 13.4, 3.4, 0); strokeP(x, [[9, 8.6], [16.4, 10.8]], "#33263a", 2); strokeP(x, [[28, 8.6], [20.6, 10.8]], "#33263a", 2); strokeP(x, [[14.6, 20], [18.6, 18.8], [22.4, 20]], "#33263a", 1.6); }
    else { [[8, 25, 4, 15], [14, 24, 12, 12], [21, 24, 22, 11.4], [28, 25, 31, 14]].forEach(function(q){ var mx = (q[0] + q[2]) / 2 - 1, my = (q[1] + q[3]) / 2; long(q[0], q[1], mx, my, 4.4); long(mx, my, q[2], q[3], 3.8); }); long(31, 28, 37, 24, 4.4); x.fillStyle = "#33263a"; blob(x, [[4, 25], [12, 21], [24, 21], [34, 25], [33, 32.6], [18, 34], [5, 32.6]]); x.fillStyle = "#e2caa2"; blob(x, [[5.6, 26], [12.4, 22.4], [23.6, 22.4], [32.4, 26], [31.6, 31.4], [18, 32.6], [6.4, 31.4]]); cross(x, 14, 27, 2); cross(x, 23.4, 27, 2); } }); });
}

/* --- the chart --- */
function drawArmChart(){
  var c = S.chart; if (!c) return; c.a = clamp((c.a || 0) + (c.on ? .06 : -.08), 0, 1); if (!c.a) return;
  var b = S.bark, u = b ? Math.min(1, b.t / Math.max(.1, b.d)) : 1, id = c.id, X = 48, WD = 288, Y = 8 - (1 - c.a) * 20, s = 108, tx = X + s + 10;
  function frac(w){ var t = ARMV[id].text; return Math.max(0, t.indexOf(w)) / t.length; }
  function txt(t, x, y, z, col, w){ g.font = (w || 700) + " " + z + "px Verdana, 'DejaVu Sans', sans-serif"; g.fillStyle = col; g.fillText(t, x, y); }
  function pic(n){ var im = MIMG.arm_hl; if (im) g.drawImage(im, n % 4 * 320, Math.floor(n / 4) * 320, 320, 320, X + 3, Y + 3, s, s); }
  function lines(t, col, a){ txt(t, tx, Y + 16, 9, col); a.forEach(function(q, n){ txt(q, tx, Y + 34 + n * 13, 7, "#d8ecf4", 600); }); }
  function cap(t){ g.textAlign = "center"; g.fillStyle = "#121f2a"; g.fillRect(X + 3, Y + s - 6, s, 9); txt(t, X + 3 + s / 2, Y + s + .6, 5.4, "#9ec8d8"); g.textAlign = "left"; }
  function limb(h, x, y, z){ g.save(); g.beginPath(); g.rect(X + 3, Y + 3, s, s); g.clip(); g.translate(x, y); g.scale(z, z); (h.limb === "roll" ? armRollBare : armElbowBare)(h); g.restore(); }
  g.save(); g.globalAlpha = c.a; g.fillStyle = "#2a1404"; g.fillRect(X - 2, Y - 2, WD + 4, 118); g.fillStyle = "#c99a30"; g.fillRect(X - 1, Y - 1, WD + 2, 116); g.fillStyle = "#1c2f3a"; g.fillRect(X + 1, Y + 1, WD - 2, 112); g.fillStyle = "#121f2a"; g.fillRect(X + 3, Y + 3, s, s); g.imageSmoothingEnabled = true; g.textAlign = "left";
  if (id === "bl_3"){ pic(0); cap("RIGHT UPPER ARM"); lines("THE UPPER ARM", "#ffe08a", ["Three muscles work the elbow."]); }
  else if (id === "bl_4"){ pic(1); cap("RIGHT ARM, FROM THE FRONT"); lines("Biceps brachii", "#ffb02a", ["At the front", "Two heads: long and short"].concat(u > frac("it bends") ? ["Bends the elbow"] : [])); }
  else if (id === "bl_5"){ pic(2); cap("BICEPS HIDDEN"); lines("Brachialis", "#3fe0cc", ["Under biceps, against the bone", "Bends the elbow, palm up or down"]); }
  else if (id === "bl_6"){ pic(3); cap("RIGHT ARM, FROM BEHIND"); lines("Triceps brachii", "#b99aff", ["At the back", "Three heads: long, lateral, medial"].concat(u > frac("it straightens") ? ["Straightens the elbow"] : [])); }
  else if (id === "bl_7" || id === "bl_8"){ var v = .5 - .5 * Math.cos(S.t * 1.7), up = Math.sin(S.t * 1.7) > 0; limb({ limb:"elbow", d:1, a:20 + 110 * v, pl:[], u:1 }, X + 34, Y + 84, .5); lines("OPPOSING PAIRS", "#ffe08a", []); [["Biceps and brachialis", "#ffb02a", up], ["Triceps", "#b99aff", !up]].forEach(function(q, n){ var y = Y + 24 + n * 34; g.fillStyle = q[2] ? "rgba(255,255,255,.14)" : "rgba(255,255,255,.04)"; g.fillRect(tx - 3, y, 170, 29); g.fillStyle = q[1]; g.fillRect(tx - 3, y, 3, 29); txt(q[0], tx + 5, y + 11, 7.6, q[1]); txt(q[2] ? (n ? "PULLS: the elbow straightens" : "PULL: the elbow bends") : (n ? "Lets go" : "Let go"), tx + 5, y + 23, 6.6, q[2] ? "#ffffff" : "#7f9aa6"); }); if (id === "bl_8") txt("Muscles pull. They never push.", tx, Y + 104, 6.8, "#d8ecf4", 600); }
  else if (id === "bf_3" || id === "bf_4"){ var n = armSlice(0), ly = Y + 3 + s * (.36 - .25 * n / 23); pic(5); g.fillStyle = "rgba(63,224,204,.35)"; g.fillRect(X + 26, ly - 1.6, 62, 3.2); g.fillStyle = "#9ff5ea"; g.fillRect(X + 26, ly - .4, 62, .8); cap("3D MODEL"); if (MIMG.arm_mri){ g.fillStyle = "#05080e"; g.fillRect(tx, Y + 3, 134, 109); g.drawImage(MIMG.arm_mri, n % 5 * 240, Math.floor(n / 5) * 240 + 22, 240, 195, tx, Y + 3, 134, 109); } g.fillStyle = "rgba(5,8,14,.75)"; g.fillRect(tx, Y + 102, 134, 10); txt("MRI, slice " + (n + 1) + " of 24", tx + 4, Y + 109.4, 6, "#9ff5ea"); for (var i = 0; i < 24; i++){ g.fillStyle = i === n ? "#3fe0cc" : "#33505e"; g.fillRect(tx + 142, Y + 108 - i * 4.4, 16, 3); } }
  else if (id === "bf_5" || id === "bf_6" || id === "bf_7"){ var a = id === "bf_6" ? 0 : 1, w0 = Math.min(1, u * 1.6), r = a ? ease(w0) : 1 - ease(w0); limb({ limb:"roll", d:1, a:r }, X + 11, Y + 62, .46); pic2(id === "bf_6"); cap(r > .5 ? "PALM UP: SUPINATED" : "PALM DOWN: PRONATED"); if (a) lines("Supinator", "#ffb02a", ["Wraps around the radius", "Turns the palm up"].concat(id === "bf_7" ? ["Hold a bowl of soup!"] : [])); else lines("The pronators", "#3fe0cc", ["Teres, near the elbow", "Quadratus, by the wrist", "Turn the palm down"]); }
  else { var ex = u > frac("the extensors"), fl = u > frac("the flexors"); pic(ex ? 7 : fl ? 6 : 5); cap(ex ? "FROM BEHIND" : "FROM THE FRONT"); lines("AT THE WRIST", "#ffe08a", (fl ? ["Flexors, at the front: bend it down"] : []).concat(ex ? ["Extensors, at the back: lift it up"] : [])); }
  function pic2(pro){ var m = FIM.am_sup, X2 = X + WD - 66, z = pro ? 70 : 62; g.fillStyle = "#121f2a"; g.fillRect(X2, Y + 3, 62, 108); if (pro){ var im = MIMG.arm_hl; if (im) g.drawImage(im, 60, 320, 170, 296, X2, Y + 3, 62, 108); } else if (m && m.b) g.drawImage(m.b, 2 * 300 + 60, 2 * 300, 172, 300, X2, Y + 3, 62, 108); }
  g.imageSmoothingEnabled = false; g.restore();
}
function armElbowBare(h){ armElbow(h, 0, 0, true); }
function armRollBare(h){ armBone(0, 190 + Math.round((1 - h.a) * 8) * 100, 240, 100, -20, -55); }
function markArm(){ return paint(16, 16, function(x){ ell(x, 8, 8, 7.8, 7.8, "#2a1436"); ell(x, 8, 8, 6.9, 6.9, "#ff9a5a"); x.lineCap = "round"; x.lineJoin = "round"; [["#4a1c2c", 5], ["#f4c4a0", 3.2]].forEach(function(q){ strokeP(x, [[3.6, 11], [10.4, 11.4], [10.6, 5.4]], q[0], q[1]); }); ell(x, 7.2, 9.4, 3, 2.4, "#4a1c2c"); ell(x, 7.2, 9.7, 2.3, 1.8, "#f4c4a0"); ell(x, 10.4, 4.6, 2.5, 2.2, "#4a1c2c"); ell(x, 10.4, 4.6, 1.7, 1.4, "#ffe0c4"); }); }

/* --- the questions --- */
// the six forearm images: name the muscle on the turning model, then find it on MRI and say what it does
var ARMQ = {
  brr:["3D model: right forearm.", "It runs down the thumb side of the forearm. Which muscle is glowing?", ["Brachioradialis", "Brachialis", "Biceps brachii", "Pronator teres"], { Brachialis:"under biceps in the upper arm, ending on the ulna", "Biceps brachii":"at the front of the upper arm", "Pronator teres":"shorter, and it slants across the front of the forearm" }, "Its name joins the arm (brachio) to the radius.", ["Brachioradialis starts low on the outside of the humerus and ends on the radius, by the styloid process."]],
  sup:["3D model: right forearm.", "It wraps round the top of the radius. Which muscle is glowing?", ["Supinator", "Pronator quadratus", "Anconeus", "Brachioradialis"], { "Pronator quadratus":"down by the wrist", Anconeus:"a small triangle behind the elbow", Brachioradialis:"long, down the thumb side of the forearm" }, "Its name says what it does to the palm.", ["Supinator runs from the outside of the elbow and the ulna, round the back of the radius."]],
  pt:["3D model: right forearm.", "It slants across the front, just below the elbow. Which muscle is glowing?", ["Pronator teres", "Supinator", "Pronator quadratus", "Brachioradialis"], { Supinator:"deeper, wrapped round the radius", "Pronator quadratus":"down by the wrist", Brachioradialis:"long, down the thumb side of the forearm" }, "Teres means round. The other pronator is square.", ["Pronator teres runs from the inside of the elbow to the middle of the radius."]],
  fdp:["3D model: right forearm.", "It’s deep in the forearm, and its four tendons go to the fingertips. Which muscle is glowing?", ["Flexor digitorum profundus", "Flexor carpi radialis", "Extensor digitorum", "Pronator teres"], { "Flexor carpi radialis":"it stops at the hand, and doesn’t reach the fingers", "Extensor digitorum":"on the back of the forearm", "Pronator teres":"short, near the elbow" }, "Profundus means deep. Digitorum is about the fingers.", ["Flexor digitorum profundus lies on the ulna. Its tendons run through the carpal tunnel to the last bone of each finger."]],
  anc:["3D model: right forearm, from behind.", "It’s a small triangle behind the elbow. Which muscle is glowing?", ["Anconeus", "Supinator", "Triceps brachii", "Brachialis"], { Supinator:"deeper, and wrapped round the radius", "Triceps brachii":"much bigger, on the back of the upper arm", Brachialis:"in front of the elbow" }, "Ancon is an old Greek word for elbow.", ["Anconeus runs from the lateral epicondyle to the olecranon and the ulna."]],
  pq:["3D model: right forearm.", "It’s flat and square, just above the wrist. Which muscle is glowing?", ["Pronator quadratus", "Pronator teres", "Supinator", "Quadratus femoris"], { "Pronator teres":"up near the elbow", Supinator:"up near the elbow, round the radius", "Quadratus femoris":"a square muscle too, but it’s at the hip" }, "Quadratus means square.", ["Pronator quadratus runs straight across from the ulna to the radius."]]
};
Object.keys(ARMQ).forEach(function(k){ var p = PUZZLES["ff_bf_" + k], a = ARMQ[k], f = "am_" + k; if (!p) return;
  p.steps = [{ kick:"3D MODEL · 1 OF 2", go:"Now on MRI", model:f, film:"ff_" + f, highlight:f, caption:a[0], prompt:a[1], options:a[2], answer:a[2][0], where:a[3], hint:a[4], explain:a[5] }, { kick:"MRI CHALLENGE · 2 OF 2" }]; });
var ARMBANK = [
  { prompt:"Which muscle straightens the elbow?", options:["Triceps brachii", "Biceps brachii", "Brachialis", "Brachioradialis"], answer:"Triceps brachii", explain:"The other three all bend it. Anconeus gives triceps a little help." },
  { prompt:"How many heads does biceps brachii have?", options:["2", "3", "1", "4"], answer:"2", explain:"Bi means two: a long head and a short head. Triceps has three." },
  { prompt:"Which muscle lies directly underneath biceps?", options:["Brachialis", "Triceps brachii", "Deltoid", "Anconeus"], answer:"Brachialis", explain:"Brachialis lies against the front of the humerus, with biceps on top of it." },
  { prompt:"Biceps bends the elbow. What else does it do?", options:["Turns the palm up", "Turns the palm down", "Straightens the elbow", "Bends the fingers"], answer:"Turns the palm up", explain:"Biceps is a strong supinator, most of all with the elbow bent. Think of turning a corkscrew." },
  { prompt:"Where does the biceps tendon end in the forearm?", options:["Radial tuberosity", "Olecranon", "Coronoid process", "Radial styloid process"], answer:"Radial tuberosity", explain:"It’s a bump on the radius just below the elbow, so biceps can turn the radius as well as lift it." },
  { prompt:"Where does triceps attach at the elbow?", options:["Olecranon of the ulna", "Radial head", "Medial epicondyle", "Radial tuberosity"], answer:"Olecranon of the ulna", explain:"The olecranon is the point of your elbow." },
  { prompt:"Where does brachialis end?", options:["Ulna", "Radius", "Scapula", "Scaphoid"], answer:"Ulna", explain:"It ends on the coronoid process and tuberosity of the ulna. The ulna doesn’t turn, so brachialis bends the elbow whichever way the palm faces." },
  { prompt:"What does supination mean?", options:["Turning the palm up", "Turning the palm down", "Bending the wrist", "Spreading the fingers"], answer:"Turning the palm up", explain:"Supinate: hold a bowl of soup. Pronation turns the palm down." },
  { prompt:"What happens to the forearm bones in pronation?", options:["The radius crosses over the ulna", "The ulna crosses over the radius", "They stay side by side", "They slide apart"], answer:"The radius crosses over the ulna", explain:"The ulna stays almost still. That’s why an AP forearm X-ray is taken with the palm up: the two bones lie side by side." },
  { prompt:"Which two muscles pronate the forearm?", options:["Pronator teres and pronator quadratus", "Supinator and biceps", "Triceps and anconeus", "Brachialis and deltoid"], answer:"Pronator teres and pronator quadratus", explain:"One is near the elbow, the other near the wrist." },
  { prompt:"When biceps pulls to bend the elbow, what does triceps do?", options:["Relaxes and lengthens", "Pushes", "Pulls just as hard", "Turns the palm"], answer:"Relaxes and lengthens", explain:"They’re an opposing pair. Muscles can only pull, so each movement needs a muscle on the other side to undo it." },
  { prompt:"Which bone is on the thumb side of the forearm?", options:["Radius", "Ulna", "Humerus", "Fibula"], answer:"Radius", explain:"With the palm up, the radius is on the outside and the ulna is on the inside." },
  { prompt:"Where do most of the wrist and finger flexors begin?", options:["Medial epicondyle", "Lateral epicondyle", "Olecranon", "Greater tubercle"], answer:"Medial epicondyle", explain:"It’s the common flexor origin, sore in golfer’s elbow. The extensors begin at the lateral epicondyle, sore in tennis elbow." },
  { prompt:"Which side of the forearm are the wrist extensors on?", options:["The back", "The front", "The ulnar side only", "Inside the bone"], answer:"The back", explain:"The extensors are at the back and lift the hand. The flexors are at the front and bend it down." },
  { prompt:"Which nerve supplies biceps and brachialis?", options:["Musculocutaneous nerve", "Ulnar nerve", "Axillary nerve", "Sciatic nerve"], answer:"Musculocutaneous nerve", explain:"It runs between the two muscles. Triceps is supplied by the radial nerve." },
  { prompt:"Which nerve runs behind the humerus, close to triceps?", options:["Radial nerve", "Median nerve", "Femoral nerve", "Musculocutaneous nerve"], answer:"Radial nerve", explain:"It winds round the back of the humeral shaft, so a mid-shaft fracture can injure it." },
  { prompt:"What does an MRI stack give you?", options:["Many slices, one after another", "One flat shadow picture", "Only the bones", "A sound recording"], answer:"Many slices, one after another", explain:"Scroll through them and you can follow a muscle from its belly to its tendon." },
  { prompt:"On a T1 MRI, how does fat look compared with muscle?", options:["Brighter", "Darker", "The same", "It can’t be seen"], answer:"Brighter", explain:"Fat is bright and muscle is a mid grey, so the fat between the muscles outlines each one." }
];
