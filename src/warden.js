/* ======================================================================
   THE WILD WARDEN: the secret boss behind the Nerve Gate (after 1-10).
   One heart for each of the twelve cranial nerves. Hearts 12 to 5 go to questions with turning models (tools/fossil/nerves);
   the last four go to his ultimate, the Twelve Pathways, where the right lane is the answer.
   He lives in S.boss with who "ww" and has his own steps and drawing; the shared parts (bar, questions, wrong answers) are the 1-11 boss engine.
   Beating him gives the Acorn of Revelation (src/acorn.js) and sets the saved flag "warden", which a secret scene will use.
   ====================================================================== */
var WWV = /*__WARDEN_VOICE__*/null;            // assets/audio/warden_voice.mp3 (cinematic/voice/warden_gen.py)
WHO.warden = { name:"The Wild Warden", col:"#7ff0e6" };
S.warden = load("warden", false);              // beaten: the secret scene to follow can use this
S.gateMet = load("gate", false);               // the gate has been seen, so the title screen offers the fight
S.lieutSeen = load("lieutSeen", false);         // the lieutenants' scene has played
if (FORD) Object.keys(FORD).forEach(function(k){ if (/^cn_/.test(k)) FNERVE[k] = ""; });
var NERVES = "Olfactory Optic Oculomotor Trochlear Trigeminal Abducens Facial Vestibulocochlear Glossopharyngeal Vagus Accessory Hypoglossal".split(" ");
var ROMAN = "I II III IV V VI VII VIII IX X XI XII".split(" ");
function cnq(k, caption, prompt, options, explain, more){ return Object.assign(qs("x", prompt, options, explain, "ff_cn_" + k), { model:"cn_" + k, caption:"3D model: " + caption }, more || {}); }
FIGHTS.ww = { hearts:12, name:"The Wild Warden", title:"THE WILD WARDEN", sub:"Guardian of the twelve pathways", music:"warden", port:"ww_port", sets:[
  { kick:"CRANIAL NERVES", moves:["acorn", "acorn"], steps:[
    cnq("i", "the floor of the skull, seen from above and behind. The front is at the top.", "The gold nerve carries smell. Which part of the skull do its fibres pass through?", ["Cribriform plate", "Optic canal", "Foramen rotundum", "Superior orbital fissure", "Foramen ovale"], "The olfactory nerve (CN I) sends fine fibres through the cribriform plate of the ethmoid. Its bulb and tract lie just above."),
    cnq("ii", "the skull cut open, seen from above. The eyes are at the top.", "The gold nerve carries sight. Which opening does it use to leave the orbit?", ["Optic canal", "Superior orbital fissure", "Inferior orbital fissure", "Foramen rotundum", "Cribriform plate"], "The optic nerve (CN II) goes through the optic canal with the ophthalmic artery. The two nerves meet behind it, at the chiasm.") ] },
  { kick:"CRANIAL NERVES", moves:["acorn2", "acorn", "acorn2"], steps:[
    cnq("viii", "the right side of the skull floor, seen from inside. Gold: CN VIII.", "Two cranial nerves enter the internal acoustic meatus together. Which two?", ["VII and VIII", "V and VI", "IX and X", "VIII and IX", "III and IV"], "The facial nerve (VII) and the vestibulocochlear nerve (VIII) enter the internal acoustic meatus. VIII ends in the inner ear. VII carries on, and leaves through the stylomastoid foramen.", { scan:"ff_fo_iam" }),
    cnq("xii", "the skull and tongue, seen from the side and below.", "The gold nerve moves the tongue. Which opening does it leave the skull through?", ["Hypoglossal canal", "Jugular foramen", "Stylomastoid foramen", "Foramen magnum", "Foramen ovale"], "The hypoglossal nerve (CN XII) has a canal of its own, the hypoglossal canal, in the occipital bone.") ] },
  { kick:"SKULL BASE", moves:["tail", "acorn2"], steps:[
    cnq("iii", "the right orbit, cut open from the side. The front is on the right.", "The gold nerve lifts the eyelid and works most of the muscles that move the eye. Which opening does it enter the orbit through?", ["Superior orbital fissure", "Optic canal", "Inferior orbital fissure", "Foramen rotundum", "Supraorbital foramen"], "The oculomotor nerve (CN III) enters the orbit through the superior orbital fissure, with CN IV, CN VI and V1."),
    cnq("v", "the three branches of the right trigeminal nerve (CN V), from the side.", "The pink branch goes to the lower jaw. Which opening does it leave the skull through?", ["Foramen ovale", "Foramen rotundum", "Superior orbital fissure", "Foramen spinosum", "Stylomastoid foramen"], "The mandibular nerve (V3, pink) uses the foramen ovale. V2 (green) uses the foramen rotundum, and V1 (gold) the superior orbital fissure.") ] },
  { kick:"SKULL BASE", moves:["pounce", "tail", "pounce"], steps:[
    cnq("vii", "the right facial nerve (CN VII) on the face, from the side.", "The gold nerve works the muscles of the face. It enters the bone by the internal acoustic meatus. Where does it leave the skull?", ["Stylomastoid foramen", "Jugular foramen", "Foramen ovale", "Carotid canal", "Mastoid foramen"], "The facial nerve (CN VII) leaves through the stylomastoid foramen, between the styloid and mastoid processes."),
    cnq("ix", "the skull base, seen from below. The front is at the top.", "Three nerves leave through the same opening, beside the foramen magnum. Which three?", ["IX, X and XI", "X, XI and XII", "VII, VIII and IX", "VIII, IX and X", "III, IV and VI"], "CN IX (gold), X (green) and XI (pink) leave through the jugular foramen. CN XII has its own canal.") ] },
  { kick:"THE TWELVE PATHWAYS", moves:["snare", "path"], steps:[] }
] };
BSAY.ww = { open:"ww_open", right:["ww_right1", "ww_right2", "ww_right3"], wrong:["ww_wrong1", "ww_wrong2", "ww_wrong3"], ko:"ww_ko", at:{ 8:"ww_8", 4:"ww_4", 1:"ww_1" } };
// the ultimate: n is the answer (0 = CN I), o the wrong lanes, c the clues (a second one for a second try)
var PATHS = [
  { k:"iv", n:3, o:[2, 5, 1], c:["Enters the orbit by the superior orbital fissure, to work one muscle: the superior oblique.", "Through the superior orbital fissure. It is the only one that leaves the back of the brainstem."], e:"CN IV, the trochlear nerve, goes through the superior orbital fissure to the superior oblique muscle." },
  { k:"vi", n:5, o:[3, 2, 6], c:["Enters the orbit by the superior orbital fissure, to work one muscle: the lateral rectus.", "Through the superior orbital fissure. It turns the eye outwards."], e:"CN VI, the abducens nerve, goes through the superior orbital fissure to the lateral rectus muscle." },
  { k:"x", n:9, o:[8, 10, 11], c:["Leaves by the jugular foramen, then wanders down to the heart and the gut.", "Out through the jugular foramen. Its name is Latin for wandering."], e:"CN X, the vagus nerve, leaves through the jugular foramen and runs down through the neck to the chest and abdomen." },
  { k:"xi", n:10, o:[9, 8, 11], c:["Leaves by the jugular foramen, to work trapezius and sternocleidomastoid.", "Out through the jugular foramen. It helps you shrug your shoulders."], e:"CN XI, the accessory nerve, leaves through the jugular foramen. It works trapezius and sternocleidomastoid." }
];
// his holes: middle, radius, how big he is inside. The middle pair are the eyes of the skull.
var HOLES = [{ x:30, y:158, r:15, s:.72 }, { x:96, y:112, r:16, s:.78 }, { x:173, y:84, r:9.5, s:.5 }, { x:211, y:84, r:9.5, s:.5 }, { x:288, y:112, r:16, s:.78 }, { x:354, y:158, r:15, s:.72 }];
function holeLip(h){ return h.y + h.r * .86; }
var PX = W / 2, PY = 118;                      // where he floats for the Twelve Pathways
function sigAt(i){ var a = Math.PI * (1.10 - 1.20 * i / 11); return { x:PX + Math.cos(a) * 163, y:116 - Math.sin(a) * 66 }; }

function buildBurrow(){
  LV.id = "ww"; LV.name = "The Warden’s Burrow"; LV.theme = "boss"; LV.cols = 24; LV.rows = 14; LV.g = new Uint8Array(24 * 14); LV.ents = []; LV.films = 0; LV.bx0 = 0; LV.bn = 0; LV.hutX = LV.exitX = 1e9; LV.pageTotal = 0; LV.totalTok = 0; LV.chase = []; LV.stones = []; LV.pits = []; LV.teeth = []; LV.rumble = false;
  for (var i = 0; i < 24; i++) for (var j = 12; j < 14; j++) LV.g[j * 24 + i] = 1;
  [4, 5, 6, 17, 18, 19].forEach(function(c){ LV.g[9 * 24 + c] = 2; });          // the two root shelves in the painting
  LV.start = { x:62, y:GY };
}
function wwRound(b){
  b.st = "idle"; b.t = 0; b.pre = false; b.hole = -1; b.sc = 1; b.path = null; b.hop = null; b.x = P.x < W / 2 ? 300 : 84; b.y = GY; b.dir = P.x < b.x ? -1 : 1; wpOff();
  if (b.round === 4){ if (!b.pq) b.pq = shuffle(PATHS).map(function(q){ return { q:q, n:0 }; }); b.moves = ["snare", "path"]; if (SFX.ctx) MUS.track("pathways"); }
}
// the turning models are big pictures: unpack them ahead of time, off the main thread, so nothing hitches when they appear
function wwReady(k){ var im = FIM[k] && FIM[k].b; if (im && im.decode) im.decode().catch(function(){}); }
function wwSay(id, opt){ bark(id, opt !== false); }
function wwHop(b, x, y, s, d, h, then){ b.hop = { x0:b.x, y0:b.y, s0:b.sc, x1:x, y1:y, s1:s, d:d, h:h, then:then }; b.hole = -1; if (Math.abs(x - b.x) > 2) b.dir = x < b.x ? -1 : 1; go(b, "hop"); SFX.play("jump"); }
function wwInto(b){                                        // into the nearest hole, then out of another
  if (b.hole >= 0){ go(b, "in"); return; }
  var n = 0; HOLES.forEach(function(h, i){ if (Math.hypot(h.x - b.x, h.y - b.y) < Math.hypot(HOLES[n].x - b.x, HOLES[n].y - b.y)) n = i; });
  wwHop(b, HOLES[n].x, holeLip(HOLES[n]), HOLES[n].s, .5, 26, function(){ b.hole = n; go(b, "in"); });
}
function wwPick(b){
  var far = P.x < W / 2 ? 5 : 0, a = b.move === "pounce" ? [2, 3] : b.move === "tail" ? [far] : b.move === "path" ? [2, 3] : [1, 2, 3, 4]; a = a.filter(function(i){ return i !== b.hole || a.length === 1; });
  return a[Math.floor(Math.random() * a.length)];
}
function wwStep(b, dt){
  var h = HOLES[b.hole], hot = b.round, u, i;
  switch (b.st){
    case "idle": if (b.hole < 0) b.dir = P.x < b.x ? -1 : 1;
      if (b.t > .55){ var m = b.moves.shift(); if (m){ b.move = m; wwInto(b); } else if (!b.haz.length) wwHop(b, clamp(b.x, 126, 258), GY, 1, .6, 30, function(){ go(b, "tired"); SFX.play("stomp"); shake(b, .25); }); } break;
    case "hop": var q = b.hop; u = Math.min(1, b.t / q.d); b.x = q.x0 + (q.x1 - q.x0) * u; b.y = q.y0 + (q.y1 - q.y0) * u - Math.sin(u * Math.PI) * q.h; b.sc = q.s0 + (q.s1 - q.s0) * u; if (u === 1){ b.hop = null; q.then(); } break;
    case "in": if (b.t > .42){ b.to = wwPick(b); for (i = 0; i < 8; i++) puff(h.x + (Math.random() - .5) * h.r * 2, holeLip(h), "#8a6a48"); b.hole = -2; go(b, "eyes"); } break;
    case "eyes": if (!b.n){ b.n = 1; SFX.play("rattle"); } h = HOLES[b.to]; if (Math.random() < dt * 14) S.parts.push({ x:h.x + (Math.random() - .5) * h.r * 2, y:h.y - h.r, vx:(Math.random() - .5) * 26, vy:8, life:.8, col:Math.random() < .5 ? "#7ab040" : "#4a7a28", s:1.6, g:60 });
      if (b.t > (hot > 2 ? .55 : .75)){ b.hole = b.to; b.x = h.x; b.y = holeLip(h); b.sc = h.s; b.dir = P.x < b.x ? -1 : 1; go(b, { acorn:"aim", acorn2:"aim", tail:"tailOut", pounce:"mark", snare:"snare", path:"pathUp" }[b.move]); } break;
    // 01 Acorn Barrage
    case "aim": b.dir = P.x < b.x ? -1 : 1; if (!b.n){ b.n = 1; tipOnce("wwA", "ACORN BARRAGE", "The gold marks show where they land"); b.land = shuffle([-46, 0, 46]).map(function(o){ return clamp(P.x + o, 14, W - 14); }); if (!b.said1){ b.said1 = 1; wwSay("ww_acorn"); } }
      if (b.t < .45) b.land[1] += (clamp(P.x, 14, W - 14) - b.land[1]) * Math.min(1, dt * 6);
      if (b.t > .85){ b.land.forEach(function(x, j){ b.haz.push({ k:"nut", x0:b.x + b.dir * 9, y0:b.y - 18, x1:x, t:-.12 * j, d:[.72, .92, 1.15][j], h:[4, 26, 50][j], back:b.move === "acorn2", x:b.x, y:b.y - 18 }); }); SFX.play("whoosh"); go(b, "threw"); } break;
    case "threw": if (b.t > .8 && !b.haz.some(function(q){ return q.k === "nut"; })) go(b, "idle"); break;
    // 02 Tail Tornado
    case "tailOut": var ex = b.hole === 0 ? 34 : W - 34; wwHop(b, ex, GY, 1, .45, 22, function(){ b.dir = ex < W / 2 ? 1 : -1; go(b, "wind"); SFX.play("stomp"); }); break;
    case "wind": if (!b.n){ b.n = 1; tipOnce("wwT", "TAIL TORNADO", "Get up on a root shelf"); if (!b.said2){ b.said2 = 1; wwSay("ww_tail"); } } if (b.t > 1.15){ go(b, "spin"); SFX.play("whoosh"); } break;
    case "spin": b.x += b.dir * (62 + hot * 6) * dt; if (P.y > GY - 36){ var away = P.x < b.x ? -1 : 1; if (Math.abs(P.x - b.x) < 170) P.x = clamp(P.x + away * 42 * dt, 9, W - 9); }
      if (Math.floor(b.t * 2.2) !== b.n){ b.n = Math.floor(b.t * 2.2); SFX.play("whoosh"); }
      if (P.inv <= 0 && hitBox(b.x, GY - 42, GY, 14)) hurt(b.x);
      if (Math.random() < dt * 34){ var la = Math.random() * 6.28; S.parts.push({ x:b.x + Math.cos(la) * 26, y:GY - 4 - Math.random() * 42, vx:-Math.sin(la) * 90, vy:-30, life:.6, col:["#7ab040", "#a8d060", "#6ff0f0"][Math.floor(Math.random() * 3)], s:1.8 }); }
      if (b.dir > 0 ? b.x > W - 32 : b.x < 32) go(b, "spun"); break;
    case "spun": if (b.t > .8) go(b, "idle"); break;
    // 05 Canopy Pounce
    case "mark": if (!b.n){ b.n = 1; b.tx = P.x; tipOnce("wwP", "CANOPY POUNCE", "Move when the ring stops"); if (!b.said3){ b.said3 = 1; wwSay("ww_pounce"); } } b.dir = P.x < b.x ? -1 : 1;
      if (b.t < .95) b.tx += (clamp(P.x, 16, W - 16) - b.tx) * Math.min(1, dt * 9); if (b.t > 1.35){ b.x0 = b.x; b.y0 = b.y; b.dir = b.tx < b.x ? -1 : 1; b.hole = -1; go(b, "dive"); SFX.play("whoosh"); } break;
    case "dive": u = Math.min(1, b.t / .4); b.x = b.x0 + (b.tx - b.x0) * u; b.y = b.y0 + (GY - b.y0) * u * u; b.sc = .5 + .5 * u; if (P.inv <= 0 && u > .55 && hitBox(b.x, b.y - 28, b.y, 11)){ hurt(b.x); }
      if (u === 1){ b.y = GY; SFX.play("stomp"); shake(b, .4); for (i = 0; i < 14; i++) puff(b.x + (Math.random() - .5) * 30, GY, "#c8b48a"); go(b, "stun"); } break;
    case "stun": if (b.t > 1.25) go(b, "idle"); break;
    // 04 Nerve Snare
    case "snare": if (!b.n){ b.n = 1; tipOnce("wwS", "NERVE SNARE", "Get out of the glowing patches before they close"); if (!b.said4){ b.said4 = 1; wwSay("ww_snare"); } SFX.play("magic");
        var ax = clamp(P.x, 34, W - 34), bx = ax < W / 2 ? ax + 92 + Math.random() * 70 : ax - 92 - Math.random() * 70; [ax, clamp(bx, 34, W - 34)].forEach(function(x){ b.haz.push({ k:"snare", x:x, w:56, t:0 }); }); }
      if (b.t > 1.4) go(b, "idle"); break;
    case "tired": if (!b.pre){ b.pre = true; var stp = b.F.sets[b.round].steps[b.queue[0]]; if (stp) wwReady(stp.model); } if (!b.haz.length && b.t > .3){ go(b, "open"); wwSay(BSAY.ww.open); say_live("The Warden is dizzy. Touch him."); } break;
    // 03 The Twelve Pathways
    case "pathUp": wwHop(b, PX, PY + 14, 1, .7, 16, function(){ b.path = { ph:"light", t:0, lit:0, k:0, lanes:null }; wwReady("cn_" + b.pq[0].q.k); go(b, "path"); SFX.play("rumble"); shake(b, .5); wwSay(b.pathN ? "ww_path3" : "ww_path1", false); b.pathN = (b.pathN || 0) + 1; }); break;
    case "path": wwPath(b, dt); break;
  }
  if (b.st !== "path") b.dim = Math.max(0, (b.dim || 0) - dt * 1.6);
  wwHaz(b, dt);
}
function wwHaz(b, dt){
  for (var i = b.haz.length - 1; i >= 0; i--){ var h = b.haz[i], gone = false; h.t += dt;
    if (h.k === "nut"){
      if (h.st === "back"){ var u2 = Math.min(1, h.t / .75); h.x = h.x1 + (h.x0 - h.x1) * u2; h.y = GY - 5 + (h.y0 - GY + 5) * u2 - Math.sin(u2 * Math.PI) * 9; gone = u2 === 1; }
      else if (h.st === "rest"){ h.x = h.x1; h.y = GY - 5; if (h.t > (h.back ? .75 : .3)){ if (h.back){ h.st = "back"; h.t = 0; SFX.play("whoosh"); if (!b.said5){ b.said5 = 1; wwSay("ww_acorn2"); } } else { gone = true; for (var k = 0; k < 6; k++) puff(h.x, GY - 3, "#d89a48"); } } }
      else { var u = clamp(h.t / h.d, 0, 1); h.x = h.x0 + (h.x1 - h.x0) * u; h.y = h.y0 + (GY - 5 - h.y0) * u - 4 * h.h * u * (1 - u); if (u === 1){ h.st = "rest"; h.t = 0; SFX.play("clack"); for (k = 0; k < 4; k++) puff(h.x, GY, "#c8b48a"); } }
      if (h.t > 0 && h.st !== "rest" && P.inv <= 0 && S.mode === "play" && hitBox(h.x, h.y - 4, h.y + 4, 4)){ hurt(h.x); gone = true; }
    } else {                                               // snare: drawn at 0, sticky from .9, shut at 2.7
      var on = Math.abs(P.x - h.x) < h.w / 2 && P.y > GY - 14;
      if (h.t > .9 && h.t < 2.7 && on) P.slow = Math.max(P.slow || 0, .08);
      if (h.t > 2.7 && !h.shut){ h.shut = true; SFX.play("clank"); shake(b, .2); if (on && P.inv <= 0 && S.mode === "play") hurt(P.x + P.face); }
      gone = h.t > 3.3;
    }
    if (gone) b.haz.splice(i, 1);
  }
}

/* --- the Twelve Pathways: light in order, choose, fire, the hologram --- */
function wwPath(b, dt){
  var p = b.path; p.t += dt; p.k = Math.min(1, p.k + dt * 1.4); b.dim = Math.min(1, (b.dim || 0) + dt * 1.4); b.x = PX; b.y = PY + 14 + Math.sin(S.t * 2) * 2; b.dir = 1; b.sc = 1; b.hole = -1;
  if (p.ph === "light"){
    var n = clamp(Math.floor((p.t - .7) / .16), 0, 12); if (n > p.lit){ p.lit = n; wwTone(n); }
    if (p.t > 3.2){ var e = b.pq[0], q = e.q; p.q = q; p.lanes = shuffle([q.n].concat(q.o)); p.ph = "choose"; p.t = 0; p.T = b.pathN === 1 ? 17 : 14; b.hand = 1; wpAsk(p, q.c[Math.min(e.n, q.c.length - 1)]); wwSay("ww_path2"); if (b.pathN === 1) banner("CHOOSE YOUR PATHWAY", "Stand in the lane of the right nerve"); }
  } else if (p.ph === "choose"){
    p.lane = clamp(Math.floor(P.x / 96), 0, 3); wpTick(p); if (p.t >= p.T){ p.ph = "fire"; p.t = 0; p.ok = p.lanes[p.lane] === p.q.n; SFX.play("grind"); }
  } else if (p.ph === "fire"){
    if (!p.shot) p.lane = clamp(Math.floor(P.x / 96), 0, 3);                     // a last step still counts, until the light falls
    if (p.t > .5 && !p.shot){ p.shot = true; p.ok = p.lanes[p.lane] === p.q.n; SFX.play("rumble"); SFX.play("magic"); shake(b, .8); if (!p.ok){ S.wrong++; S.asked++; bossSay(pickSay(b, "wrong")); hurt(P.x + P.face, true); if (S.mode !== "play"){ wpOff(); return; } } }
    if (p.ok && p.t > 1.05 && !p.hit){ p.hit = true; SFX.play("right"); shake(b, .5); bossRight(); b.roundHp = b.hp; for (var i = 0; i < 26; i++) spark(b.x, b.y - 18); }
    if (p.t > 1.9){ p.ph = "show"; p.t = 0; p.at = S.t; S.mode = "intro"; P.vx = 0; P.roll = 0; wpShow(p, function(){ if (S.boss !== b || b.path !== p) return; wpOff(); S.mode = "play"; KEY = {}; PAD = {}; wwPathEnd(b, p); }); }
  }
}
function wwPathEnd(b, p){
  var e = b.pq.shift(); b.path = null;
  if (b.hp <= 0){ wwHop(b, PX, GY, 1, .5, 6, function(){ SFX.play("stomp"); shake(b, .6); bossWon(); }); return; }
  if (!p.ok){ e.n++; b.pq.push(e); b.moves = ["acorn", "path"]; } else b.moves = [["snare", "path"], ["snare", "pounce", "path"], ["tail", "snare", "path"], ["snare", "acorn2", "path"]][4 - b.hp];
  if (p.ok && S.hearts < 3 && b.hp === 2){ S.hearts++; hud(true); }
  wwHop(b, PX, GY, 1, .5, 6, function(){ go(b, "stun"); SFX.play("stomp"); });
}
function wwTone(n){ if (!SFX.on || !SFX.ensure()) return; var f = 330 * Math.pow(2, [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 28][n - 1] / 12); SFX.tone(f, f, .32, "triangle", .06); SFX.tone(f * 2, f * 2, .2, "sine", .03); }
// the words of the ultimate are page elements, so they stay readable on a phone
function wpAsk(p, clue){
  $("wpL").innerHTML = p.lanes.map(function(n, i){ return '<span style="left:' + (12.5 + 25 * i) + '%"><b>CN ' + ROMAN[n] + "</b>" + NERVES[n] + "</span>"; }).join("");
  $("wpK").textContent = "WHICH NERVE?"; $("wpQ").textContent = clue; $("wpGo").hidden = true; $("wpT").hidden = false; $("wp").className = "wpath on"; say_live("Which nerve? " + clue + " Lanes from left to right: " + p.lanes.map(function(n){ return NERVES[n]; }).join(", "));
}
function wpTick(p){ $("wpB").style.width = Math.max(0, 100 * (1 - p.t / p.T)) + "%"; Array.prototype.forEach.call($("wpL").children, function(s, i){ s.classList.toggle("me", i === p.lane); }); }
function wpShow(p, done){
  $("wpL").innerHTML = ""; $("wpK").textContent = p.ok ? "CORRECT: CN " + ROMAN[p.q.n] : "NOT QUITE: IT WAS CN " + ROMAN[p.q.n]; $("wpQ").textContent = p.q.e + (p.ok ? "" : " This one will come back."); $("wpT").hidden = true; $("wp").className = "wpath on " + (p.ok ? "yes" : "no");
  var g1 = $("wpGo"); g1.hidden = false; g1.innerHTML = "Carry on &#9654;"; g1.onclick = function(){ g1.onclick = null; SFX.play("select"); done(); }; say_live($("wpK").textContent + ". " + $("wpQ").textContent); setTimeout(function(){ if (!g1.hidden) g1.focus({ preventScroll:true }); }, 350);
}
function wpOff(){ $("wp").className = "wpath"; $("wpL").innerHTML = ""; }

/* --- after a round, a knock-out, the end --- */
function wwWon(b){
  b.round++; b.roundHp = b.hp; S.cp = null; if (S.hearts < 3){ S.hearts++; hud(true); }
  bossRound(); P.inv = 1.2; banner(b.round === 2 ? "SKULL BASE" : b.round === 4 ? "THE TWELVE PATHWAYS" : "ROUND " + (b.round + 1), b.round === 4 ? "The last four hearts" : b.hp + " hearts to go");
}
function wwRetry(){                                        // knocked out in an optional fight: she can always walk away
  var b = S.boss; S.mode = "intro"; b.st = "wait"; b.haz = [];
  wwPanel("Knocked out!", "The Warden still has " + b.roundHp + (b.roundHp === 1 ? " heart." : " hearts.") + " Try again from here, or leave the burrow and come back " + (S.lieutSeen ? "another day." : "before you beat Katrina."), "Try again", "Leave").then(function(r){
    if (S.boss !== b) return; if (r){ S.hearts = 3; respawn(); return; } b.quit = true;
  });
}
function wwPanel(t, p, yes, no){
  return new Promise(function(res){
    var y = $("gYes"), n = $("gNo"); $("gT").textContent = t; $("gP").textContent = p; y.textContent = yes; n.textContent = no || ""; n.hidden = !no; $("gate").classList.toggle("ask", !!no && false); gatePanel(true); say_live(t + " " + p); setTimeout(function(){ y.focus({ preventScroll:true }); }, 30);
    function done(r){ y.onclick = n.onclick = null; gatePanel(false); KEY = {}; PAD = {}; SFX.play("select"); res(r); } y.onclick = function(){ done(true); }; n.onclick = function(){ done(false); };
  });
}
function wwSkip(b){                                        // editor
  if (b.round < 4){ b.hp -= b.F.sets[b.round].steps.length; bossHud(true); bossWon(); return; }
  if (b.st === "path" && b.path && b.path.ph === "choose"){ P.x = b.path.lanes.indexOf(b.path.q.n) * 96 + 48; b.path.t = b.path.T; return; }
  b.moves = ["path"]; b.haz = []; if (b.st !== "path" && b.move !== "path"){ b.hop = null; b.move = "path"; b.hole = 2; go(b, "in"); }
}

/* --- the whole encounter. Resolves "won", "left" or "quit" (back to the title part-way) --- */
async function wardenFight(){
  var quick = ED4; ED4 = false; loadVO(); loadForam(); buildBurrow(); buildLevelArt(); S.arrows = []; S.rocks = []; S.rolls = []; S.parts = []; S.bones = []; S.cp = null; S.warp = S.next = S.chart = null; S.quake = 0; S.portal = 0; $("wp").className = "wpath";
  S.fade = S.fadeTo = 1; S.hearts = 3; S.camY = 0; S.cam = 0; var b = bossSetup("ww"); $("bossBar").hidden = true; resetPlayer(LV.start); P.ground = true; S.mode = "intro"; b.st = "wait"; b.hole = -2; b.sc = 1; b.dim = 0; hud(); $("edBar").hidden = !ED; $("edNext").textContent = "Win this round ▶";
  function live(){ return S.boss === b; }
  for (var si = 0; si < 12; si++) sigil(si);
  var k = S.trick = { skip:quick }, on = function(){ return live() && !k.skip; };
  if (SFX.ctx) MUS.track(false); await fade(0); if (!live()) return "quit"; $("bSkip").textContent = "Skip ▸▸"; $("bSkip").hidden = false;
  b.shade = S.t; SFX.play("rumble"); shake(b, .8); await after(.8); if (on()) await bark("ww_boom1"); if (on()) await bark("ww_big"); if (on()){ shake(b, .6); SFX.play("rumble"); await bark("ww_boom2"); }
  if (on()){ b.shadeOff = S.t; await after(1.1); }
  if (on()){ b.hole = -1; b.x = 354; b.y = holeLip(HOLES[5]); b.sc = .72; b.intro = S.t; SFX.play("jump"); await after(.75); await bark("ww_down"); }
  if (on()) await bark("ww_sq"); if (on()) await bark("ww_the");
  if (!live()) return "quit"; S.trick = null; $("bSkip").hidden = true; b.shade = undefined; b.intro = undefined; $("bossBar").hidden = false; if (quick){ b.round = 4; b.hp = b.roundHp = 4; } bossRound(); b.x = 300; b.y = GY; b.sc = 1; b.st = "wait"; P.x = LV.start.x;
  MUS.track(quick ? "pathways" : "warden"); banner(b.F.title, b.F.sub.toUpperCase()); await bark("ww_start"); if (!live()) return "quit";
  b.st = "idle"; b.t = 0; S.mode = "play";
  await waitFor(function(){ return !live() || b.st === "beaten" || b.quit; }); if (!live()) return "quit";
  if (b.quit){ MUS.track(false); await fade(1); if (!live()) return "quit"; bossOff(); return "left"; }
  // beaten
  S.mode = "intro"; P.vx = 0; P.roll = 0; P.inv = 0; b.hurt = 0; b.y = GY; b.sc = 1; b.hole = -1; b.moves = []; MUS.track(false); banner("THE WARDEN IS BEATEN!", "Twelve nerves, twelve hearts"); await waitFor(function(){ return !S.bark || !live(); }); await after(1.4); if (!live()) return "quit";
  if (Math.abs(P.x - b.x) < 60) P.x = b.x < W / 2 ? b.x + 64 : b.x - 64; P.y = GY; P.ground = true; P.face = P.x < b.x ? 1 : -1; b.dir = -P.face;
  k = S.trick = { skip:false }; $("bSkip").hidden = false;
  if (on()) await bark("ww_out"); b.up = true; if (on()){ b.gift = S.t; SFX.play("magic"); await bark("ww_prize"); } if (on()) await bark("ww_prize2"); b.gift = b.gift || S.t - 9; b.given = true; SFX.play("page"); if (on()) await bark("ww_thanks");
  if (on()){ SFX.play("tap"); await after(.3); SFX.play("magic"); var jx = clamp(P.x - P.face * 44, 30, W - 30); S.jas = { x:jx, y:GY, tx:null, face:P.face, behind:0, bt:0, a:0, at:1, anim:0 }; for (var i = 0; i < 20; i++) spark(jx, GY - 14); await after(.8); }
  var L = ["ww_j1", "ww_you", "ww_know", "ww_j2", "ww_no"]; for (i = 0; i < L.length && on(); i++){ if (i === 2) P.face *= -1; await bark(L[i]); }
  if (!live()){ S.jas = null; return "quit"; } S.trick = null; $("bSkip").hidden = true;
  b.prize = S.t; $("bossBar").hidden = true; MUS.flourish(); S.acorn = S.warden = true; save("acorn", true); save("warden", true); unlock("nerve"); acornHud(); await after(.6); if (!live()) return "quit";
  await wwPanel("The Acorn of Revelation", "Press " + actKeys("throw") + " to throw it. It stuns the enemy it hits and makes it show its image. It doesn’t work on bosses.", "Take the acorn");
  if (!live()) return "quit"; await fade(1); if (!live()) return "quit"; S.jas = null; bossOff(); await wardenScene(); return S.mode === "title" ? "quit" : "won";
}
// THE SECRET SCENE, "Next in Line": the lieutenants have been watching. Only a win gets here. It plays once by itself, then stays on the title screen.
function playLieut(){ return LT_TIMING && ASSETS.lt_video ? videoCutscene(LT_TIMING, ASSETS.lt_video, false) : Promise.resolve("none"); }
async function wardenScene(){
  if (S.lieutSeen) return;
  var r = await playLieut(); if (r === "ended" || r === "skipped"){ S.lieutSeen = true; save("lieutSeen", true); }
}
// from the gate at the end of 1-10: the level is put back afterwards, so its results are still its own
async function gateFight(fn){
  var lv = Object.assign({}, LV), art = LVC, keep = {}, p = P; ["tokens", "pages", "hearts", "kos", "asked", "beaten", "wrong", "named", "first", "time", "turns", "cp"].forEach(function(k){ keep[k] = S[k]; });
  S.kos = S.asked = S.beaten = S.wrong = 0; var r = await (fn || wardenFight)(); if (r === "quit") return r;
  Object.keys(LV).forEach(function(k){ delete LV[k]; }); Object.assign(LV, lv); LVC = art; Object.assign(S, keep); P = p; S.mode = "intro"; S.fade = S.fadeTo = 1; S.parts = []; S.jas = null; hud(); return r;
}
// from the title screen or the editor
function wardenAlone(){ return edRun(async function(){ if (!ED) ED4 = false; var r = await wardenFight(); return r === "quit" ? false : undefined; }); }

/* --- drawing --- */
function wwSpr(name, x, y, flip, sc, a){
  var im = SPR.ww[name]; if (!im) return; var w = im.width / RS * sc, h = im.height / RS * sc, yb = y + 14 / RS * sc; g.save(); if (a !== undefined) g.globalAlpha = a; g.imageSmoothingEnabled = sc !== 1; g.translate(snap(x), snap(yb)); if (flip) g.scale(-1, 1); g.drawImage(im, -w / 2, -h, w, h); g.restore(); g.imageSmoothingEnabled = false;
}
function add_(fn){ g.save(); g.globalCompositeOperation = "lighter"; fn(); g.restore(); }
function wwPose(b){
  var q = Math.floor(S.t * 7) % 6, talk = S.bark && S.bark.L.who === "warden";
  if (b.st === "beaten") return b.up ? "idle" + q : "dizzy" + Math.floor(S.t * 3) % 2;
  if (b.hurt > 0 && b.st !== "path") return "dizzy0"; if (b.bash) return b.bash.t < .45 ? "tell" + Math.floor(S.t * 8) % 2 : b.bash.t < 1.4 ? "throw0" : "idle0";
  switch (b.st){
    case "tired": case "open": case "stun": return "dizzy" + Math.floor(S.t * 3) % 2;
    case "hop": case "tailOut": return "leap"; case "dive": return "dive"; case "mark": return b.t < .95 ? "tell" + Math.floor(S.t * 6) % 2 : "leap";
    case "aim": return "tell" + Math.floor(S.t * 9) % 2; case "threw": return b.t < .12 ? "throw0" : b.t < .5 ? "throw1" : "shout" + Math.floor(S.t * 4) % 2;
    case "wind": return "tell" + Math.floor(S.t * 12) % 2; case "spun": return "shout" + Math.floor(S.t * 5) % 2;
    case "snare": case "path": case "pathUp": return "cast" + Math.floor(S.t * 5) % 4;
  }
  return S.t % 3.4 < .13 ? "blink" : talk && b.st === "wait" && b.intro === undefined ? "shout" + Math.floor(S.t * 5) % 2 : "idle" + q;
}
function drawWardenBack(b){
  var i, h, x = b.x + (b.hurt > 0 ? Math.sin(S.t * 60) : 0);
  if (b.shade !== undefined){ wwShade(b); }
  if (b.dim > 0){ g.fillStyle = "rgba(2,10,20," + .62 * b.dim + ")"; g.fillRect(-8, -8, W + 16, H + 16); }
  if (b.path || b.dim > .5) wwRingBack(b);
  if (b.st === "eyes"){ h = HOLES[b.to]; var o = Math.min(1, b.t * 4) * (Math.abs(b.t - .4) < .05 ? .1 : 1), ey = holeLip(h) - 25 * h.s, col = { acorn:"255,180,50", acorn2:"255,180,50" }[b.move] || "70,240,250"; add_(function(){ glow(h.x, h.y, h.r * 1.3, "rgba(" + col + ",A)", .35 * o); [-3.6, 3.6].forEach(function(d){ glow(h.x + d * h.s * 1.5, ey, 4.5, "rgba(" + col + ",A)", .9 * o); }); }); [-3.6, 3.6].forEach(function(d){ ell(g, h.x + d * h.s * 1.5, ey, 1.5, 1.9 * o, "#fff4c0"); }); }
  if (b.gift && !b.given) wwGift(b);
  if (b.hole === -2) return;
  if (b.intro !== undefined && b.st === "wait"){ var u = Math.min(1, (S.t - b.intro) / .6); b.x = 354 - 74 * u; b.y = holeLip(HOLES[5]) + (GY - holeLip(HOLES[5])) * u - Math.sin(u * Math.PI) * 22; b.sc = .72 + .28 * u; b.dir = -1; wwSpr(u < 1 ? "leap" : wwPose(b), b.x, b.y, true, b.sc); if (u === 1) shadow(b.x, GY, 9); return; }
  if (b.hole >= 0){                                        // in a hole: the rim hides what is outside it
    h = HOLES[b.hole]; var dip = b.st === "in" ? Math.min(1, b.t / .32) * h.r * 2.3 : 0; g.save(); g.beginPath(); g.rect(-10, -10, W + 20, holeLip(h) + 11); g.clip(); if (b.st === "in"){ g.beginPath(); g.ellipse(h.x, h.y, h.r * 1.15, h.r * 1.15, 0, 0, 7); g.clip(); }
    wwSpr(wwPose(b), x, b.y + dip, b.dir < 0, b.sc); g.restore();
  } else if (b.st === "spin") wwTornado(b);
  else {
    if (b.y > GY - 60 && b.st !== "path") shadow(b.x, GY, 9 * b.sc); if (b.path) add_(function(){ glow(b.x, b.y - 18, 44, "rgba(60,230,240,A)", .30 + .08 * Math.sin(S.t * 3)); });
    wwSpr(wwPose(b), x, b.y, b.dir < 0, b.sc);
  }
  if (b.st === "aim") add_(function(){ glow(b.x + b.dir * 6 * b.sc, b.y - 12 * b.sc, 13, "rgba(255,190,60,A)", .4 + .4 * Math.sin(S.t * 22)); });
  if (b.st === "wind"){ var tk = Math.min(1, b.t / 1.1); add_(function(){ for (i = 0; i < 3; i++){ g.strokeStyle = "rgba(90,240,250," + (.7 - i * .18) + ")"; g.lineWidth = 1.2; g.beginPath(); g.ellipse(b.x, GY + 1, (10 + i * 8) * tk, (2.4 + i * 1.2) * tk, 0, S.t * 7 + i * 2, S.t * 7 + i * 2 + 4.2); g.stroke(); } }); wwArrows(b); }
  if (b.st === "stun" || b.st === "tired" || b.st === "open") wwStars(b.x + b.dir * 6, b.y - 38);
  if (b.st === "open" && !b.bash) marker(b.x, GY - 48);
}
function wwArrows(b){ g.fillStyle = Math.floor(S.t * 8) % 2 ? "#6ff0f0" : "#ffcf3a"; for (var i = 0; i < 3; i++){ var ax = b.x + b.dir * (34 + i * 11); g.beginPath(); g.moveTo(ax - 4 * b.dir, GY - 22); g.lineTo(ax + 5 * b.dir, GY - 15); g.lineTo(ax - 4 * b.dir, GY - 8); g.fill(); } }
function wwStars(x, y){ for (var i = 0; i < 3; i++){ var a = S.t * 4 + i * 2.094, X = x + Math.cos(a) * 11, Y = y + Math.sin(a) * 2.6; poly(g, [[X, Y - 2.8], [X + .8, Y - .8], [X + 2.8, Y], [X + .8, Y + .8], [X, Y + 2.8], [X - .8, Y + .8], [X - 2.8, Y], [X - .8, Y - .8]], "#ffe27a"); } }
// the enormous shadow that turns out to be his
function wwShade(b){
  if (!SPR.wwDark){ var im = SPR.ww.idle0, c = mk(im.width, im.height), x = c.getContext("2d"); x.drawImage(im, 0, 0); x.globalCompositeOperation = "source-in"; x.fillStyle = "#03060c"; x.fillRect(0, 0, c.width, c.height); SPR.wwDark = c; }
  var sh = clamp((S.t - b.shade) / 1.1, 0, 1), off = b.shadeOff ? clamp((S.t - b.shadeOff) / .9, 0, 1) : 0, sc = 5.2 * (1 - off * .8), k = sh * (1 - off * off), d = SPR.wwDark, w = d.width / RS * sc, h = d.height / RS * sc, X = 214 + 130 * off + Math.sin(S.t * 1.7) * 2;
  g.fillStyle = "rgba(2,8,16," + .45 * sh * (1 - off) + ")"; g.fillRect(-8, -8, W + 16, H + 16); g.save(); g.globalAlpha = .88 * k; g.imageSmoothingEnabled = true; g.translate(X, GY + 22 * (1 - off)); g.scale(-1, 1 + .015 * Math.sin(S.t * 2.3)); g.drawImage(d, -w / 2, -h, w, h); g.restore(); g.imageSmoothingEnabled = false;
  if (off < .4) add_(function(){ [[-8, 0], [-30, 0]].forEach(function(q){ glow(X + q[0], 51 + q[1], 13, "rgba(90,240,250,A)", .9 * k); glow(X + q[0], 51 + q[1], 4.5, "rgba(255,255,255,A)", .9 * k); }); });
}
function wwTornado(b){
  var f = "spin" + Math.floor(S.t * 20) % 8, i, n = 9, layer = function(front){ add_(function(){ for (i = 0; i < n; i++){ var u = i / (n - 1), y = GY - 2 - u * 45, r = 9 + u * 19 + Math.sin(S.t * 9 + i) * 1.5, a0 = S.t * (13 - u * 4) + i * 1.3, sx = b.x + Math.sin(S.t * 6 + u * 3) * 2.4 * u; for (var j = 0; j < 2; j++){ var a = (a0 + j * 3.1) % 6.283, hid = Math.sin(a + 1) > 0; if (hid !== front) continue; [[3.4, .16], [1.3, .75]].forEach(function(q){ g.strokeStyle = "rgba(110,245,245," + q[1] + ")"; g.lineWidth = q[0]; g.lineCap = "round"; g.beginPath(); g.ellipse(sx, y, r, r * .26, 0, a, a + 2.1); g.stroke(); }); } } }); };
  add_(function(){ glow(b.x, GY - 22, 44, "rgba(50,210,220,A)", .28); g.strokeStyle = "rgba(110,245,245,.6)"; g.lineWidth = 1; g.beginPath(); g.ellipse(b.x, GY + 1, 17, 3.4, 0, 0, 7); g.stroke(); });
  layer(false); wwSpr(f, b.x, GY - 4 + Math.sin(S.t * 14), b.dir < 0, .92); layer(true);
}
function wwNut(x, y, a, sc, hot){ var im = SPR.ww.acorn, w = im.width / RS * sc, h = im.height / RS * sc; if (hot) add_(function(){ glow(x, y, 13 * sc, "rgba(255,190,70,A)", .55); }); g.save(); g.translate(x, y); g.rotate(a); g.imageSmoothingEnabled = true; g.drawImage(im, -w / 2, -h / 2, w, h); g.restore(); g.imageSmoothingEnabled = false; }
function drawWardenFront(b){
  if (b.st === "aim" && b.n) b.land.forEach(function(x){ wwMark(x, 9, "255,190,60"); });
  if (b.st === "mark" && b.n || b.st === "dive"){ var lock = b.st === "dive" || b.t > .95; wwMark(b.tx, lock ? 13 : 17 + Math.sin(S.t * 12) * 2, "80,240,250", lock); }
  b.haz.forEach(function(h){
    if (h.k === "nut"){
      if (!h.st && h.t > 0){ wwMark(h.x1, 8, "255,190,60"); add_(function(){ for (var i = 1; i < 7; i++){ var u = clamp((h.t - i * .035) / h.d, 0, 1), x = h.x0 + (h.x1 - h.x0) * u, y = h.y0 + (GY - 5 - h.y0) * u - 4 * h.h * u * (1 - u); glow(x, y, 6 - i * .6, "rgba(255,190,70,A)", .5 - i * .07); } }); }
      if (h.t > 0 || h.st) wwNut(h.x + (h.st === "rest" && h.back && h.t > .35 ? Math.sin(S.t * 60) : 0), h.y, h.st === "rest" ? .3 : S.t * 9, 1, h.st !== "rest" || h.back && h.t > .35);
    } else wwSnare(h);
  });
  if (b.bash && b.bash.bone) wwNut(b.bash.bone.x, b.bash.bone.y, S.t * 14, 1.15, true);
  if (b.path) wwPathFront(b);
  if (b.prize){ var t = S.t - b.prize, k = Math.min(1, t * 1.6), y = 96 + Math.sin(S.t * 2) * 3; g.fillStyle = "rgba(4,10,18," + .72 * k + ")"; g.fillRect(-8, -8, W + 16, H + 16); add_(function(){ g.save(); g.translate(W / 2, y); g.rotate(S.t * .18); for (var i = 0; i < 12; i++){ g.rotate(Math.PI / 6); var gr = g.createLinearGradient(0, 0, 0, -130); gr.addColorStop(0, "rgba(255,205,90," + .34 * k + ")"); gr.addColorStop(1, "rgba(255,205,90,0)"); g.fillStyle = gr; g.beginPath(); g.moveTo(0, 0); g.lineTo(-13, -130); g.lineTo(13, -130); g.fill(); } g.restore(); glow(W / 2, y, 74, "rgba(255,190,70,A)", .55 * k); });
    var im = SPR.ww.acornbig, s = (1 + .7 * Math.max(0, 1 - t * 2)) * 1.05, w = im.width / RS * s, h = im.height / RS * s; g.globalAlpha = k; g.drawImage(im, W / 2 - w / 2, y - h / 2, w, h); g.globalAlpha = 1; if (Math.random() < .25){ var sa = Math.random() * 6.28; S.parts.push({ x:W / 2 + Math.cos(sa) * 34, y:y + Math.sin(sa) * 34, vx:Math.cos(sa) * 16, vy:Math.sin(sa) * 16, life:.7, col:"#ffe27a", s:1 }); } }
}
function wwGift(b){ var u = clamp((S.t - b.gift - 1.2) / 5.5, 0, 1), e = u * u * (3 - 2 * u), x = b.x + (P.x - b.x) * e, y = GY - 20 - Math.sin(e * Math.PI) * 20; add_(function(){ glow(x, y, 26, "rgba(255,200,80,A)", .7 + .15 * Math.sin(S.t * 6)); }); wwNut(x, y, Math.sin(S.t * 2) * .2, 1.25, true); }
function wwMark(x, r, rgb, lock){ add_(function(){ g.strokeStyle = "rgba(" + rgb + "," + (.65 + .3 * Math.sin(S.t * 14)) + ")"; g.lineWidth = lock ? 1.6 : 1; g.beginPath(); g.ellipse(x, GY + 1, r, r * .24, 0, 0, 7); g.stroke(); g.beginPath(); g.ellipse(x, GY + 1, r * .5, r * .12, 0, 0, 7); g.stroke(); glow(x, GY, r * 1.1, "rgba(" + rgb + ",A)", .3); }); }
// two vines that branch like nerve fibres
function wwSnare(h){
  var up = clamp((h.t - .5) / 1.6, 0, 1), shut = h.t > 2.7, fade_ = h.t > 2.9 ? 1 - (h.t - 2.9) / .4 : 1, x0 = h.x - h.w / 2, x1 = h.x + h.w / 2;
  g.fillStyle = "rgba(40,210,225," + (.16 + .08 * Math.sin(S.t * 10)) * fade_ + ")"; g.beginPath(); g.ellipse(h.x, GY + 2, h.w / 2, 3.6, 0, 0, 7); g.fill();
  add_(function(){
    var gr = g.createLinearGradient(0, GY - 34, 0, GY); gr.addColorStop(0, "rgba(60,230,240,0)"); gr.addColorStop(1, "rgba(60,230,240," + .3 * up * fade_ + ")"); g.fillStyle = gr; g.fillRect(x0, GY - 34, h.w, 34);
    g.strokeStyle = "rgba(110,245,250," + .9 * fade_ + ")"; g.lineWidth = 1; g.beginPath(); g.ellipse(h.x, GY + 2, h.w / 2, 3.6, 0, 0, 7); g.stroke();
    [[x0, 1, 11, 1.8], [x1, -1, 11, 1.8], [x0 + h.w * .3, 1, 6.5, 1.1], [x1 - h.w * .3, -1, 6.5, 1.1]].forEach(function(s, si){ (function br(x, y, a, l, w, d){ if (d > 5 || up * 6 < d) return; var k = Math.min(1, up * 6 - d), bend = shut ? .55 : .12 + .3 * up, X = x + Math.cos(a) * l * k, Y = y + Math.sin(a) * l * k; [[w * 3, .14], [w, .9]].forEach(function(q){ g.strokeStyle = "rgba(100,245,245," + q[1] * fade_ + ")"; g.lineWidth = q[0]; g.lineCap = "round"; g.beginPath(); g.moveTo(x, y); g.lineTo(X, Y); g.stroke(); }); if (k < 1) return; var wv = Math.sin(S.t * 3 + d + si) * .06; br(X, Y, a + s[1] * bend + wv, l * .93, w * .82, d + 1); if (d === 0 || d === 1 || d === 3) br(X, Y, a - s[1] * .6 + wv, l * .62, w * .62, d + 2); })(s[0], GY, -Math.PI / 2 - s[1] * .22, s[2], s[3], 0); });
  });
}
// --- the ultimate's art. Twelve line drawings, one for what each nerve does
var SIG = [
  function(x){ x.moveTo(-1.5, -6); x.quadraticCurveTo(-2, 0, -4.5, 3); x.quadraticCurveTo(-5, 6, -2, 5.4); x.quadraticCurveTo(0, 7, 2, 5.4); x.quadraticCurveTo(5, 6, 4.5, 3); x.quadraticCurveTo(2, 0, 1.5, -6); },
  function(x){ x.moveTo(-7.5, 0); x.quadraticCurveTo(0, -7.5, 7.5, 0); x.quadraticCurveTo(0, 7.5, -7.5, 0); x.moveTo(3, 0); x.arc(0, 0, 3, 0, 7); x.moveTo(.9, 0); x.arc(0, 0, .9, 0, 7); },
  function(x){ x.moveTo(-7, 2); x.quadraticCurveTo(0, -4.5, 7, 2); x.quadraticCurveTo(0, 7.5, -7, 2); x.moveTo(2, 2); x.arc(0, 2, 2, 0, 7); x.moveTo(-6, -3); x.quadraticCurveTo(0, -8.5, 6, -3); x.moveTo(0, -3.5); x.lineTo(0, -8); x.moveTo(-1.8, -6.4); x.lineTo(0, -8.4); x.lineTo(1.8, -6.4); },
  function(x){ x.moveTo(3.5, 2); x.arc(-.5, 2, 4, 0, 7); x.moveTo(.8, 3); x.arc(-.5, 3, 1.3, 0, 7); x.moveTo(-1, -2); x.quadraticCurveTo(1, -6, 5, -6); x.moveTo(6.7, -5.4); x.arc(5.6, -5.4, 1.2, 0, 7); x.moveTo(6, -4.2); x.lineTo(7.6, 1); },
  function(x){ x.moveTo(-7, 0); x.lineTo(-2.5, 0); x.moveTo(-2.5, 0); x.quadraticCurveTo(0, -5.5, 6.5, -6); x.moveTo(-2.5, 0); x.lineTo(7, 0); x.moveTo(-2.5, 0); x.quadraticCurveTo(0, 5.5, 6.5, 6); x.moveTo(3, -5); x.lineTo(5, -3); x.moveTo(3, 5); x.lineTo(5, 3); },
  function(x){ x.moveTo(-7.5, 0); x.quadraticCurveTo(-1, -6.5, 5, 0); x.quadraticCurveTo(-1, 6.5, -7.5, 0); x.moveTo(3.2, 0); x.arc(1.2, 0, 2, 0, 7); x.moveTo(5.8, 0); x.lineTo(8.4, 0); x.moveTo(6.8, -1.6); x.lineTo(8.5, 0); x.lineTo(6.8, 1.6); },
  function(x){ x.moveTo(6.5, 0); x.arc(0, 0, 6.5, 0, 7); x.moveTo(-3, -1.8); x.lineTo(-1.6, -1.8); x.moveTo(1.6, -1.8); x.lineTo(3, -1.8); x.moveTo(-3.2, 2); x.quadraticCurveTo(0, 5.2, 3.2, 2); },
  function(x){ x.moveTo(-3.5, -1); x.bezierCurveTo(-3.5, -8.5, 5.5, -8, 4.6, -1.5); x.bezierCurveTo(4, 2, 1.5, 2.5, 1, 5); x.bezierCurveTo(.4, 7.8, -3.4, 7, -3, 4.2); x.moveTo(-1, -1.4); x.bezierCurveTo(-1, -5, 2.8, -4.6, 2.2, -1.6); x.bezierCurveTo(1.8, .4, -.4, .4, -.2, 2.4); },
  function(x){ x.moveTo(-6.5, -4); x.quadraticCurveTo(0, -8, 6.5, -4); x.moveTo(-6.5, -4); x.quadraticCurveTo(-4.5, 6.5, 0, 6.5); x.quadraticCurveTo(4.5, 6.5, 6.5, -4); x.moveTo(-3.5, 3); x.quadraticCurveTo(-3, -1, 0, -1); x.quadraticCurveTo(3, -1, 3.5, 3); x.moveTo(0, -5.6); x.lineTo(0, -3.4); },
  function(x){ x.moveTo(0, 6.5); x.bezierCurveTo(-8.5, 1, -7, -5.5, -3.4, -5.5); x.quadraticCurveTo(-.8, -5.5, 0, -2.8); x.quadraticCurveTo(.8, -5.5, 3.4, -5.5); x.bezierCurveTo(7, -5.5, 8.5, 1, 0, 6.5); x.moveTo(-4.6, .4); x.lineTo(-1.8, .4); x.lineTo(-.6, -1.6); x.lineTo(1, 2.4); x.lineTo(2, .4); x.lineTo(4.6, .4); },
  function(x){ x.moveTo(2, -4.8); x.arc(0, -4.8, 2.1, 0, 7); x.moveTo(-7, 5.5); x.quadraticCurveTo(-6.6, -.6, -1.4, -1.2); x.lineTo(1.4, -1.2); x.quadraticCurveTo(6.6, -.6, 7, 5.5); x.moveTo(-6.6, -2.6); x.lineTo(-6.6, -6.4); x.moveTo(-8, -5); x.lineTo(-6.6, -6.6); x.lineTo(-5.2, -5); x.moveTo(6.6, -2.6); x.lineTo(6.6, -6.4); x.moveTo(8, -5); x.lineTo(6.6, -6.6); x.lineTo(5.2, -5); },
  function(x){ x.moveTo(-6.5, -3.5); x.quadraticCurveTo(0, -7.5, 6.5, -3.5); x.quadraticCurveTo(0, -1, -6.5, -3.5); x.moveTo(-3.4, -2.4); x.lineTo(-3.4, 3); x.quadraticCurveTo(0, 9.5, 3.4, 3); x.lineTo(3.4, -2.4); x.moveTo(0, -1); x.lineTo(0, 4); }
];
function sigil(i){                                         // baked once: ring, drawing and glow
  var A = SPR.sig || (SPR.sig = []); if (A[i]) return A[i]; var c = mk(120, 120), x = c.getContext("2d"); x.translate(60, 60); x.scale(3.4, 3.4); x.lineCap = x.lineJoin = "round";
  var gr = x.createRadialGradient(0, 0, 2, 0, 0, 12.6); gr.addColorStop(0, "rgba(6,40,56,.92)"); gr.addColorStop(1, "rgba(8,64,82,.86)"); x.fillStyle = gr; x.beginPath(); x.arc(0, 0, 12.6, 0, 7); x.fill();
  [[14, 1.5, "#22dcec"], [5, .9, "#d8ffff"]].forEach(function(q){ x.shadowColor = "#30f0ff"; x.shadowBlur = q[0]; x.strokeStyle = q[2]; x.lineWidth = q[1]; x.beginPath(); x.arc(0, 0, 12.6, 0, 7); x.stroke(); x.lineWidth = q[1] * .82; x.beginPath(); SIG[i](x); x.stroke(); });
  return A[i] = c;
}
function drawSig(i, x, y, r, a){ if (a <= 0) return; g.save(); g.globalAlpha = Math.min(1, a); g.imageSmoothingEnabled = true; var s = r * 2 * 120 / (12.6 * 3.4 * 2); g.drawImage(sigil(i), x - s / 2, y - s / 2, s, s); g.restore(); g.imageSmoothingEnabled = false; }
function fibre(x0, y0, x1, y1, seed, amp, n){ var P2 = [], i; n = n || 9; var dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1; for (i = 0; i <= n; i++){ var u = i / n, w = Math.sin(u * Math.PI) * amp * (Math.sin(seed * 7.3 + i * 2.1 + S.t * 1.6) + .6 * Math.sin(seed * 3.1 + i * 4.7 - S.t * 2.3)); P2.push([x0 + dx * u - dy / L * w, y0 + dy * u + dx / L * w]); } return P2; }
function noise(n){ var v = Math.sin(n * 127.1 + 3.7) * 43758.55; return v - Math.floor(v); }
function bolt(x0, y0, x1, y1, seed, amp, n){               // lightning: a new shape about fifteen times a second
  var A = [], f = REDUCED ? 0 : Math.floor(S.t * 15), dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1; for (var i = 0; i <= n; i++){ var u = i / n, w = (noise(seed * 13 + i * 3.3 + f * 7.7) - .5) * 2 * amp * Math.min(1, 5 * u, 5 * (1 - u)); A.push([x0 + dx * u - dy / L * w, y0 + dy * u + dx / L * w]); } return A;
}
function wwRingBack(b){
  var p = b.path, k = (b.dim || 0), lit = p ? p.ph === "light" ? p.lit : 12 : 12, i; if (!p) return;
  add_(function(){
    [172, 212].forEach(function(x){ glow(x, 84, 20, "rgba(60,235,250,A)", .55 * k + .1 * Math.sin(S.t * 5)); });                                        // the skull wakes
    glow(PX, PY, 120, "rgba(30,170,190,A)", .22 * k);
    for (i = 0; i < 3; i++){ var u = (S.t * .35 + i / 3) % 1; g.strokeStyle = "rgba(80,235,245," + (1 - u) * .5 * k + ")"; g.lineWidth = 1.3; g.beginPath(); g.ellipse(PX, GY - 4, 20 + u * 210, 3 + u * 34, 0, 0, 7); g.stroke(); }
    for (i = 0; i < 12; i++){ var a = i / 12 * 6.283 + .26; g.strokeStyle = "rgba(80,235,245," + (i < lit ? .34 : .08) * k + ")"; g.lineWidth = .9; g.beginPath(); g.moveTo(PX + Math.cos(a) * 26, GY - 4 + Math.sin(a) * 4); g.lineTo(PX + Math.cos(a) * 230, GY - 4 + Math.sin(a) * 37); g.stroke(); }
    var dimF = p.lanes ? .3 : 1;
    for (i = 0; i < lit; i++){ var q = sigAt(i), F = fibre(PX, PY - 6, q.x, q.y, i + 1, 5); strokeP(g, F, "rgba(40,210,225," + .16 * dimF + ")", 4); strokeP(g, F, "rgba(150,250,255," + .55 * dimF + ")", .8); var m = (S.t * 1.1 + i * .37) % 1, f = F[Math.floor(m * 9)], f2 = F[Math.min(9, Math.floor(m * 9) + 1)], r = m * 9 % 1; glow(f[0] + (f2[0] - f[0]) * r, f[1] + (f2[1] - f[1]) * r, 5, "rgba(200,255,255,A)", .8 * dimF);
      [3, 6].forEach(function(j){ var s = (i + j) % 2 ? 1 : -1, w = F[j], ang = Math.atan2(q.y - PY, q.x - PX) + s * .7; strokeP(g, [w, [w[0] + Math.cos(ang) * 9, w[1] + Math.sin(ang) * 9]], "rgba(120,240,250," + .35 * dimF + ")", .6); }); }
  });
  for (i = 0; i < 12; i++){ var at = sigAt(i), on = i < lit, age = p.ph === "light" ? p.t - .7 - .16 * (i + 1) : 9, pop = on ? 1 + .45 * Math.max(0, 1 - age * 4) : 1, used = p.lanes && p.lanes.indexOf(i) >= 0 && p.ph !== "show";
    drawSig(i, at.x, at.y, 13 * pop, (on ? used ? .22 : p.lanes ? .5 : 1 : .16) * k); if (on && age < .35) add_(function(){ glow(at.x, at.y, 34, "rgba(170,255,255,A)", (1 - age / .35) * .8); }); }
  if (Math.random() < .35) S.parts.push({ x:Math.random() * W, y:GY - Math.random() * 20, vx:0, vy:-24 - Math.random() * 20, life:1.1, col:"#6ff0f0", s:1 });
}
function wwPathFront(b){
  var p = b.path, i; if (!p.lanes) return;
  if (p.ph === "show"){ wwHolo(p); return; }
  var fly = p.ph === "choose" ? Math.min(1, p.t / .7) : 1, e = 1 - Math.pow(1 - fly, 3), left = p.ph === "choose" ? p.T - p.t : 0, fire = p.ph === "fire";
  for (i = 0; i < 4; i++){ var n = p.lanes[i], s = sigAt(n), cx = 48 + 96 * i, x = s.x + (cx - s.x) * e, y = s.y + (147 - s.y) * e + Math.sin(S.t * 2.4 + i) * 1.5 * e, me = i === p.lane, good = n === p.q.n;
    add_(function(){ var gr = g.createLinearGradient(0, GY - 62, 0, GY + 6); gr.addColorStop(0, "rgba(60,230,240,0)"); gr.addColorStop(1, "rgba(60,230,240," + (me ? .34 : .12) * e + ")"); g.fillStyle = gr; g.fillRect(i * 96 + 3, GY - 62, 90, 68); g.strokeStyle = "rgba(120,245,250," + (me ? .95 : .4) * e + ")"; g.lineWidth = me ? 1.4 : .8; g.strokeRect(i * 96 + 3, GY + .5, 90, 5.5); });
    if (fire && p.t < .5 && !REDUCED) x += Math.sin(S.t * 60 + i) * .8;
    if (!(fire && good && p.t > .75)) drawSig(n, x, y, me && !fire ? 15.5 : 14, e);
    if (fire && p.t > .5 && !good) wwBeam(i, p.t - .5); if (fire && p.t > .5 && good) wwSafe(i, p.t - .5, p, b);
  }
  if (p.ph === "choose" && left < 3 && !REDUCED) add_(function(){ glow(PX, PY - 4, 60, "rgba(150,255,255,A)", .18 * (1 - left / 3) * (1 + Math.sin(S.t * 10))); });
}
function wwBeam(i, t){                                     // a wrong pathway: light pours down it
  var k = Math.min(1, t * 9) * clamp((1.25 - t) / .5, 0, 1), cx = 48 + 96 * i; if (k <= 0) return;
  add_(function(){ var gr = g.createLinearGradient(i * 96, 0, i * 96 + 96, 0); [[0, 0], [.18, .35], [.5, .8], [.82, .35], [1, 0]].forEach(function(q){ gr.addColorStop(q[0], "rgba(40,200,225," + q[1] * k + ")"); }); g.fillStyle = gr; g.fillRect(i * 96 + 2, 30, 92, GY - 24);
    for (var j = 0; j < 5; j++){ var F = bolt(cx + (j - 2) * 6, 32, cx + (j - 2) * 17, GY + 2, j * 17 + i * 5, 13, 16); strokeP(g, F, "rgba(60,225,240," + .35 * k + ")", 5); strokeP(g, F, "rgba(225,255,255," + .9 * k + ")", j === 2 ? 1.8 : 1); [4, 8, 12].forEach(function(m){ var q = F[m + j % 3], d = noise(j * 31 + m + i) > .5 ? 1 : -1; strokeP(g, bolt(q[0], q[1], clamp(q[0] + d * 17, i * 96 + 3, i * 96 + 93), q[1] + 22, m + j * 7, 5, 5), "rgba(170,250,255," + .7 * k + ")", .7); }); }
    glow(cx, GY, 54, "rgba(150,250,255,A)", .7 * k); });
}
function wwSafe(i, t, p, b){                               // the right one: pale light shelters her, then goes for him
  var cx = 48 + 96 * i, k = Math.min(1, t * 5) * clamp((1.4 - t) / .4, 0, 1), u = clamp((t - .2) / .38, 0, 1);
  add_(function(){ g.strokeStyle = "rgba(255,255,240," + .85 * k + ")"; g.lineWidth = 1.6; g.beginPath(); g.ellipse(cx, GY + 1, 42, 46, 0, Math.PI, 0); g.stroke(); glow(cx, GY - 14, 48, "rgba(255,255,235,A)", .3 * k);
    if (p.ok && u > 0 && t < .95){ var F = fibre(cx, 147, b.x, b.y - 18, 5, 8, 12), n = Math.max(2, Math.ceil(u * 13)); F = F.slice(0, n); strokeP(g, F, "rgba(255,255,230,.35)", 7); strokeP(g, F, "rgba(255,255,255,.95)", 2); var q = F[F.length - 1]; glow(q[0], q[1], 24, "rgba(255,255,240,A)", .9); } });
  if (t < .25) drawSig(p.q.n, cx, 147, 14 + t * 12, 1 - t * 3);
}
function wwHolo(p){                                        // what the pathway really looks like, turning in the middle of the ring
  var k = Math.min(1, (S.t - p.at) * 2.2), m = FIM["cn_" + p.q.k], im = m && m.b, small = cv.clientWidth < 500, r = (small ? 33 : 58) * (1 - Math.pow(1 - k, 3)), y = small ? 78 : 104;          // on a phone the words need more of the picture
  g.fillStyle = "rgba(2,12,22," + .5 * k + ")"; g.fillRect(-8, -8, W + 16, H + 16);
  g.save(); var gr = g.createRadialGradient(PX, y, 4, PX, y, r + 6); gr.addColorStop(0, "rgba(6,34,52,.97)"); gr.addColorStop(1, "rgba(4,20,34,.95)"); g.fillStyle = gr; g.beginPath(); g.arc(PX, y, r + 5, 0, 7); g.fill(); g.clip();
  if (im){ var s = im.width / 5, u = REDUCED ? 0 : Math.sin((S.t - p.at) * .8), fr = clamp(Math.round(7 + u * 7), 0, 14); g.imageSmoothingEnabled = true; g.globalAlpha = k; g.drawImage(im, fr % 5 * s, Math.floor(fr / 5) * s, s, s, PX - r, y - r, r * 2, r * 2); g.imageSmoothingEnabled = false; } g.restore();
  add_(function(){ g.lineWidth = 1.6; g.strokeStyle = p.ok ? "rgba(255,250,215,.9)" : "rgba(80,235,245,.8)"; g.beginPath(); g.arc(PX, y, r + 5, 0, 7); g.stroke(); for (var i = 0; i < 12; i++){ var a = S.t * .25 + i / 12 * 6.283; glow(PX + Math.cos(a) * (r + 5), y + Math.sin(a) * (r + 5), i === p.q.n ? 11 : 5, i === p.q.n ? "rgba(255,240,170,A)" : "rgba(90,240,250,A)", .8 * k); } });
  drawSig(p.q.n, PX - r - 24, y, 16, k);
}
function wwHint(b){ return b.st === "open" ? "The Warden is dizzy: touch him!" : b.st === "wind" || b.st === "spin" ? "Get up on a root shelf!" : ""; }
// a question that comes with a real scan as well as the model: the scan first
function wwTabs(q){
  var t0 = $("qTab0"), t1 = $("qTab1"); if (!q.scan) return; var pz = PUZZLES[q.scan];
  function show(scan){ if (!QZ) return; QZ.scan = scan; t0.setAttribute("aria-pressed", !scan); t1.setAttribute("aria-pressed", scan); $("qTurn").hidden = scan || !(FIM[q.model] && FIM[q.model].b); $("qCap").textContent = scan ? pz.caption : q.caption; var qc = $("qCv"), F = FILMS[q.scan]; if (scan){ var c = qc.getContext("2d"), s = qc.width / Math.max(F.w, F.h); c.fillStyle = "#05080c"; c.fillRect(0, 0, qc.width, qc.height); drawFilm(c, q.scan, (qc.width - F.w * s) / 2, (qc.height - F.h * s) / 2, F.w * s, F.h * s, pz.highlight); } }
  WWT = [t0.onclick, t1.onclick, t1.innerHTML]; t1.innerHTML = "Real scan"; $("qTabs").hidden = false; t0.onclick = function(){ show(false); }; t1.onclick = function(){ show(true); }; show(true);
}
var WWT = null, ED4 = false;
function wwTabsOff(){ if (!WWT) return; $("qTab0").onclick = WWT[0]; $("qTab1").onclick = WWT[1]; $("qTab1").innerHTML = WWT[2]; $("qTabs").hidden = true; WWT = null; }
function markNerve(){ return bake(16, 16, function(R){ R(5, 1, 2, 2, "#c46a2a"); R(9, 1, 2, 2, "#c46a2a"); R(4, 3, 8, 2, "#7a4a20"); R(3, 5, 10, 2, "#5a3416"); R(4, 7, 8, 4, "#f0a030"); R(5, 11, 6, 2, "#e08a20"); R(7, 13, 2, 2, "#c06a18"); R(7, 8, 2, 4, "#6ff0f0"); R(5, 7, 1, 2, "#6ff0f0"); R(10, 7, 1, 2, "#6ff0f0"); R(6, 9, 1, 1, "#6ff0f0"); R(9, 9, 1, 1, "#6ff0f0"); }); }
