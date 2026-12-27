/* ======================================================================
   FOSSIL FALLS 1-10 "FORAMEN FORTRESS": the base of the giant's skull, and the ways through it
   Five stretches, each a passage of three images and then a hall. The back wall of a hall is a real view of the skull base, with
   every opening where it belongs: from below, from inside, from below again, from inside again, then the orbit. The one that is asked
   for leads on. Any other goes round in a loop, back to the door of the hall, and leaves its name behind.
   New here:
     k.sec, k.hall    a stretch with its own walls (LV.secs; the camera stays inside it), and its hall (HALL)
     openings         LV.opens; up on the way in: foraEnter, foraTick, drawWarp
     models           nine of the questions show a bone turning, with the opening ringed; a right answer runs the nerve or artery through it
                      (assets/foramen, made by tools/fossil/foramen/)
     sentry, golem, gbat   three image carriers
   ====================================================================== */
var FORD = /*__FORAMEN__*/null, FIM = {}, FIMGO = false;
var FROCK = ["#1a1430", "#332948", "#4c3f60", "#695874", "#8b7788", "#b09b9c", "#d3c2b2", "#f4e8d0"],
    FMARR = ["#251c3a", "#2f2546", "#3b3054", "#4a3d62", "#5c4d70", "#75637f", "#957f90", "#bba7a6"],
    FMOSS = ["#a4f4d6", "#54ccac", "#2e9288", "#205f66"],
    FDEEP = ["#120e26", "#1a1534", "#231d44", "#2d2654", "#393064", "#473c74", "#584b86", "#6d5f9c"];
function fora(){ return LV.theme === "foramen"; }

// what goes through each opening, as the player reads it on coming out
var OPENING = {
  magnum:["Foramen magnum", "The brainstem becomes the spinal cord here"], jugular:["Jugular foramen", "CN IX, X and XI, and the start of the internal jugular vein"],
  carotid:["Carotid canal", "The internal carotid artery goes up through it"], ovale:["Foramen ovale", "The mandibular nerve (V3) comes down through it"],
  condylar:["Condylar canal", "Only an emissary vein, and not everyone has one"], hypoglossal:["Hypoglossal canal", "CN XII, the nerve that moves the tongue"],
  iam:["Internal acoustic meatus", "CN VII and VIII go into the temporal bone here"], rotundum:["Foramen rotundum", "The maxillary nerve (V2) goes forward through it"],
  optic:["Optic canal", "The optic nerve (CN II) and the ophthalmic artery"], sof:["Superior orbital fissure", "CN III, IV, VI and V1 reach the orbit through it"],
  iof:["Inferior orbital fissure", "The infraorbital nerve and vessels run along it"], infraorbital:["Infraorbital foramen", "The infraorbital nerve comes out onto the cheek"]
};
// each hall: its picture, the openings in it [x, y, reach], and the ledges [x, y of the top, tiles], all in picture pixels. two: the same again on the other side
var HALL = {
  out:{ img:"fow_out", two:true, at:{ jugular:[108, 155, 22], carotid:[122, 126, 20], ovale:[152, 35, 22], condylar:[154, 252, 20] }, one:{ magnum:[268, 242, 100] },
    ledge:[[170, 310, 2], [130, 270, 3], [64, 232, 3], [26, 196, 2], [76, 172, 3], [128, 140, 3], [188, 106, 2], [206, 76, 2], [132, 52, 3]], mid:[[220, 348, 6], [250, 48, 2]] },
  inn:{ img:"fow_in", two:true, at:{ hypoglossal:[214, 264, 20], jugular:[150, 246, 22], iam:[160, 196, 20], ovale:[176, 128, 22], rotundum:[198, 61, 18], optic:[231, 28, 18] }, one:{ magnum:[272, 316, 74] },
    ledge:[[92, 344, 3], [146, 310, 2], [194, 278, 2], [126, 260, 3], [78, 232, 2], [138, 210, 3], [92, 176, 2], [156, 144, 3], [212, 112, 2], [174, 78, 3], [220, 46, 2]], mid:[] },
  orb:{ img:"fow_orb", at:{}, one:{ optic:[326, 84, 18], sof:[284, 98, 20], iof:[214, 274, 24], infraorbital:[318, 367, 20] },
    ledge:[], mid:[[116, 346, 3], [170, 316, 2], [204, 290, 3], [268, 254, 2], [322, 220, 3], [276, 184, 2], [216, 152, 2], [252, 116, 3], [312, 98, 2], [384, 188, 3], [432, 150, 2], [464, 112, 3]] }
};
var FNERVE = { transverse:"Red: the vertebral arteries.", mental:"Yellow: the mental nerve.", hypoglossal:"Yellow: the hypoglossal nerves (CN XII).", jugular:"Yellow: CN IX, X and XI.", ovale:"Yellow: the mandibular nerve (V3).", rotundum:"Yellow: the maxillary nerve (V2).", optic:"Yellow: the optic nerve (CN II), and the chiasm where the two meet.", infraorbital:"Yellow: the infraorbital nerve, the end of V2.", sof:"Yellow: CN III, IV, VI and V1." };

/* --- the kit --- */
function foraKit(k, N){
  LV.secs = []; LV.opens = []; LV.halls = []; LV.lamps = []; LV.spurs = []; var sec;
  k.wall = function(n){ var x0 = k.c; for (var x = x0; x < x0 + n; x++) for (var y = 0; y < N; y++) lvSet(x, y, 1); k.c += n; return x0; };
  k.sec = function(t, s){ var c0 = k.c; k.h = 3; k.wall(2); sec = { c0:c0, c1:0, x:(c0 + 4) * T, y:(N - 3) * T }; LV.secs.push(sec); k.zone("", t, s, LV.secs.length > 1 ? c0 : 7); return k.c; };
  k.roofed = function(){ for (var x = sec.c0 + 2; x < k.c; x++){ var d = 17 + (vnoise(x * .4, 3) > .56 ? 1 : 0) + (vnoise(x * .9, 8) > .74 ? 1 : 0); if (x < sec.c0 + 6) d = 17; for (var y = 0; y <= d; y++) lvSet(x, y, 1); if ((x - sec.c0) % 13 === 6) LV.lamps.push([x * T + 8, 21 * T]); } };
  k.port = function(x, ph){ k.on("chomp", x, { x:x * T, t:ph || 0 }); };
  k.hall = function(id, goal, clue, page){
    k.roofed(); var c = k.run(34, 3), H0 = HALL[id], X = c * T, Y = 3 * T, no = LV.halls.length; k.wall(2); sec.c1 = k.c; for (var x = c; x < c + 34; x++) for (var y = 0; y < 3; y++) lvSet(x, y, 1);
    LV.halls.push({ x:X, y:Y, w:34 * T, h:H0, goal:goal, clue:clue, sec:sec, door:{ x:X + 14, y:(N - 3) * T } });
    function open(key, q, flip){ LV.opens.push({ k:key, x:X + (flip ? 544 - q[0] : q[0]), y:Y + q[1], r:q[2], hall:no }); }
    for (var a in H0.at){ open(a, H0.at[a]); if (H0.two) open(a, H0.at[a], true); } for (a in H0.one) open(a, H0.one[a]);
    function ledge(q, flip){ lvEnt("mover", 0, 0, { x:X + (flip ? 544 - q[0] - q[2] * T : q[0]), y:Y + q[1], bx:X + (flip ? 544 - q[0] - q[2] * T : q[0]), by:Y + q[1], n:q[2], mx:0, my:0, per:9, t:0 }); }
    H0.ledge.forEach(function(q){ ledge(q); if (H0.two) ledge(q, true); }); H0.mid.forEach(function(q){ ledge(q); });
    LV.lamps.push([X + 26, Y + 336], [X + 518, Y + 336]); if (page) lvEnt("page", 0, 0, { id:page[0], x:X + page[1], y:Y + page[2] });
  };
}
BUILD["1-10"] = function(k){
  var N = LV.rows, x; foraKit(k, N); var T9 = N - 6;
  k.sec("THE OUTER WORKS", "Under the skull. Every foramen here is a doorway"); x = k.run(9); k.tok(x + 3, x + 7, T9); k.skel("fo_vertebral");
  x = k.gap(6); k.slab(x + 2, N - 4, 2); k.arc(x, x + 5, N - 6); k.on("cp", k.run(6) + 3); k.foe("sentry", "fo_transverse"); x = k.run(8); k.port(x + 4); k.on("cp", k.run(3) + 1); k.foe("gbat", "fo_magnum"); k.on("cp", k.run(3) + 1);
  k.hall("out", "magnum", "The biggest way in. The spinal cord uses it.", ["p1", 266, 48]);

  k.sec("THE POSTERIOR FOSSA", "Inside the skull now, looking down at its floor"); x = k.run(7); k.on("cp", x + 2); k.foe("sentry", "fo_interv");
  x = k.gap(9); k.mover(x + 1, N - 4, 3, 4, 0, 4.4); k.arc(x, x + 8, N - 7); k.on("cp", k.run(6) + 3); k.skel("fo_sacral"); x = k.run(5, 5); k.tok(x + 1, x + 3, N - 7); x = k.run(9, 3); k.port(x + 2); k.port(x + 6, 1.6); k.on("cp", k.run(3) + 1); k.foe("golem", "fo_hypoglossal"); k.on("cp", k.run(3) + 1);
  k.hall("inn", "hypoglossal", "The nerve that moves the tongue leaves by it.");

  k.sec("THE UNDERCROFT", "Back outside, under the temporal bone"); x = k.run(7); k.on("cp", x + 2); k.foe("gbat", "fo_mental");
  x = k.gap(10); k.slab(x + 1, N - 4, 2); k.slab(x + 5, N - 5, 2); k.slab(x + 8, N - 4, 2); k.arc(x + 1, x + 8, N - 7); k.on("cp", k.run(6) + 3); k.foe("sentry", "fo_carotid"); x = k.run(12); k.on("ribguard", x + 6); k.on("cp", k.run(3) + 1); k.foe("golem", "fo_jugular"); k.on("cp", k.run(3) + 1);
  k.hall("out", "jugular", "Just behind the carotid canal. CN IX, X and XI use it.");

  k.sec("THE MIDDLE FOSSA", "Inside again. The way on is high up, near the front"); x = k.run(7); k.on("cp", x + 2); k.foe("sentry", "fo_iam");
  x = k.run(6, 5); k.on("crab", x + 3); x = k.gap(6); k.mover(x + 1, N - 6, 3, 0, -1.6, 4); k.tok(x + 2, x + 3, N - 10); x = k.run(5, 6); k.on("cp", k.run(3, 3) + 1); k.foe("golem", "fo_ovale"); x = k.run(13); k.port(x + 3); k.port(x + 7, 1.1); k.port(x + 11, 2.2); k.tok(x + 4, x + 6, T9); k.on("cp", k.run(3) + 1); k.foe("gbat", "fo_optic"); k.on("cp", k.run(3) + 1);
  k.hall("inn", "optic", "It leads to the orbit, and the nerve of sight uses it.");

  k.sec("THE ORBIT", "The giant’s eye socket, seen from the front"); x = k.run(7); k.on("cp", x + 2); k.skel("fo_infraorbital");
  x = k.gap(11); k.slab(x + 1, N - 4, 2); k.mover(x + 4, N - 5, 3, 3.5, 0, 4); k.arc(x + 1, x + 10, N - 7); k.on("cp", k.run(6) + 3); k.foe("gbat", "fo_rotundum"); x = k.run(14); lvEnt("bonebat", x + 4, 0, { y:19 * T + 34 }); k.port(x + 9); k.on("cp", k.run(3) + 1); k.foe("golem", "fo_sof"); k.on("cp", k.run(3) + 1);
  k.hall("orb", "sof", "A slit, not a round hole. Four nerves share it.", ["p2", 488, 112]);

  k.sec("THE CRANIAL VAULT", "The grooves in the wall held an artery: the middle meningeal"); k.roofed(); x = k.run(17); LV.halls.push({ x:x * T, y:3 * T, w:32 * T, dome:true, sec:LV.secs[5] }); k.tok(x + 3, x + 14, T9); LV.secs[5].c1 = 1e9;
};

/* --- finding the way --- */
function foraSec(X){ X = X === undefined ? P.x : X; for (var i = 0; i < LV.secs.length; i++) if (X < LV.secs[i].c1 * T) return LV.secs[i]; return LV.secs[0]; }
function camLim(t){ if (!LV.secs || !LV.secs.length) return clamp(t, 0, LV.cols * T - W); var s = foraSec(); return clamp(t, s.c0 * T, Math.min(s.c1, LV.cols) * T - W); }
function foraHall(){ return LV.halls.filter(function(h){ return h.goal && P.x > h.x - 6 && P.x < h.x + h.w + 6; })[0]; }
function nearOpen(){
  if (!fora() || S.mode !== "play" || !P.ground || P.roll > 0) return null; var best = null, m = 1;
  LV.opens.forEach(function(o){ var d = Math.hypot(P.x - o.x, P.y - 12 - o.y) / o.r; if (d < m){ m = d; best = o; } }); return best;
}
function foraEnter(){
  var o = nearOpen(); if (!o) return false; var h = LV.halls[o.hall]; P.vx = 0; S.mode = "warp"; S.warp = { t:0, o:o, h:h, x:P.x, y:P.y, ok:o.k === h.goal }; SFX.play("whoosh"); return true;
}
function foraTick(dt){
  forFig(); var w = S.warp; if (!w) return; w.t += dt;
  if (w.t > .85 && !w.moved){
    w.moved = true; w.o.seen = true; var at;
    if (w.ok){ var n = LV.secs[LV.secs.indexOf(w.h.sec) + 1]; at = { x:n.x, y:n.y }; S.arrows = []; } else { S.turns = (S.turns || 0) + 1; at = w.h.door; }
    resetPlayer(at); P.ground = true; P.inv = 1; S.cp = { x:at.x, y:at.y }; S.cam = camLim(P.x - W / 2); SFX.play(w.ok ? "magic" : "wrong");
  }
  if (w.t > 1.5){
    var q = OPENING[w.o.k]; S.warp = null; S.mode = "play";
    if (w.ok){ var z = LV.zones.filter(function(e){ return !e.on && Math.abs(e.x * T - foraSec().c0 * T) < 40; })[0]; if (z) z.on = true; banner(q[0].toUpperCase(), q[1]); S.bannerT = 4; if (z) S.next = { t:S.t + 4.2, z:z }; }
    else { banner("ROUND IN A LOOP!", "That was the " + q[0].toLowerCase() + ". " + q[1]); S.bannerT = 4.6; say_live("That was the " + q[0].toLowerCase()); }
  }
}
function foraStep(){
  if (S.next && S.t > S.next.t && S.mode === "play"){ banner(S.next.z.t, S.next.z.s); S.bannerT = 2.8; S.next = null; }
  var h = foraHall(); if (h && !h.told && P.x > h.x + 20){ h.told = true; tipOnce("halls", "WHICH WAY IN?", "The name is at the bottom of the screen. Climb to that opening and press " + actKeys("up")); }
}

/* --- the turning models in the questions --- */
function loadForam(){
  if (FIMGO || !FORD) return; FIMGO = true;
  Object.keys(FORD).forEach(function(k){ if (/^(am|pn)_/.test(k)) return; FIM[k] = {}; ["b", "r", "n"].forEach(function(p){ var u = ASSETS["for_" + k + "_" + p]; if (!u) return;
    fetchMedia(u).then(function(b){ return loadImg(URL.createObjectURL(new Blob([b], { type:"image/webp" }))); }).catch(function(){ return loadImg(u); }).then(function(i){ FIM[k][p] = i; }, function(){}); }); });
}
if (FORD) Object.keys(FORD).forEach(function(k){ if (PUZZLES["ff_fo_" + k]) PUZZLES["ff_fo_" + k].model = k; });          // the cn_ ones belong to the Wild Warden
function forFig(){
  if (!QZ || !QZ.q.model || QZ.scan) return; var k = QZ.q.model, m = FIM[k], d = FORD[k]; if (!m || !m.b) return;            // until then the still picture stands in
  if (QZ.at === undefined){ QZ.at = S.t; $("qTurn").hidden = false; }
  if (!QZ.man){ var u = REDUCED ? 0 : Math.sin((S.t - QZ.at) * .55); QZ.fr = Math.round(u < 0 ? d.mid + u * d.mid : d.mid + u * (d.n - 1 - d.mid)); }
  var cx = $("qCv").getContext("2d"), w = cx.canvas.width, s = m.b.width / 5; cx.imageSmoothingEnabled = true;
  function put(im, a){ if (!im || a <= 0) return; cx.globalAlpha = Math.min(1, a); cx.drawImage(im, QZ.fr % 5 * s, Math.floor(QZ.fr / 5) * s, s, s, 0, 0, w, w); cx.globalAlpha = 1; }
  put(m.b, 1); put(m.r, REDUCED || QZ.right ? 1 : .72 + .28 * Math.sin(S.t * 4));
  if (QZ.right){ if (!QZ.rt){ QZ.rt = S.t; $("qCap").textContent = QZ.q.caption + " " + FNERVE[k]; } put(m.n, (S.t - QZ.rt) * 1.6); }
}
function forTurn(d){ if (!QZ || QZ.fr === undefined) return; QZ.man = true; QZ.fr = clamp(QZ.fr - d, 0, FORD[QZ.q.model].n - 1); }

/* --- the garrison --- */
DFOE.sentry = { name:"Skeletal Sentry", tip:"Spear low: jump it. Spear high: roll under it", w:20, bone:true, step:sentryStep, draw:sentryDraw };
DFOE.golem = { name:"Osteo-Golem", tip:"Jump the shockwave each time its fists come down", w:40, bone:true, step:golemStep, draw:golemDraw };
DFOE.gbat = { name:"Great Bone Bat", tip:"Roll under it as it swoops", w:26, bone:true, step:gbatStep, draw:gbatDraw };
function sentryStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (here && Math.abs(dx) > 86) e.x = clamp(e.x + e.dir * 30 * dt, L + 24, e.bar - 4); if (dfoeHit(e.x, e.y, 14, 28)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 128){ e.st = "tell"; e.u = 0; e.high = e.n % 2 === 1; SFX.play("rattle"); } }
  else if (e.st === "tell"){ if (dfoeHit(e.x, e.y, 14, 28)) hurt(e.x); if (e.u > .62){ e.st = "lunge"; e.u = 0; SFX.play("whoosh"); } }
  else { var go = e.u < .5; if (go){ e.x = clamp(e.x + e.dir * 190 * dt, L + 16, e.bar - 2); if (Math.random() < dt * 30) puff(e.x - e.dir * 8, e.y, "#d3c2b2"); if (dfoeHit(e.x + e.dir * 18, e.high ? e.y - 15.5 : e.y - 2, 30, e.high ? 8 : 9)) hurt(e.x); }
    if (e.u > .95){ e.n++; if (e.n >= 3){ SFX.play("clang"); dfoeDizzy(e, 4.2); } else { e.st = "idle"; e.cd = .5; } } }
}
function golemStep(e, dt, here, dx, L){
  if (!e.wv) e.wv = [];
  for (var i = e.wv.length - 1; i >= 0; i--){ var w = e.wv[i]; w.x += w.d * 122 * dt; w.l -= dt; if (dfoeHit(w.x, e.y, 9, 12)) hurt(w.x); if (w.l <= 0 || w.x < L - 10 || w.x > e.bar + 26) e.wv.splice(i, 1); }
  if (e.st === "idle"){ e.cd -= dt; e.dir = dx < 0 ? -1 : 1; if (here && Math.abs(dx) > 70) e.x = clamp(e.x + e.dir * 15 * dt, L + 34, e.bar - 2); if (dfoeHit(e.x, e.y, 32, 34)) hurt(e.x); if (here && e.cd <= 0 && Math.abs(dx) < 150){ e.st = "tell"; e.u = 0; SFX.play("grind"); } }
  else if (e.st === "tell"){ if (dfoeHit(e.x, e.y, 32, 34)) hurt(e.x); if (e.u > .85){ e.st = "slam"; e.u = 0; e.n++; SFX.play("stomp"); S.quake = .3; e.wv.push({ x:e.x - 22, d:-1, l:1.5 }, { x:e.x + 22, d:1, l:1.5 }); for (i = 0; i < 16; i++) puff(e.x + (Math.random() - .5) * 60, e.y, i % 2 ? "#d3c2b2" : "#8b7788"); } }
  else { if (dfoeHit(e.x, e.y, 40, 30)) hurt(e.x); if (e.u > .7){ if (e.n >= 3 && !e.wv.length){ e.wv = []; dfoeDizzy(e, 4.6); } else if (e.n < 3){ e.st = "idle"; e.cd = .5; } } }
}
function gbatStep(e, dt, here, dx, L){
  if (e.st === "idle"){ e.cd -= dt; e.lift = (e.lift || 0) + (62 + Math.sin(S.t * 3) * 4 - (e.lift || 0)) * Math.min(1, dt * 4); e.dir = dx < 0 ? -1 : 1; if (here && e.cd <= 0 && Math.abs(dx) < 170 && e.lift > 50){ e.st = "tell"; e.u = 0; SFX.play("rattle"); } }
  else if (e.st === "tell"){ if (e.u > .5){ e.st = "swoop"; e.u = 0; e.fx = e.x; e.tx = clamp(P.x + e.dir * 74, L + 16, e.bar - 4); SFX.play("whoosh"); } }
  else { var u = Math.min(1, e.u / 1.02); e.x = e.fx + (e.tx - e.fx) * u; e.lift = 62 - Math.sin(u * Math.PI) * 45.5; if (dfoeHit(e.x, e.y - e.lift, 24, 14)) hurt(e.x);
    if (u === 1){ e.n++; if (e.n >= 3){ e.lift = 0; S.quake = .12; SFX.play("stomp"); for (var i = 0; i < 10; i++) puff(e.x + (Math.random() - .5) * 30, e.y, "#d3c2b2"); dfoeDizzy(e, 4.4); } else { e.st = "idle"; e.cd = .5; } } }
}
function sentryDraw(e, x, y, dz, flip, sw){
  var sh = e.st === "tell" && e.u > .4 ? Math.sin(S.t * 60) * .7 : 0, f = dz ? 3 : e.st === "idle" ? Math.floor(e.t * 5) % 2 : 2, d = e.dir, low = !e.high, hy = dz ? -13 : e.st === "idle" ? -15 : low ? -6.5 : -20, rx = e.st === "lunge" && e.u < .55 ? 8 : e.st === "tell" ? -6 : 0;
  shadow(x, y, 9); drawSpr(SPR.sentry[f], x + sw + sh, y + .5, flip);
  g.save(); g.translate(snap(x + sw + sh + d * (4 + rx)), snap(y + hy)); if (dz) g.rotate(d * 1.25); g.scale(d, 1); [["#1a1430", 3.4, -13, 25], ["#d3c2b2", 1.7, -12.4, 24]].forEach(function(q){ g.fillStyle = q[0]; g.fillRect(q[2], -q[1] / 2, q[3] - q[2], q[1]); }); poly(g, [[23, -3.8], [33.6, 0], [23, 3.8], [25, 0]], "#1a1430"); poly(g, [[24, -2.5], [31.6, 0], [24, 2.5], [25.8, 0]], e.st === "tell" ? "#a4f4d6" : "#f4e8d0"); g.restore();
  if (e.st === "tell"){ g.globalCompositeOperation = "lighter"; glow(x + d * 24, y + hy, 14, "rgba(120,250,210,A)", .5); g.globalCompositeOperation = "source-over"; } return 40;
}
function golemDraw(e, x, y, dz, flip, sw){
  var f = dz ? 3 : e.st === "tell" ? 1 : e.st === "slam" ? 2 : 0, b = e.st === "idle" ? Math.abs(Math.sin(e.t * 3)) * 1.2 : 0;
  shadow(x, y, 24); drawSpr(SPR.golem[f], x + sw + (e.st === "tell" && e.u > .5 ? Math.sin(S.t * 60) : 0), y + .5 - b, flip);
  (e.wv || []).forEach(function(w){ var X = x + w.x - e.x, i; g.globalAlpha = clamp(w.l * 2, 0, 1); for (i = 0; i < 4; i++){ var h = 12 - i * 2.8 + Math.sin(S.t * 30 + i) * 1.2; poly(g, [[X - w.d * i * 5 - 3.6, y], [X - w.d * i * 5 + w.d * 1.8, y - h - 1.4], [X - w.d * i * 5 + 3.6, y]], "#1a1430"); poly(g, [[X - w.d * i * 5 - 2.3, y], [X - w.d * i * 5 + w.d * 1.3, y - h + .6], [X - w.d * i * 5 + 2.3, y]], i ? "#54ccac" : "#c8ffe8"); } g.globalAlpha = 1; }); return dz ? 42 : 52;
}
function gbatDraw(e, x, y, dz, flip, sw){
  var Y = y - (e.lift || 0); shadow(x, y, 15 - (e.lift || 0) * .1); if (dz){ drawSpr(SPR.gbat[3], x + sw, y + .5, flip); return 24; }
  var f = e.st === "swoop" ? 2 : e.st === "tell" ? 0 : Math.floor(e.t * 7) % 2; drawSpr(SPR.gbat[f], x + (e.st === "tell" ? Math.sin(S.t * 60) : 0), Y + 8, flip);
  if (e.st === "swoop") for (var i = 1; i < 4; i++){ g.fillStyle = "rgba(190,250,230," + (.4 - i * .1) + ")"; g.fillRect(snap(x - (e.tx > e.fx ? 1 : -1) * (18 + i * 7) - 4), Y - 4 - i * 2, 9, .8); } return 24;
}
function buildForaFoes(){
  var OL = "#1a1430", D = "#695874", M = "#b09b9c", C = "#d3c2b2", A = "#f4e8d0", E = "#58f0c8";
  function bone(x, a, b, c, d, w){ strokeP(x, [[a, b], [c, d]], OL, w + 1.6); strokeP(x, [[a, b], [c, d]], C, w); strokeP(x, [[a - .3, b], [c - .3, d]], A, w * .35); }
  function knob(x, X, Y, r){ ell(x, X, Y, r + .8, r + .8, OL); ell(x, X, Y, r, r, C); ell(x, X - r * .3, Y - r * .35, r * .5, r * .4, A); }
  function cross(x, X, Y, r){ strokeP(x, [[X - r, Y - r], [X + r, Y + r]], OL, 1.1); strokeP(x, [[X + r, Y - r], [X - r, Y + r]], OL, 1.1); }
  // the sentry: a skeleton in a bone helm, its shield the shape of a sphenoid
  SPR.sentry = [0, 1, 2, 3].map(function(f){ return paint(34, 38, function(x){
    var st = f === 1 ? 2.4 : f === 2 ? 3.4 : 0, dz = f === 3, dy = dz ? 2 : 0; bone(x, 15, 25, 13 - st, 31, 1.8); bone(x, 13 - st, 31, 12 - st, 36, 1.6); bone(x, 19, 25, 21 + st * .8, 31, 1.8); bone(x, 21 + st * .8, 31, 20 + st, 36, 1.6); ell(x, 13.4 - st, 36.6, 3, 1.4, OL); ell(x, 21.6 + st, 36.6, 3, 1.4, OL); ell(x, 13.6 - st, 36.4, 2.2, .8, C); ell(x, 21.8 + st, 36.4, 2.2, .8, C);
    ell(x, 17, 25, 5.4, 2.8, OL); ell(x, 17, 24.8, 4.4, 1.9, M); strokeP(x, [[17, 14], [17, 25]], OL, 3); strokeP(x, [[17, 14], [17, 25]], C, 1.5); for (var i = 0; i < 4; i++){ x.beginPath(); x.ellipse(17.4, 15.6 + i * 2.3, 5.8 - i * .5, 1.7, 0, -.4, 3.5); x.strokeStyle = OL; x.lineWidth = 2; x.stroke(); x.strokeStyle = i ? C : A; x.lineWidth = 1; x.stroke(); }
    x.save(); x.translate(18, 8 + dy); if (dz) x.rotate(.24); ell(x, 0, 0, 6.6, 6.2, OL); ell(x, 0, 0, 5.6, 5.2, C); x.fillStyle = OL; x.fillRect(-3, 3.8, 7.6, 3.8); x.fillStyle = C; x.fillRect(-2.2, 3.8, 6, 2.8); x.fillStyle = OL; x.fillRect(-.6, 4.8, .7, 1.8); x.fillRect(1.6, 4.8, .7, 1.8);
    if (dz){ cross(x, -.6, 1, 1.3); cross(x, 3.6, 1, 1.3); } else { ell(x, -.6, .9, 1.9, 2, OL); ell(x, 3.7, .9, 1.5, 1.9, OL); ell(x, -.2, 1, .8, .9, E); ell(x, 4, 1, .7, .9, E); }
    poly(x, [[-7.4, .2], [-6, -6.2], [0, -8.8], [6.2, -5.6], [6.8, -1.4], [-1, -2.6]], OL); poly(x, [[-6.2, -.8], [-5, -5.6], [0, -7.6], [5.4, -4.8], [5.8, -2.6], [-1, -3.8]], D); poly(x, [[-5, -3], [-4.2, -5.4], [0, -7], [1, -6], [-2, -4.2]], M); poly(x, [[-1.2, -7.6], [.4, -12], [2.4, -7.4]], OL); poly(x, [[-.4, -7.6], [.5, -10.4], [1.5, -7.4]], E); x.restore();
    x.save(); x.translate(9.4, 20 + dy); if (dz) x.rotate(-.5); x.scale(.92, 1.06); [["#1a1430", 1], [M, .86], [C, .68]].forEach(function(q){ x.fillStyle = q[0]; x.save(); x.scale(q[1], q[1]); blob(x, [[0, -4], [4, -8], [7.4, -5], [5.4, 0], [6.6, 5], [3, 9], [0, 5.4], [-3, 9], [-6.6, 5], [-5.4, 0], [-7.4, -5], [-4, -8]]); x.restore(); }); ell(x, 0, 0, 1.7, 1.7, OL); ell(x, 0, 0, 1, 1, E); ell(x, -3, 1.6, .9, 1.2, D); ell(x, 3, 1.6, .9, 1.2, D); x.restore(); }); });
  // the golem: a heap of great bones, with a skull base for a chest
  var body = sculpt(40, 34, [{ r:13, b:4, f:function(c){ blob(c, [[3, 14], [6, 4], [20, 0], [34, 4], [37, 14], [32, 26], [26, 33], [14, 33], [8, 26]]); }, add:function(a, b){ return (vnoise(a * .24, b * .24) - .5) * 5 - 3.4 * Math.exp(-(Math.pow(a - 20, 2) + Math.pow(b - 21, 2)) / 16); } }], { pal:FROCK }),
      fist = sculpt(19, 17, [{ r:8, b:3, f:function(c){ blob(c, [[1, 8], [3, 1], [10, 0], [17, 2], [18, 9], [15, 16], [5, 16]]); }, add:function(a, b){ return Math.abs(a - 7) < 1 || Math.abs(a - 12) < 1 ? -1.6 : 0; } }], { pal:FROCK }), head = sculpt(20, 17, [{ r:8, b:3, f:function(c){ blob(c, [[1, 9], [2, 2], [10, 0], [18, 2], [19, 9], [15, 16], [5, 16]]); } }], { pal:FROCK }), foot = sculpt(15, 14, [{ r:6, b:2, f:function(c){ blob(c, [[2, 0], [11, 0], [12, 7], [15, 13], [0, 13], [2, 7]]); } }], { pal:FROCK });
  SPR.golem = [0, 1, 2, 3].map(function(f){ return paint(70, 60, function(x){
    var by = f === 2 ? 20 : f === 3 ? 21 : 15, up = f === 1, hd = f === 3 ? 11 : f === 2 ? 11 : 4; setPx(x, foot, 19, 46); setPx(x, foot, 36, 46);
    var L = up ? [7, 0] : f === 2 ? [2, 42] : f === 3 ? [4, 43] : [2, 33], R = up ? [44, 0] : f === 2 ? [49, 42] : f === 3 ? [47, 43] : [49, 33]; [[20, by + 9, L], [50, by + 9, R]].forEach(function(q){ bone(x, q[0], q[1], (q[0] + q[2][0] + 9) / 2 + (q[0] < 35 ? -4 : 4), (q[1] + q[2][1] + 8) / 2, 6); bone(x, (q[0] + q[2][0] + 9) / 2 + (q[0] < 35 ? -4 : 4), (q[1] + q[2][1] + 8) / 2, q[2][0] + 9, q[2][1] + 8, 5); });
    setPx(x, body, 15, by); ell(x, 35, by + 21, 4.6, 5, OL); ell(x, 35, by + 21, 3.6, 4, f === 3 ? "#205f66" : "#2e9288"); if (f !== 3) ell(x, 35, by + 21, 2, 2.4, "#c8ffe8"); setPx(x, head, 26, hd);
    [[31.4, hd + 8], [40, hd + 8]].forEach(function(q){ ell(x, q[0], q[1], 2.6, 2.4, OL); if (f === 3) cross(x, q[0], q[1], 1.6); else { ell(x, q[0] + .4, q[1] + .2, 1.6, 1.4, E); ell(x, q[0] + .6, q[1], .7, .6, "#ffffff"); } }); strokeP(x, [[28, hd + 4], [33.4, hd + 6.4]], OL, 2.2); strokeP(x, [[43.4, hd + 4], [38, hd + 6.4]], OL, 2.2); x.fillStyle = OL; x.fillRect(31, hd + 12.4, 9.6, 2.2); x.fillStyle = A; for (var i = 0; i < 3; i++) x.fillRect(32 + i * 3, hd + 12.6, 1.7, 1.3);
    setPx(x, fist, L[0], L[1]); setPx(x, fist, R[0], R[1]); [[17, by + 7, 6], [50, by + 6, 7], [30, hd + 1.4, 6]].forEach(function(q){ for (var j = 0; j < q[2]; j++) ell(x, q[0] + j * 1.2, q[1] + Math.sin(j * 1.7) * .8, 1.3, 1, j % 2 ? FMOSS[1] : FMOSS[2]); }); }); });
  // the great bone bat: finger bones for wing struts, as in a real bat
  SPR.gbat = [0, 1, 2, 3].map(function(f){ return paint(66, 36, function(x){
    var tip = [-9, 9, 2, 13][f], q; [-1, 1].forEach(function(s){ var X = 33, sx = function(v){ return X + s * v; }; if (f === 3) tip = 15; var F = [[30, 15 + tip], [26, 24 + tip * .5], [18, 27 + tip * .2]], el = [12, 13 + tip * .35];
      x.fillStyle = OL; blob(x, [[sx(4), 14], [sx(el[0]), el[1] - 1.6], [sx(F[0][0] + 1), F[0][1] - 1], [sx(F[1][0]), F[1][1] - 2], [sx(F[1][0] - 3), F[1][1] + .6], [sx(F[2][0]), F[2][1] - 1.6], [sx(F[2][0] - 5), F[2][1]], [sx(4), 24]]); x.fillStyle = s < 0 ? "#473c74" : "#584b86"; blob(x, [[sx(4), 15], [sx(el[0]), el[1]], [sx(F[0][0] - 1), F[0][1]], [sx(F[1][0] - 1), F[1][1] - 3], [sx(F[2][0]), F[2][1] - 3], [sx(4), 22]]);
      bone(x, sx(4), 15, sx(el[0]), el[1], 2); F.forEach(function(p){ bone(x, sx(el[0]), el[1], sx((el[0] + p[0]) / 2 + 1), (el[1] + p[1]) / 2 - 1.6, 1.3); bone(x, sx((el[0] + p[0]) / 2 + 1), (el[1] + p[1]) / 2 - 1.6, sx(p[0]), p[1], 1); }); knob(x, sx(el[0]), el[1], 1.4); poly(x, [[sx(el[0] - 1), el[1] - 1], [sx(el[0] + 1), el[1] - 5], [sx(el[0] + 2), el[1]]], A); });
    ell(x, 33, 20, 5.4, 6.6, OL); ell(x, 33, 20, 4.4, 5.6, M); for (q = 0; q < 3; q++){ x.beginPath(); x.ellipse(33, 18 + q * 2.4, 3.6, 1.1, 0, 0, Math.PI); x.strokeStyle = A; x.lineWidth = .9; x.stroke(); }
    poly(x, [[26.4, 11], [25.4, 1.4], [31.6, 6]], OL); poly(x, [[39.6, 11], [40.6, 1.4], [34.4, 6]], OL); poly(x, [[27.4, 9.4], [26.4, 3.4], [30.8, 6.8]], C); poly(x, [[38.6, 9.4], [39.6, 3.4], [35.2, 6.8]], C); ell(x, 33, 11, 7.2, 6.2, OL); ell(x, 33, 11, 6.2, 5.2, C); ell(x, 31.4, 8.4, 3, 1.6, A);
    [30.2, 35.8].forEach(function(X){ ell(x, X, 11, 2.1, 2.3, OL); if (f === 3) cross(x, X, 11, 1.4); else ell(x, X, 11.2, 1.1, 1.4, E); }); poly(x, [[32.2, 13.4], [33.8, 13.4], [33, 12]], OL); x.fillStyle = OL; x.fillRect(29.6, 14.6, 7, 1.8); poly(x, [[30.4, 14.8], [32, 14.8], [31.2, 18.4]], "#ffffff"); poly(x, [[34, 14.8], [35.6, 14.8], [34.8, 18.4]], "#ffffff"); }); });
}

/* --- the look of it --- */
function buildForamen(){
  buildForaFoes(); if (!SPR.fow || !SPR.fow.fow_out) return;
  BG.oSky = (function(){ var c = mk(W, H), x = c.getContext("2d"), D = x.createImageData(W, H), A = D.data, S0 = hexs(["#0e0a20", "#15102e", "#1d173e", "#271f50", "#33295f", "#41366f"]);
    for (var j = 0; j < H; j++) for (var i = 0; i < W; i++){ var by = BAYER[(j & 3) * 4 + (i & 3)] / 16 - .47, d = Math.hypot((i - 210) * .6, j - 96), C = S0[clamp(Math.floor(4.4 - d / 42 + vnoise(i * .03, j * .05) * 1.6 + by), 0, 5)], k = (j * W + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; } x.putImageData(D, 0, 0); return c; })();
  BG.oFar = layer(1120, 330, function(x){ setPx(x, relief(SPR.fow.fow_orb, FDEEP, { gain:.78, haze:[.5, [40, 32, 84]] }), 0, -10); setPx(x, relief(SPR.fow.fow_in, FDEEP, { gain:.74, haze:[.5, [40, 32, 84]] }), 560, -20); });
  // pillars of trabecular bone, with arrow slits lit from inside
  BG.oMid = layer(900, 330, function(x){ var r = mulberry(12), R = ["#0c0920", "#171230", "#211a42", "#2d2454", "#3b3064", "#4c4076", "#62548c", "#8070a6"];
    for (var i = 0; i < 6; i++){ var X = 20 + i * 150 + r() * 30, w = 44 + r() * 26, im = sculpt(w + 40, 330, [{ r:18, cyl:.5, up:true, b:4, f:function(c){ blob(c, [[0, -20], [w + 40, -20], [w + 22, 40], [w + 16, 130], [w + 20, 230], [w + 40, 350], [0, 350], [20, 230], [24, 130], [18, 40]]); }, add:function(a, b){ return (vnoise(a * .16, b * .1) - .5) * 4; } }], { pal:R }); setPx(x, im, X, 0);
      for (var q = 0; q < 3; q++){ var wx = X + 20 + w * .5 + (q % 2 ? 6 : -6), wy = 60 + q * 74 + r() * 20; ell(x, wx, wy, 4.6, 7.6, "#0c0920"); ell(x, wx, wy, 3.4, 6.2, "#2e9288"); ell(x, wx, wy + 1.6, 2, 3.4, "#a4f4d6"); } }
    for (i = 0; i < 6; i++){ X = 98 + i * 150; x.strokeStyle = "#171230"; x.lineWidth = 15; x.beginPath(); x.arc(X + 20, 128, 58, Math.PI, 0); x.stroke(); x.strokeStyle = "#2d2454"; x.lineWidth = 10; x.stroke(); x.strokeStyle = "#4c4076"; x.lineWidth = 2; x.beginPath(); x.arc(X + 20, 128, 61, Math.PI * 1.05, Math.PI * 1.7); x.stroke(); } });
  // what is seen through the openings: the glow of the next hall
  BG.oHole = (function(){ var c = mk(544, 384), x = c.getContext("2d"), D = x.createImageData(544, 384), A = D.data, P8 = hexs(["#080614", "#0c0a1e", "#121030", "#182044", "#1c3a56", "#205f66"]); for (var j = 0; j < 384; j++) for (var i = 0; i < 544; i++){ var by = BAYER[(j & 3) * 4 + (i & 3)] / 16 - .47, C = P8[clamp(Math.floor(vnoise(i * .03, j * .03) * 4.6 - .6 + by), 0, 5)], k = (j * 544 + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; } x.putImageData(D, 0, 0); return c; })();
}
function drawForaBack(){
  g.drawImage(BG.oSky, 0, 0, W, H); if (!BG.oFar) return; var up = LV.rows * T - H - S.camY; tileBg(BG.oFar, .12, snap(-78 + up * .1)); tileBg(BG.oMid, .36, snap(-92 + up * .24));
  g.globalCompositeOperation = "lighter"; glow(200, 120, 150, "rgba(90,150,220,A)", .16); g.globalCompositeOperation = "source-over";
}
function drawForaFront(cam){ var y0 = LV.rows * T - 40; g.fillStyle = lin(g, 0, y0, 0, y0 + 40, [[0, "rgba(46,146,136,0)"], [1, "rgba(84,204,172,.6)"]]); g.fillRect(0, y0, W, 40); for (var i = 0; i < 8; i++){ var x = ((i * 67 + S.t * (7 + i % 3 * 4) - cam * .95) % (W + 120) + W + 120) % (W + 120) - 60; ell(g, x, y0 + 26 + Math.sin(S.t + i) * 4, 42, 9, "rgba(150,240,214,.2)"); } }
function foramenArt(X){                                        // painted at one pixel per world pixel, then put down in one go (much quicker)
  var c0 = mk(LV.cols * T, LV.rows * T), x = c0.getContext("2d", { willReadFrequently:true }); foraPaint(x); setPx(X, c0, 0, 0);
}
// the inside of the vault: the coronal suture, and the grooves that the middle meningeal artery leaves in the bone
function domeWall(x, X, Y){
  var G = [[[70, 214, 96, 168, 2.8], [96, 168, 92, 120, 2.2], [92, 120, 66, 74, 1.7], [66, 74, 50, 40, 1.2], [92, 120, 124, 82, 1.6], [124, 82, 132, 44, 1.2], [124, 82, 168, 58, 1.1], [96, 168, 156, 146, 2.2], [156, 146, 214, 142, 1.8], [214, 142, 270, 112, 1.5], [270, 112, 300, 78, 1.1], [214, 142, 262, 160, 1.4], [262, 160, 330, 158, 1.2], [156, 146, 190, 104, 1.3], [190, 104, 226, 76, 1], [270, 112, 330, 112, 1]]][0], w = 512;
  var im = sculpt(w, 210, [{ r:26, b:8, f:function(c){ c.beginPath(); c.moveTo(0, 212); c.lineTo(0, 90); c.bezierCurveTo(30, 20, 140, 2, 256, 2); c.bezierCurveTo(372, 2, 482, 20, w, 90); c.lineTo(w, 212); c.closePath(); c.fillStyle = "#fff"; c.fill(); }, add:function(a, b){
    var v = (vnoise(a * .03, b * .03) - .5) * 9 + (vnoise(a * .2, b * .2) - .5) * 1.2, i, m = 0, wa = a + (vnoise(b * .08, 4) - .5) * 12, wb = b + (vnoise(a * .08, 9) - .5) * 12;
    for (i = 0; i < G.length; i++){ var q = G[i], dx = q[2] - q[0], dy = q[3] - q[1], t = clamp(((wa - q[0]) * dx + (wb - q[1]) * dy) / (dx * dx + dy * dy), 0, 1), d = Math.hypot(wa - q[0] - dx * t, wb - q[1] - dy * t) / q[4]; m = Math.max(m, 1 - d * .5); }
    var su = Math.abs(a - 380 - (b - 100) * .22 - (Math.abs(b % 9 - 4.5) - 2.2) * 2.6 - (Math.abs(b % 23 - 11.5) - 5.7) * .8); return v - m * 4.6 - (su < 1.1 ? 4 : 0); } }], { pal:FDEEP.slice(0, 2).concat(["#2f2748", "#443859", "#5c4e6c", "#776680", "#958293", "#b3a0a4"]) });
  setPx(x, im, X, Y);
}
function foraPaint(x){
  LV.halls.forEach(function(h){ var im;
    if (h.dome){ domeWall(x, h.x - 8, 27 * T - 210); return; }
    im = SPR.fow[h.h.img]; setPx(x, BG.oHole, h.x, h.y); setPx(x, im, h.x, h.y);
    x.fillStyle = lin(x, h.x, 0, h.x + 60, 0, [[0, "rgba(18,12,36,.75)"], [1, "rgba(18,12,36,0)"]]); x.fillRect(h.x, h.y, 60, 384); x.fillStyle = lin(x, h.x + h.w - 60, 0, h.x + h.w, 0, [[0, "rgba(18,12,36,0)"], [1, "rgba(18,12,36,.75)"]]); x.fillRect(h.x + h.w - 60, h.y, 60, 384); x.fillStyle = lin(x, 0, h.y, 0, h.y + 40, [[0, "rgba(18,12,36,.8)"], [1, "rgba(18,12,36,0)"]]); x.fillRect(h.x, h.y, h.w, 40); });
  // the small openings: a dark mouth with a lit rim, one pixel at a time
  LV.opens.forEach(function(o){ if (o.r > 40 || o.k === "sof" || o.k === "iof") return; var rx = { rotundum:6, optic:7, hypoglossal:7, iam:7, condylar:5, carotid:9 }[o.k] || 9, ry = o.k === "ovale" ? 6 : rx * .8;
    for (var j = -12; j < 13; j++) for (var i = -14; i < 15; i++){ var d = Math.hypot(i / rx, j / ry); if (d < 1){ x.fillStyle = d > .8 && j < 0 ? "#080614" : d > .72 && j > 0 ? "#205f66" : "#0c0a1e"; x.fillRect(Math.round(o.x) + i, Math.round(o.y) + j, 1, 1); } else if (d < 1.22){ x.fillStyle = j > 0 ? "#d3c2b2" : "#332948"; x.fillRect(Math.round(o.x) + i, Math.round(o.y) + j, 1, 1); } } });
  pelvGround(x, FROCK, FMARR, FMOSS, 46);
  // the doorway into each hall: a carved arch
  LV.halls.forEach(function(h){ if (h.dome) return; var X = h.x, y = 27 * T, im = sculpt(26, 146, [{ r:9, b:3, up:true, f:function(c){ poly(c, [[3, 146], [3, 128], [7, 124], [7, 22], [3, 16], [3, 0], [23, 0], [23, 16], [19, 22], [19, 124], [23, 128], [23, 146]], "#fff"); }, add:function(a, b){ return b % 26 < 1.4 ? -2 : (vnoise(a * .3, b * .1) - .5) * 2; } }], { pal:FROCK }); setPx(x, im, X - 13, y - 146); });
  var r = mulberry(31); LV.halls.forEach(function(h, i){ for (var q = 0; q < 12; q++) ivy(x, h.x + 10 + r() * (h.w - 20), 3 * T - 2, 8 + Math.floor(r() * 26), i * 20 + q, true); });
  for (var c = 4; c < LV.cols - 2; c += 3 + Math.floor(r() * 6)){ var d = 0; if (LV.g[c] !== 1) continue; while (d < LV.rows && LV.g[d * LV.cols + c] === 1) d++; if (d > 20 || d < 16) continue; var l = 9 + r() * 15, w = 5 + r() * 4, st = sculpt(w + 4, l + 6, [{ r:4, b:1, f:function(b){ poly(b, [[0, 0], [w + 4, 0], [w * .62 + 2, l * .6], [w * .5 + 2, l + 5], [w * .4 + 2, l * .6]], "#fff"); } }], { pal:FROCK }); setPx(x, st, Math.round(c * T + r() * 6), d * T - 4); }
}
function drawForaLedge(e, x, y){
  if (e.gone > 0){ if (e.gone > .4) return; g.globalAlpha = 1 - e.gone / .4; } var k = (e.kind === "slab" ? "fsl" : "fld") + e.n, sl = e.kind === "slab", w = e.n * T, im = BG[k] || (BG[k] = sculpt(w + 8, 18, [{ r:6, b:2, f:function(c){ poly(c, sl ? [[2, 2], [w + 6, 1], [w + 3, 9], [w * .7, 11], [w * .5, 16], [w * .3, 11], [5, 10]] : [[1, 1], [w + 7, 1], [w + 7, 7], [w + 2, 9], [w - 6, 16], [w - 12, 10], [20, 10], [14, 16], [6, 9], [1, 7]], "#fff"); }, add:function(a, b){ return (vnoise(a * .2, b * .4) - .5) * 3 - (sl && Math.abs(a - w * .45 - Math.sin(b) * 2) < 1 ? 2.6 : 0); } }], { pal:FROCK, cap:function(a, b, u){ return u < 1.2 + vnoise(a * .2, e.n) * 2.6 && !sl ? hexs(FMOSS)[u < 1 ? 0 : u < 2 ? 1 : 2] : null; } }));
  setPx(g, im, x - 4 + (e.shake > 0 ? Math.sin(S.t * 70) * .9 : 0), y - 1); g.globalAlpha = 1;
}
function drawBoneGate(e, cam){
  var x = snap(e.x - cam + (e.sh ? Math.sin(S.t * 70) * 1.2 : 0)), y = snap(e.by === undefined ? e.y - 82 : e.by), im = BG.fgate || (BG.fgate = sculpt(38, 180, [{ r:4, b:2, up:true, f:function(c){ for (var i = 0; i < 4; i++) poly(c, [[2 + i * 9.4, 0], [8 + i * 9.4, 0], [8 + i * 9.4, 166], [5 + i * 9.4, 179], [2 + i * 9.4, 166]], "#fff"); for (i = 0; i < 6; i++) c.fillRect(0, 8 + i * 30, 38, 6); } }], { pal:FROCK }));
  g.fillStyle = "rgba(80,240,200," + (.1 + .2 * (e.k || 0) + (e.sh ? .16 : 0)) + ")"; g.beginPath(); g.ellipse(e.x - cam, e.y - .5, 18, 2.2, 0, 0, 7); g.fill();
  g.save(); g.beginPath(); g.rect(x - 30, 18 * T - 6, 60, 300); g.clip(); setPx(g, im, x - 19, y - 180); g.restore();
}
function lampF(x, y){
  var f = Math.sin(S.t * 13 + x) * .5 + Math.sin(S.t * 7.3 + x * 2) * .5; g.globalCompositeOperation = "lighter"; glow(x, y, 46 + f * 4, "rgba(70,230,200,A)", .26); g.globalCompositeOperation = "source-over";
  poly(g, [[x - 5, y + 2], [x + 5, y + 2], [x + 3, y + 8], [x + 1.4, y + 16], [x - 1.4, y + 16], [x - 3, y + 8]], "#1a1430"); poly(g, [[x - 3.8, y + 3], [x + 3.8, y + 3], [x + 2, y + 7.4], [x + .6, y + 14.6], [x - .6, y + 14.6], [x - 2, y + 7.4]], "#b09b9c"); g.fillStyle = "#f4e8d0"; g.fillRect(x - 3.8, y + 3, 7.6, 1);
  ell(g, x, y - 3 - f, 3.6, 6.6 + f, "#2ec4a4"); ell(g, x, y - 1.4, 2, 4, "#d8fff0");
}
function drawForaWorld(cam){                                    // lamps, and what shows at the openings
  LV.lamps.forEach(function(q){ var x = q[0] - cam; if (x > -60 && x < W + 60) lampF(x, q[1]); });
  var on = nearOpen(); LV.opens.forEach(function(o){ var x = o.x - cam, big = o.r > 40, r = big ? 0 : 11; if (x < -120 || x > W + 120) return;
    if (!big){ var a = .2 + .12 * Math.sin(S.t * 2.4 + o.x); g.globalCompositeOperation = "lighter"; glow(x, o.y, o === on ? 24 : 15, "rgba(90,240,205,A)", o === on ? .6 : a); g.globalCompositeOperation = "source-over"; }
    if (o === on){ g.strokeStyle = "rgba(200,255,236," + (.6 + .3 * Math.sin(S.t * 6)) + ")"; g.lineWidth = 1.3; g.beginPath(); if (big) g.ellipse(x, P.y - 24, 20, 26, 0, 0, 7); else g.arc(x, o.y, r + 3, 0, 7); g.stroke(); }
  });
}
function tagF(t, x, y, col){ g.font = "600 7px 'Pixelify Sans', sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; var w = g.measureText(t).width + 8; g.fillStyle = "rgba(14,10,30,.86)"; g.fillRect(snap(x - w / 2), snap(y - 5.4), w, 10.6); g.fillStyle = col; g.fillText(t, x, y + .2); }
function drawWarp(cam){                                         // the radiographer steps in, getting smaller
  var w = S.warp, k = clamp(w.t / .6, 0, 1), u = k * k * (3 - 2 * k), o = w.o, big = o.r > 40, tx = o.x, ty = big ? w.y - 14 : o.y + 4, im = SPR.hero.climb, s = 1 - .82 * u; if (w.moved) return;
  g.save(); g.globalAlpha = 1 - u * .35; g.translate(w.x + (tx - w.x) * u - cam, w.y + (ty - w.y) * u); g.scale(s, s); drawSpr(SPR.hero.idle || im, 0, 1, P.face < 0); g.restore(); g.globalAlpha = 1;
}
function drawForaTop(cam){                                      // over everything: the opening to find, and the closing circle
  LV.opens.forEach(function(o){ var x = o.x - cam, y = o.y - S.camY - (o.r > 40 ? 8 : 17); if (o.seen && !S.warp && x > -60 && x < W + 60 && y > 6 && y < H - 40) tagF(OPENING[o.k][0], x, y, LV.halls[o.hall].goal === o.k ? "#a4f4d6" : "#ffd6b0"); });
  var h = foraHall();
  if (h && S.mode !== "quiz" && S.bannerT <= 0){ var t = "Find the " + OPENING[h.goal][0].toLowerCase(), a = clamp((P.x - h.x + 6) / 24, 0, 1); g.globalAlpha = a; g.font = "700 11px 'Pixelify Sans', sans-serif"; var w1 = g.measureText(t).width; g.font = "500 7.5px 'Pixelify Sans', sans-serif"; var w2 = g.measureText(h.clue).width, w = Math.max(w1, w2) + 22, x = W / 2, y = H - 33;
    g.fillStyle = "#1a1430"; g.fillRect(snap(x - w / 2 - 2), y - 2, w + 4, 31); g.fillStyle = "#b09b9c"; g.fillRect(snap(x - w / 2 - 1), y - 1, w + 2, 29); g.fillStyle = "#241c3e"; g.fillRect(snap(x - w / 2), y, w, 27); g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#a4f4d6"; g.font = "700 11px 'Pixelify Sans', sans-serif"; g.fillText(t, x, y + 9); g.fillStyle = "#f4e8d0"; g.font = "500 7.5px 'Pixelify Sans', sans-serif"; g.fillText(h.clue, x, y + 20); g.globalAlpha = 1; }
  if (S.warp){ var q = S.warp, u = q.t < .85 ? clamp((.8 - q.t) / .5, 0, 1) : clamp((q.t - .95) / .5, 0, 1), X = q.moved ? P.x - S.cam : q.o.x - S.cam, Y = q.moved ? P.y - 12 - S.camY : (q.o.r > 40 ? q.y - 20 : q.o.y) - S.camY; if (u < 1){ g.fillStyle = "#0c0818"; g.beginPath(); g.rect(-2, -2, W + 4, H + 4); g.arc(X, Y, Math.max(.01, u * u * 300), 0, 7); g.fill("evenodd"); } }
}
function markFora(){ return paint(16, 16, function(x){ x.scale(16 / 30, 16 / 30); ell(x, 15, 15, 14, 14, "#1a1430"); ell(x, 15, 15, 12.6, 12.6, "#473c74"); x.fillStyle = "#1a1430"; blob(x, [[4, 12], [8, 4], [15, 3], [22, 4], [26, 12], [24, 21], [15, 27], [6, 21]]); x.fillStyle = "#d3c2b2"; blob(x, [[5.4, 12], [9, 5.4], [15, 4.4], [21, 5.4], [24.6, 12], [22.8, 20.2], [15, 25.4], [7.2, 20.2]]); ell(x, 15, 17.6, 4.8, 5.6, "#1a1430"); ell(x, 15, 18, 3, 3.8, "#58f0c8"); [[9.4, 12.4], [20.6, 12.4], [11.4, 8], [18.6, 8]].forEach(function(q){ ell(x, q[0], q[1], 1.6, 1.4, "#1a1430"); }); }); }

/* --- questions from the ordinary enemies here --- */
var FOBANK = [
  { prompt:"What is a foramen?", options:["An opening through bone", "A bump for a tendon", "A joint between two bones", "The shaft of a long bone"], answer:"An opening through bone", explain:"Nerves and vessels pass through a foramen. It comes from the Latin for to bore a hole. The plural is foramina." },
  { prompt:"Which bone is the foramen magnum in?", options:["Occipital bone", "Sphenoid bone", "Frontal bone", "Mandible"], answer:"Occipital bone", explain:"The foramen magnum is the large opening in the occipital bone, at the base of the skull." },
  { prompt:"The foramen rotundum, ovale and spinosum are all in which bone?", options:["Sphenoid bone", "Occipital bone", "Zygomatic bone", "Atlas"], answer:"Sphenoid bone", explain:"All three are in the greater wing of the sphenoid, the butterfly-shaped bone in the middle of the skull base." },
  { prompt:"What does “magnum” mean?", options:["Great", "Round", "Oval", "Hidden"], answer:"Great", explain:"It’s Latin for great: the foramen magnum is the largest opening in the skull." },
  { prompt:"The transverse foramina are found in which vertebrae?", options:["Cervical", "Thoracic", "Lumbar", "Sacral"], answer:"Cervical", explain:"Only the cervical vertebrae have a foramen in each transverse process." },
  { prompt:"The mental foramen is in which bone?", options:["Mandible", "Maxilla", "Frontal bone", "Temporal bone"], answer:"Mandible", explain:"Mental here comes from mentum, the Latin for chin. There is one on each side of the mandible." },
  { prompt:"The internal acoustic meatus is in which part of the temporal bone?", options:["Petrous part", "Squamous part", "Mastoid process", "Styloid process"], answer:"Petrous part", explain:"Petrous means like rock. This dense wedge of bone also holds the inner ear." },
  { prompt:"The optic canal opens into which space?", options:["The orbit", "The nasal cavity", "The mouth", "The middle ear"], answer:"The orbit", explain:"It joins the cranial cavity to the orbit, and carries the optic nerve and the ophthalmic artery." }
];
