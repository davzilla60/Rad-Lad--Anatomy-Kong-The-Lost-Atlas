/* ======================================================================
   WORLD 2 TUTORIAL "What's in a Name?" (Muscle Mayhem), straight after the film of that name.
   Ten muscles. At each frame Jasper gives a clue about the name, the player finds the muscle on a 3D model, sees it on a
   real CT, MRI or X-ray, and then that muscle pulls and opens the way on. A wrong answer never costs a heart.
   Inlined into game.html by build.py. Pictures: assets/muscles (cinematic/muscles/*.py). Voices: cinematic/voice/mtut_gen.py.
   ====================================================================== */
var MUSD = /*__MUSCLES__*/null;                          // assets/muscles/muscles.json: label points on the models, marks on the scans
var MUSV = /*__MUSCLE_VOICE__*/null;                     // assets/audio/muscle_voice.json
var CAT = { size:["size", "#ffcf5a"], place:["position", "#58e0cc"], shape:["shape", "#c8acff"], heads:["heads", "#ffa66a"], job:["job", "#a6ec78"], part:["body part", "#8fd0ff"] };
var GLOSS = [
  ["size", [["maximus / minimus", "greatest / smallest"], ["major / minor", "larger / smaller"], ["magnus", "great"], ["longus / brevis", "long / short"], ["vastus", "very large"]]],
  ["place", [["medialis", "toward the midline"], ["lateralis", "toward the side"], ["anterior / posterior", "front / back"]]],
  ["shape", [["deltoid", "a triangle, like the Greek letter delta"], ["rectus", "straight"], ["obliquus", "slanting"]]],
  ["heads", [["biceps", "two heads"], ["triceps", "three heads"], ["quadriceps", "four heads"]]],
  ["job", [["flexor / extensor", "bends / straightens a joint"], ["adductor", "pulls toward the midline"], ["abductor", "moves away from the midline"]]],
  ["part", [["brachii", "of the arm"], ["femoris", "of the thigh"], ["gluteus", "buttock"], ["gastro + cnemius", "belly + leg"], ["sterno + cleido + mastoid", "sternum + clavicle + mastoid process"]]]
];
var MCOL = { gold:"#ffc21a", teal:"#3fe0cc", violet:"#a97cff" };
// cols: the colours of the model's three muscles, in the order of MUSD.turn. opts: [button, model muscle] (pick) or [name] (name)
var MQ = {
  gmax:{ n:"Gluteus maximus", mod:"CT", prompt:"Which one is gluteus maximus?", cols:["gold", "teal", "violet"], names:["Gluteus maximus", "Gluteus medius", "Gluteus minimus"], pick:["B", "A", "C"], side:"Seen from behind. The three gluteal muscles have been moved apart.",
    where:{ A:"That’s gluteus medius. It sits higher up, and it isn’t the biggest.", C:"That’s gluteus minimus, the smallest of the three." }, hint:"Maximus means the greatest.",
    parts:[["Gluteus", "buttock", "part"], ["maximus", "greatest", "size"]], fact:"The biggest of the three gluteal muscles. It straightens the hip when you stand up or climb stairs.",
    scan:"CT slice through the pelvis, seen from the feet. Gluteus maximus is outlined on both sides.", tag:"", go:"Raise the platform" },
  vl:{ n:"Vastus lateralis", mod:"MRI", prompt:"Which one is vastus lateralis?", cols:["teal", "gold", "violet"], names:["Vastus lateralis", "Vastus medialis", "Rectus femoris"], pick:["A", "C", "B"], side:"Right thigh, from the front.", compass:true,
    where:{ B:"That’s rectus femoris. It runs straight down the front.", C:"That’s vastus medialis, on the inner side." }, hint:"Lateralis means toward the side, away from the midline.",
    parts:[["Vastus", "very large", "size"], ["lateralis", "toward the side", "place"]], fact:"Part of the quadriceps, on the outer side of the thigh. It straightens the knee.",
    scan:"MRI slice across the right thigh, seen from the feet. The front of the thigh is at the top.", tag:"Vastus lateralis", go:"Stretch the bridge" },
  biceps:{ n:"Biceps brachii", mod:"CT", prompt:"Two heads, in the arm. What is this muscle called?", cols:["teal"], names:["Biceps brachii"], opts:["Biceps brachii", "Biceps femoris", "Triceps brachii", "Brachioradialis"], side:"Left arm, from the front.",
    where:{ "Biceps femoris":"It has two heads as well, but femoris means it’s in the thigh.", "Triceps brachii":"That’s in the arm too, but tri means three heads.", Brachioradialis:"That one runs from the arm to the radius, along the forearm." }, hint:"Bi means two. Brachii means of the arm.",
    parts:[["Biceps", "two heads", "heads"], ["brachii", "of the arm", "part"]], fact:"Its two heads, long and short, start at the shoulder. It bends the elbow and turns the palm up.",
    scan:"CT slice across the left upper arm, seen from the feet. The front of the arm is at the top.", tag:"Biceps brachii", go:"Lift the gate" },
  rf:{ n:"Rectus femoris", mod:"MRI", prompt:"Which one is rectus femoris?", cols:["gold", "violet", "teal"], names:["Rectus femoris", "Sartorius", "Adductor longus"], pick:["C", "A", "B"], side:"Right thigh, from the front.",
    where:{ A:"That’s sartorius. It slants right across the thigh.", B:"That’s adductor longus, on the inner side of the thigh." }, hint:"Rectus means straight. Which one runs straight down the front?",
    parts:[["Rectus", "straight", "shape"], ["femoris", "of the thigh", "part"]], fact:"The only quadriceps muscle that crosses both the hip and the knee.",
    scan:"The same MRI slice of the right thigh. The front of the thigh is at the top.", tag:"Rectus femoris", go:"Start the elevator" },
  deltoid:{ n:"Deltoid", mod:"X-ray", prompt:"Which muscle is named after the triangle shape of a Greek letter?", cols:["teal"], names:["Deltoid"], opts:["Deltoid", "Trapezius", "Pectoralis major", "Latissimus dorsi"], side:"Right shoulder, from the side.",
    where:{ Trapezius:"That’s named for its shape too, but it has four sides, and it covers the neck and upper back.", "Pectoralis major":"That’s the large muscle of the chest.", "Latissimus dorsi":"Its name means the widest muscle of the back." }, hint:"The Greek letter delta is drawn as a triangle.",
    parts:[["Delt", "delta, a triangle", "shape"], ["oid", "shaped like", "shape"]], fact:"It caps the shoulder and lifts the arm out to the side.",
    scan:"X-ray of a right shoulder. Muscle shows only as a soft grey shadow beside the bones.", tag:"Deltoid", go:"Raise the arm" },
  triceps:{ n:"Triceps brachii", mod:"CT", prompt:"What is this three-headed muscle of the arm called?", cols:["teal"], names:["Triceps brachii"], opts:["Triceps brachii", "Biceps brachii", "Brachialis", "Quadriceps femoris"], side:"Left arm, from behind.",
    where:{ "Biceps brachii":"Bi means two heads, and it’s on the front of the arm.", Brachialis:"That one lies under the biceps, on the front of the arm.", "Quadriceps femoris":"Quadri means four heads, and femoris means the thigh." }, hint:"Tri means three.",
    parts:[["Triceps", "three heads", "heads"], ["brachii", "of the arm", "part"]], fact:"Its heads are called long, lateral and medial. Together they straighten the elbow.",
    scan:"The same CT slice of the left upper arm. The back of the arm is at the bottom.", tag:"Triceps brachii", go:"Unfold the bridge" },
  scm:{ n:"Sternocleidomastoid", mod:"CT", prompt:"Which name lists the sternum, the clavicle and the mastoid process?", cols:["teal"], names:["Sternocleidomastoid"], opts:["Sternocleidomastoid", "Sternohyoid", "Trapezius", "Masseter"], side:"The neck, from the front and side.",
    where:{ Sternohyoid:"That runs from the sternum to the hyoid bone, so it’s missing two of the clues.", Trapezius:"That covers the neck and upper back. It’s named for its shape.", Masseter:"That’s a chewing muscle, on the side of the jaw." }, hint:"Say the clues in order: sterno, cleido, mastoid.",
    parts:[["Sterno", "sternum (breastbone)", "part"], ["cleido", "clavicle (collarbone)", "part"], ["mastoid", "mastoid process, behind the ear", "part"]], fact:"There is one on each side of the neck. They turn and tilt the head.",
    scan:"CT slice through the neck after contrast, seen from the feet. The front of the neck is at the top.", tag:"Sternocleidomastoid", go:"Turn the stone head" },
  addm:{ n:"Adductor magnus", mod:"MRI", prompt:"Which one is adductor magnus?", cols:["violet", "gold", "teal"], names:["Adductor magnus", "Adductor longus", "Adductor brevis"], pick:["B", "A", "C"], side:"Right thigh, from the front and inner side.",
    where:{ A:"That’s adductor longus, the long one. It lies in front.", C:"That’s adductor brevis, the short one. Turn the model to see more of it." }, hint:"Magnus means great. Which of the three is the biggest?",
    parts:[["Adductor", "pulls toward the midline", "job"], ["magnus", "great", "size"]], fact:"The largest of the adductor muscles. It pulls the thigh in toward the midline.",
    scan:"The same MRI slice of the right thigh. The inner side is on the right of the picture.", tag:"Adductor magnus", go:"Pull the halves together" },
  gastroc:{ n:"Gastrocnemius", mod:"X-ray", prompt:"Which name means “belly of the leg”?", cols:["teal"], names:["Gastrocnemius"], opts:["Gastrocnemius", "Soleus", "Tibialis anterior", "Biceps femoris"], side:"Right lower leg, from behind.",
    where:{ Soleus:"That’s the flat muscle underneath. It’s named after a sole, for its shape.", "Tibialis anterior":"That’s on the front of the shin: anterior means front.", "Biceps femoris":"That’s at the back of the thigh, with two heads." }, hint:"Gaster is Greek for belly, as in gastric.",
    parts:[["Gastro", "belly", "shape"], ["cnemius", "of the leg", "part"]], fact:"The bulge of the calf. It pulls on the heel through the Achilles (calcaneal) tendon.",
    scan:"X-ray of a left ankle from the side. The tendon is the soft grey band behind the ankle.", tag:"Achilles tendon", go:"Load the spring" },
  vm:{ n:"Vastus medialis", mod:"MRI", kick:"THE MUSCLE NAMING MACHINE", prompt:"Which is the large muscle on the medial side of the thigh?", cols:["violet", "gold", "teal"], names:["Vastus medialis", "Vastus lateralis", "Rectus femoris"], opts:["Vastus medialis", "Vastus lateralis", "Rectus femoris"], side:"Right thigh, from the front.", compass:true,
    where:{ "Vastus lateralis":"That’s a large one too, but it’s on the outer side.", "Rectus femoris":"That’s the straight one, down the front of the thigh." }, hint:"Vastus tells you about size. Which word tells you about being closer to the midline?",
    parts:[["Vastus", "very large", "size"], ["medialis", "toward the midline", "place"]], fact:"Part of the quadriceps. It bulges on the inner side, just above the knee.",
    scan:"MRI of the right thigh from the front, down to the knee. The inner side is on the right of the picture.", tag:"Vastus medialis", go:"Raise the last bridge" }
};
var MORD = ["gmax", "vl", "biceps", "rf", "deltoid", "triceps", "scm", "addm", "gastroc", "vm"];

// ---- pictures: fetched when the tutorial starts, then kept
var MIMG = { turn:{}, scan:{}, bg:null, belly:null, go:null };
function loadMuscles(){
  if (MIMG.go) return MIMG.go;
  function one(k, put){ var u = ASSETS[k]; if (!u) return Promise.resolve();
    return fetchMedia(u).then(function(b){ return loadImg(URL.createObjectURL(new Blob([b], { type:/\.jpg/.test(u) ? "image/jpeg" : "image/webp" }))); }).catch(function(){ return loadImg(u); }).then(put, function(){}); }
  var must = [one("mus_bg", function(i){ MIMG.bg = i; }), one("mus_belly", function(i){ MIMG.belly = i; }), one("mus_turn_gmax", function(i){ MIMG.turn.gmax = i; })];
  MIMG.go = Promise.all(must);
  MORD.forEach(function(k){ if (k !== "gmax") one("mus_turn_" + k, function(i){ MIMG.turn[k] = i; musRedraw(k); }); one("mus_scan_" + k, function(i){ MIMG.scan[k] = i; musRedraw(k); }); });
  return MIMG.go;
}
function musRedraw(k){ if (QZ && QZ.q.mus && QZ.q.key === k) musFig(); }

/* ---------------------------------------------------------------- the level */
var MF = { end:0 };
// where things are, in tiles. trig: Jasper starts on the clue. disp: the frame.
var MX = { jas0:12, jas1:53, over:334, exit:344,
  st:[ { q:"gmax", trig:14, disp:20 }, { q:"vl", trig:46, disp:55 }, { q:"biceps", trig:84, disp:91 }, { q:"rf", trig:113, disp:120 }, { q:"deltoid", trig:152, disp:158 },
       { q:"triceps", trig:190, disp:197 }, { q:"scm", trig:212, disp:218 }, { q:"addm", trig:241, disp:247 }, { q:"gastroc", trig:264, disp:271 }, { q:"vm", trig:296, disp:304 } ],
  gaps:[[59, 72], [105, 112], [161, 170], [200, 211], [232, 240], [250, 263], [308, 323]] };
function buildMuscle(){
  LV.id = "mm"; LV.theme = "muscle"; LV.cols = 347; LV.name = "What’s in a Name?"; LV.pageTotal = 0; LV.films = 10; LV.g = new Uint8Array(LV.cols * LV.rows); LV.ents = []; LV.bx0 = 0; LV.bn = 0;
  function G(x0, x1, h){ for (var x = x0; x <= x1; x++) for (var y = 0; y < 14; y++) lvSet(x, y, y >= 14 - h ? 1 : 0); }
  function plat(x, y, n){ for (var i = 0; i < n; i++) lvSet(x + i, y, 2); }
  function pad(m, x, y, n, o){ var e = lvEnt("mover", x, y, Object.assign({ m:m, x:x * T, y:y * T, n:n, k:0, act:false, dur:1.3 }, o)); e.x0 = e.x; e.y0 = e.y; e.nn = n; return e; }
  function toks(x0, x1, y, step){ for (var x = x0; x <= x1; x += step || 2) lvEnt("tok", x, y, {}); }
  G(0, LV.cols - 1, 3); MX.gaps.forEach(function(q){ G(q[0], q[1], 0); });
  LV.pads = {};
  // 1 gluteus maximus: a step rises below a ledge
  G(26, 40, 8); G(41, 42, 5); toks(29, 37, 5); LV.pads.gmax = [pad("rise", 23, 11, 3, { y1:8.5 * T })];
  // 2 vastus lateralis: a bridge stretches out
  LV.pads.vl = [pad("grow", 59, 11, 14, { gone:1 })]; toks(61, 71, 9);
  for (var x = 80; x <= 82; x++) for (var y = 0; y <= 9; y++) lvSet(x, y, 1);                 // a low arch: roll
  // 3 biceps brachii: a gate is lifted
  LV.pads.biceps = [lvEnt("mgate", 97, 10, { m:"biceps", x:97 * T + 8, hw:13, k:0, act:false, dur:1.2 })];
  toks(100, 104, 10); pad("ride", 105, 11, 3, { mx:5 * T, act:true, per:5 }); toks(107, 111, 8);
  // 4 rectus femoris: an elevator
  G(123, 125, 1); G(126, 142, 10); G(143, 147, 7); G(148, 150, 5); LV.pads.rf = [pad("elev", 123, 11, 3, { y1:4 * T, per:6 })]; toks(129, 141, 3, 3);
  // 5 deltoid: an arm swings up; then a tendon to climb
  LV.pads.deltoid = [pad("swing", 161, 11, 10, { gone:1 })]; toks(163, 169, 9);
  for (y = 2; y <= 10; y++) lvSet(181, y, 3); G(182, 187, 8); G(188, 189, 5); toks(183, 187, 5);
  // 6 triceps brachii: a folded bridge straightens
  LV.pads.triceps = [pad("fold", 200, 11, 12, { n:6, dur:1.6 })]; toks(201, 210, 9, 3);
  // 7 sternocleidomastoid: a stone head turns
  LV.pads.scm = [lvEnt("mgate", 224, 10, { m:"scm", x:224 * T + 8, hw:20, k:0, act:false, dur:2 })]; toks(227, 231, 10); plat(234, 10, 2); plat(237, 9, 2);
  // 8 adductor magnus: two halves are pulled together
  LV.pads.addm = [pad("close", 243, 11, 7, { x1:250 * T, side:-1, dur:1.6 }), pad("close", 264, 11, 7, { x1:257 * T, side:1, dur:1.6 })]; toks(252, 262, 9);
  // 9 gastrocnemius: a spring
  G(274, 276, 2); LV.pads.gastroc = [pad("spring", 274, 11, 3, { dur:.8 })]; G(277, 291, 8); G(292, 293, 5); toks(275, 275, 6); toks(281, 291, 5);
  // 10 the Naming Machine: the last bridge
  LV.pads.vm = [pad("raise", 308, 17, 16, { y1:11 * T, dur:2.6 })]; toks(310, 322, 9);
  LV.disp = {}; MX.st.forEach(function(s, i){ LV.disp[s.q] = lvEnt("mdisp", s.disp, 10, { x:s.disp * T + 8, i:i, q:s.q, done:false }); });
  LV.zones = [{ x:44, t:"FASCICLE FIELDS", s:"Muscle Mayhem" }, { x:87, t:"PULLEY GROVE", s:"Muscle Mayhem" }, { x:172, t:"STRIATION STEPS", s:"Muscle Mayhem" }, { x:266, t:"MOTOR POINT", s:"Muscle Mayhem" }];
  LV.tower = { k:0, act:false }; LV.exitX = 1e9; LV.start = { x:3 * T, y:11 * T }; LV.totalTok = LV.ents.filter(function(e){ return e.kind === "tok"; }).length; LV.sinkX = 0;
}
function musEase(k){ return k * k * (3 - 2 * k); }
function musMove(e, dt){                                  // the platforms the muscles work
  var ox = e.x, oy = e.y, u; if (e.sq > 0) e.sq = Math.max(0, e.sq - dt * 2.4);
  if (!e.act) return;
  if (e.k < 1){ e.k = Math.min(1, e.k + dt / e.dur); if (e.k === 1){ SFX.play("clank"); for (var i = 0; i < 12; i++) puff(e.x + Math.random() * e.nn * T, e.y + 2, "#f6e2cc"); } } u = musEase(e.k);
  switch (e.m){
    case "rise": case "raise": e.y = e.y0 + (e.y1 - e.y0) * u; break;
    case "close": e.x = e.x0 + (e.x1 - e.x0) * u; break;
    case "grow": e.n = Math.max(.1, e.nn * u); e.gone = u < .02 ? 1 : 0; break;
    case "swing": e.gone = e.k < 1 ? 1 : 0; break;
    case "fold": e.n = e.k < 1 ? 6 : e.nn; break;
    case "elev": e.t += dt; e.u = (1 - Math.cos(e.t / e.per * 6.283)) / 2; e.y = e.y0 + (e.y1 - e.y0) * e.u; break;
    case "ride": e.t += dt; e.u = (1 - Math.cos(e.t / e.per * 6.283)) / 2; e.x = e.x0 + e.mx * e.u; break;
  }
  if (P.on === e && P.ground){ P.x += e.x - ox; P.y += e.y - oy; }
}
function musEnt(e, dt){
  if (e.kind === "mgate"){
    if (e.act && e.k < 1){ e.k = Math.min(1, e.k + dt / e.dur); if (e.k === 1) SFX.play("clank"); }
    if (e.k < .7 && P.x > e.x - e.hw - 5 && P.x < e.x + e.hw){ P.x = e.x - e.hw - 5; if (P.vx > 0) P.vx = 0; P.roll = 0; }
    return;
  }
  if (!e.done && S.mode === "play" && P.ground && Math.abs(P.x - e.x) < 9 && Math.abs(P.y - e.y) < 4 && S.tut){ P.vx = 0; P.roll = 0; openQuiz(Object.assign({ mus:true, key:e.q }, MQ[e.q]), { kind:"mus", e:e }); }
}
function musPull(q){                                      // the right answer: that muscle contracts
  LV.pads[q].forEach(function(e){ e.act = true; }); SFX.play("grind"); SFX.play("magic"); shakeCam(.5);
}
function shakeCam(t){ MF.end = REDUCED ? 0 : S.t + t; }

/* ---------------------------------------------------------------- the question panel */
function drawTurn(cx, q, frame, W0, names){
  var im = MIMG.turn[q.key], s = im ? im.width / 6 : 420, D = MUSD.turn[q.key][frame], k = W0 / 540;
  cx.imageSmoothingEnabled = true; cx.fillStyle = lin(cx, 0, 0, 0, W0, [[0, "#25304a"], [1, "#131a2a"]]); cx.fillRect(0, 0, W0, W0);
  ell(cx, W0 / 2, W0 * .97, W0 * .36, W0 * .05, "rgba(0,0,0,.28)");
  if (!im){ cx.fillStyle = "#cfd8ea"; cx.font = 22 * k + "px sans-serif"; cx.textAlign = "center"; cx.fillText("Loading the model…", W0 / 2, W0 / 2); return; }
  cx.drawImage(im, frame % 6 * s, Math.floor(frame / 6) * s, s, s, 0, 0, W0, W0);
  if (names){                                              // after the answer: every name, the right one placed first, and none on top of another
    var used = []; D.forEach(function(p){ if (p) used.push([p[0] * W0 - 8 * k, p[1] * W0 - 8 * k, 16 * k, 16 * k]); });
    q.names.forEach(function(n, i){
      var p = D[i]; if (!p) return; var best = !i, x = p[0] * W0, y = p[1] * W0; cx.font = (best ? "700 " : "600 ") + (best ? 25 : 19) * k + "px sans-serif"; cx.textAlign = "left"; cx.textBaseline = "middle";
      var w = cx.measureText(n).width + 16 * k, h = (best ? 34 : 27) * k, at = null, low = 1e9;
      [0, -30, 30, -58, 58, -86, 86].forEach(function(dy){ [x + 18 * k, x - 18 * k - w].forEach(function(bx, sd){
        var by = y + dy * k - h / 2, bad = Math.abs(dy) / 40 + sd * .3 + (bx < 4 || bx + w > W0 - 4 || by < 4 || by + h > W0 - 36 * k ? 50 : 0);
        used.forEach(function(r){ var ox = Math.min(bx + w, r[0] + r[2]) - Math.max(bx, r[0]), oy = Math.min(by + h, r[1] + r[3]) - Math.max(by, r[1]); if (ox > 0 && oy > 0) bad += 20; });
        if (bad < low){ low = bad; at = [bx, by]; } }); });
      var bx = clamp(at[0], 4, W0 - w - 4), by = at[1]; used.push([bx, by, w, h]);
      cx.strokeStyle = MCOL[q.cols[i]]; cx.lineWidth = 2 * k; cx.beginPath(); cx.moveTo(x, y); cx.lineTo(bx > x ? bx : bx + w, by + h / 2); cx.stroke();
      cx.fillStyle = "rgba(12,14,26,.9)"; cx.lineWidth = (best ? 3 : 1.5) * k; cx.beginPath(); cx.rect(bx, by, w, h); cx.fill(); cx.stroke(); cx.fillStyle = best ? "#fff" : "#d6deee"; cx.fillText(n, bx + 8 * k, by + h / 2 + 1);
      ell(cx, x, y, 6 * k, 6 * k, "#0c0e1a"); ell(cx, x, y, 4 * k, 4 * k, MCOL[q.cols[i]]);
    });
  }
  else if (q.pick) q.pick.forEach(function(l, i){ var p = D[i]; if (!p) return; var x = p[0] * W0, y = p[1] * W0; ell(cx, x, y, 19 * k, 19 * k, "#0c0e1a"); ell(cx, x, y, 16 * k, 16 * k, "#fff"); cx.fillStyle = "#0c0e1a"; cx.font = "800 " + 23 * k + "px sans-serif"; cx.textAlign = "center"; cx.textBaseline = "middle"; cx.fillText(l, x, y + 1.5 * k); });
  if (q.compass && Math.min(frame, 24 - frame) <= 3){ cx.font = "700 " + 17 * k + "px sans-serif"; cx.textBaseline = "middle"; cx.fillStyle = "#bfeee6"; cx.textAlign = "left"; cx.fillText("◀ LATERAL (outer)", 12 * k, W0 - 20 * k); cx.textAlign = "right"; cx.fillText("(inner) MEDIAL ▶", W0 - 12 * k, W0 - 20 * k); }
  cx.textBaseline = "alphabetic";
}
function drawScan(cx, q, W0){
  var im = MIMG.scan[q.key], d = MUSD.scan[q.key], f = Math.min(W0 / d.w, W0 / d.h), ox = (W0 - d.w * f) / 2, oy = (W0 - d.h * f) / 2, k = W0 / 540;
  cx.imageSmoothingEnabled = true; cx.fillStyle = "#05070c"; cx.fillRect(0, 0, W0, W0); if (im) cx.drawImage(im, ox, oy, d.w * f, d.h * f);
  cx.lineJoin = "round";
  d.rings.forEach(function(r){ cx.beginPath(); r.forEach(function(p, i){ cx[i ? "lineTo" : "moveTo"](ox + p[0] * f, oy + p[1] * f); }); cx.closePath(); cx.fillStyle = "rgba(63,224,204,.22)"; cx.fill(); cx.lineWidth = 5 * k; cx.strokeStyle = "rgba(0,20,20,.6)"; cx.stroke(); cx.lineWidth = 2.6 * k; cx.strokeStyle = MCOL.teal; cx.stroke(); });
  d.pts.forEach(function(p, i){ var x = ox + p[0] * f, y = oy + p[1] * f; [["rgba(0,20,20,.7)", 7], [MCOL.teal, 3.6]].forEach(function(c){ cx.beginPath(); cx.arc(x, y, 14 * k, 0, 7); cx.strokeStyle = c[0]; cx.lineWidth = c[1] * k; cx.stroke(); }); });
  if (q.tag && d.pts.length){ var p0 = d.pts[0]; cx.font = "700 " + 21 * k + "px sans-serif"; cx.textBaseline = "middle"; cx.textAlign = "left"; var w = cx.measureText(q.tag).width + 16 * k, x = clamp(ox + p0[0] * f - w / 2, 6, W0 - w - 6), y = oy + p0[1] * f + (p0[1] * f > W0 * .75 ? -48 : 20) * k;
    cx.fillStyle = "rgba(4,16,18,.88)"; cx.strokeStyle = MCOL.teal; cx.lineWidth = 2 * k; cx.beginPath(); cx.rect(x, y, w, 30 * k); cx.fill(); cx.stroke(); cx.fillStyle = "#e6fffb"; cx.fillText(q.tag, x + 8 * k, y + 16 * k); cx.textBaseline = "alphabetic"; }
}
function musFig(){
  var q = QZ.q, cx = $("qCv").getContext("2d"), scan = QZ.view === "scan";
  if (scan) drawScan(cx, q, 540); else drawTurn(cx, q, QZ.fr, 540, QZ.done);
  $("qCap").textContent = scan ? q.scan : q.side; $("qTurn").hidden = scan;
  $("qTabs").hidden = !QZ.seen; $("qTab0").setAttribute("aria-pressed", !scan); $("qTab1").setAttribute("aria-pressed", scan); $("qTab1").innerHTML = "Real " + sans(q.mod);
}
function sans(t){ return '<span class="sn">' + t + "</span>"; }           // in the pixel font CT reads as OT
function musTurn(d){ if (QZ && QZ.q.model){ forTurn(d); return; } if (!QZ || !QZ.q.mus || QZ.view === "scan") return; QZ.fr = ((QZ.fr + d) % 24 + 24) % 24; musFig(); }
function openMus(q, ctx){
  QZ = { q:q, ctx:ctx, tries:0, done:false, right:false, view:"model", fr:q.key === "addm" ? 4 : 0, seen:false };
  S.mode = "quiz"; hint(""); hidePrompt(); KEY = {}; PAD = {}; MUS.duck(true);
  $("quiz").classList.remove("film", "wide"); $("quiz").classList.add("mus");
  $("qKick").textContent = q.kick || "MUSCLE " + (ctx.e.i + 1) + " OF 10"; $("qPrompt").textContent = q.prompt; $("qFb").innerHTML = ""; $("qGo").hidden = true;
  var qc = $("qCv"); qc.width = qc.height = 540; qc.style.aspectRatio = "1/1"; qc.setAttribute("role", "img"); qc.setAttribute("aria-label", "3D model. " + q.side);
  var box = $("qOpts"); box.innerHTML = ""; box.hidden = false; box.classList.toggle("three", !!q.pick);
  var list = q.pick ? q.pick.map(function(l, i){ return { o:l, i:i }; }).sort(function(a, b){ return a.o < b.o ? -1 : 1; }) : shuffle(q.opts).map(function(n){ return { o:n }; });
  list.forEach(function(it, n){ var b = document.createElement("button"); b.dataset.o = it.o; b.innerHTML = q.pick ? '<i class="sw" style="background:' + MCOL[q.cols[it.i]] + '"></i><b>' + it.o + "</b> " + q.cols[it.i] : "<kbd>" + (n + 1) + "</kbd>" + esc(it.o); b.onclick = function(){ answer(b); }; box.appendChild(b); });
  $("quiz").classList.add("on"); SFX.play("select"); musFig(); barkHost();
  setTimeout(function(){ if (QZ && QZ.q === q && box.firstChild) box.firstChild.focus({ preventScroll:true }); }, 30);
}
function musAnswer(b){
  var q = QZ.q, o = b.dataset.o, right = o === (q.pick ? q.pick[0] : q.n), i = QZ.ctx.e.i; QZ.tries++;
  if (!right){
    b.disabled = true; SFX.play("wrong"); S.wrong++;
    $("qFb").innerHTML = '<b class="n">Not quite.</b> ' + esc(q.where[o]) + " <span>" + esc(q.hint) + "</span>";
    if (q.key === "vm" && QZ.tries === 1){ barkEnd(); bark("mm_h"); } else bark("w_" + (1 + S.wrong % 3), true);
    return;
  }
  QZ.done = QZ.right = true; QZ.ctx.e.done = true; SFX.play("right"); S.named++; if (QZ.tries === 1) S.first++; hud();
  $("qOpts").hidden = true; $("qPrompt").textContent = q.n + "!";
  $("qFb").innerHTML = '<div class="nm">' + q.parts.map(function(p){ var c = CAT[p[2]]; return '<div style="--c:' + c[1] + '"><b>' + esc(p[0]) + "</b><span>" + esc(p[1]) + "</span><small>" + c[0] + "</small></div>"; }).join("") + "</div><p>" + esc(q.fact) + "</p>";
  $("qGo").innerHTML = "See it on a real " + sans(q.mod) + " &#9654;"; $("qGo").hidden = false; $("qGo").focus({ preventScroll:true });
  musFig(); barkEnd(); say_live("Correct: " + q.n); bark("m" + (i === 9 ? "m" : i + 1) + "_r");
}
function musNext(){                                       // the big button: first the scan, then on with the level
  if (QZ.view !== "scan" && !QZ.seen){ QZ.seen = true; QZ.view = "scan"; musFig(); SFX.play("flash"); $("qGo").innerHTML = esc(QZ.q.go) + " &#9654;"; $("qPrompt").innerHTML = esc(QZ.q.n) + ", on a real " + sans(QZ.q.mod); barkEnd(); bark("m" + (QZ.ctx.e.i === 9 ? "m" : QZ.ctx.e.i + 1) + "_s"); return; }
  var e = QZ.ctx.e; $("quiz").classList.remove("on", "mus"); $("qOpts").hidden = false; $("qOpts").classList.remove("three"); $("qTurn").hidden = $("qTabs").hidden = true; QZ = null; S.mode = "play"; MUS.duck(!!S.bark); barkHost();
  S.cp = { x:P.x, y:P.y }; musPull(e.q); say_live(MQ[e.q].n + " contracts");
}
function barkHost(){                                      // a line that is being spoken moves with the player, into the panel and out again
  var b = S.bark, q = QZ && QZ.q.mus; $("qSay").hidden = !(b && q); if (!b) return;
  if (q){ b.el = "qSayT"; $("dlg").classList.remove("on", "bark"); $("qSayP").src = b.L.who === "jasper" ? ASSETS.jas_port0 || "" : heroPort(); $("qSayN").textContent = WHO[b.L.who].name; $("qSayN").style.color = WHO[b.L.who].col; }
  else { b.el = "dlgText"; b.pf = -1; $("dlgPort").src = b.L.who === "jasper" ? ASSETS.jas_port0 || "" : heroPort(); $("dlgName").textContent = WHO[b.L.who].name; $("dlgName").style.color = WHO[b.L.who].col; $("dlg").classList.remove("done", "top"); $("dlg").classList.add("on", "bark"); }
}
(function(){                                              // drag to turn the model; tap a muscle to choose it
  var c = $("qCv"), at = null, moved = 0;
  c.addEventListener("pointerdown", function(e){ if (!QZ || !(QZ.q.mus || QZ.q.model) || QZ.view === "scan") return; at = e.clientX; moved = 0; c.setPointerCapture(e.pointerId); });
  c.addEventListener("pointermove", function(e){ if (at === null || !QZ) return; var st = c.getBoundingClientRect().width / 26, n = Math.trunc((e.clientX - at) / st); if (n){ at += n * st; moved += Math.abs(n); musTurn(-n); } });
  c.addEventListener("pointerup", function(e){
    if (at === null) return; at = null; if (moved || !QZ || !QZ.q.pick || QZ.done) return;
    var q = QZ.q, im = MIMG.turn[q.key]; if (!im) return; var r = c.getBoundingClientRect(), s = im.width / 6, t = mk(1, 1), tx = t.getContext("2d"), u = (e.clientX - r.left) / r.width, v = (e.clientY - r.top) / r.height, hit = -1;
    MUSD.turn[q.key][QZ.fr].forEach(function(p, i){ if (p && Math.hypot(p[0] - u, p[1] - v) < .04) hit = i; });          // on a letter
    if (hit < 0){ tx.drawImage(im, (QZ.fr % 6 + u) * s, (Math.floor(QZ.fr / 6) + v) * s, 1, 1, 0, 0, 1, 1); var p = tx.getImageData(0, 0, 1, 1).data, R = p[0], Gn = p[1], B = p[2];
      if (p[3] > 128) hit = q.cols.indexOf(B > R + 25 && Gn > R + 40 ? "teal" : B > Gn + 50 ? "violet" : R > B + 90 && Gn > B + 60 ? "gold" : ""); }
    if (hit >= 0) Array.prototype.forEach.call($("qOpts").children, function(b){ if (b.dataset.o === q.pick[hit]) answer(b); });
  });
  c.addEventListener("pointercancel", function(){ at = null; });
  $("qL").onclick = function(){ musTurn(1); }; $("qR").onclick = function(){ musTurn(-1); };
  $("qTab0").onclick = function(){ QZ.view = "model"; musFig(); }; $("qTab1").onclick = function(){ QZ.view = "scan"; musFig(); };
  $("glB").innerHTML = GLOSS.map(function(g0){ var c0 = CAT[g0[0]]; return '<section style="--c:' + c0[1] + '"><h4>' + c0[0] + "</h4>" + g0[1].map(function(w){ return "<div><b>" + w[0] + "</b><span>" + w[1] + "</span></div>"; }).join("") + "</section>"; }).join("");
  $("bGloss").onclick = function(){ this.blur(); gloss(true); }; $("glX").onclick = function(){ gloss(false); }; $("qGl").onclick = function(){ gloss(true); };
})();
function gloss(on){                                       // the name clues: open at any time, and the game waits
  var c = $("gloss"); if (on === c.classList.contains("on")) return;
  if (on){ if (S.mode !== "play" && S.mode !== "quiz") return; S.gl = S.mode; if (S.mode === "play") S.mode = "gloss"; KEY = {}; PAD = {}; c.classList.add("on"); $("glX").focus({ preventScroll:true }); }
  else { c.classList.remove("on"); if (S.mode === "gloss") S.mode = "play"; else if (S.mode === "quiz" && QZ){ var f = QZ.done ? $("qGo") : $("qOpts").firstChild; if (f) f.focus({ preventScroll:true }); } }
}

/* ---------------------------------------------------------------- the story */
Object.assign(PROMPTS, {
  mframe:{ t:"NAME THE MUSCLE", acts:[], s:"Walk up to the frame" },
  mstep:{ t:"JUMP", acts:["jump"], s:"Use the step to reach the ledge" },
  mroll:{ t:"ROLL", acts:["roll"], s:"Roll under the low arch" },
  mride:{ t:"JUMP", acts:["jump"], s:"Ride the pad across" },
  melev:{ t:"RIDE", acts:[], s:"Stand on the pad and let the fibres lift you" },
  mclimb:{ t:"CLIMB", acts:["up"], s:"Climb the tendon, then jump right" },
  mspring:{ t:"SPRING", acts:[], s:"Step on the pad, and steer right in the air" },
  mon:{ t:"ONWARD", acts:["right"], s:"Walk on into Muscle Mayhem" }
});
function jasPuff(x, y, face, on){                         // he arrives, and leaves, in a swirl of gold dust, as in the film
  if (on) S.jas = { x:x, y:y, face:face, tx:null, spd:34, anim:0, behind:0, bt:0, tapT:0, k:false, a:0, at:1 }; else if (S.jas) S.jas.at = 0;
  var j = S.jas; if (!j) return; SFX.play(on ? "magic" : "whoosh");
  for (var i = 0; i < 46; i++){ var a = Math.random() * 6.28, r = 4 + Math.random() * 16; S.parts.push({ x:j.x + Math.cos(a) * r, y:j.y - 15 + Math.sin(a) * r * 1.2, vx:-Math.sin(a) * 30, vy:Math.cos(a) * 26 - 12, life:.5 + Math.random() * .6, col:Math.random() < .5 ? "#fff2a8" : "#ffcf3a", s:1 }); }
}
async function runMuscleTutorial(){
  loadLevel("mm"); S.tut = { alive:true, skip:false, doorReady:false, hit:false, hitT:-99, wrongT:-99 };
  S.named = S.first = S.wrong = S.tokens = S.kos = 0; S.hearts = 3; hud();
  var me = S.tut, gy = 11 * T; $("bGloss").hidden = false;
  function live(){ return S.tut === me && tutLive(); }
  function tutWait(fn){ return waitFor(function(){ return !live() || fn(); }); }
  function after(secs){ var t0 = S.t; return tutWait(function(){ return S.t - t0 >= secs; }); }
  function quiet(){ return waitFor(function(){ return !S.bark; }); }
  async function says(){ for (var i = 0; i < arguments.length; i++){ if (!live()) return; await bark(arguments[i]); } }
  loadVO(); MUS.track("muscle"); S.mode = "intro"; S.cam = 0;
  await Promise.race([loadMuscles(), new Promise(function(r){ setTimeout(r, 12000); })]);
  if (S.tut !== me) return false;
  buildLevelArt(); $("bSkip").hidden = false; $("bSkip").textContent = "Skip tutorial ▸▸"; S.mode = "play";
  S.jas = { x:MX.jas0 * T, y:gy, face:-1, tx:null, spd:34, anim:0, behind:0, bt:0, tapT:0, k:false, a:1, at:1 };
  banner("MUSCLE MAYHEM", "Tendon Gate"); await fade(0);
  await after(.5); await says("mi_1", "mi_2", "mi_3", "mi_4");
  if (live()) jasWalk((MX.st[0].disp - 2) * T);
  // the ten frames: a clue as the player comes up, which breaks off as soon as the question is answered
  async function station(i, tipK, tipTo){
    var s = MX.st[i], e = LV.disp[s.q], id = "m" + (i === 9 ? "m" : i + 1);
    await tutWait(function(){ return P.x > s.trig * T || e.done; }); if (!live()) return;
    S.cp = { x:(s.trig + 1) * T, y:gy }; await waitFor(function(){ return !S.bark || e.done; });
    if (live() && !e.done && !QZ) showPrompt("mframe");
    for (var c of ["_a", "_b"]) if (live() && !e.done) await bark(id + c);
    await tutWait(function(){ return e.done && S.mode === "play"; }); if (!live()) return;
    hidePrompt(); if (tipK){ showPrompt(tipK); tutWait(function(){ return P.x > tipTo * T; }).then(function(){ if (S.promptK === tipK) hidePrompt(); }); }
  }
  async function tip(x0, x1, k){ await tutWait(function(){ return P.x > x0 * T; }); if (!live()) return; S.cp = { x:x0 * T, y:P.ground ? P.y : gy }; showPrompt(k); await tutWait(function(){ return P.x > x1 * T && P.ground; }); if (live() && S.promptK === k) hidePrompt(); }
  tip(76, 83, "mroll"); tip(101, 113, "mride"); tip(176, 182, "mclimb");
  await station(0, "mstep", 26);
  await tutWait(function(){ return P.x > 30 * T; }); if (live()) jasPuff(0, 0, 0, false);
  await tutWait(function(){ return !S.jas || S.jas.a <= 0; }); await tutWait(function(){ return P.x > 43 * T; });
  if (live()) jasPuff(MX.jas1 * T, gy, -1, true);
  await station(1);
  await quiet(); var near = P.x < 74 * T; if (near) await says("m2_go"); if (live()) jasPuff(0, 0, 0, false); await after(.8); if (near) await says("m2_gone"); if (live()) S.jas = null;
  await station(2); await station(3, "melev", 126); await station(4); await station(5); await station(6); await station(7); await station(8, "mspring", 278); await station(9);
  // the overlook
  await tutWait(function(){ return P.x > (MX.over - 6) * T && P.ground; }); if (!live()) return S.tut === me;
  S.cp = { x:P.x, y:gy }; await quiet(); jasPuff(MX.over * T, gy, -1, true); await after(.9);
  if (live()){ S.mode = "intro"; P.vx = 0; P.face = 1; KEY = {}; PAD = {}; }
  await says("me_1", "me_2", "me_3", "me_4");
  if (live()){ LV.tower.act = true; SFX.play("grind"); shakeCam(.8); S.jas.look = true; } await after(1.3);
  await says("me_5", "me_6"); if (S.jas) S.jas.look = false;
  if (live()) $("dlgPort").classList.add("here"); await says("me_7"); $("dlgPort").classList.remove("here");
  await says("me_8", "me_9", "me_10");
  if (live()){ S.mode = "play"; showPrompt("mon"); }
  await tutWait(function(){ return P.x > MX.exit * T; });
  if (live()){ S.mode = "intro"; P.vx = 0; hidePrompt(); unlock("muscle"); }
  return S.tut === me;
}
// World 2: the film, then the tutorial, then its results
async function startWorld2(film){
  S.seenIntro = true; S.mode = "intro"; S.fade = S.fadeTo = 1; loadMuscles();
  if (film && M1_TIMING && ASSETS.m1_video){ await videoCutscene(M1_TIMING, ASSETS.m1_video, false); S.fade = S.fadeTo = 1; }
  if (ED){ $("edBar").hidden = false; $("edNext").textContent = "Next muscle ▶"; }
  if (!await runMuscleTutorial()) return false;
  var done = S.named, first = S.first; S.mode = "intro"; barkEnd(); hidePrompt(); SFX.play("clear"); await fade(1, 1.6);
  endTutorial(); $("edBar").hidden = true; if (!S.reached.w2 || !S.reached["2-1"]){ S.reached.w2 = S.reached["2-1"] = true; save("reached", S.reached); }
  $("endT").textContent = done >= 10 ? "Tutorial complete!" : "Tutorial skipped"; $("eSub").textContent = "MUSCLE MAYHEM · WHAT’S IN A NAME?";
  $("eStats").innerHTML = [["MUSCLES NAMED", done + "/10"], ["FIRST TIME", first + "/10"], ["TOKENS", S.tokens + "/" + LV.totalTok]].map(function(s){ return "<div><span>" + s[0] + "</span><b>" + s[1] + "</b></div>"; }).join("");
  $("eMarks").innerHTML = MARKERS.filter(function(m){ return S.unlocked[m.id]; }).map(function(m){ return '<div class="on"><img alt="" src="' + MARKIMG[m.id] + '">' + m.title + "</div>"; }).join("");
  $("eNext").textContent = "Next: 2-1 " + LEVELS["2-1"].name + ". " + LEVELS["2-1"].about + "."; $("eAgain").innerHTML = "Next level &#9654;"; S.after = "2-1";
  S.mode = "end"; S.fadeTo = .2; $("end").classList.add("on"); setTimeout(function(){ $("eAgain").focus({ preventScroll:true }); }, 30);
  return true;
}
function edNextMuscle(){                                  // editor: to the next frame that hasn't been answered
  if (S.mode !== "play") return; var s = MX.st.filter(function(q){ return !LV.disp[q.q].done; }), q = s[0];
  if (q && Math.abs(P.x - LV.disp[q.q].x) < 90){ LV.disp[q.q].done = true; S.named++; hud(); musPull(q.q); q = s[1]; }
  MX.st.forEach(function(w){ if (LV.disp[w.q].done) LV.pads[w.q].forEach(function(e){ e.act = true; }); });
  resetPlayer({ x:(q ? q.disp - 4 : MX.over - 8) * T, y:11 * T }); S.cp = { x:P.x, y:P.y }; S.cam = clamp(P.x - W / 2, 0, LV.cols * T - W);
}

/* ---------------------------------------------------------------- drawing */
// a muscle belly between two points, pale tendon at each end. k: 0 at rest, 1 contracted (shorter and thicker). w: how thick at rest
function drawBelly(c, x0, y0, x1, y1, w, k){
  var L = Math.hypot(x1 - x0, y1 - y0), im = MIMG.belly; if (L < 2) return;
  c.save(); c.translate(x0, y0); c.rotate(Math.atan2(y1 - y0, x1 - x0));
  if (im){ c.imageSmoothingEnabled = true; var f = clamp(Math.round(k * 5), 0, 5), h = w * 1.62; c.drawImage(im, 5, f * 120, 590, 120, 0, -h / 2, L, h); c.imageSmoothingEnabled = false; }
  else { c.fillStyle = "#f2dcc6"; c.fillRect(0, -1.2, L, 2.4); ell(c, L / 2, 0, L * (.32 - .06 * k), w * (.5 + .16 * k), "#d8645c"); }
  c.restore();
}
function padSlab(c, x, y, w){                             // what the player stands on: a strap of muscle edged with tendon
  if (w < 1) return; c.fillStyle = "#5a2430"; c.fillRect(x - .7, y - .7, w + 1.4, 9); c.fillStyle = "#f8e6d2"; c.fillRect(x, y, w, 2.4); c.fillStyle = "#d9665e"; c.fillRect(x, y + 2.4, w, 3.6); c.fillStyle = "#b44450"; for (var i = 2; i < w - 1; i += 4) c.fillRect(x + i, y + 2.4, 1.2, 3.6); c.fillStyle = "#e3c4aa"; c.fillRect(x, y + 6, w, 1.6);
}
function bonePost(c, x, y0, y1){ c.fillStyle = "#6b4a42"; c.fillRect(x - 3.6, y0, 7.2, y1 - y0); c.fillStyle = lin(c, x - 3, 0, x + 3, 0, [[0, "#f8ead2"], [.6, "#dfc4a2"], [1, "#a98468"]]); c.fillRect(x - 3, y0, 6, y1 - y0); ell(c, x - 2.4, y0, 3.6, 3, "#f2e0c4"); ell(c, x + 2.4, y0, 3.6, 3, "#dcc2a0"); }
function tendon(c, pts, w){ strokeP(c, pts, "#7a5048", (w || 2) + 1.2); strokeP(c, pts, "#f6e4d0", w || 2); }
function drawMus(e, cam){
  var x = e.x - cam, y = e.y, w = e.n * T, u = musEase(e.k), i, live_ = e.act ? 1 : 0, br = .06 * Math.sin(S.t * 1.3 + e.x0), cx = x + w / 2;
  switch (e.m){
    case "rise": case "elev": var k = e.m === "elev" ? (e.u || 0) : u;
      bonePost(g, x - 7, 14, 11 * T); bonePost(g, x + w + 7, 14, e.m === "elev" ? 4 * T : 6 * T); g.fillStyle = "#6b4a42"; g.fillRect(x - 12, 9, w + 24, 8); g.fillStyle = "#f2e0c4"; g.fillRect(x - 11, 10, w + 22, 3); g.fillStyle = "#cfae90"; g.fillRect(x - 11, 13, w + 22, 3);
      if (e.m === "rise") drawBelly(g, cx, 16, cx, y - 8, 26, k + br); else for (i = -1; i <= 1; i++) drawBelly(g, cx + i * 13, 16, cx + i * 13, y - 8, 11, k + br);
      tendon(g, [[cx, y - 10], [x + 3, y + 1]], 1.8); tendon(g, [[cx, y - 10], [x + w - 3, y + 1]], 1.8); if (e.m === "elev") tendon(g, [[cx - 13, y - 9], [cx + 13, y - 9]], 2); padSlab(g, x, y, w); break;
    case "ride": tendon(g, [[e.x0 - cam - 6, 26], [e.x0 - cam + e.mx + w + 6, 26]], 1.4); drawBelly(g, cx, 26, cx, y - 5, 12, .4 + .4 * Math.sin(S.t * 1.25)); tendon(g, [[cx, y - 7], [x + 3, y + 1]], 1.4); tendon(g, [[cx, y - 7], [x + w - 3, y + 1]], 1.4); padSlab(g, x, y, w); break;
    case "grow": var a = x, b = x + e.nn * T; bonePost(g, a - 5, y - 4, y + 26); bonePost(g, b + 5, y - 4, y + 26); var sag = (1 - u) * 26;
      for (i = 0; i < 3; i++){ g.save(); g.globalAlpha = .35 + .65 * Math.max(.4, u); drawBelly(g, a, y + 9 + i * 5, a + (b - a) / 2, y + 10 + i * 6 + sag, 11, u); drawBelly(g, a + (b - a) / 2, y + 10 + i * 6 + sag, b, y + 9 + i * 5, 11, u); g.restore(); }
      if (e.act) padSlab(g, x, y, w); break;
    case "swing": var an = (1 - u) * 1.32, Lw = e.nn * T, ex = x + Math.cos(an) * Lw, ey = y + 4 + Math.sin(an) * Lw; bonePost(g, x - 9, 46, y + 6); drawBelly(g, x - 9, 50, x + Math.cos(an) * Lw * .55, y + 2 + Math.sin(an) * Lw * .55, 24, u + br);
      if (e.k >= 1) padSlab(g, x, y, Lw); else { g.save(); g.translate(x, y); g.rotate(an); padSlab(g, 0, 0, Lw); g.restore(); } ell(g, x, y + 4, 6, 6, "#6b4a42"); ell(g, x, y + 4, 5, 5, "#f2e0c4"); break;
    case "fold": var hf = 6 * T, f = Math.PI * (1 - u) * .97; drawBelly(g, x - 6, y + 13, x + hf + 5, y + 11, 17, u + br); padSlab(g, x, y, hf); if (e.k >= 1) padSlab(g, x + hf, y, hf); else { g.save(); g.translate(x + hf, y); g.rotate(-f); if (f > 1.57){ g.scale(1, -1); g.translate(0, 0); } padSlab(g, 0, 0, hf); g.restore(); } ell(g, x + hf, y + 4, 6.4, 6.4, "#6b4a42"); ell(g, x + hf, y + 4, 5.2, 5.2, "#f2e0c4"); break;
    case "close": var g0 = 250 * T - cam, g1 = 264 * T - cam; g.save(); g.beginPath(); g.rect(g0, 0, g1 - g0, H); g.clip(); if (e.side < 0){ var o = LV.pads.addm[1], xa = Math.max(g0, x + w - 12), xb = Math.min(g1, o.x - cam + 12); drawBelly(g, xa, y + 17, Math.max(xb, xa + 30), y + 17, 26, u + br); tendon(g, [[g0, y + 17], [xa, y + 17]], 2.4); tendon(g, [[xb, y + 17], [g1, y + 17]], 2.4); } padSlab(g, x, y, w); g.restore(); break;
    case "spring": var q = e.sq || 0, up = 3 * Math.sin(S.t * 3) * e.k; bonePost(g, x - 5, y - 52, y); drawBelly(g, x - 5, y - 48, x + 6, y + 3, 20, Math.max(u * .55, q) + br); padSlab(g, x, y + q * 4, w); if (e.k >= 1) for (i = 0; i < 3; i++){ g.fillStyle = "rgba(63,224,204," + (.8 - i * .22) + ")"; poly(g, [[cx - 5, y - 8 - i * 8 - up], [cx, y - 13 - i * 8 - up], [cx + 5, y - 8 - i * 8 - up]], g.fillStyle); } break;
    case "raise": var l = x - 9, r = x + w + 9; [[l, x + 10], [r, x + w - 10], [l, x + w * .32], [r, x + w * .68]].forEach(function(p, n){ drawBelly(g, p[0], 34, p[1], y + 2, n < 2 ? 18 : 15, u + br); }); bonePost(g, l, 30, 11 * T); bonePost(g, r, 30, 11 * T); padSlab(g, x, y, w); if (u < 1){ g.fillStyle = "rgba(255,240,180," + .4 * Math.sin(Math.PI * u) + ")"; g.fillRect(x, y - 8, w, 8); } break;
  }
}
function drawMusEnt(e, cam){
  var x = e.x - cam, gy = 11 * T;
  if (e.kind === "mgate"){
    var u = musEase(e.k);
    if (e.m === "biceps"){                                 // two heads, one tendon, and a slab that swings up like a forearm
      var b = gy - u * 62; g.fillStyle = "#6b4a42"; g.fillRect(x - 28, 0, 56, 12); g.fillStyle = "#e9d2b4"; g.fillRect(x - 27, 0, 54, 10);
      drawBelly(g, x - 11, 10, x - 1, b - 66, 17, u); drawBelly(g, x + 11, 10, x + 1, b - 66, 17, u); tendon(g, [[x, b - 72], [x, b - 60]], 3.4);
      g.fillStyle = "#5a2430"; g.fillRect(x - 13, b - 64, 26, 64); g.fillStyle = lin(g, x - 12, 0, x + 12, 0, [[0, "#f3dcc0"], [.5, "#e2b896"], [1, "#a8745e"]]); g.fillRect(x - 12, b - 63, 24, 62);
      g.fillStyle = "rgba(120,60,50,.35)"; for (var i = 1; i < 6; i++) g.fillRect(x - 12, b - 63 + i * 10.5, 24, 1); ell(g, x, b - 34, 6, 6, "#3fe0cc"); ell(g, x, b - 34, 4, 4, "#1d7a70"); return;
    }
    var s = Math.min(1, u * 1.6), dn = Math.max(0, (u - .55) / .45) * 100, hy = gy - 52 + dn, wd = 21 - 3 * Math.sin(Math.PI * s);       // the stone head: it looks at you, turns, and sinks away
    g.save(); g.beginPath(); g.rect(x - 60, 0, 120, gy); g.clip();
    g.fillStyle = "#6b4a42"; g.fillRect(x - 23, hy + 28, 46, 40); g.fillStyle = lin(g, x - 22, 0, x + 22, 0, [[0, "#e9cba8"], [1, "#a87862"]]); g.fillRect(x - 22, hy + 29, 44, 40); g.fillStyle = "#f6e4d0"; g.fillRect(x - 22, hy + 29, 44, 3);
    ell(g, x, hy, wd + 1, 30, "#6b4a42"); ell(g, x, hy, wd, 29, lin(g, x - wd, hy - 26, x + wd, hy + 26, [[0, "#f8e4c8"], [.55, "#dcb394"], [1, "#96665a"]]));
    var fx = s * 17; [-8, 8].forEach(function(o){ var ex = x + o + fx; if (Math.abs(ex - x) < wd - 3){ ell(g, ex, hy - 5, 3.6 * (1 - s * .4), 3, "#5a3a38"); ell(g, ex + s, hy - 5, 1.6, 1.8, "#3fe0cc"); g.fillStyle = "#8a5c50"; g.fillRect(ex - 4, hy - 11, 8 * (1 - s * .4), 1.8); } });
    poly(g, [[x + fx * 1.25 - 2, hy - 4], [x + fx * 1.35 + 2 + s * 4, hy + 6], [x + fx * 1.2 - 3, hy + 6]], "#b98870"); strokeP(g, [[x + fx - 6, hy + 14], [x + fx, hy + 15.5], [x + fx + 5 - s * 2, hy + 14]], "#6b4038", 1.6);
    [-1, 1].forEach(function(d){ drawBelly(g, x + d * 5, hy + 40, x + d * 20 + s * 5 * -d, hy + 1, d < 0 ? 12 : 9, d < 0 ? s : 0); }); g.restore(); return;
  }
  // a frame: bone uprights, a tendon rope, and the muscle's own model inside
  var gl = .5 + .5 * Math.sin(S.t * 3), big = e.q === "vm" ? 1.35 : 1, fw = 34 * big, fh = 36 * big, top = gy - fh - 12, im = MIMG.turn[e.q];
  if (!e.done){ g.fillStyle = "rgba(63,224,204," + (.12 + .12 * gl) + ")"; g.beginPath(); g.ellipse(x, top + fh / 2, fw * .85, fh * .8, 0, 0, 7); g.fill(); }
  bonePost(g, x - fw / 2, top - 3, gy); bonePost(g, x + fw / 2, top - 3, gy); g.fillStyle = "#4a2230"; g.fillRect(x - fw / 2 + 2, top, fw - 4, fh); g.fillStyle = lin(g, 0, top, 0, top + fh, [[0, "#2c3a58"], [1, "#161d30"]]); g.fillRect(x - fw / 2 + 3.4, top + 1.4, fw - 6.8, fh - 2.8);
  if (im){ g.imageSmoothingEnabled = true; g.drawImage(im, 0, 0, im.width / 6, im.width / 6, x - fw / 2 + 3, top + (fh - fw + 6) / 2, fw - 6, fw - 6); g.imageSmoothingEnabled = false; }
  g.lineWidth = 1.4; g.strokeStyle = e.done ? "#ffcf3a" : "rgba(63,224,204," + (.6 + .4 * gl) + ")"; g.strokeRect(x - fw / 2 + 3, top + 1, fw - 6, fh - 2);
  g.fillStyle = "#3a1c28"; g.beginPath(); g.arc(x, top - 6, 7, 0, 7); g.fill(); g.fillStyle = e.done ? "#ffcf3a" : "#3fe0cc"; g.beginPath(); g.arc(x, top - 6, 5.8, 0, 7); g.fill(); g.fillStyle = "#1c1420"; g.font = "700 8px 'Pixelify Sans', sans-serif"; g.textAlign = "center"; g.fillText(e.done ? "✓" : "?", x, top - 3.2);
  if (e.q === "vm") ["VASTUS LATERALIS", "VASTUS MEDIALIS", "RECTUS FEMORIS"].forEach(function(n, i){ var on = e.done && i === 1, py = gy - 62 + i * 17; g.fillStyle = "#6b4a42"; g.fillRect(x + 29, py, 66, 13); g.fillStyle = on ? "#3fe0cc" : "#f0d8b8"; g.fillRect(x + 30, py + 1, 64, 11); g.fillStyle = "#3a1c28"; g.font = "600 6.4px 'Pixelify Sans', sans-serif"; g.fillText(n, x + 62, py + 8.8); });
}
// behind the level: the film's own landscape, then a slow row of living muscles, then the near fields
function drawMusBack(cam){
  g.fillStyle = "#f0a878"; g.fillRect(0, 0, W, H); var im = MIMG.bg;
  if (im){ g.imageSmoothingEnabled = true; var w = im.width * H / im.height; g.drawImage(im, snap(-(w - W) * clamp(S.cam / (LV.cols * T - W), 0, 1)), 0, w, H); }
  g.fillStyle = "rgba(247,190,150,.16)"; g.fillRect(0, 0, W, H);
  var span = 260, off = S.cam * .34; for (var i = Math.floor(off / span) - 1; i * span < off + W + span; i++){
    var h = hash2(i, 5) % 1, x = i * span - off + 40 * h, p = (S.t / 5.2 + h) % 1, k = p < .32 ? musEase(p / .32) : p < .42 ? 1 : 1 - musEase(Math.min(1, (p - .42) / .4)); g.globalAlpha = .82;          // one slow pull every five seconds
    drawBelly(g, x, 206, x + 66, 96 + 20 * h, 40, k); drawBelly(g, x + 24, 210, x + 98, 112 + 20 * h, 32, k * .8); [['#a8705e', 4.2], ['#f4dcc4', 3]].forEach(function(q){ g.strokeStyle = q[0]; g.lineWidth = q[1]; g.beginPath(); g.moveTo(x + 62, 98 + 20 * h); g.bezierCurveTo(x + 100, 70 + 20 * h, x + 160, 90, x + 196, 210); g.stroke(); }); g.globalAlpha = 1; }
  g.fillStyle = lin(g, 0, 120, 0, H, [[0, "rgba(250,206,170,0)"], [1, "rgba(250,206,170,.55)"]]); g.fillRect(0, 120, W, H - 120);
  g.imageSmoothingEnabled = false; if (BG.muNear) tileBg(BG.muNear, .62);
}
function drawMusFront(cam){                               // the far platform that rises at the end
  var t = LV.tower; if (!t) return; if (t.act){ if (!t.t0) t.t0 = S.t; t.k = Math.min(1, (S.t - t.t0) / 2.2); } var u = musEase(t.k), x = 334.6 * T - cam; if (x > W + 60) return;
  var y = 250 - u * 178; [0, 26, 52].forEach(function(d, i){ drawBelly(g, x + d, -10, x + d, y, 20, u); }); g.fillStyle = "#6b4a42"; g.fillRect(x - 17, y - 1, 86, 14); padSlab(g, x - 16, y, 84); g.fillStyle = "#e8bd98"; g.fillRect(x - 12, y + 8, 76, 5); g.fillStyle = "#58b8a4"; g.fillRect(x - 16, y - 2, 84, 2.4);
}
function musNear(){                                       // the near hills, shared with 2-1
  if (!BG.muNear) BG.muNear = layer(512, H, function(x){
    var rnd = mulberry(77); for (var n = 0; n < 2; n++){ var base = n ? 186 : 170, cA = n ? "#d98a72" : "#e9a98a", cB = n ? "#c06a62" : "#d58f78"; x.beginPath(); x.moveTo(0, H); for (var i = 0; i <= 512; i += 4) x.lineTo(i, base + Math.sin(i / 512 * 6.283 * (n + 2) + n * 2) * 9 + Math.sin(i / 512 * 6.283 * 5) * 3); x.lineTo(512, H); x.fillStyle = lin(x, 0, base - 10, 0, H, [[0, cA], [1, cB]]); x.fill();
      x.save(); x.clip(); for (var j = 0; j < 9; j++){ x.beginPath(); for (i = 0; i <= 512; i += 6) x[i ? "lineTo" : "moveTo"](i, base + 3 + j * 7 + Math.sin(i / 512 * 6.283 * (n + 2) + n * 2) * (9 - j * .5) + Math.sin(i / 512 * 6.283 * 5) * 3); x.strokeStyle = "rgba(150,60,66,.2)"; x.lineWidth = 1.4; x.stroke(); } x.restore(); }
    for (i = 0; i < 90; i++){ var px = rnd() * 500 + 6, py = 190 + rnd() * 22; for (j = -1; j <= 1; j++) strokeP(x, [[px, py], [px + j * 2.4, py - 4 - rnd() * 4]], rnd() < .7 ? "#5fb4a2" : "#d8606a", .8); }
  });
}
function musArt(){
  musNear();
  var c = mk(LV.cols * T * RS, H * RS), x = c.getContext("2d"), rnd = mulberry(91), tx, ty, i; x.scale(RS, RS); x.lineCap = "round"; x.lineJoin = "round";
  function st(a, b){ return a < 0 || a >= LV.cols || b >= LV.rows || (b >= 0 && LV.g[b * LV.cols + a] === 1); }
  function top(a){ for (var b = LV.rows - 1; b >= 0; b--) if (!st(a, b)) return b + 1; return 0; }
  MX.gaps.forEach(function(q){ x.fillStyle = lin(x, 0, 11 * T, 0, H, [[0, "rgba(110,40,60,0)"], [1, "rgba(80,26,50,.85)"]]); x.fillRect(q[0] * T, 11 * T, (q[1] - q[0] + 1) * T, H - 11 * T); });
  x.save(); x.beginPath(); for (tx = 0; tx < LV.cols; tx++) for (ty = 0; ty < LV.rows; ty++) if (st(tx, ty)) x.rect(tx * T, ty * T, T, T); x.clip();                                     // the rock: warm bands, like the film's
  for (tx = 0; tx < LV.cols; tx++) if (st(tx, 13)){ var y0 = top(tx) * T; x.fillStyle = lin(x, 0, y0, 0, y0 + 96, [[0, "#eebd98"], [.35, "#dd9a7c"], [1, "#a0584f"]]); x.fillRect(tx * T, y0, T + .5, H - y0); }
  for (tx = 80; tx <= 82; tx++){ x.fillStyle = lin(x, 0, 0, 0, 160, [[0, "#c65a56"], [1, "#e48a74"]]); x.fillRect(tx * T, 0, T + .5, 160); }
  for (i = 0; i < 26; i++){ x.beginPath(); for (var wx = 0; wx <= LV.cols * T; wx += 5) x[wx ? "lineTo" : "moveTo"](wx, i * 9 + Math.sin(wx * .031 + i * 1.7) * 3.4 + Math.sin(wx * .083 + i) * 1.6); x.strokeStyle = i % 2 ? "rgba(255,232,205,.32)" : "rgba(140,62,58,.26)"; x.lineWidth = i % 3 ? 1.3 : 2.4; x.stroke(); }
  x.restore();
  for (tx = 0; tx < LV.cols; tx++) for (ty = 0; ty < LV.rows; ty++){                            // edges, and the striped path along the top
    var X = tx * T, Y = ty * T, v = LV.g[ty * LV.cols + tx];
    if (v === 1){
      if (!st(tx - 1, ty)){ x.fillStyle = "#6b3238"; x.fillRect(X, Y, 1, T); x.fillStyle = "rgba(255,240,220,.5)"; x.fillRect(X + 1, Y, 1.2, T); }
      if (!st(tx + 1, ty)){ x.fillStyle = "#6b3238"; x.fillRect(X + T - 1, Y, 1, T); x.fillStyle = "rgba(90,30,40,.3)"; x.fillRect(X + T - 3, Y, 2, T); }
      if (ty + 1 < LV.rows && !st(tx, ty + 1)){ x.fillStyle = "#6b3238"; x.fillRect(X, Y + T - 1, T, 1); x.fillStyle = "#f6e2cc"; x.fillRect(X, Y + T - 3.4, T, 2.4); }
      if (ty > 0 && !st(tx, ty - 1)){
        x.fillStyle = "#fbeedd"; x.fillRect(X, Y, T, 1.8); x.fillStyle = "#d8625c"; x.fillRect(X, Y + 1.8, T, 5); x.fillStyle = "#b8444e"; for (i = 0; i < T; i += 4) x.fillRect(X + i + .6, Y + 1.8, 1.3, 5); x.fillStyle = "rgba(255,190,170,.4)"; x.fillRect(X, Y + 3, T, .8); x.fillStyle = "#f3dcc4"; x.fillRect(X, Y + 6.8, T, 1.8); x.fillStyle = "rgba(90,30,40,.25)"; x.fillRect(X, Y + 8.6, T, 1.6);
        if (rnd() < .55) for (i = 0; i < 5; i++){ var gx = X + 3 + rnd() * 10; strokeP(x, [[gx, Y + .6], [gx + (rnd() - .5) * 5, Y - 3 - rnd() * 5]], rnd() < .72 ? (rnd() < .5 ? "#3f9a8a" : "#78cbb8") : "#d04a58", 1); }
        if (rnd() < .09){ gx = X + 8; strokeP(x, [[gx, Y], [gx + 1, Y - 12]], "#f2dcc6", 1); ell(x, gx + 1, Y - 13, 2.6, 2.6, "#2c8f86"); ell(x, gx + .6, Y - 13.5, 1.8, 1.8, "#9ff5ea"); }
      }
    } else if (v === 2){ padSlab(x, X, Y, T); if (LV.g[ty * LV.cols + tx - 1] !== 2){ tendon(x, [[X + 3, Y], [X + 9, 0]], 1.5); } else tendon(x, [[X + 13, Y], [X + 7, 0]], 1.5); }
    else if (v === 3){ x.fillStyle = "#7a5048"; x.fillRect(X + 5, Y, 6, T); x.fillStyle = lin(x, X + 5.6, 0, X + 10.4, 0, [[0, "#fff4e4"], [1, "#d8b698"]]); x.fillRect(X + 5.6, Y, 4.8, T); strokeP(x, [[X + 6, Y + 3], [X + 10, Y + 7]], "rgba(150,90,80,.6)", .8); strokeP(x, [[X + 6, Y + 11], [X + 10, Y + 15]], "rgba(150,90,80,.6)", .8); }
  }
  // the compass by the second frame: which way is lateral, which is medial, on a right leg seen from the front
  var sx = 49 * T, sy = 11 * T; bonePost(x, sx, sy - 34, sy); x.fillStyle = "#6b4a42"; x.fillRect(sx - 34, sy - 48, 68, 17); x.fillStyle = "#f4e0c4"; x.fillRect(sx - 33, sy - 47, 66, 15); x.fillStyle = "#3a1c28"; x.font = "600 6.4px 'Pixelify Sans', sans-serif"; x.textAlign = "center"; x.fillText("◀ LATERAL", sx - 15, sy - 40.5); x.fillText("MEDIAL ▶", sx + 15, sy - 34.6); x.fillStyle = "#c0564e"; x.fillRect(sx - .4, sy - 46, .8, 13);
  // a pair of bellies hangs either side of the first path: the Tendon Gate
  [[1, 26], [8, 22]].forEach(function(q){ bonePost(x, q[0] * T, 20, 11 * T); }); tendon(x, [[1 * T, 22], [4.5 * T, 34], [8 * T, 22]], 3); drawBelly(x, 1 * T, 30, 8 * T, 30, 20, .3);
  x.fillStyle = "#6b4a42"; x.fillRect(342 * T, 6.2 * T, 5 * T, 16); x.fillStyle = "#f4e0c4"; x.fillRect(342 * T + 1, 6.2 * T + 1, 5 * T, 14); x.fillStyle = "#3a1c28"; x.font = "700 9px 'Pixelify Sans', sans-serif"; x.fillText("LEVEL 1 ▶", 344.6 * T, 6.2 * T + 11); bonePost(x, 344.5 * T, 7.2 * T, 11 * T);
  return c;
}
function markMuscle(){
  return bake(16, 16, function(R){
    R(1, 7, 3, 2, "#f6e4d0"); R(12, 7, 3, 2, "#f6e4d0"); R(4, 5, 8, 6, "#d8625c"); R(5, 4, 6, 8, "#d8625c"); R(6, 3, 4, 10, "#e47a6e"); R(5, 6, 6, 1, "#b0404c"); R(5, 9, 6, 1, "#b0404c"); R(6, 4, 3, 1, "#f4a898");
  });
}
