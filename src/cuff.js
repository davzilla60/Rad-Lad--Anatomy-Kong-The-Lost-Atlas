/* ======================================================================
   MUSCLE MAYHEM 2-1: ROTATOR CUFF CHAOS
   Giant shoulder joints span the gaps. Pulling a muscle's handle turns the joint the way that muscle turns a real one, so knowing
   what each one does lines up the way across. All of them are LEFT shoulders, drawn the way a scan is read:
     front   seen from the front: supraspinatus pulls the top of the ball inward, and the arm swings up and out to the side
     above   an axial slice, front at the top: subscapularis (front) turns it inward, anticlockwise on screen; infraspinatus and teres
             minor (back) turn it outward, clockwise
     back    seen from behind: teres minor holds the ball in its socket; teres major only pulls on the shaft
   Lessons: SITS at the start, and why teres minor is in the cuff but teres major isn't.
   ====================================================================== */
var CUFFV = /*__CUFF_VOICE__*/null;                      // assets/audio/cuff_voice.json (cinematic/voice/cuff_gen.py)
var CM = {                                               // letter, name, colour, dark colour, what it does
  ss:{ l:"S", n:"SUPRASPINATUS", c:"#ffc21a", d:"#7a4e00", does:"helps raise the arm to the side" },
  is:{ l:"I", n:"INFRASPINATUS", c:"#3fe0cc", d:"#0b5a52", does:"turns the arm outward" },
  tm:{ l:"T", n:"TERES MINOR", c:"#ff7ab0", d:"#7a1f48", does:"turns the arm outward" },
  sc:{ l:"S", n:"SUBSCAPULARIS", c:"#b48cff", d:"#40207a", does:"turns the arm inward" },
  maj:{ l:"", n:"TERES MAJOR", c:"#a9b8c8", d:"#36424f", does:"pulls on the shaft of the humerus" },
  delt:{ l:"D", n:"DELTOID", c:"#ff9a4a", d:"#7a3400", does:"raises the arm to the side" },
  lat:{ l:"L", n:"LATISSIMUS DORSI", c:"#9fd86a", d:"#2f5a10", does:"pulls the arm down and in" }
};
var CORD = ["ss", "is", "tm", "sc"];
var CBONE = ["#4a2430", "#7a4c48", "#a87862", "#cb9f7e", "#e2c4a0", "#f2dfc0", "#fcf1da", "#fffbf0"];
var CDIM = ["#6a3a44", "#8f6258", "#b08672", "#c6a085", "#d6b698", "#e2c8ac", "#ecd8be", "#f4e4d0"];
function cuff(){ return LV.theme === "cuff"; }

/* --- the joints --- */
function cuffKit(k, N){
  function hub(cx, y, o){
    var h = lvEnt("hub", 0, 0, Object.assign({ cuff:true, x:cx, y:y, R:36, L:76, n:4, arms:[], a:0, from:0, to:0, u:1, dur:1, lim:null, view:"above", mk:{}, seat:1, tilt:0, spin:0 }, o));
    h.rib = lvEnt("rib", 0, 0, { x:cx - h.R - (h.arm ? -3 : 14), y:y - 10, w:h.R * 2 + (h.arm ? -6 : 28), hgt:h.R - 10, ball:h, off:h.seat < 1 });
    h.pl = h.arms.map(function(q){ return lvEnt("mover", 0, 0, { hub:h, ang:q, n:h.n, x:0, y:0, off:h.seat < 1 }); }); hubPlace(h);
    CORD.concat("maj", "delt").forEach(function(m){ h.mk[m] = 0; }); h.mt = Object.assign({}, h.mk); return h; }
  function top(){ return (N - k.h) * T; }
  // the arm hangs down in the gap; supraspinatus swings it up level. hold: seconds before it sinks again
  k.arm = function(o){ var x0 = k.gap(13), h = hub(x0 * T + 34, top() + 10, Object.assign({ view:"front", R:34, L:100, n:9, arms:[90], a:0, lim:[-90, 0], arm:true }, o)); h.pl[0].off = true; return h; };
  // pads round the ball, level with the ground at 0 and 180 degrees
  k.wheel = function(o){ var x0 = k.gap(o && o.gap || 13), g0 = (o && o.gap || 13) * T; return hub(x0 * T + g0 / 2, top() + 10, o || {}); };
  // the way on is higher: a pad waits level with the low ground, under the ball, and rides up to the far side
  k.lift = function(o){ var low = top(), x0 = k.gap(9); k.h += 5; return hub(x0 * T + 32, low - 70, Object.assign({ L:80, arms:[90], lim:[-90, 0] }, o)); };
  k.pull = function(x, h, m, d){ return k.on("lever", x, { hub2:h, hubs:[h], m:m, d:d, k:0 }); };
  k.pullPad = function(h, i, m, d, alt){ return lvEnt("lever", 0, 0, { hub2:h, hubs:[h], m:m, m0:m, alt:alt, d:d, k:0, pad:h.pl[i], x:h.pl[i].x + h.n * T / 2, y:h.pl[i].y }); };
  k.sign = function(x, t, s){ LV.signs.push({ x:x * T, y:top(), t:t, s:s }); };
  k.ring = function(h, a0, a1, n){ for (var i = 0; i < n; i++){ var t = (a0 + (a1 - a0) * i / (n - 1)) * Math.PI / 180; lvEnt("tok", 0, 0, { x:h.x + Math.cos(t) * h.L, y:h.y - 14 + Math.sin(t) * h.L }); } };
}
BUILD["2-1"] = function(k){
  var N = LV.rows, x, h; LV.signs = []; cuffKit(k, N);
  x = k.run(20, 3); k.tok(13, 17, N - 6); k.skel("cf_ss1");
  // one: raise the arm
  x = k.run(5, 5); k.arc(x, x + 4, N - 8); x = k.run(18, 7); k.on("cp", x + 1); k.zone("", "RAISE THE ARM", "Supraspinatus works from the top", x); k.sign(x + 6, "SEEN FROM THE FRONT", "Raise the arm to cross");
  h = k.arm(); k.on("lever", x + 14, { hub2:h, hubs:[h], m:"ss", d:-90, k:0 }); k.tok(k.c - 9, k.c - 3, N - 10); k.run(5); k.foe("knot", "cf_sc1");
  // springs and a swing between
  x = k.gap(13); k.fdisc(x + 2, N - 7, 2); k.fdisc(x + 6, N - 8, 2); k.fdisc(x + 10, N - 7, 2); k.arc(x + 2, x + 7, N - 13); k.arc(x + 6, x + 11, N - 13); x = k.run(9); k.on("cp", x + 1); k.on("crab", x + 6);
  // two: turn it outward
  x = k.run(22); k.zone("", "TURN IT OUTWARD", "Which muscles are at the back?", x); k.on("cp", x + 1); k.sign(x + 6, "AXIAL VIEW, FRONT AT THE TOP", "Turn the arm outward to line up the pads");
  h = k.wheel({ arms:[135, 315], lim:[-45, 45] }); k.on("lever", x + 14, { hub2:h, hubs:[h], m:"sc", d:-45, k:0 }); k.on("lever", x + 19, { hub2:h, hubs:[h], m:"is", d:45, k:0 }); k.run(5); k.skel("cf_is1");
  // over the top, with the first page up high
  x = k.run(6, 9); k.on("spiky", x + 4); x = k.run(9, 11); k.plat(x + 2, N - 14, 3); k.plat(x + 5, N - 17, 4); k.tok(x + 2, x + 4, N - 15); k.on("page", x + 7, { id:"p1", y:(N - 17) * T }); k.on("cp", k.run(7, 9) + 2);
  // the joint that never stops: right round in a circle
  k.zone("", "ROUND AND ROUND", "Swinging the arm in a circle is called circumduction", k.c - 3); h = k.wheel({ gap:15, L:92, n:4, arms:[0, 90, 180, 270], spin:20, view:"all" }); k.ring(h, 200, 340, 7);
  k.on("cp", k.run(4) + 1); k.foe("sling", "cf_ss2");
  // three: turn it inward, riding up out of the hollow
  x = k.run(5, 6); k.on("crab", x + 3); x = k.run(18, 3); k.zone("", "TURN IT INWARD", "Only one of the four is at the front", x); k.on("cp", x + 1); k.sign(x + 6, "AXIAL VIEW, FRONT AT THE TOP", "Ride the pad: turn the arm inward");
  h = k.lift(); k.pullPad(h, 0, "sc", -90); lvEnt("lever", x + 14, N - 4, { hub2:h, hubs:[h], m:"is", d:90, k:0 }); k.ring(h, 70, 10, 4);
  k.on("cp", k.run(5) + 2); k.skel("cf_sc2");
  // four: minor or major?
  x = k.gap(9); k.mover(x + 1, N - 8, 3, 3.4, 0, 4.6); k.arc(x, x + 8, N - 12); k.on("cp", k.run(4) + 2); k.skel("cf_tm1");
  x = k.run(26); LV.teres = (x + 4) * T; k.on("cp", x + 2); k.sign(x + 10, "SEEN FROM BEHIND", "Which teres holds the ball in its socket?");
  h = k.wheel({ view:"back", arms:[0, 180], seat:0, tilt:24 }); k.on("lever", x + 18, { hub2:h, hubs:[h], m:"maj", d:0, k:0 }); k.on("lever", x + 23, { hub2:h, hubs:[h], m:"tm", d:0, k:0 }); k.run(4); k.foe("major", "cf_tmaj");
  x = k.run(4); k.on("cp", x + 1); x = k.gap(16); k.slab(x + 1, N - 9, 2); k.fdisc(x + 5, N - 9, 2); k.plat(x + 7, N - 15, 4); k.on("page", x + 9, { id:"p2", y:(N - 15) * T }); k.slab(x + 9, N - 10, 2); k.fdisc(x + 13, N - 9, 2); k.arc(x + 5, x + 9, N - 13);
  k.on("cp", k.run(4) + 2); k.skel("cf_is2"); x = k.run(17); k.on("ribguard", x + 9); k.on("bonebat", x + 13, { y:(N - 8) * T - 126 });
  // all four together: a tired arm, then a ride right over the top
  x = k.run(22); k.zone("", "ALL FOUR TOGETHER", "The arm is tired now: it won’t stay up for long", x); k.on("cp", x + 1); k.sign(x + 6, "SEEN FROM THE FRONT", "Raise it, then run!");
  h = k.arm({ hold:5.5 }); k.on("lever", x + 14, { hub2:h, hubs:[h], m:"sc", d:0, no:"That one turns the arm inward. Try another!", k:0 }); k.on("lever", x + 19, { hub2:h, hubs:[h], m:"ss", d:-90, k:0 }); k.tok(k.c - 9, k.c - 3, N - 11);
  k.on("cp", k.run(5) + 2); k.foe("knot", "cf_tm2");
  x = k.run(18); k.zone("", "OVER THE TOP", "Turn it outward, twice", x); k.on("cp", x + 1); k.sign(x + 6, "AXIAL VIEW, FRONT AT THE TOP", "Two muscles turn it outward: use both");
  h = k.wheel({ gap:14, L:80, R:38, arms:[180], lim:[0, 180] }); k.on("lever", x + 15, { hub2:h, hubs:[h], m:"sc", d:-180, k:0 }); k.pullPad(h, 0, "is", 90, "tm"); k.ring(h, 195, 345, 9);
  k.on("cp", k.run(5) + 2); k.foe("sling", "cf_ss3");
  // the other muscles round the shoulder: name each one, then say where it attaches
  x = k.run(24); LV.girdle = (x + 5) * T; k.on("cp", x + 2); k.zone("", "THE BIG MOVERS", "Name the muscle, then find where it attaches", x + 3); k.sign(x + 13, "THE SHOULDER GIRDLE", "What’s it called? Where does it attach?"); k.tok(x + 17, x + 22, N - 7); k.foe("knot", "cg_delt");
  x = k.run(22); k.on("cp", x + 1); k.zone("", "RAISE THE ARM", "The cuff starts it. Which big muscle takes over?", x); k.sign(x + 6, "SEEN FROM THE FRONT", "Raise the arm to cross");
  h = k.arm({ big:"delt" }); k.on("lever", x + 14, { hub2:h, hubs:[h], m:"lat", d:0, no:"That one pulls the arm down and in. Try the other!", k:0 }); k.on("lever", x + 19, { hub2:h, hubs:[h], m:"delt", d:-90, k:0 }); k.tok(k.c - 9, k.c - 3, N - 10);
  k.on("cp", k.run(5) + 2); k.foe("sling", "cg_trap"); x = k.run(8, 7); k.on("spiky", x + 4); k.foe("flex", "cg_pmaj");
  x = k.gap(13); k.fdisc(x + 2, N - 7, 2); k.fdisc(x + 6, N - 9, 2); k.fdisc(x + 10, N - 7, 2); k.arc(x + 2, x + 7, N - 14); k.arc(x + 6, x + 11, N - 14); k.on("cp", k.run(5) + 2); k.foe("knot", "cg_pmin");
  x = k.run(9, 9); k.on("crab", x + 5); k.foe("sling", "cg_serr"); x = k.gap(9); k.mover(x + 1, N - 10, 3, 3.4, 0, 4.6); k.arc(x, x + 8, N - 14); k.on("cp", k.run(5, 7) + 2); k.foe("flex", "cg_lat"); k.run(4, 5);
};
function cuffHub(h, dt){
  if (h.spin) h.a = (h.a + h.spin * dt) % 360;
  if (h.u < 1){ h.u = Math.min(1, h.u + dt / h.dur); h.a = h.from + (h.to - h.from) * ease(h.u); if (Math.random() < dt * 26) puff(h.x + (Math.random() - .5) * h.R * 1.6, h.y + h.R * .7, "#f2dfc0");
    if (h.u === 1){ h.a = h.to; SFX.play("stomp"); S.quake = .16; for (var i = 0; i < 12; i++) puff(h.x + (Math.random() - .5) * h.R * 2, h.y + 8, "#f2dfc0"); h.held = 0; } }
  if (h.arm){ var up = h.u >= 1 && h.a === h.lim[0]; h.pl[0].off = !up;
    if (up && h.hold && S.mode === "play"){ h.held += dt; if (h.held > h.hold){ cuffTurn(h, 0, 1.2); h.mt.ss = 0; SFX.play("grind"); } } }
  if (h.going){ h.seat = Math.min(1, h.seat + dt / 1.1); if (h.seat === 1){ h.going = false; h.rib.off = false; h.pl.forEach(function(m){ m.off = false; }); SFX.play("stomp"); S.quake = .3; for (i = 0; i < 22; i++) spark(h.x - 20 + Math.random() * 40, h.y + (Math.random() - .5) * 50); } }
  if (h.wig > 0) h.wig = Math.max(0, h.wig - dt);
  for (var m in h.mk){ var t = h.spin ? .5 + .5 * Math.sin(S.t * 1.4 + CORD.indexOf(m) * 1.57) : h.mt[m]; h.mk[m] += clamp(t - h.mk[m], -dt / .9, dt / .9); }
}
function cuffTurn(h, to, sec){ h.from = h.a; h.to = to; h.u = 0; h.dur = sec || .55 + Math.abs(to - h.a) / 90; }
function pullTendon(){
  var e = nearLever(); if (!e || S.mode !== "play") return false; var h = e.hub2; if (h.u < 1 || h.going || h.wig > 0) return true;
  e.pt = 1; SFX.play("clack");
  if (e.m === "maj"){ h.wig = 1.1; h.mt.maj = 1; h.mt.tm = 0; SFX.play("grind"); bark("cx_major"); setTimeout(function(){ h.mt.maj = 0; }, 1300); return true; }
  if (h.view === "back"){ if (h.seat >= 1){ tipOnce("cseat", "HELD IN PLACE", "The ball is snug in its socket"); return true; } h.going = true; h.mt.tm = 1; SFX.play("grind"); bark("cx_minor"); return true; }
  if (e.no){ h.mt[e.m] = 1; setTimeout(function(){ h.mt[e.m] = 0; }, 900); banner(CM[e.m].n, e.no); S.bannerT = 2.8; SFX.play("wrong"); return true; }
  var to = clamp(h.a + e.d, h.lim[0], h.lim[1]);
  if (to === h.a){ if (h.arm){ h.held = 0; return true; } banner(CM[e.m].n, "It can’t turn any further that way"); S.bannerT = 2.2; SFX.play("clang"); return true; }
  for (var m in h.mt) h.mt[m] = 0; h.mt[e.m] = 1; cuffTurn(h, to); SFX.play("grind"); return true;
}
function cuffHint(){ var e = nearLever(); return e ? "Press " + actKeys("up") + " to pull " + CM[e.m].n.toLowerCase() : ""; }
function cuffStep(dt){                                          // called each step of play in 2-1
  LV.ents.forEach(function(e){ if (e.kind !== "lever") return; if (e.pt > 0) e.pt = Math.max(0, e.pt - dt / .8); if (e.pad){ e.x = e.pad.x + e.pad.n * T / 2; e.y = e.pad.y; e.m = e.alt && e.hub2.a >= 90 ? e.alt : e.m0; } });
  if (S.sitsT > 0 && !S.trick) S.sitsT -= dt;
  if (!CUFFV || S.trick || S.mode !== "play" || !P.ground) return;
  if (!LV.taught && P.x > 7 * T){ LV.taught = true; cuffTalk(["cl_1", "cl_2", "cl_3", "cl_4", "cl_5", "cl_6", "cl_7", "cl_8", "cl_9", "cl_10", "cl_11", "cl_12"], P.x + 46, -1, 2); }
  else if (!LV.minor && P.x > LV.teres && P.x < LV.teres + 14 * T){ LV.minor = true; cuffTalk(["ct_1", "ct_2", "ct_3", "ct_4", "ct_5", "ct_6", "ct_7", "ct_8"], P.x + 46, -1, 0); }
  else if (!LV.big && P.x > LV.girdle && P.x < LV.girdle + 12 * T){ LV.big = true; cuffTalk(["cg_1", "cg_2", "cg_3", "cg_4", "cg_5"], P.x + 46, -1, 99); }
  else if (!LV.ended && P.x > LV.hutX - 62){ LV.ended = true; cuffTalk(["ce_1", "ce_2", "ce_3", "ce_4", "ce_5"], P.x - 34, 1, 99); }
}
async function cuffTalk(lines, x, face, from){                  // Jasper drops in, in a swirl of gold dust, with his chart
  var k = S.trick = { t:0, skip:false }, go = function(){ return S.trick === k && !k.skip; };
  loadVO(); if (S.bark) barkEnd(); S.sitsT = 0; S.mode = "intro"; P.vx = 0; P.roll = 0; P.face = -face; KEY = {}; $("bSkip").textContent = "Skip ▸▸"; $("bSkip").hidden = false;
  $("edBar").style.visibility = "hidden"; jasPuff(x, P.y, face, true); await after(.8);
  for (var i = 0; i < lines.length && go(); i++){ S.chart = { id:lines[i], on:i >= from && i < lines.length - 1, a:S.chart ? S.chart.a : 0 }; await bark(lines[i]); }
  $("edBar").style.visibility = "";
  if (S.trick !== k) return;                                    // back to the menu part-way
  S.chart = null; S.trick = null; $("bSkip").hidden = true; jasPuff(0, 0, 0, false);
  if (S.mode === "intro") S.mode = "play";
}
function cuffNamed(q){ if (/^ff_cg/.test(q)){ bark(q.slice(3)); return; } var k = q.replace("ff_cf_", ""), m = k.replace(/\d/, ""); if (m === "tmaj") m = "maj"; LV.sits = LV.sits || {}; LV.sits[m] = true; S.sitsM = m; S.sitsT = 4.6; bark("ca_" + k.replace("1", "")); }

/* --- three creatures that carry an image --- */
DFOE.knot = { name:"Muscle Knot", tip:"It bounces at you. Run or roll underneath!", w:26, soft:true, end:"The Muscle Knot unwinds", step:knotStep, draw:knotDraw };
DFOE.sling = { name:"Tendon Twanger", tip:"Jump the low shots, roll under the high ones", w:24, bone:true, end:"The Tendon Twanger falls to bits", step:slingStep, draw:slingDraw };
DFOE.flex = { name:"Flexing Fred", tip:"Jump the shock waves he slams out", w:30, soft:true, end:"Flexing Fred deflates", step:flexStep, draw:flexDraw };
DFOE.major = { name:"Major Teres", tip:"He pulls you in! Jump his stick", w:28, soft:true, end:"Major Teres flops down", step:majorStep, draw:majorDraw };
function knotStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (dfoeHit(e.x, e.y, 18, 18)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 170){ e.st = "tell"; e.u = 0; SFX.play("rattle"); } }
  else if (e.st === "tell"){ if (dfoeHit(e.x, e.y, 20, 13)) hurt(e.x); if (e.u > .62){ e.st = "hop"; e.u = 0; e.from = e.x; e.to = clamp(P.x + P.face * 10, Math.max(L + 14, e.x - 78), Math.min(e.bar - 6, e.x + 78)); e.dir = e.to < e.x ? -1 : 1; SFX.play("jump"); } }
  else { var u = Math.min(1, e.u / .82); e.x = e.from + (e.to - e.from) * u; e.lift = Math.sin(u * Math.PI) * 56; if (dfoeHit(e.x, e.y - e.lift, 18, 18)) hurt(e.x);
    if (u === 1){ e.lift = 0; e.n++; SFX.play("stomp"); S.quake = .14; for (var i = 0; i < 10; i++) puff(e.x + (Math.random() - .5) * 26, e.y, "#f0a090"); if (e.n >= 3) dfoeDizzy(e, 4.2); else { e.st = "tell"; e.u = .22; } } }
}
function slingStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (dfoeHit(e.x, e.y, 14, 26)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 185){ e.st = "tell"; e.u = 0; e.hi = e.n % 2; SFX.play("rattle"); } }
  else if (e.st === "tell"){ e.k = Math.min(1, e.u / .7); if (dfoeHit(e.x, e.y, 14, 26)) hurt(e.x); if (e.u > .85){ e.st = "shot"; e.u = 0; e.k = 0; e.n++; e.bo = { x:e.x + e.dir * 12, y:e.y - (e.hi ? 22 : 7), a:0 }; SFX.play("boing"); } }
  else { if (dfoeHit(e.x, e.y, 14, 26)) hurt(e.x); e.k = -Math.sin(e.u * 40) * Math.exp(-e.u * 6); e.bo.x += e.dir * 156 * dt; e.bo.a += dt * 12 * e.dir; if (dfoeHit(e.bo.x, e.bo.y + 4, 8, 8)) hurt(e.bo.x);
    if (e.bo.x < L - 24 || e.bo.x > e.bar + 40 || e.u > 1.5){ e.bo = null; e.k = 0; if (e.n >= 3){ SFX.play("crumble"); dfoeDizzy(e, 4.2); } else { e.st = "idle"; e.cd = .35; } } }
}
function majorStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (dfoeHit(e.x, e.y, 18, 26)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 165){ e.st = "tug"; e.u = 0; SFX.play("grind"); } }
  else if (e.st === "tug"){ e.dir = dx < 0 ? -1 : 1; if (S.mode === "play" && Math.abs(dx) > 30 && P.x > L){ P.x -= e.dir * 52 * dt; if (solidAt(Math.floor(P.x / T), Math.floor((P.y - 6) / T))) P.x += e.dir * 52 * dt; } if (dfoeHit(e.x, e.y, 18, 26)) hurt(e.x); if (e.u > 1.25 || Math.abs(dx) < 34){ e.st = "wind"; e.u = 0; } }
  else if (e.st === "wind"){ if (e.u > .5){ e.st = "swipe"; e.u = 0; SFX.play("whoosh"); } }
  else { if (e.u < .22 && dfoeHit(e.x + e.dir * 22, e.y, 34, 11)) hurt(e.x); if (e.u > .55){ e.n++; if (e.n >= 3) dfoeDizzy(e, 4.4); else { e.st = "idle"; e.cd = .5; } } }
}
function flexStep(e, dt, here, dx, L){                          // flexes, slams both fists down and sends a wave each way
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (here && e.cd <= 0 && Math.abs(dx) < 175){ e.st = "tell"; e.u = 0; SFX.play("grind"); } }
  else if (e.st === "tell"){ if (e.u > .7){ e.st = "slam"; e.u = 0; e.n++; SFX.play("stomp"); SFX.play("clank"); S.quake = .22; e.wv = [{ x:e.x - 16, d:-1 }, { x:e.x + 16, d:1 }]; for (var i = 0; i < 12; i++) puff(e.x + (Math.random() - .5) * 44, e.y, "#f0c0a0"); } }
  else if (e.u > 1.25 && !e.wv.length){ if (e.n >= 3) dfoeDizzy(e, 4.4); else { e.st = "idle"; e.cd = .25; } }
  if (e.st !== "dizzy" && dfoeHit(e.x, e.y, 20, 28)) hurt(e.x);
  e.wv = (e.wv || []).filter(function(w){ w.x += w.d * 128 * dt; if (dfoeHit(w.x, e.y, 9, 11)) hurt(w.x); return w.x > L - 6 && w.x < e.bar + 30; });
}
function flexDraw(e, x, y, dz, flip, sw){
  shadow(x, y, 15); drawSpr(SPR.flex[dz ? 3 : e.st === "tell" ? 1 : e.st === "slam" && e.u < .5 ? 2 : 0], x + sw + (e.st === "tell" ? Math.sin(S.t * 50) * .7 : 0), y + .8, !flip);
  (e.wv || []).forEach(function(w){ var X = x + w.x - e.x, h = 11 + Math.sin(S.t * 30) * 1.5; [["#4a1c2c", 1.4], ["#ffd9a0", 0]].forEach(function(q){ g.fillStyle = q[0]; g.beginPath(); g.moveTo(X - 7 - q[1], y); g.quadraticCurveTo(X - w.d * 2, y - h * 1.7 - q[1], X + w.d * (6 + q[1]), y - h - q[1]); g.quadraticCurveTo(X + w.d * 2, y - h * .5, X + 7 + q[1], y); g.fill(); }); });
  return dz ? 34 : 48;
}
var COL_ = "#4a1c2c";
function buildCuffFoes(){
  function eye(x, X, Y, r, px){ ell(x, X, Y, r + .8, r + .9, COL_); ell(x, X, Y, r, r * 1.08, "#fff8ea"); ell(x, X + (px || 0), Y + .2, r * .46, r * .58, "#2a1020"); ell(x, X + (px || 0) - .4, Y - .4, .45, .5, "#fff"); }
  function cross(x, X, Y, r){ strokeP(x, [[X - r, Y - r], [X + r, Y + r]], COL_, 1.3); strokeP(x, [[X + r, Y - r], [X - r, Y + r]], COL_, 1.3); }
  // Muscle Knot: a ball of wound-up fibres with loose tendon ends. 0 waiting, 1 bunched up, 2 in the air, 3 unwound
  SPR.knot = [0, 1, 2, 3].map(function(f){ return paint(40, 34, function(x){ var cy = f === 1 ? 23 : f === 3 ? 25 : 19, rx = f === 1 ? 14.5 : f === 3 ? 15 : 12, ry = f === 1 ? 8.6 : f === 3 ? 7 : 12;
    [[-1, 1], [1, 1]].forEach(function(q){ var X = 20 + q[0] * rx * .8, w = f === 2 ? -7 : 5; [["#4a1c2c", 4.2], ["#f8e6d2", 2.6]].forEach(function(p){ x.strokeStyle = p[0]; x.lineWidth = p[1]; x.beginPath(); x.moveTo(X, cy + 2); x.quadraticCurveTo(X + q[0] * 5, cy + 2 + w, X + q[0] * 3.4, cy + (f === 2 ? 11 : 7)); x.stroke(); }); });
    ell(x, 20, cy, rx + 1, ry + 1, COL_); ell(x, 20, cy, rx, ry, "#c24a54"); x.save(); x.beginPath(); x.ellipse(20, cy, rx, ry, 0, 0, 7); x.clip();
    for (var i = 0; i < 6; i++){ x.strokeStyle = ["#e8786e", "#d8605e", "#f29a88", "#cf5058", "#ee8a7a", "#dc6a64"][i]; x.lineWidth = 3; x.beginPath(); x.ellipse(20 + (i % 2 ? 4 : -4), cy - ry + 3 + i * ry * .36, rx * 1.05, ry * .42, (i % 2 ? .5 : -.5), 0, 7); x.stroke(); }
    ell(x, 15, cy - ry * .55, rx * .3, ry * .16, "rgba(255,226,206,.75)"); x.restore();
    if (f === 3){ cross(x, 15, cy - 1, 2); cross(x, 25, cy - 1, 2); ell(x, 20, cy + 3.4, 2.4, 1.4, COL_); return; }
    eye(x, 15.6, cy - 1, 3.1, -.9); eye(x, 24, cy - 1, 3.1, -.9); strokeP(x, [[11.6, cy - 6.4], [18, cy - 3.6]], COL_, 1.9); strokeP(x, [[28, cy - 6.4], [21.6, cy - 3.6]], COL_, 1.9); strokeP(x, [[16, cy + 5.4], [19, cy + 4.2], [23.4, cy + 5.4]], COL_, 1.5); }); });
  // Tendon Twanger: a forked bone on two feet; the band is drawn live. 0 up, 1 collapsed
  SPR.sling = [0, 1].map(function(f){ return paint(36, 46, function(x){ x.lineCap = "round"; function b(p, w){ [[COL_, w + 1.8], ["#d9b792", w], ["#fbf0dc", w * .5]].forEach(function(q, i){ x.strokeStyle = q[0]; x.lineWidth = q[1]; x.beginPath(); p.forEach(function(z, n){ x[n ? "lineTo" : "moveTo"](z[0] - (i === 2 ? .7 : 0), z[1] - (i === 2 ? .7 : 0)); }); x.stroke(); }); }
    if (f){ b([[6, 42], [28, 40]], 4); b([[10, 36], [20, 41]], 3.4); ell(x, 26, 34, 6.6, 6, COL_); ell(x, 26, 34, 5.6, 5, "#f2dfc0"); cross(x, 24, 33.6, 1.4); cross(x, 28.4, 33.6, 1.4); return; }
    b([[18, 32], [13, 43]], 3); b([[18, 32], [23, 43]], 3); b([[18, 34], [18, 22]], 5); b([[18, 23], [9, 8]], 4); b([[18, 23], [27, 8]], 4); [[9, 7], [27, 7]].forEach(function(q){ ell(x, q[0], q[1], 4, 3.8, COL_); ell(x, q[0], q[1], 3, 2.8, "#fbf0dc"); }); ell(x, 18, 25, 7.4, 6.4, COL_); ell(x, 18, 25, 6.4, 5.4, "#f2dfc0"); eye(x, 15, 25, 1.9, -.6); eye(x, 21, 25, 1.9, -.6); strokeP(x, [[12, 21.6], [16.6, 23.2]], COL_, 1.5); strokeP(x, [[24, 21.6], [19.4, 23.2]], COL_, 1.5); }); });
  // Flexing Fred: a strongman made of one big muscle. 0 standing, 1 flexing, 2 fists down, 3 flat out
  SPR.flex = [0, 1, 2, 3].map(function(f){ return paint(56, 46, function(x){ x.lineCap = "round"; x.lineJoin = "round"; var dy = f === 3 ? 10 : f === 2 ? 5 : 0, sk = "#c9544f", hi = "#ee8a78";
    [[21, 1], [35, -1]].forEach(function(q){ strokeP(x, [[q[0], 34], [q[0] - q[1] * 2, 43]], COL_, 6.4); strokeP(x, [[q[0], 34], [q[0] - q[1] * 2, 42.4]], "#f8e6d2", 4.4); });
    var arm = { 0:[[12, 22], [6, 30], [9, 36]], 1:[[13, 19], [4, 17], [7, 7]], 2:[[13, 26], [6, 34], [6, 41]], 3:[[13, 32], [5, 38], [2, 42]] }[f];
    [1, -1].forEach(function(s){ var p = arm.map(function(q){ return [s > 0 ? q[0] : 56 - q[0], q[1] + (f === 1 ? 0 : dy * .4)]; }); strokeP(x, p, COL_, 8.6); strokeP(x, p, sk, 6.6); ell(x, (p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2 - (f === 1 ? 2 : 0), f === 1 ? 5.4 : 4, f === 1 ? 4.6 : 3.6, hi); ell(x, p[2][0], p[2][1], 4, 4, COL_); ell(x, p[2][0], p[2][1], 3, 3, "#f8e6d2"); });
    x.fillStyle = COL_; blob(x, [[12, 20 + dy], [28, 12 + dy], [44, 20 + dy], [38, 34 + dy * .4], [28, 39], [18, 34 + dy * .4]]); x.fillStyle = sk; blob(x, [[13.4, 20.6 + dy], [28, 13.4 + dy], [42.6, 20.6 + dy], [37, 33 + dy * .4], [28, 37.6], [19, 33 + dy * .4]]);
    ell(x, 21.6, 22 + dy, 6.2, 4.4, hi); ell(x, 34.4, 22 + dy, 6.2, 4.4, hi); strokeP(x, [[28, 18 + dy], [28, 36]], "#8a2f3c", 1.2); [28.5, 32.5].forEach(function(Y){ strokeP(x, [[22, Y + dy * .4], [34, Y + dy * .4]], "#8a2f3c", 1); });
    x.fillStyle = "#3a56a8"; x.fillRect(20, 34.4, 16, 3.4); ell(x, 28, 36, 2.6, 2.2, "#ffd24a");
    var hy = 9 + dy * 1.2; ell(x, 28, hy, 8, 7.6, COL_); ell(x, 28, hy, 7, 6.6, "#e07468"); x.fillStyle = "#ffd24a"; x.fillRect(21, hy - 4.6, 14, 2.6); if (f === 3){ cross(x, 25, hy + .6, 1.5); cross(x, 31, hy + .6, 1.5); } else { eye(x, 25, hy + .4, 1.9, -.5); eye(x, 31, hy + .4, 1.9, -.5); } strokeP(x, [[24, hy + 4.4], [28, hy + 3.4], [32, hy + 4.4]], "#3a1420", 2); }); });
  // Major Teres: a broad slate-grey muscle in an officer's cap. 0 standing, 1 pulling, 2 wound up, 3 swiping, 4 down
  SPR.major = [0, 1, 2, 3, 4].map(function(f){ return paint(52, 46, function(x){ x.lineCap = "round"; var dy = f === 4 ? 9 : 0;
    [[19, 1], [31, -1]].forEach(function(q){ strokeP(x, [[q[0], 34], [q[0] - q[1] * (f === 1 ? 3 : 0), 42]], COL_, 5); strokeP(x, [[q[0], 34], [q[0] - q[1] * (f === 1 ? 3 : 0), 41]], "#f8e6d2", 3); ell(x, q[0] - q[1] * (f === 1 ? 3 : 0) - 1, 43, 4.2, 2.2, "#2a2230"); });
    x.fillStyle = COL_; blob(x, [[9, 30 + dy], [11, 17 + dy], [25, 12 + dy], [39, 17 + dy], [41, 30 + dy], [34, 39], [16, 39]]); x.fillStyle = "#7d8fa2"; blob(x, [[10.4, 30 + dy], [12.4, 18 + dy], [25, 13.4 + dy], [37.6, 18 + dy], [39.6, 30 + dy], [33.4, 37.6], [16.6, 37.6]]);
    x.save(); x.beginPath(); x.rect(12, 16 + dy, 27, 22); x.clip(); for (var i = 0; i < 6; i++) strokeP(x, [[8 + i * 6, 40], [16 + i * 6, 14 + dy]], i % 2 ? "#a5b6c6" : "#64768a", 1.6); x.restore(); ell(x, 18, 20 + dy, 4, 1.8, "rgba(240,248,255,.55)");
    ell(x, 32, 32, 2.6, 2.6, "#7a5400"); ell(x, 32, 31.6, 2, 2, "#ffd24a");
    if (f === 4){ cross(x, 20, 26, 1.9); cross(x, 29, 26, 1.9); } else { eye(x, 19.6, 22.4, 2.4, -.7); eye(x, 28, 22.4, 2.4, -.7); strokeP(x, [[16, 18.6], [21.6, 19.8]], "#e8eef4", 1.7); strokeP(x, [[31.6, 18.6], [26, 19.8]], "#e8eef4", 1.7); }
    x.fillStyle = COL_; blob(x, [[13, 28.6 + dy * .4], [18, 26 + dy * .4], [24, 27.6 + dy * .4], [30, 26 + dy * .4], [35, 28.6 + dy * .4], [29, 31.4 + dy * .4], [24, 29.6 + dy * .4], [19, 31.4 + dy * .4]]); x.fillStyle = "#f2f6fa"; blob(x, [[14.4, 28.4 + dy * .4], [18, 27 + dy * .4], [24, 28.4 + dy * .4], [30, 27 + dy * .4], [33.6, 28.4 + dy * .4], [29, 30.4 + dy * .4], [24, 29 + dy * .4], [19, 30.4 + dy * .4]]);
    x.save(); x.translate(24.5, 13 + dy); if (f === 4) x.rotate(.35); poly(x, [[-14, -8], [12, -8], [10.6, 1.4], [-12, 1.4]], COL_); poly(x, [[-12.6, -7], [10.8, -7], [9.8, .4], [-11.2, .4]], "#3f7a54"); ell(x, -1, -7.4, 13.6, 3.6, COL_); ell(x, -1, -7.8, 12.6, 2.8, "#5a9a6c"); x.fillStyle = "#c93a4a"; x.fillRect(-12, -2.4, 22.4, 2.8); poly(x, [[-15.6, .4], [3, .4], [1, 3.4], [-14, 3.4]], "#1c1a28"); ell(x, -4, -3.8, 1.9, 1.9, "#ffd24a"); x.restore();
    var A = { 0:[[40, 27], [46, 33]], 1:[[39, 24], [46, 20]], 2:[[39, 22], [45, 13]], 3:[[11, 30], [4, 35]], 4:[[40, 34], [47, 40]] }[f]; strokeP(x, A, COL_, 5.4); strokeP(x, A, "#7d8fa2", 3.6); ell(x, A[1][0], A[1][1], 2.8, 2.8, COL_); ell(x, A[1][0], A[1][1], 2, 2, "#f8e6d2"); }); });
}
function knotDraw(e, x, y, dz, flip, sw){ shadow(x, y, 12 - (e.lift || 0) * .1); var tl = e.st === "tell"; drawSpr(SPR.knot[dz ? 3 : tl ? 1 : e.lift > 2 ? 2 : 0], x + sw + (tl ? Math.sin(S.t * 55) * .8 : 0), y - (e.lift || 0) + 1, !flip); return dz ? 22 : 34; }
function slingDraw(e, x, y, dz, flip, sw){
  shadow(x, y, 10); drawSpr(SPR.sling[dz ? 1 : 0], x + sw, y + .8, !flip); if (dz) return 26;
  var k = e.k || 0, hi = e.hi, bx = x - e.dir * 14 * k, by = y - 38 + (e.st === "tell" ? (hi ? 12 : 27) * k : 6); [["#4a1c2c", 3.2], [hi ? "#ffcf5a" : "#fff0dc", 1.9]].forEach(function(q){ strokeP(g, [[x - 9, y - 38], [bx, by], [x + 9, y - 38]], q[0], q[1]); });
  if (e.st === "tell"){ spinSpr(SPR.stone, bx, by, 0); }
  if (e.bo){ g.fillStyle = "rgba(60,20,40,.3)"; g.fillRect(snap(x + e.bo.x - e.x - 6), y - .6, 12, 1.2); spinSpr(SPR.stone, x + e.bo.x - e.x, e.bo.y - 2, e.bo.a); } return 44;
}
function majorDraw(e, x, y, dz, flip, sw){
  shadow(x, y, 15); var f = dz ? 4 : { idle:0, tug:1, wind:2, swipe:3 }[e.st] || 0;
  if (e.st === "tug"){ var px = x + P.x - e.x, py = P.y - 14, n = 7; g.strokeStyle = "rgba(200,214,228,.9)"; g.lineWidth = 1.6; g.beginPath(); g.moveTo(x + e.dir * 18, y - 24); for (var i = 1; i <= n; i++) g.lineTo(x + e.dir * 18 + (px - x - e.dir * 18) * i / n, y - 24 + (py - y + 24) * i / n + (i < n ? Math.sin(S.t * 26 + i * 2) * 2.4 : 0)); g.stroke(); }
  drawSpr(SPR.major[f], x + sw, y + .8, !flip);
  if (!dz){ var hx = x + (f === 3 ? e.dir * 20 : -e.dir * 20), hy = y - (f === 3 ? 10 : f === 2 ? 32 : f === 1 ? 25 : 12), a = f === 3 ? (e.dir > 0 ? .1 : Math.PI - .1) : f === 2 ? (e.dir > 0 ? -2.2 : -.94) : (e.dir > 0 ? -1.9 : -1.24); g.save(); g.translate(hx, hy); g.rotate(a); g.fillStyle = "#2a1a18"; g.fillRect(-2, -1.6, 23, 3.2); g.fillStyle = "#a8713e"; g.fillRect(-1.2, -.9, 21, 1.8); ell(g, 20, 0, 2.4, 2.4, "#ffd24a"); g.restore(); }
  if (e.st === "swipe" && e.u < .2){ g.strokeStyle = "rgba(255,255,255," + (.7 - e.u * 3) + ")"; g.lineWidth = 2; g.beginPath(); g.arc(x + e.dir * 10, y - 14, 30, e.dir > 0 ? -.7 : Math.PI - .4, e.dir > 0 ? .4 : Math.PI + .7); g.stroke(); } return dz ? 38 : 46;
}

/* --- the look of it --- */
function loadCuff(){
  if (MIMG.cuffGo) return MIMG.cuffGo; loadMuscles();
  MIMG.cuffGo = Promise.all(["turn", "hl", "big"].map(function(k){ var u = ASSETS["mus_cuff_" + k]; if (!u) return null; return fetchMedia(u).then(function(b){ return loadImg(URL.createObjectURL(new Blob([b], { type:"image/webp" }))); }).catch(function(){ return loadImg(u); }).then(function(i){ MIMG["cuff_" + k] = i; }, function(){}); }));
  return MIMG.cuffGo;
}
function cuffShapes(){                                          // the giant bones, once
  if (BG.cfCup) return; buildCuffFoes();
  function ball(r){ var s = r * 2 + 6; return sculpt(s, s, [{ r:r, b:4, f:function(c){ c.beginPath(); c.arc(s / 2, s / 2, r, 0, 7); c.fill(); }, add:function(a, b){ return -4 * Math.exp(-(Math.pow(a - s * .7, 2) + Math.pow(b - s * .66, 2)) / 30); } }], { pal:CBONE }); }
  BG.cfBall = {}; [34, 36, 38].forEach(function(r){ BG.cfBall[r] = ball(r); });
  // the shoulder blade side on: a shallow cup on a broad neck of bone
  BG.cfCup = sculpt(104, 150, [
    { r:20, b:4, f:function(c){ blob(c, [[0, 30], [22, 34], [48, 40], [64, 46], [70, 60], [70, 90], [64, 104], [48, 110], [24, 122], [0, 134]]); } },
    { r:10, b:3, f:function(c){ c.lineWidth = 17; c.beginPath(); c.arc(116, 75, 50, Math.PI * .8, Math.PI * 1.2); c.stroke(); } },
    { r:9, b:3, f:function(c){ blob(c, [[0, 14], [26, 8], [58, 4], [86, 8], [96, 16], [84, 22], [58, 18], [30, 24], [0, 32]]); } }], { pal:CDIM });
  BG.cfArm = sculpt(38, 152, [{ r:12, cyl:.35, up:true, b:4, f:function(c){ blob(c, [[19, -10], [33, 0], [31, 14], [27, 40], [26, 90], [29, 122], [37, 140], [34, 151], [19, 148], [4, 151], [1, 140], [9, 122], [12, 90], [11, 40], [7, 14], [5, 0]]); } }], { pal:CBONE });
  BG.cfStrut = sculpt(20, 64, [{ r:7, cyl:.3, up:true, b:3, f:function(c){ blob(c, [[10, -6], [17, 0], [14, 18], [13.4, 40], [18, 56], [17, 63], [10, 61], [3, 63], [2, 56], [6.6, 40], [6, 18], [3, 0]]); } }], { pal:CBONE });
}
function drawCuffBack(cam){
  g.fillStyle = "#f0a878"; g.fillRect(0, 0, W, H); var im = MIMG.bg, up = LV.rows * T - H - S.camY, i;
  if (im){ g.imageSmoothingEnabled = true; var w = im.width * (H + 40) / im.height; g.drawImage(im, snap(-(w - W) * clamp(S.cam / (LV.cols * T - W), 0, 1)), snap(-34 + up * .1), w, H + 40); }
  g.fillStyle = "rgba(250,200,160,.2)"; g.fillRect(0, 0, W, H);
  var big = MIMG.cuff_big; if (big){ g.imageSmoothingEnabled = true; var sp = 560, off = S.cam * .2; for (i = Math.floor(off / sp) - 1; i * sp < off + W; i++){ var x = i * sp - off + 210, f = ((i % 2) + 2) % 2, z = f ? 270 : 300; g.globalAlpha = .62; g.drawImage(big, f * 620, 0, 620, 620, snap(x), snap(-24 + up * .16), z, z); g.globalAlpha = 1; } }      // whole shoulders standing in the haze, back view and front view by turns
  g.fillStyle = lin(g, 0, 40, 0, H, [[0, "rgba(252,212,176,.1)"], [1, "rgba(252,206,168,.72)"]]); g.fillRect(0, 0, W, H);
  var span = 300, o2 = S.cam * .36; for (i = Math.floor(o2 / span) - 1; i * span < o2 + W + span; i++){ var hh = hash2(i, 9) % 1, X = i * span - o2 + 60 * hh, y0 = 210 + up * .3, p = (S.t / 5.2 + hh) % 1, k = p < .32 ? musEase(p / .32) : p < .42 ? 1 : 1 - musEase(Math.min(1, (p - .42) / .4)); g.globalAlpha = .85; drawBelly(g, X, y0, X + 58, y0 - 96 + 20 * hh, 36, k); drawBelly(g, X + 24, y0 + 4, X + 92, y0 - 80 + 20 * hh, 28, k * .8); [['#a8705e', 4.2], ['#f4dcc4', 3]].forEach(function(q){ g.strokeStyle = q[0]; g.lineWidth = q[1]; g.beginPath(); g.moveTo(X + 54, y0 - 94 + 20 * hh); g.bezierCurveTo(X + 96, y0 - 124, X + 160, y0 - 100, X + 200, y0 + 6); g.stroke(); }); g.globalAlpha = 1; }
  g.imageSmoothingEnabled = false; if (BG.muNear) tileBg(BG.muNear, .62, snap(up * .4)); var fy = H + up * .4; if (fy < H + 90 && up > 0){ g.fillStyle = "#c06a62"; g.fillRect(0, fy - 1, W, H); }
  g.fillStyle = lin(g, 0, H - 80, 0, H, [[0, "rgba(120,44,66,0)"], [1, "rgba(120,44,66,.35)"]]); g.fillRect(0, H - 80, W, 80);
}
// behind the ground: each socket, and the muscles that work the joint
function drawCuffFront(cam){ LV.ents.forEach(function(h){ if (h.kind === "hub" && h.x - cam > -210 && h.x - cam < W + 210) cuffSocket(h, h.x - cam); }); }
function cuffOff(h){ var q = 1 - musEase(h.seat), w = h.wig > 0 ? Math.sin(h.wig * 22) * h.wig * 5 : 0; return [(h.view === "back" ? -1 : 1) * 17 * q, 26 * q, h.tilt * q + w]; }
function badge(x, y, m, r){ var c = CM[m]; ell(g, x, y, (r || 6) + 1.2, (r || 6) + 1.2, "#4a1c2c"); ell(g, x, y, r || 6, r || 6, c.c); g.fillStyle = "#2a1020"; g.font = armlv() || qdlv() || catlv() ? "700 7.4px Verdana, 'DejaVu Sans', sans-serif" : "700 8px 'Pixelify Sans', sans-serif"; g.textAlign = "center"; g.fillText(c.l || "✕", x, y + 2.8); }
function cuffSocket(h, x){
  var y = h.y, R = h.R, d = h.view === "back" ? -1 : 1, o = cuffOff(h), bx = x + o[0], by = y + o[1], s = 1, i;
  g.save(); g.translate(x, y); if (d < 0) g.scale(-1, 1); g.imageSmoothingEnabled = false; g.drawImage(BG.cfCup, -R - 73, -75); g.restore();
  function pull(m, ax, ay, rim, w){                             // from the shoulder blade to a point on the ball that turns with it
    var k = h.mk[m], t = (rim + (h.arm ? (h.a + 90) * .28 : h.lim ? clamp(h.a, -45, 45) * .5 : 0)) * Math.PI / 180, ex = bx + d * Math.cos(t) * (R - 2), ey = by + Math.sin(t) * (R - 2), sx = x + d * ax, sy = y + ay;
    if (k > .05){ g.globalCompositeOperation = "lighter"; glow((sx + ex) / 2, (sy + ey) / 2, 34, "rgba(255,190,120,A)", .35 * k); g.globalCompositeOperation = "source-over"; }
    drawBelly(g, sx, sy, ex, ey, w, k); strokeP(g, [[ex - d * 7 * Math.cos(Math.atan2(ey - sy, (ex - sx) * d)), ey - 7 * Math.sin(Math.atan2(ey - sy, (ex - sx) * d))], [ex, ey]], CM[m].c, 4); badge(sx + (ex - sx) * .36, sy + (ey - sy) * .36, m); }
  if (h.big){                                                 // deltoid, from the edge of the shoulder blade to halfway down the arm
    var t0 = (h.pl[0].ang + h.a) * Math.PI / 180, k0 = h.mk.delt, ex0 = bx + Math.cos(t0) * 92 + Math.sin(t0) * 13, ey0 = by + Math.sin(t0) * 92 - Math.cos(t0) * 13; pull("ss", -112, -50, -78, 22); h.dl = [x - 8, y - 66, bx + Math.sin(t0) * (R + 13) + 4, by - Math.cos(t0) * (R + 13) * .9 - 4, ex0, ey0, k0]; }
  else if (h.view === "front") pull("ss", -112, -50, -78, 30);
  else { if (h.view === "above" || h.view === "all"){ pull("sc", -112, -46, -100, 30); pull("is", -114, 40, 112, 28); pull("tm", -92, 66, 80, 20); }
    else { pull("ss", -112, -50, -80, 26); pull("is", -114, 24, 126, 24); pull("tm", -92, 58, 84, 20); var k = h.mk.maj, mx = bx + d * 14, my = by + R + 40; strokeP(g, [[bx + d * 6, by + 20], [bx + d * 16, by + R + 80]], "#7a4c48", 17); strokeP(g, [[bx + d * 6, by + 20], [bx + d * 16, by + R + 80]], "#e2c4a0", 14.6); drawBelly(g, x - d * 86, y + 108, mx, my, 24, k); strokeP(g, [[mx - d * 6, my + 2], [mx, my]], CM.maj.c, 4); badge(x - d * 50, y + 98, "maj"); } }
}
function drawCuffHub(h, x){                                     // the ball, its arm or pads
  var o = cuffOff(h), y = h.y, bx = snap(x + o[0]), by = snap(y + o[1]), R = h.R, i;
  if (h.arm){ var t = h.pl[0].ang + h.a, warn = h.hold && h.a === h.lim[0] && h.u >= 1 && h.held > h.hold - 1.4 ? Math.sin(S.t * 50) * 1.2 : 0; g.save(); g.translate(bx, by + warn); g.rotate((t - 90) * Math.PI / 180); g.drawImage(BG.cfArm, -19, R - 9, 38, 152); g.restore();
    if (!h.pl[0].off) padSlab(g, snap(bx + R + 2), snap(h.pl[0].y + warn), h.n * T - 8); }
  else h.pl.forEach(function(m){ var a = (m.ang + h.a + o[2]) * Math.PI / 180, L = h.L - R + 2, px = bx + Math.cos(a) * h.L, py = by + Math.sin(a) * h.L; g.save(); g.translate(bx, by); g.rotate(a - Math.PI / 2); g.drawImage(BG.cfStrut, -10, R - 6, 20, L + 6); g.restore();
    var w = m.n * T; if (o[2]){ g.save(); g.translate(px, py); g.rotate(o[2] * Math.PI / 180); padSlab(g, -w / 2, -10, w); g.restore(); } else { g.fillStyle = "#4a2430"; g.fillRect(snap(px) - 13, snap(py) - 3, 26, 8); g.fillStyle = "#e2c4a0"; g.fillRect(snap(px) - 12, snap(py) - 2, 24, 6); padSlab(g, snap(px - w / 2), snap(py - 10), w); } ell(g, px, py + 2, 4.6, 4.6, "#4a2430"); ell(g, px, py + 2, 3.4, 3.4, "#fcf1da"); });
  var im = BG.cfBall[R], s = im.width; setPx(g, im, bx - s / 2, by - s / 2); g.save(); g.translate(bx, by); g.rotate((h.a + o[2]) * Math.PI / 180);
  for (i = 0; i < 3; i++){ g.strokeStyle = "rgba(122,76,72," + (.5 - i * .12) + ")"; g.lineWidth = 1.2; g.beginPath(); g.arc(0, 0, R - 5 - i * 5, .3 + i * .1, 1.5 - i * .12); g.stroke(); } ell(g, R * .55, -R * .2, 3.4, 3, "#a87862"); ell(g, R * .55 + .5, -R * .2 + .6, 2.2, 1.8, "#7a4c48"); g.restore();          // the marks show it turning
  if (h.dl){ var D = h.dl, w0 = 19 + D[6] * 9; g.lineCap = "round"; [["#6a2430", w0 + 2.4], ["#d9665e", w0], ["#ee9080", w0 * .5]].forEach(function(q){ g.strokeStyle = q[0]; g.lineWidth = q[1]; g.beginPath(); g.moveTo(D[0], D[1]); g.quadraticCurveTo(D[2], D[3], D[4], D[5]); g.stroke(); }); for (i = -1; i < 2; i++){ g.strokeStyle = "rgba(140,40,54,.5)"; g.lineWidth = 1; g.beginPath(); g.moveTo(D[0], D[1] + i * 4); g.quadraticCurveTo(D[2] + i * 5, D[3] + i * 3, D[4], D[5]); g.stroke(); } strokeP(g, [[D[4] - 2, D[5] - 2], [D[4] + 2, D[5] + 2]], CM.delt.c, 7); badge((D[0] + D[2]) / 2 + 2, (D[1] + D[3]) / 2, "delt"); }
  if (h.spin){ g.strokeStyle = "rgba(255,244,214,.8)"; g.lineWidth = 2; g.beginPath(); g.arc(bx, by, 15, -2.6, .9); g.stroke(); var q = .9; poly(g, [[bx + Math.cos(q) * 15 - 5, by + Math.sin(q) * 15 - 1], [bx + Math.cos(q) * 15 + 5, by + Math.sin(q) * 15 - 2], [bx + Math.cos(q) * 15 - 1.4, by + Math.sin(q) * 15 + 6]], "rgba(255,244,214,.9)"); }
  if (h.hold && h.a === h.lim[0] && h.u >= 1){ var f = clamp(1 - h.held / h.hold, 0, 1); g.strokeStyle = "rgba(74,28,44,.6)"; g.lineWidth = 5; g.beginPath(); g.arc(bx, by, 14, 0, 7); g.stroke(); g.strokeStyle = f < .3 ? "#ff6a5a" : "#ffcf3a"; g.lineWidth = 3; g.beginPath(); g.arc(bx, by, 14, -1.57, -1.57 + 6.283 * f); g.stroke(); }
}
function drawTendon(e, cam){                                    // a handle: a ring on a cord, in its muscle's colour
  var x = e.x - cam; if (x < -60 || x > W + 60) return; var y = e.y, c = CM[e.m], near = nearLever() === e, dn = e.pt > 0 ? Math.sin(Math.min(1, e.pt) * Math.PI) * 8 : 0, top = y - 50, ry = y - 27 + dn, w;
  if (e.pad){ g.fillStyle = "#4a2430"; g.fillRect(x + 11, top + 2, 5, 48); g.fillStyle = "#f2dfc0"; g.fillRect(x + 12, top + 3, 3, 47); } else bonePost(g, x + 13.5, top, y);
  g.fillStyle = "#4a2430"; g.fillRect(x - 5, top - 1, 21, 5); g.fillStyle = "#f2dfc0"; g.fillRect(x - 4, top, 19, 3); tendon(g, [[x, top + 3], [x, ry - 5]], 1.8);
  if (near || Math.sin(S.t * 3 + e.x) > -.2){ g.globalCompositeOperation = "lighter"; glow(x, ry, near ? 19 : 12, "rgba(255,240,190,A)", near ? .6 : .28); g.globalCompositeOperation = "source-over"; }
  g.lineWidth = 5; g.strokeStyle = "#4a1c2c"; g.beginPath(); g.arc(x, ry, 5.6, 0, 7); g.stroke(); g.lineWidth = 3; g.strokeStyle = c.c; g.beginPath(); g.arc(x, ry, 5.6, 0, 7); g.stroke();
  g.font = armlv() || qdlv() || catlv() ? "700 6.4px Verdana, 'DejaVu Sans', sans-serif" : "700 7.4px 'Pixelify Sans', sans-serif"; g.textAlign = "center"; w = g.measureText(c.n).width + 10; var lx = x + 4; g.fillStyle = "#4a1c2c"; g.fillRect(snap(lx - w / 2 - 1), top - 16, w + 2, 13); g.fillStyle = near ? "#fff8e4" : c.c; g.fillRect(snap(lx - w / 2), top - 15, w, 11); g.fillStyle = "#2a1020"; g.fillText(c.n, lx, top - 6.8);
}
function drawCuffEnt(e, cam){ var x = e.x - cam; if (e.kind === "lever") drawTendon(e, cam); else if (x > -230 && x < W + 230) drawCuffHub(e, x); }
function cuffArt(){
  cuffShapes(); musNear(); var c = mk(LV.cols * T * RS, LV.rows * T * RS), x = c.getContext("2d"), rnd = mulberry(2101), R = LV.rows, tx, ty, i, j; x.scale(RS, RS); x.lineCap = "round"; x.lineJoin = "round";
  function st(a, b){ return a < 0 || a >= LV.cols || b >= R || (b >= 0 && LV.g[b * LV.cols + a] === 1); }
  function top(a){ for (var b = R - 1; b >= 0; b--) if (!st(a, b)) return b + 1; return 0; }
  LV.pits.forEach(function(q){ x.fillStyle = lin(x, 0, (R - 6) * T, 0, R * T, [[0, "rgba(110,40,60,0)"], [1, "rgba(80,26,50,.9)"]]); x.fillRect(q[0] * T, (R - 6) * T, (q[1] - q[0]) * T, 6 * T); });
  x.save(); x.beginPath(); for (tx = 0; tx < LV.cols; tx++) for (ty = 0; ty < R; ty++) if (st(tx, ty)) x.rect(tx * T, ty * T, T, T); x.clip();
  for (tx = 0; tx < LV.cols; tx++){ var y0 = top(tx) * T; x.fillStyle = lin(x, 0, y0, 0, y0 + 130, [[0, "#f0c09a"], [.3, "#de9a7c"], [.7, "#b8655c"], [1, "#8a4450"]]); x.fillRect(tx * T, y0, T + .5, R * T - y0); }
  for (i = 0; i < 44; i++){ x.beginPath(); for (var wx = 0; wx <= LV.cols * T; wx += 5) x[wx ? "lineTo" : "moveTo"](wx, i * 9 + Math.sin(wx * .031 + i * 1.7) * 3.4 + Math.sin(wx * .083 + i) * 1.6); x.strokeStyle = i % 2 ? "rgba(255,232,205,.3)" : "rgba(130,52,60,.28)"; x.lineWidth = i % 3 ? 1.3 : 2.4; x.stroke(); }
  for (tx = 3; tx < LV.cols - 3; tx += 5 + Math.floor(rnd() * 6)){ var t0 = top(tx); if (t0 >= R - 2) continue; var yy = t0 * T + 26 + rnd() * 50, L = 34 + rnd() * 34; if (rnd() < .55) drawBelly(x, tx * T, yy, tx * T + L, yy + (rnd() - .5) * 26, 13 + rnd() * 8, rnd()); else { x.save(); x.translate(tx * T, yy); x.rotate(rnd() * 3); ell(x, 0, 0, 7, 5, "#7a4c48"); ell(x, 0, 0, 6, 4, "#e2c4a0"); ell(x, -1.4, -1, 3, 1.6, "#fcf1da"); x.restore(); } }        // muscle and bone showing in the cliffs
  x.restore();
  for (tx = 0; tx < LV.cols; tx++) for (ty = 0; ty < R; ty++){
    var X = tx * T, Y = ty * T, v = LV.g[ty * LV.cols + tx], gx;
    if (v === 1){
      if (!st(tx - 1, ty)){ x.fillStyle = "#6b3238"; x.fillRect(X, Y, 1, T); x.fillStyle = "rgba(255,240,220,.5)"; x.fillRect(X + 1, Y, 1.4, T); if (rnd() < .4) strokeP(x, [[X + 1, Y + 3], [X - 3 - rnd() * 3, Y + 10], [X - 1, Y + 16]], "#f3dcc4", 1); }
      if (!st(tx + 1, ty)){ x.fillStyle = "#6b3238"; x.fillRect(X + T - 1, Y, 1, T); x.fillStyle = "rgba(90,30,40,.3)"; x.fillRect(X + T - 3, Y, 2, T); if (rnd() < .4) strokeP(x, [[X + 15, Y + 3], [X + 19 + rnd() * 3, Y + 10], [X + 17, Y + 16]], "#f3dcc4", 1); }
      if (ty > 0 && !st(tx, ty - 1)){
        x.fillStyle = "#fbeedd"; x.fillRect(X, Y, T, 1.8); x.fillStyle = "#d8625c"; x.fillRect(X, Y + 1.8, T, 5); x.fillStyle = "#b8444e"; for (i = 0; i < T; i += 4) x.fillRect(X + i + .6, Y + 1.8, 1.3, 5); x.fillStyle = "rgba(255,190,170,.4)"; x.fillRect(X, Y + 3, T, .8); x.fillStyle = "#f3dcc4"; x.fillRect(X, Y + 6.8, T, 1.8); x.fillStyle = "rgba(90,30,40,.25)"; x.fillRect(X, Y + 8.6, T, 2);
        if (rnd() < .5) for (i = 0; i < 5; i++){ gx = X + 3 + rnd() * 10; strokeP(x, [[gx, Y + .6], [gx + (rnd() - .5) * 5, Y - 3 - rnd() * 6]], rnd() < .72 ? (rnd() < .5 ? "#3f9a8a" : "#78cbb8") : "#d04a58", 1); }
        if (rnd() < .08){ gx = X + 8; for (j = 0; j < 3; j++){ var hh = 9 + rnd() * 9, lx = gx + (j - 1) * 5; strokeP(x, [[gx, Y], [lx, Y - hh]], "#f2dcc6", 1); ell(x, lx, Y - hh - 1, 2.6, 2.6, "#2c8f86"); ell(x, lx - .4, Y - hh - 1.5, 1.8, 1.8, "#9ff5ea"); } }
        else if (rnd() < .05){ x.strokeStyle = "#7a4c48"; x.lineWidth = 4.6; x.beginPath(); x.arc(X + 8, Y + 1, 10, Math.PI, 0); x.stroke(); x.strokeStyle = "#f2dfc0"; x.lineWidth = 3; x.stroke(); }
      }
    } else if (v === 2){ padSlab(x, X, Y, T); if (LV.g[ty * LV.cols + tx - 1] !== 2) drawBelly(x, X + 5, Y - 44, X + 5, Y + 2, 9, .4); if (LV.g[ty * LV.cols + tx + 1] !== 2) drawBelly(x, X + 11, Y - 44, X + 11, Y + 2, 9, .4); }
  }
  LV.signs.forEach(function(s){ x.font = "700 7.6px 'Pixelify Sans', sans-serif"; var w = Math.max(x.measureText(s.t).width, x.measureText(s.s).width) + 16, X = s.x, Y = s.y - 74; x.textAlign = "center"; bonePost(x, X - w * .32, Y + 6, s.y); bonePost(x, X + w * .32, Y + 6, s.y); x.fillStyle = "#4a1c2c"; x.fillRect(X - w / 2 - 1.4, Y - 1.4, w + 2.8, 32.8); x.fillStyle = "#f8e6cc"; x.fillRect(X - w / 2, Y, w, 30); x.fillStyle = "#1d7a70"; x.fillRect(X - w / 2, Y, w, 13); x.fillStyle = "#e8fff8"; x.fillText(s.t, X, Y + 9.2); x.fillStyle = "#3a1c28"; x.fillText(s.s, X, Y + 23); });
  return c;
}
/* --- the chart --- */
function cuffFrac(id, w){ var t = CUFFV[id].text; return Math.max(0, t.indexOf(w)) / t.length; }
function drawCuffChart(){
  var c = S.chart; if (!c) return; c.a = clamp((c.a || 0) + (c.on ? .06 : -.08), 0, 1); if (!c.a) return;
  var b = S.bark, u = b ? Math.min(1, b.t / Math.max(.1, b.d)) : 1, id = c.id, ct = /^ct/.test(id), hl = -1, one = "", X = 48, WD = 288, Y = 8 - (1 - c.a) * 20, i, s = 108;
  g.save(); g.globalAlpha = c.a; g.fillStyle = "#2a1404"; g.fillRect(X - 2, Y - 2, WD + 4, 118); g.fillStyle = "#c99a30"; g.fillRect(X - 1, Y - 1, WD + 2, 116); g.fillStyle = "#1c2f3a"; g.fillRect(X + 1, Y + 1, WD - 2, 112);
  if (ct) hl = { ct_1:6, ct_2:6, ct_3:4, ct_4:5, ct_5:5, ct_6:u < cuffFrac("ct_6", "Major") ? 4 : 5, ct_7:6 }[id]; else { one = { cl_7:"ss", cl_8:"is", cl_9:"tm", cl_10:"sc" }[id] || ""; if (one) hl = CORD.indexOf(one); }
  g.imageSmoothingEnabled = true; g.fillStyle = "#121f2a"; g.fillRect(X + 3, Y + 3, s, s); var im = hl < 0 ? MIMG.cuff_turn : MIMG.cuff_hl;
  if (im){ if (hl < 0){ var f = Math.floor(S.t * 5) % 24; g.drawImage(im, f % 6 * 240, Math.floor(f / 6) * 240, 240, 240, X + 3, Y + 3, s, s); } else g.drawImage(im, hl % 4 * 320, Math.floor(hl / 4) * 320, 320, 320, X + 3, Y + 3, s, s); }
  g.imageSmoothingEnabled = false; g.textAlign = "center"; g.fillStyle = "#9ec8d8"; g.font = "700 5.4px Verdana, 'DejaVu Sans', sans-serif"; g.fillStyle = "#121f2a"; g.fillRect(X + 3, Y + s - 6, s, 9); g.fillStyle = "#9ec8d8"; g.fillText("RIGHT SHOULDER" + (hl < 0 ? "" : hl === 3 || hl === 5 ? ", FRONT VIEW" : ", BACK VIEW"), X + 3 + s / 2, Y + s + .6);
  var tx = X + s + 10; g.textAlign = "left"; function txt(t, x, y, z, col, w){ g.font = (w || 700) + " " + z + "px Verdana, 'DejaVu Sans', sans-serif"; g.fillStyle = col; g.fillText(t, x, y); }
  if (!ct){
    var show = id === "cl_3" || id === "cl_4" || id === "cl_5" ? 0 : id === "cl_6" ? 0 : id === "cl_7" ? 1 : id === "cl_8" ? 2 : id === "cl_9" ? 3 : 4, big = id === "cl_6" ? ["S.", " I.", " T.", " S. "].filter(function(w){ return u >= cuffFrac("cl_6", w) - .01; }).length : show;
    if (id === "cl_3" || id === "cl_4" || id === "cl_5"){ txt("THE ROTATOR CUFF", tx, Y + 16, 9, "#ffe08a"); ["Four muscles.", "Their tendons wrap round the ball", "and hold it in the shallow socket."].forEach(function(t, n){ if (id !== "cl_3" || n === 0) txt(t, tx, Y + 34 + n * 13, 7, "#d8ecf4", 600); }); }
    else { txt("It SITS on the shoulder", tx, Y + 14, 8.4, "#ffe08a");
      CORD.forEach(function(m, n){ var on = n < big || show === 4, y = Y + 21 + n * 22, cur = one === m, q = CM[m]; g.fillStyle = cur ? "rgba(255,255,255,.14)" : "rgba(255,255,255,.04)"; g.fillRect(tx - 3, y, 170, 20); g.fillStyle = on ? q.c : "#33505e"; g.fillRect(tx, y + 2, 16, 16); g.textAlign = "center"; txt(q.l, tx + 8, y + 14, 11.4, on ? "#1c1020" : "#567382"); g.textAlign = "left"; if (n < show || cur){ txt(q.n.charAt(0) + q.n.slice(1).toLowerCase(), tx + 21, y + 8.6, 7.6, "#ffffff"); txt(q.does, tx + 21, y + 17, 6.2, "#b8d4de", 600); } }); }
  } else {
    txt("Teres minor or teres major?", tx, Y + 14, 8.4, "#ffe08a"); var lv = +id.slice(3);
    [["tm", "Teres minor", ["To the greater tubercle, by the ball", "Blends with the joint capsule", "Turns the arm outward"], 3, "IN THE CUFF"], ["maj", "Teres major", ["To the shaft, lower down, at the front", "Misses the joint capsule", "Turns the arm inward"], 4, "NOT IN THE CUFF"]].forEach(function(q, n){ var y = Y + 20 + n * 46, k = CM[q[0]]; g.fillStyle = "rgba(255,255,255,.06)"; g.fillRect(tx - 3, y, 170, 43); g.fillStyle = k.c; g.fillRect(tx - 3, y, 3, 43); txt(q[1], tx + 4, y + 10, 8, k.c);
      if (lv >= q[3]){ txt(q[2][0], tx + 4, y + 20, 6.2, "#e4f2f8", 600); txt(q[2][1], tx + 4, y + 29, 6.2, "#e4f2f8", 600); if (lv > 6 || lv === 6 && u >= cuffFrac("ct_6", n ? "Major" : "Minor") - .02) txt(q[2][2], tx + 4, y + 38, 6.2, "#ffe08a", 700); g.textAlign = "right"; txt(q[4], tx + 163, y + 10, 5.8, n ? "#ff9a8a" : "#9cf0a8"); g.textAlign = "left"; } });
  }
  g.restore();
}
function drawSits(){                                            // SITS along the top: a letter fills in when its muscle is named, and the row grows for a moment
  if (S.chart || S.trick || S.mode !== "play" || !LV.taught || LV.girdle && P.x > LV.girdle && !(S.sitsT > 0)) return;
  var t = S.sitsT > 0 ? S.sitsT : 0, k = REDUCED ? (t ? 1 : 0) : ease(clamp(Math.min(t * 3, (4.6 - t) * 5), 0, 1)), z = 14 + 8 * k, gp = 3, X = W / 2 - (z * 4 + gp * 3) / 2, Y = 5 + 7 * k; g.save(); g.textAlign = "center";
  CORD.forEach(function(m, n){ var on = LV.sits && LV.sits[m], q = CM[m], now = t > 0 && m === S.sitsM, r = now ? k : 0, x = X + n * (z + gp); g.fillStyle = "#2a1020"; g.fillRect(x - r - 1, Y - r - 1, z + 2 + r * 2, z + 2 + r * 2); g.fillStyle = on ? q.c : "#6b4a55"; g.fillRect(x - r, Y - r, z + r * 2, z + r * 2); g.fillStyle = on ? "#2a1020" : "#c0a0aa"; g.font = "700 " + (z * .68) + "px 'Pixelify Sans', sans-serif"; g.fillText(q.l, x + z / 2, Y + z * .745); });
  if (t > 0){ var s = CM[S.sitsM].n + (S.sitsM === "maj" ? ": not in the cuff" : ""), w; g.globalAlpha = k; g.font = "700 7.4px 'Pixelify Sans', sans-serif"; w = g.measureText(s).width + 12; g.fillStyle = "#2a1020"; g.fillRect(W / 2 - w / 2, Y + z + 5, w, 12); g.fillStyle = CM[S.sitsM].c; g.fillText(s, W / 2, Y + z + 13.6); }
  g.restore();
}
// where the six big movers attach: the second half of each one's question
var CATT = {
  cg_delt:["The deltoid narrows down to one point on the arm. What is the glowing spot called?", ["Deltoid tuberosity", "Greater tubercle", "Medial epicondyle", "Coracoid process"], { "Greater tubercle":"higher up, beside the ball", "Medial epicondyle":"down at the elbow", "Coracoid process":"on the scapula" }, "It’s named after the muscle.", ["The deltoid tuberosity is a rough patch about halfway down the outside of the humeral shaft.", "At the top, the deltoid comes from the clavicle, the acromion and the spine of the scapula."]],
  cg_trap:["Seen from behind. Where on the shoulder does trapezius attach?", ["Clavicle, acromion and spine of scapula", "Greater tubercle of the humerus", "Inferior angle of the scapula", "Coracoid process"], { "Greater tubercle of the humerus":"where three of the rotator cuff tendons go", "Inferior angle of the scapula":"the bottom tip of the scapula", "Coracoid process":"at the front, where pectoralis minor goes" }, "Follow the glowing line along the top of the shoulder.", ["Trapezius ends on the lateral third of the clavicle, the acromion and the spine of the scapula.", "It starts from the back of the skull and the midline, all the way down to T12."]],
  cg_pmaj:["Seen from the front. Where on the humerus does pectoralis major attach?", ["Lateral lip of the intertubercular groove", "Lesser tubercle", "Deltoid tuberosity", "Lateral epicondyle"], { "Lesser tubercle":"where subscapularis goes, just inside the groove", "Deltoid tuberosity":"further down, on the outside of the shaft", "Lateral epicondyle":"down at the elbow" }, "The biceps tendon runs in the groove. This is the groove’s outer edge.", ["Pectoralis major crosses in front of the groove to its lateral (outer) lip.", "It comes from the clavicle, the sternum and the upper costal cartilages."]],
  cg_pmin:["Seen from the front. Pectoralis minor hooks onto this point of the scapula. Which one?", ["Coracoid process", "Acromion", "Glenoid", "Inferior angle"], { Acromion:"the roof of the shoulder, further out and further back", Glenoid:"the socket for the ball", "Inferior angle":"the bottom tip of the scapula" }, "It sticks out forwards, like a bent finger.", ["Pectoralis minor runs from ribs 3 to 5 up to the coracoid process.", "Coracobrachialis and the short head of biceps attach to the coracoid process too."]],
  cg_serr:["Seen from behind. Which edge of the scapula does serratus anterior attach to?", ["Medial border", "Lateral border", "Spine of the scapula", "Glenoid"], { "Lateral border":"the edge nearest the armpit, home of the teres muscles", "Spine of the scapula":"the ridge across the back", Glenoid:"the socket for the ball" }, "It’s the edge nearest the backbone.", ["Serratus anterior runs from the upper eight or nine ribs, in front of the scapula, to its medial border.", "It holds the scapula flat against the ribs. When it’s weak, the scapula sticks out: a “winged” scapula."]],
  cg_lat:["Seen from the front. Where on the humerus does latissimus dorsi end?", ["Floor of the intertubercular groove", "Greater tubercle", "Deltoid tuberosity", "Olecranon fossa"], { "Greater tubercle":"higher up, where three of the cuff tendons go", "Deltoid tuberosity":"further down, on the outside of the shaft", "Olecranon fossa":"at the back of the elbow" }, "It slips in between pectoralis major and teres major.", ["Pectoralis major takes the lateral lip, teres major the medial lip and latissimus dorsi the floor between them.", "Some people remember it as “a lady between two majors”."]]
};
Object.keys(CATT).forEach(function(k){ var p = PUZZLES["ff_" + k], a = CATT[k], f = "at_" + k.slice(3); if (!p) return;
  p.steps = [{ kick:"MRI CHALLENGE · 1 OF 2", go:"Where does it attach?" }, { kick:"ATTACHMENT · 2 OF 2", film:"ff_" + f, highlight:f, caption:"3D model: right shoulder.", prompt:a[0], options:a[1], answer:a[1][0], where:a[2], hint:a[3], explain:a[4], go:p.go }]; });
function markCuff(){ return paint(16, 16, function(x){ ell(x, 8, 8, 7.8, 7.8, "#4a1c2c"); [["#ffc21a", -2.36], ["#3fe0cc", -.79], ["#ff7ab0", .79], ["#b48cff", 2.36]].forEach(function(q){ x.beginPath(); x.moveTo(8, 8); x.arc(8, 8, 7, q[1], q[1] + 1.571); x.closePath(); x.fillStyle = q[0]; x.fill(); }); ell(x, 8, 8, 4.6, 4.6, "#4a1c2c"); ell(x, 8, 8, 3.8, 3.8, "#f2dfc0"); ell(x, 7, 6.8, 1.6, 1.2, "#fffbf0"); }); }
// questions the other enemies ask in here
var CBANK = [
  { prompt:"What does SITS stand for?", options:["Supraspinatus, infraspinatus, teres minor, subscapularis", "Supraspinatus, infraspinatus, trapezius, subscapularis", "Subscapularis, infraspinatus, teres major, supraspinatus", "Sternum, ilium, tibia, scapula"], answer:"Supraspinatus, infraspinatus, teres minor, subscapularis", explain:"The rotator cuff SITS on the shoulder. The T is teres minor, not teres major or trapezius." },
  { prompt:"How many muscles make up the rotator cuff?", options:["4", "3", "2", "6"], answer:"4", explain:"Supraspinatus, infraspinatus, teres minor and subscapularis." },
  { prompt:"Which rotator cuff muscle is at the front of the scapula?", options:["Subscapularis", "Supraspinatus", "Infraspinatus", "Teres minor"], answer:"Subscapularis", explain:"It lies in the subscapular fossa, between the scapula and the ribs. The other three are at the top or the back." },
  { prompt:"Which rotator cuff muscle turns the arm inward?", options:["Subscapularis", "Infraspinatus", "Teres minor", "Supraspinatus"], answer:"Subscapularis", explain:"It pulls on the front of the humerus, so the arm rotates inward (medial rotation)." },
  { prompt:"Which two rotator cuff muscles turn the arm outward?", options:["Infraspinatus and teres minor", "Subscapularis and teres minor", "Supraspinatus and subscapularis", "Teres major and teres minor"], answer:"Infraspinatus and teres minor", explain:"Both pull on the back of the greater tubercle, so the arm rotates outward (lateral rotation)." },
  { prompt:"Which rotator cuff muscle sits above the spine of the scapula?", options:["Supraspinatus", "Infraspinatus", "Subscapularis", "Teres minor"], answer:"Supraspinatus", explain:"Supra means above, and spinatus is about the spine of the scapula." },
  { prompt:"What does infraspinatus mean?", options:["Below the spine of the scapula", "Above the spine of the scapula", "Under the scapula", "Beside the backbone"], answer:"Below the spine of the scapula", explain:"Infra means below. It fills the hollow on the back of the scapula, under its spine." },
  { prompt:"Where does teres minor attach on the humerus?", options:["Greater tubercle", "Lesser tubercle", "The shaft, at the front", "Medial epicondyle"], answer:"Greater tubercle", explain:"Supraspinatus and infraspinatus attach there too. Subscapularis goes to the lesser tubercle." },
  { prompt:"Why isn’t teres major part of the rotator cuff?", options:["Its tendon doesn’t blend with the joint capsule", "It’s too big", "It isn’t attached to the scapula", "It’s in the leg"], answer:"Its tendon doesn’t blend with the joint capsule", explain:"It attaches lower down, on the front of the humeral shaft, so it moves the arm but doesn’t hold the ball in the socket." },
  { prompt:"Which way does teres major turn the arm?", options:["Inward", "Outward", "It doesn’t turn it", "Upward"], answer:"Inward", explain:"Teres major turns the arm inward and pulls it towards the body. Teres minor turns it outward." },
  { prompt:"What is the rotator cuff’s main job?", options:["Holding the ball in the socket", "Bending the elbow", "Shrugging the shoulders", "Turning the head"], answer:"Holding the ball in the socket", explain:"The socket is shallow. The four tendons keep the head of the humerus centred in it as the arm moves." },
  { prompt:"Which rotator cuff muscle attaches to the lesser tubercle?", options:["Subscapularis", "Supraspinatus", "Infraspinatus", "Teres minor"], answer:"Subscapularis", explain:"The lesser tubercle is at the front of the humerus. The other three attach to the greater tubercle." },
  { prompt:"Which rotator cuff tendon is torn most often?", options:["Supraspinatus", "Teres minor", "Subscapularis", "Infraspinatus"], answer:"Supraspinatus", explain:"It passes through the narrow space under the acromion. MRI and ultrasound both show tears in it." },
  { prompt:"Where does the long head of biceps attach at the top?", options:["Supraglenoid tubercle", "Coracoid process", "Acromion", "Greater tubercle"], answer:"Supraglenoid tubercle", explain:"It’s just above the socket. The short head goes to the coracoid process." },
  { prompt:"Where does the long head of triceps attach at the top?", options:["Infraglenoid tubercle", "Supraglenoid tubercle", "Coracoid process", "Deltoid tuberosity"], answer:"Infraglenoid tubercle", explain:"It’s just below the socket. The long head of biceps is just above it." },
  { prompt:"Which tendon runs in the intertubercular groove?", options:["Long head of biceps", "Supraspinatus", "Deltoid", "Triceps"], answer:"Long head of biceps", explain:"The groove runs between the greater and lesser tubercles, so it’s also called the bicipital groove." },
  { prompt:"Which muscles join the medial border of the scapula to the backbone?", options:["Rhomboids", "Pectorals", "Obliques", "Deltoids"], answer:"Rhomboids", explain:"Rhomboid major and minor pull the scapula back towards the midline." },
  { prompt:"Which scan shows the rotator cuff muscles best?", options:["MRI", "X-ray", "Bone scan", "DEXA"], answer:"MRI", explain:"MRI shows soft tissues such as muscle and tendon in detail. An X-ray mainly shows the bones." }
];
