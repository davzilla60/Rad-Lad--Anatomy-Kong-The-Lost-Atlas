/* ======================================================================
   THE PLEXUS KEEPER: the secret boss behind the Plexus Gate (after 2-5), all about the nerves of the arms and legs.
   Twelve hearts. The first eight go to questions with turning models (tools/muscle/plexus/nerves.py); the last four go to
   the Great Weave: something in a body has stopped working, and she jumps up and pulls the cord of the nerve that failed.
   The Keeper lives in S.boss with who "pk"; the bar, the questions and wrong answers are the 1-11 boss engine, as for the Warden.
   Beating the Keeper gives the Reflex: once a level, a fall is caught and costs nothing.
   ====================================================================== */
var PKV = /*__PLEXUS_VOICE__*/null;            // assets/audio/plexus_voice.mp3 (cinematic/voice/plexus_boss_gen.py)
WHO.keeper = { name:"The Plexus Keeper", col:"#ffcf7a" };
S.plexus = load("plexus", false);              // beaten
S.plexMet = load("plexMet", false);            // the gate has been seen, so the title screen offers the fight
S.reflex = load("reflex", false); S.reflexUsed = false;
if (FORD) Object.keys(FORD).forEach(function(k){ if (/^pn_/.test(k)) FNERVE[k] = ""; });
function pnq(k, caption, prompt, options, explain){ return Object.assign(qs("x", prompt, options, explain, "ff_pn_" + k), { model:"pn_" + k, caption:"3D model: " + caption }); }
FIGHTS.pk = { hearts:12, name:"The Plexus Keeper", title:"THE PLEXUS KEEPER", sub:"Guardian of the nerves of the arms and legs", music:"plexus", port:"pk_port", sets:[
  { kick:"THE ROOTS", moves:["shut", "warp"], steps:[
    pnq("roots", "the right side of the neck and shoulder, seen from the front.", "These gold nerves weave together to supply the whole arm: the brachial plexus. Which roots do they start from?", ["C5 to T1", "C1 to C4", "T2 to T6", "L2 to L4", "L4 to S3"], "The brachial plexus comes from C5, C6, C7, C8 and T1. It passes behind the clavicle and into the armpit."),
    pnq("sciatic", "the pelvis and right thigh, seen from behind.", "The gold nerve is the thickest in the body. It runs down the back of the thigh. Which roots does it start from?", ["L4 to S3", "C5 to T1", "T1 to T5", "L1 to L2", "S4 to S5"], "The sciatic nerve comes from L4 to S3. It works the hamstrings, then splits into the tibial and common fibular nerves.") ] },
  { kick:"THE ARM", moves:["tap", "shut2"], steps:[
    pnq("axil", "the right shoulder, seen from behind.", "The gold nerve winds round the top of the humerus, so a dislocated shoulder can stretch it. Which big muscle does it work?", ["Deltoid", "Biceps brachii", "Triceps brachii", "Pectoralis major", "Latissimus dorsi"], "The axillary nerve (C5 and C6) works the deltoid and teres minor. It passes round the surgical neck of the humerus."),
    pnq("radial", "the right arm, seen from behind.", "The gold nerve runs in a groove down the back of the humerus. Which movements does it power?", ["Straightening the elbow and wrist", "Bending the elbow", "Spreading the fingers", "Bending the wrist", "Lifting the arm out to the side"], "The radial nerve (C5 to T1) works triceps and the muscles that straighten the wrist and fingers. A fracture of the humeral shaft can injure it.") ] },
  { kick:"THE HAND", moves:["warp", "tap2", "shut2"], steps:[
    pnq("ulnar", "the right elbow, seen from the inner side and behind.", "Knock this nerve and your hand tingles: it’s the ‘funny bone’. Which nerve passes behind the medial epicondyle?", ["Ulnar nerve", "Median nerve", "Radial nerve", "Axillary nerve", "Musculocutaneous nerve"], "The ulnar nerve (C8 and T1) lies just under the skin behind the medial epicondyle. It works most of the small muscles of the hand."),
    pnq("median", "the right hand, palm towards you.", "The gold nerve goes through the carpal tunnel, then works the muscles at the base of the thumb. Which nerve is it?", ["Median nerve", "Ulnar nerve", "Radial nerve", "Musculocutaneous nerve", "Long thoracic nerve"], "The median nerve (C5 to T1) goes through the carpal tunnel. When it is squeezed there, the thumb gets weak and the thumb, index and middle fingers go numb.") ] },
  { kick:"THE LEG", moves:["shut2", "warp2", "tap2"], steps:[
    pnq("femoral", "the pelvis and right thigh, seen from the front.", "The gold nerve comes from L2 to L4 and enters the front of the thigh. Which movement does it power?", ["Straightening the knee", "Bending the knee", "Standing on tiptoe", "Lifting the foot", "Pulling the thighs together"], "The femoral nerve (L2 to L4) works the quadriceps, which straightens the knee. It is the nerve tested by the knee jerk."),
    pnq("fibular", "the right knee, seen from the outer side.", "The gold nerve winds round the neck of a bone, just under the skin, where a tight cast can press on it. Which bone?", ["Fibula", "Tibia", "Femur", "Patella", "Talus"], "The common fibular nerve winds round the neck of the fibula. Pressure there can cause foot drop.") ] },
  { kick:"THE GREAT WEAVE", moves:["shut", "weave"], steps:[] }
] };
BSAY.pk = { open:"pk_open", right:["pk_right1", "pk_right2", "pk_right3"], wrong:["pk_wrong1", "pk_wrong2", "pk_wrong3"], ko:"pk_ko", at:{ 8:"pk_8", 4:"pk_4", 1:"pk_1" } };
// the cords of the Great Weave: name, roots, arm (gold) or leg (silver blue)
var CORDS = { axil:["Axillary", "C5, C6", 0], radial:["Radial", "C5 to T1", 0], median:["Median", "C5 to T1", 0], ulnar:["Ulnar", "C8, T1", 0], mc:["Musculocutaneous", "C5 to C7", 0], lt:["Long thoracic", "C5 to C7", 0], ss:["Suprascapular", "C5, C6", 0],
  fem:["Femoral", "L2 to L4", 1], obt:["Obturator", "L2 to L4", 1], tib:["Tibial", "L4 to S3", 1], cfib:["Common fibular", "L4 to S2", 1], sg:["Superior gluteal", "L4 to S1", 1], ig:["Inferior gluteal", "L5 to S2", 1] };
// k: the hologram, n the answer, o the others, c the clues (a second one for a second try), e what it was
var WEAVES = [
  { k:"xfoot", n:"cfib", o:["tib", "fem", "obt"], c:["The front of the foot won’t lift. It drags and slaps the ground with every step.", "Foot drop. This nerve winds round the neck of the fibula."], e:"The common fibular nerve works the muscles that lift the foot, such as tibialis anterior. Losing it causes foot drop." },
  { k:"xwrist", n:"radial", o:["median", "ulnar", "axil"], c:["The hand hangs down. The wrist and fingers won’t straighten.", "Wrist drop, after a break in the shaft of the humerus."], e:"The radial nerve works the muscles that straighten the wrist and fingers. Losing it causes wrist drop." },
  { k:"xwing", n:"lt", o:["ss", "axil", "mc"], c:["Pushing on a wall makes the shoulder blade stick out like a wing.", "Winged scapula. Serratus anterior has gone quiet."], e:"The long thoracic nerve works serratus anterior, which holds the scapula against the ribs." },
  { k:"xthigh", n:"obt", o:["fem", "sg", "tib"], c:["The thigh won’t pull in towards the other leg.", "The adductors are weak. This nerve goes through the obturator foramen."], e:"The obturator nerve works the adductor muscles on the inner side of the thigh." },
  { k:"xtoe", n:"tib", o:["cfib", "fem", "obt"], c:["Standing on tiptoe is impossible on this side.", "The calf is weak. This nerve runs behind the knee and behind the medial malleolus."], e:"The tibial nerve works gastrocnemius and soleus, which push the foot down." },
  { k:"xhip", n:"sg", o:["ig", "obt", "fem"], c:["Standing on this leg, the hip on the other side drops.", "Gluteus medius and minimus can’t hold the pelvis level."], e:"The superior gluteal nerve works gluteus medius and minimus, which keep the pelvis level on one leg." },
  { k:"xelbow", n:"mc", o:["axil", "ulnar", "lt"], c:["Biceps is weak: the elbow bends poorly, and the outer forearm is numb.", "Biceps and brachialis are weak."], e:"The musculocutaneous nerve works biceps brachii and brachialis, then gives feeling to the outer forearm." },
  { k:"xfing", n:"ulnar", o:["median", "axil", "mc"], c:["The fingers won’t spread apart, and the little finger is numb.", "Most of the small muscles of the hand are weak. This is the ‘funny bone’ nerve."], e:"The ulnar nerve works the interossei, which spread the fingers and close them again." }
];
var PKX = [96, 192, 288], PKH = 12, HY = GY - 50;      // where the Keeper hovers, how far off the floor, and how high the cords' rings hang
function loadPlex(){
  if (PKGO || !FORD) return; PKGO = true;
  Object.keys(FORD).forEach(function(k){ if (!/^pn_/.test(k)) return; FIM[k] = {}; var u = ASSETS["for_" + k + "_b"]; if (!u) return;
    fetchMedia(u).then(function(b){ return loadImg(URL.createObjectURL(new Blob([b], { type:"image/webp" }))); }).catch(function(){ return loadImg(u); }).then(function(i){ FIM[k].b = i; }, function(){}); });
}
var PKGO = false, EDW = false;

function buildLoom(){
  buildBurrow(); LV.id = "pk"; LV.name = "The Loom";
  [4, 5, 6, 17, 18, 19].forEach(function(c){ LV.g[9 * 24 + c] = 0; });           // one clear floor
}
function pkRound(b){
  b.st = "idle"; b.t = 0; b.pre = false; b.w = null; b.path = null; b.sc = 1; b.y = GY - PKH; b.tx = b.x = P.x < W / 2 ? 288 : 96; wpOff();
  if (b.round === 4){ if (!b.pq) b.pq = shuffle(WEAVES).slice(0, 4).map(function(q){ return { q:q, n:0 }; }); b.moves = ["shut", "weave"]; if (SFX.ctx) MUS.track("weave"); }
}
function pkSay(id){ bark(id, true); }
function pkFar(b){ var a = PKX.filter(function(x){ return Math.abs(x - b.x) > 20; }); return a[Math.floor(Math.random() * a.length)]; }
function pkStep(b, dt){
  var hot = b.round, i, u;
  b.x += (b.tx - b.x) * Math.min(1, dt * 3.2);
  var ty = b.st === "tired" || b.st === "open" || b.st === "stun" ? GY : b.st === "weave" ? GY - 26 : GY - PKH; b.y += (ty - b.y) * Math.min(1, dt * 5);
  switch (b.st){
    case "idle": if (b.t > .6){ var m = b.moves.shift(); if (!m){ if (!b.haz.length) go(b, "tired"); break; } b.move = m; if (m === "weave"){ b.tx = W / 2; go(b, "rise"); break; } b.tx = pkFar(b); go(b, m.slice(0, 4)); b.left = m === "shut" ? 2 : m === "shut2" ? 3 + (hot > 2 ? 1 : 0) : m === "warp" || m === "tap" ? 2 : 3; } break;
    // the shuttle: gold ones fly high (roll), silver ones fly low (jump)
    case "shut": if (!b.n){ b.n = 1; tipOnce("pkS", "THE SHUTTLE", "Gold flies high: roll. Silver flies low: jump"); if (!b.said1){ b.said1 = 1; pkSay("pk_shut"); }
        var d = b.sd = b.sd ? -b.sd : P.x < W / 2 ? -1 : 1, hi = b.last === undefined ? Math.random() < .5 : Math.random() < .7 ? !b.last : b.last; b.last = hi; b.haz.push({ k:"shut", d:d, hi:hi, x:d > 0 ? -26 : W + 26, t:-(hot > 1 ? .75 : .95), v:205 + hot * 14 }); SFX.play("rattle"); }
      if (b.t > (hot > 1 ? 1.15 : 1.4)){ if (--b.left > 0) go(b, "shut"); else go(b, "rest"); } break;
    // the warp: threads drop from the roof, all but one gap
    case "warp": if (!b.n){ b.n = 1; tipOnce("pkW", "THE WARP", "Stand in the gap"); if (!b.said2){ b.said2 = 1; pkSay("pk_warp"); }
        var c = Math.floor(P.x / 48), g0 = b.gap === undefined ? c : b.gap, far = hot > 2 ? 3 : 2, G = []; for (i = 0; i < 8; i++) if (i !== c && Math.abs(i - c) <= far && i !== g0) G.push(i); b.gap = G[Math.floor(Math.random() * G.length)]; b.haz.push({ k:"warp", gap:b.gap, t:-(hot > 2 ? 1.05 : 1.25) }); SFX.play("rattle"); }
      if (b.t > (hot > 2 ? 1.65 : 1.9)){ if (--b.left > 0) go(b, "warp"); else { b.gap = undefined; go(b, "rest"); } } break;
    // the reflex tap: waves run out along the floor both ways
    case "tap": case "tap2": if (!b.n){ b.n = 1; tipOnce("pkT", "THE REFLEX", "Jump the waves"); if (!b.said3){ b.said3 = 1; pkSay("pk_tap"); } SFX.play("whoosh"); }
      if (b.n === 1 && b.t > .75){ b.n = 2; SFX.play("stomp"); shake(b, .4); [-1, 1].forEach(function(s){ b.haz.push({ k:"wave", x:b.x + s * 12, vx:s * (118 + hot * 9) }); }); for (i = 0; i < 10; i++) puff(b.x + (Math.random() - .5) * 30, GY, "#a8d8ff"); }
      if (b.t > 1.55){ if (--b.left > 0){ b.tx = pkFar(b); go(b, "tap"); } else go(b, "rest"); } break;
    case "rest": if (!b.haz.some(function(h){ return h.k !== "wave"; }) && b.t > .5) go(b, "idle"); break;
    case "tired": if (!b.pre){ b.pre = true; var stp = b.F.sets[b.round].steps[b.queue[0]]; if (stp) wwReady(stp.model); SFX.play("fall"); } if (!b.haz.length && b.t > .7){ go(b, "open"); bark(BSAY.pk.open, true); say_live("The Keeper's threads have gone slack. Touch the Keeper."); } break;
    case "stun": if (b.t > 1.3) go(b, "idle"); break;
    case "rise": if (b.haz.length) break; if (b.t > .8){ go(b, "weave"); b.wN = (b.wN || 0) + 1; b.path = { ph:"fall", t:0 }; wwReady("pn_" + b.pq[0].q.k); SFX.play("rumble"); shake(b, .5); bark(b.wN > 1 ? "pk_weave3" : "pk_weave1", false); } break;
    case "weave": pkWeave(b, dt); break;
  }
  if (b.st !== "weave") b.dim = Math.max(0, (b.dim || 0) - dt * 1.6);
  pkHaz(b, dt);
}
function pkHaz(b, dt){
  for (var i = b.haz.length - 1; i >= 0; i--){ var h = b.haz[i], gone = false, live = P.inv <= 0 && S.mode === "play"; h.t = (h.t || 0) + dt;
    if (h.k === "shut"){ if (h.t > 0){ if (!h.on){ h.on = true; SFX.play("whoosh"); } h.x += h.d * h.v * dt; if (live && (h.hi ? hitBox(h.x, GY - 27, GY - 17, 11) : hitBox(h.x, GY - 9, GY, 11))) hurt(h.x); gone = h.d > 0 ? h.x > W + 40 : h.x < -40; } }
    else if (h.k === "warp"){ if (h.t > 0){ if (!h.on){ h.on = true; SFX.play("stomp"); shake(b, .3); } if (h.t < .2 && live){ var c = clamp(Math.floor(P.x / 48), 0, 7); if (c !== h.gap && Math.abs(P.x - (h.gap * 48 + 24)) > 28) hurt(P.x + P.face); } } gone = h.t > .55; }
    else { h.x += h.vx * dt; if (live && hitBox(h.x, GY - 11, GY, 4)) hurt(h.x); gone = h.x < -12 || h.x > W + 12; }
    if (gone) b.haz.splice(i, 1);
  }
}

/* --- the Great Weave: the cords come down, one is pulled, the hologram --- */
function cordX(i){ return 48 + 96 * i; }
function pkWeave(b, dt){
  var p = b.path, i; p.t += dt; b.dim = Math.min(1, (b.dim || 0) + dt * 1.4); b.tx = W / 2;
  if (p.ph === "fall"){
    if (p.t > 1.5){ var e = b.pq[0], q = e.q; p.q = q; p.lanes = shuffle([q.n].concat(q.o)); p.ph = "choose"; p.t = 0; p.T = b.wN === 1 ? 24 : 19; p.lane = -1; pkAsk(p, q.c[Math.min(e.n, q.c.length - 1)]); bark("pk_weave2", true); if (b.wN === 1) banner("THE GREAT WEAVE", "Jump and pull the cord of the nerve that failed"); }
  } else if (p.ph === "choose"){
    var L = clamp(Math.floor(P.x / 96), 0, 3); if (L !== p.lane){ p.lane = L; Array.prototype.forEach.call($("wpL").children, function(s, j){ s.classList.toggle("me", j === L); }); }
    $("wpB").style.width = Math.max(0, 100 * (1 - p.t / p.T)) + "%";
    if (p.t > .6 && !P.ground && P.y - ph() < HY + 7 && Math.abs(P.x - cordX(L)) < 13){ p.pick = L; pkPull(b, p, p.lanes[L] === p.q.n); }
    else if (p.t >= p.T){ p.pick = -1; pkPull(b, p, false); }
  } else if (p.ph === "pull"){
    if (!p.hit && p.t > .55){ p.hit = true;
      if (p.ok){ SFX.play("right"); shake(b, .5); bossRight(); b.roundHp = b.hp; for (i = 0; i < 26; i++) spark(b.x, b.y - 100); }
      else { S.wrong++; S.asked++; bossSay(pickSay(b, "wrong")); shake(b, .4); hurt(P.x + P.face, true); if (S.mode !== "play"){ wpOff(); return; } } }
    if (p.t > 1.5){ p.ph = "show"; p.t = 0; p.at = S.t; S.mode = "intro"; P.vx = 0; P.roll = 0; pkShow(p, function(){ if (S.boss !== b || b.path !== p) return; wpOff(); S.mode = "play"; KEY = {}; PAD = {}; pkWeaveEnd(b, p); }); }
  }
}
function pkPull(b, p, ok){ p.ph = "pull"; p.t = 0; p.ok = ok; P.vy = Math.max(P.vy, 40); SFX.play(p.pick < 0 ? "grind" : "clank"); SFX.play("magic"); }
function pkWeaveEnd(b, p){
  var e = b.pq.shift(); b.path = null;
  if (b.hp <= 0){ go(b, "stun"); SFX.play("stomp"); shake(b, .6); bossWon(); return; }
  if (!p.ok){ e.n++; b.pq.push(e); b.moves = ["shut", "weave"]; } else b.moves = [["shut", "weave"], ["tap", "weave"], ["warp", "shut", "weave"], ["tap2", "shut2", "weave"]][4 - b.hp];
  if (p.ok && S.hearts < 3 && b.hp === 2){ S.hearts++; hud(true); }
  go(b, "stun");
}
// the words are page elements, so they stay readable on a phone
function pkAsk(p, clue){
  $("wpL").innerHTML = p.lanes.map(function(n, i){ var c = CORDS[n]; return '<span style="left:' + (12.5 + 25 * i) + '%"><b>' + c[0] + "</b>" + c[1] + "</span>"; }).join("");
  $("wpK").textContent = "WHICH NERVE HAS FAILED?"; $("wpQ").textContent = clue; $("wpGo").hidden = true; $("wpT").hidden = false; $("wp").className = "wpath pk on"; say_live("Which nerve has failed? " + clue + " Cords from left to right: " + p.lanes.map(function(n){ return CORDS[n][0]; }).join(", ") + ". Jump under a cord to pull it.");
}
function pkShow(p, done){
  var c = CORDS[p.q.n]; $("wpL").innerHTML = ""; $("wpK").textContent = (p.ok ? "CORRECT: " : p.pick < 0 ? "TOO SLOW: IT WAS THE " : "NOT QUITE: IT WAS THE ") + c[0].toUpperCase() + " NERVE (" + c[1] + ")"; $("wpQ").textContent = p.q.e + (p.ok ? "" : " This one will come back."); $("wpT").hidden = true; $("wp").className = "wpath pk on " + (p.ok ? "yes" : "no");
  var g1 = $("wpGo"); g1.hidden = false; g1.innerHTML = "Carry on &#9654;"; g1.onclick = function(){ g1.onclick = null; SFX.play("select"); done(); }; say_live($("wpK").textContent + ". " + $("wpQ").textContent); setTimeout(function(){ if (!g1.hidden) g1.focus({ preventScroll:true }); }, 350);
}

/* --- after a round, a knock-out, the end --- */
function pkWon(b){
  b.round++; b.roundHp = b.hp; S.cp = null; if (S.hearts < 3){ S.hearts++; hud(true); }
  bossRound(); P.inv = 1.2; banner(b.F.sets[b.round].kick, b.round === 4 ? "The last four hearts" : b.hp + " hearts to go");
}
function pkRetry(){
  var b = S.boss; S.mode = "intro"; b.st = "wait"; b.haz = []; wpOff();
  wwPanel("Knocked out!", "The Keeper still has " + b.roundHp + (b.roundHp === 1 ? " heart." : " hearts.") + " Try again from here, or leave the Loom and come back another day.", "Try again", "Leave").then(function(r){
    if (S.boss !== b) return; if (r){ S.hearts = 3; respawn(); return; } b.quit = true;
  });
}
function pkSkip(b){                                        // editor
  if (b.round < 4){ b.hp -= b.F.sets[b.round].steps.length; bossHud(true); bossWon(); return; }
  if (b.path){ if (b.path.ph === "choose"){ b.path.pick = b.path.lanes.indexOf(b.path.q.n); P.x = cordX(b.path.pick); pkPull(b, b.path, true); } return; }
  b.moves = ["weave"]; b.haz = []; if (b.st !== "rise") go(b, "idle");
}
async function keeperFight(){
  var quick = EDW; EDW = false; loadVO(); loadPlex(); buildLoom(); buildLevelArt(); S.arrows = []; S.rocks = []; S.rolls = []; S.parts = []; S.bones = []; S.cp = null; S.warp = S.next = S.chart = null; S.quake = 0; S.portal = 0; wpOff();
  S.fade = S.fadeTo = 1; S.hearts = 3; S.camY = 0; S.cam = 0; var b = bossSetup("pk"); $("bossBar").hidden = true; resetPlayer(LV.start); P.ground = true; S.mode = "intro"; b.st = "wait"; b.x = b.tx = 268; b.y = GY - PKH; b.dim = 0; b.wake = 0; hud(); $("edBar").hidden = !ED; $("edNext").textContent = "Win this round ▶";
  function live(){ return S.boss === b; }
  var k = S.trick = { skip:quick }, on = function(){ return live() && !k.skip; };
  if (SFX.ctx) MUS.track(false); await fade(0); if (!live()) return "quit"; $("bSkip").textContent = "Skip ▸▸"; $("bSkip").hidden = false;
  if (on()){ SFX.play("rattle"); await after(.8); } if (on()) await bark("pk_who");
  if (on()){ b.wake = S.t; SFX.play("magic"); SFX.play("rumble"); shake(b, .6); await after(1.3); } var L = ["pk_you", "pk_i", "pk_test", "pk_know"], i; for (i = 0; i < L.length && on(); i++) await bark(L[i]);
  if (!live()) return "quit"; S.trick = null; $("bSkip").hidden = true; b.wake = undefined; $("bossBar").hidden = false; if (quick){ b.round = 4; b.hp = b.roundHp = 4; } bossRound(); b.st = "wait"; P.x = LV.start.x; b.x = b.tx = 268;
  MUS.track(quick ? "weave" : "plexus"); banner(b.F.title, b.F.sub.toUpperCase()); await bark("pk_start"); if (!live()) return "quit";
  b.st = "idle"; b.t = 0; S.mode = "play";
  await waitFor(function(){ return !live() || b.st === "beaten" || b.quit; }); if (!live()) return "quit";
  if (b.quit){ MUS.track(false); await fade(1); if (!live()) return "quit"; bossOff(); return "left"; }
  // beaten
  S.mode = "intro"; P.vx = 0; P.roll = 0; P.inv = 0; b.hurt = 0; b.moves = []; b.path = null; b.dim = 0; wpOff(); MUS.track(false); banner("THE KEEPER IS BEATEN!", "Every thread in its place"); await waitFor(function(){ return !S.bark || !live(); }); await after(1.4); if (!live()) return "quit";
  if (Math.abs(P.x - b.x) < 70) P.x = b.x < W / 2 ? b.x + 78 : b.x - 78; P.y = GY; P.ground = true; P.face = P.x < b.x ? 1 : -1;
  k = S.trick = { skip:false }; $("bSkip").hidden = false; b.bow = S.t;
  if (on()) await bark("pk_out"); if (on()){ b.gift = S.t; SFX.play("magic"); await bark("pk_prize"); } if (on()) await bark("pk_prize2"); b.given = true; SFX.play("page"); if (on()) await bark("pk_thanks");
  if (on()){ SFX.play("tap"); await after(.3); SFX.play("magic"); var jx = clamp(P.x - P.face * 44, 30, W - 30); S.jas = { x:jx, y:GY, tx:null, face:P.face, behind:0, bt:0, a:0, at:1, anim:0 }; for (i = 0; i < 20; i++) spark(jx, GY - 14); await after(.8); }
  L = ["pk_j1", "pk_owe", "pk_j2"]; for (i = 0; i < L.length && on(); i++) await bark(L[i]);
  if (!live()){ S.jas = null; return "quit"; } S.trick = null; $("bSkip").hidden = true;
  b.prize = S.t; $("bossBar").hidden = true; MUS.flourish(); S.reflex = S.plexus = true; save("reflex", true); save("plexus", true); unlock("plexus"); reflexHud(); await after(.6); if (!live()) return "quit";
  await wwPanel("The Reflex", "If you fall, it pulls you straight back, and you don’t lose a heart. It works by itself, once in each level.", "Take the Reflex");
  if (!live()) return "quit"; await fade(1); if (!live()) return "quit"; S.jas = null; bossOff(); return "won";
}
function keeperGate(){ return gateFight(keeperFight); }                          // from the gate at the end of 2-5: the level is put back afterwards
function keeperAlone(){ return edRun(async function(){ if (!ED) EDW = false; var r = await keeperFight(); return r === "quit" ? false : undefined; }); }
function pkHint(b){ return b.st === "open" ? "The threads are slack: touch the Keeper!" : b.path && b.path.ph === "choose" ? "Jump and pull a cord!" : b.st === "warp" ? "Stand in the gap!" : ""; }

/* --- the Reflex: a fall is caught once a level --- */
function reflexHud(){ var on = S.reflex && LEVELS[LV.id] && !S.boss, c = $("hReflex"); if (!c) return; c.hidden = !on; $("hReflexI").style.opacity = S.reflexUsed ? .25 : 1; c.title = "The Reflex: catches you once in each level" + (S.reflexUsed ? " (used)" : ""); }
function reflexStep(){                                     // the last piece of real floor she stood on
  if (!S.reflex || !P.ground || P.on || P.fly) return; var y = Math.floor(P.y / T); if (P.y % T) return;
  function firm(x){ var c = Math.floor(x / T); return solidAt(c, y) || topAt(c, y); } if (firm(P.x - 7) && firm(P.x + 7)) S.firm = { x:P.x, y:P.y, lv:LV.id };
}
function reflexCatch(){
  if (!S.reflex || S.reflexUsed || S.boss || S.tut || !LEVELS[LV.id]) return false; S.reflexUsed = true; reflexHud(); SFX.play("magic"); banner("THE REFLEX!", "Caught. It’s back in the next level");
  var f = S.firm; if (!f || f.lv !== LV.id || LV.chase.length){ S.mode = "ko"; S.koT = 1.6; P.ko = false; return true; }
  P.x = f.x; P.y = f.y; P.prevBottom = f.y; P.vx = P.vy = 0; P.roll = 0; P.climb = false; P.fly = null; P.on = null; P.inv = 1.6; S.cam = camLim(P.x - W / 2); S.pull = S.t; for (var i = 0; i < 16; i++) spark(P.x, P.y - 12); return true;
}
function drawReflex(){ if (S.pull === undefined) return; var t = S.t - S.pull; if (t > .9){ S.pull = undefined; return; } add_(function(){ var F = fibre(P.x, P.y - 230, P.x, P.y - 14, 3, 5, 12), a = 1 - t / .9; strokeP(g, F, "rgba(255,190,70," + .3 * a + ")", 6); strokeP(g, F, "rgba(255,240,200," + a + ")", 1.4); glow(P.x, P.y - 14, 26, "rgba(255,200,90,A)", .6 * a); }); }

/* --- drawing --- */
var PKC = [["255,176,60", "#ffb63c"], ["110,190,255", "#7cc4ff"]];                 // gold for the arm, silver blue for the leg
function pkPose(b){
  var q = Math.floor(S.t * 4.5) % 4, w2 = Math.floor(S.t * 5) % 2;
  if (b.st === "beaten") return b.bow ? "bow" : "limp" + Math.floor(S.t * 2) % 2;
  if (b.hurt > 0 && b.st !== "weave") return "limp0"; if (b.bash) return "cast" + w2;
  switch (b.st){
    case "tired": case "open": case "stun": return "limp" + Math.floor(S.t * 2) % 2;
    case "shut": case "warp": return "cast" + w2; case "tap": case "tap2": return b.n < 2 ? "tap0" : b.t < 1.15 ? "tap1" : "idle" + q;
    case "weave": case "rise": return "weave" + w2;
  }
  return "idle" + q;
}
function pkSpr(name, x, y, sc, a, dark){
  var im = SPR.pk[name]; if (!im) return; if (dark){ var K = SPR.pkDark || (SPR.pkDark = {}); if (!K[name]){ var c = mk(im.width, im.height), q = c.getContext("2d"); q.drawImage(im, 0, 0); q.globalCompositeOperation = "source-in"; q.fillStyle = "#04070f"; q.fillRect(0, 0, c.width, c.height); K[name] = c; } im = K[name]; }
  var w = im.width / RS * sc, h = im.height / RS * sc; g.save(); if (a !== undefined) g.globalAlpha = a; g.translate(snap(x), snap(y + 6)); g.drawImage(im, -w / 2, -h, w, h); g.restore();
}
var PKEYE = { tap0:[-5, 102], tap1:[13, 89], weave0:[2, 104], weave1:[-2, 104], limp0:[4, 83], limp1:[-4, 83], bow:[0, 84] };          // where the eye is in each pose (pose3d.py prints it)
function pkEye(b){ return PKEYE[pkPose(b)] || [0, 103]; }
function drawKeeperBack(b){
  var i, x = b.x + (b.hurt > 0 ? Math.sin(S.t * 60) : 0), slack = b.st === "tired" || b.st === "open" || b.st === "stun" || b.st === "beaten", y = b.y + (slack ? 0 : Math.sin(S.t * 1.8) * 2.2), wk = b.wake === undefined ? 1 : b.wake ? clamp((S.t - b.wake) / 1.2, 0, 1) : 0;
  if (b.dim > 0){ g.fillStyle = "rgba(3,6,18," + .55 * b.dim + ")"; g.fillRect(-8, -8, W + 16, H + 16); }
  if (wk < 1){ g.fillStyle = "rgba(2,4,12," + .72 * (1 - wk) + ")"; g.fillRect(-8, -8, W + 16, H + 16); }
  // the Keeper's own threads, up to the loom; slack ones sag
  add_(function(){ for (i = 0; i < 10; i++){ var s = i % 2 ? 1 : -1, n = Math.floor(i / 2), x0 = x + s * (7 + n * 2.4), y0 = y - (slack ? 92 : 108) + n * 3, x1 = x + s * (24 + n * 26) + Math.sin(S.t * .7 + i) * 4, sag = slack ? 26 + n * 7 : 5, c = PKC[i % 2][0], a = (slack ? .22 : .5) * wk * (b.st === "weave" ? .6 : 1), P2 = [], j; for (j = 0; j <= 10; j++){ var u = j / 10; P2.push([x0 + (x1 - x0) * u, y0 + (-10 - y0) * u + Math.sin(u * Math.PI) * sag * (1 + .1 * Math.sin(S.t * 2 + i))]); }
      strokeP(g, P2, "rgba(" + c + "," + a * .3 + ")", 4); strokeP(g, P2, "rgba(" + c + "," + a + ")", 1); if (!slack){ var m = (S.t * .5 + i * .31) % 1, f = P2[Math.floor((1 - m) * 9.99)]; glow(f[0], f[1], 5, "rgba(" + c + ",A)", .8 * wk); } } });
  shadow(x, GY, 26); if (b.path) add_(function(){ glow(x, y - 60, 80, "rgba(255,190,90,A)", .22 + .06 * Math.sin(S.t * 3)); });
  if (wk < 1) pkSpr("idle0", x, y, 1, 1, true); if (wk > 0) pkSpr(pkPose(b), x, y, 1, wk);
  var E = pkEye(b), ex = x + E[0], ey = y - E[1], e = slack ? .28 + .1 * Math.sin(S.t * 5) : (b.st === "idle" || b.st === "wait" ? .42 : .58) * (b.wake === undefined ? 1 : Math.max(.15, wk)); if (b.st !== "beaten" || !b.bow) add_(function(){ glow(ex, ey, 20, "rgba(255,190,80,A)", e); glow(ex, ey, 7, "rgba(255,240,190,A)", e); });
  if (b.st === "tap" && b.n < 2){ var tk = Math.min(1, b.t / .75); add_(function(){ for (i = 0; i < 3; i++){ g.strokeStyle = "rgba(130,205,255," + (.8 - i * .2) + ")"; g.lineWidth = 1.2; g.beginPath(); g.ellipse(x, GY + 1, (8 + i * 9) * tk, (2 + i * 1.3) * tk, 0, 0, 7); g.stroke(); } }); }
  if (slack && b.st !== "beaten") wwStars(ex, ey - 16); if (b.st === "open" && !b.bash) marker(ex, ey - 26);
  if (b.path) pkCords(b);
}
function pkShuttle(x, y, d, k){                              // a weaver's shuttle, trailing its thread
  var c = PKC[k]; g.save(); g.translate(x, y); g.scale(d, 1); [["#1c1420", 1], [k ? "#8fb8dc" : "#d99a3c", 0]].forEach(function(q){ var o = q[1]; g.fillStyle = q[0]; g.beginPath(); g.moveTo(13 + o, 0); g.quadraticCurveTo(4, -5.2 - o, -9, -3.4 - o); g.lineTo(-13 - o, 0); g.lineTo(-9, 3.4 + o); g.quadraticCurveTo(4, 5.2 + o, 13 + o, 0); g.fill(); });
  g.fillStyle = k ? "#dcefff" : "#ffe3a4"; g.beginPath(); g.ellipse(-1, -.4, 5.4, 1.7, 0, 0, 7); g.fill(); g.fillStyle = c[1]; g.fillRect(-4.5, -1.1, 7, 1.5); g.restore(); add_(function(){ glow(x, y, 15, "rgba(" + c[0] + ",A)", .5); });
}
function drawKeeperFront(b){
  b.haz.forEach(function(h){
    if (h.k === "shut"){ var y = h.hi ? GY - 22 : GY - 5, k = h.hi ? 0 : 1, c = PKC[k][0], x0 = h.d > 0 ? 0 : W;
      add_(function(){ if (h.t < 0){ var f = .35 + .35 * Math.sin(S.t * 22); g.strokeStyle = "rgba(" + c + "," + f + ")"; g.lineWidth = 1; g.setLineDash([7, 5]); g.lineDashOffset = -h.d * S.t * 60; g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); g.setLineDash([]); g.fillStyle = "rgba(" + c + "," + .10 + ")"; g.fillRect(0, y - 5, W, 10); }
        else { var F = [], i; for (i = 0; i <= 14; i++){ var u = i / 14; F.push([x0 + (h.x - x0) * u, y + Math.sin(u * 15 + S.t * 14) * 1.6 * (1 - u)]); } strokeP(g, F, "rgba(" + c + ",.25)", 4); strokeP(g, F, "rgba(" + c + ",.9)", 1.1); } });
      if (h.t < 0) pkShuttle(h.d > 0 ? 9 : W - 9, y + Math.sin(S.t * 40) * .7, h.d, k); else pkShuttle(h.x, y, h.d, k);
      if (h.t < 0){ var ax = h.d > 0 ? 30 : W - 30; g.fillStyle = PKC[k][1]; g.beginPath(); if (h.hi){ g.moveTo(ax - 5, GY - 40); g.lineTo(ax + 5, GY - 40); g.lineTo(ax, GY - 33); } else { g.moveTo(ax - 5, GY - 18); g.lineTo(ax + 5, GY - 18); g.lineTo(ax, GY - 25); } g.fill(); } }
    else if (h.k === "warp"){ var on = h.t > 0, fa = on ? clamp(1 - (h.t - .2) / .35, 0, 1) : 1;
      for (var q = 0; q < 8; q++){ var ok = q === h.gap; if (on && !ok) continue; if (on && h.t > .25) continue; var px = q * 48 + 2, fl = .6 + .4 * Math.sin(S.t * 14); g.fillStyle = "#1a1220"; g.fillRect(px - 1, GY, 46, 7); g.fillStyle = ok ? "#7dff8a" : "rgba(255," + Math.round(70 + 50 * fl) + ",60,1)"; g.fillRect(px, GY + 1, 44, 5); if (!ok){ g.fillStyle = "rgba(255,70,50,.13)"; g.fillRect(px, GY - 60, 44, 60); }
        else { var ay = GY - 44 + 3 * Math.sin(S.t * 9); g.fillStyle = "#1a1220"; g.beginPath(); g.moveTo(px + 11, ay - 2); g.lineTo(px + 33, ay - 2); g.lineTo(px + 22, ay + 12); g.fill(); g.fillStyle = "#7dff8a"; g.beginPath(); g.moveTo(px + 14, ay); g.lineTo(px + 30, ay); g.lineTo(px + 22, ay + 9.5); g.fill(); } }
      add_(function(){
        for (var i = 0; i < 8; i++){ var X = i * 48, c = PKC[i % 2][0]; if (i === h.gap){ if (!on || h.t < .25){ var gr = g.createLinearGradient(0, GY - 50, 0, GY); gr.addColorStop(0, "rgba(150,255,170,0)"); gr.addColorStop(1, "rgba(150,255,170,.24)"); g.fillStyle = gr; g.fillRect(X + 3, GY - 50, 42, 50); } continue; }
          for (var j = 0; j < 4; j++){ var tx = X + 7 + j * 11.5; if (!on){ var dn = clamp((h.t + 1.25) / 1.1, 0, 1); g.strokeStyle = "rgba(" + c + "," + (.5 + .2 * Math.sin(S.t * 16 + i)) + ")"; g.lineWidth = 1.1; g.beginPath(); g.moveTo(tx, -4); g.lineTo(tx, 40 + 60 * dn); g.stroke(); glow(tx, 40 + 60 * dn, 5, "rgba(" + c + ",A)", .5); }
            else { [[5, .22], [1.6, .95]].forEach(function(q){ g.strokeStyle = "rgba(" + c + "," + q[1] * fa + ")"; g.lineWidth = q[0]; g.beginPath(); g.moveTo(tx, -4); g.lineTo(tx, GY); g.stroke(); }); glow(tx, GY, 9, "rgba(" + c + ",A)", .7 * fa); } }
          } }); }
    else add_(function(){ var s = h.vx > 0 ? 1 : -1; for (var i = 0; i < 4; i++){ g.strokeStyle = "rgba(130,205,255," + (.95 - i * .22) + ")"; g.lineWidth = 2 - i * .35; g.beginPath(); g.arc(h.x - s * i * 5, GY + 2, 11 - i * 1.6, s > 0 ? -1.75 : -3.0, s > 0 ? -.14 : -1.39); g.stroke(); } glow(h.x, GY - 5, 14, "rgba(120,200,255,A)", .6); });
  });
  if (b.bash && b.bash.bone) pkShuttle(b.bash.bone.x, b.bash.bone.y, P.x < b.x ? -1 : 1, 0);
  if (b.gift && !b.given){ var u = clamp((S.t - b.gift - 1) / 4.5, 0, 1), e = u * u * (3 - 2 * u), gx = b.x + (P.x - b.x) * e, gy = GY - 58 + 38 * e - Math.sin(e * Math.PI) * 14; pkCoil(gx, gy, 9, 1); }
  if (b.path && b.path.ph === "show") pkHolo(b.path);
  if (b.prize){ var t = S.t - b.prize, kk = Math.min(1, t * 1.6); g.fillStyle = "rgba(4,8,20," + .74 * kk + ")"; g.fillRect(-8, -8, W + 16, H + 16); add_(function(){ g.save(); g.translate(W / 2, 92); g.rotate(S.t * .18); for (var i = 0; i < 12; i++){ g.rotate(Math.PI / 6); var gr = g.createLinearGradient(0, 0, 0, -130), c = PKC[i % 2][0]; gr.addColorStop(0, "rgba(" + c + "," + .34 * kk + ")"); gr.addColorStop(1, "rgba(" + c + ",0)"); g.fillStyle = gr; g.beginPath(); g.moveTo(0, 0); g.lineTo(-13, -130); g.lineTo(13, -130); g.fill(); } g.restore(); }); pkCoil(W / 2, 92 + Math.sin(S.t * 2) * 3, 27, kk); }
}
function pkCoil(x, y, r, a){                                 // the Reflex: a coil of gold and silver nerve
  add_(function(){ glow(x, y, r * 2.2, "rgba(255,200,90,A)", .55 * a); }); g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(Math.sin(S.t * 1.4) * .15); g.lineCap = "round";
  for (var p = 0; p < 2; p++) for (var i = 0; i < 5; i++){ g.strokeStyle = p ? ["#ffb63c", "#ffe0a0", "#7cc4ff", "#ffcf6a", "#cfeaff"][i] : "#241624"; g.lineWidth = r * (p ? .15 : .28); g.beginPath(); g.ellipse(0, 0, r * (.72 + .07 * i), r * (.42 + .10 * i), i * .63, 0, 6.283); g.stroke(); }
  g.restore();
}
function pkCords(b){                                         // four nerve cords with a ring on the end
  var p = b.path, i, dn = p.ph === "fall" ? clamp((p.t - .3) / 1.1, 0, 1) : 1; dn = 1 - Math.pow(1 - dn, 3); if (p.ph === "show") return;
  for (i = 0; i < 4; i++){ var x = cordX(i), n = p.lanes && p.lanes[i], k = n ? CORDS[n][2] : i % 2, c = PKC[k][0], me = p.ph === "choose" && p.lane === i, pk = p.ph === "pull" && p.pick === i, sw = Math.sin(S.t * 1.7 + i * 1.3) * 2.4 * (pk ? 0 : 1), hy = -20 + (HY + 20) * dn + (pk ? 9 * Math.exp(-p.t * 3) * Math.cos(p.t * 26) + 4 : 0), dead = p.ph === "pull" && p.hit && n !== p.q.n, a = dead ? .25 : 1, j;
    for (var s = 0; s < 3; s++){ var F = []; for (j = 0; j <= 12; j++){ var u = j / 12; F.push([x + sw * u * u + Math.sin(u * 13 + s * 2.09 + (pk ? 0 : S.t * .5)) * 2.1, -6 + (hy + 2) * u]); } strokeP(g, F, "rgba(20,14,28," + a + ")", 3.2); strokeP(g, F, s === 1 ? "rgba(255,248,230," + a + ")" : "rgba(" + c + "," + a + ")", 1.7); }
    [["#1c1420", 3.6], [PKC[k][1], 2]].forEach(function(q){ g.globalAlpha = a; g.strokeStyle = q[0]; g.lineWidth = q[1]; g.beginPath(); g.arc(x + sw, hy + 4, me ? 6.6 : 5.8, 0, 7); g.stroke(); g.globalAlpha = 1; });
    add_(function(){ glow(x + sw, hy + 4, me ? 20 : 13, "rgba(" + c + ",A)", (me ? .75 : .4) * a); if (p.ph === "choose"){ var m = (S.t * .7 + i * .27) % 1; glow(x + sw * m * m, m * hy, 6, "rgba(" + c + ",A)", .6); if (me){ var gr = g.createLinearGradient(0, GY - 40, 0, GY + 4); gr.addColorStop(0, "rgba(" + c + ",0)"); gr.addColorStop(1, "rgba(" + c + ",.28)"); g.fillStyle = gr; g.fillRect(x - 20, GY - 40, 40, 44); } }
      if (pk){ var z = clamp(p.t / .5, 0, 1); if (p.ok){ var yy = hy * (1 - z); glow(x, yy, 30, "rgba(255,250,220,A)", 1 - .4 * z); if (p.t > .3){ var B = bolt(x, 0, b.x, b.y - 100, 5, 8, 12), aa = clamp(1.2 - p.t, 0, 1); strokeP(g, B, "rgba(255,210,110," + .4 * aa + ")", 6); strokeP(g, B, "rgba(255,255,240," + aa + ")", 1.8); } } else if (p.t > .4 && p.t < .9){ var B2 = bolt(x, hy, P.x, P.y - 12, 9, 6, 8); strokeP(g, B2, "rgba(255,120,90,.9)", 1.6); } } });
    if (p.ph === "pull" && p.hit && !p.ok && n === p.q.n) add_(function(){ glow(x, hy + 4, 30, "rgba(190,255,190,A)", .5 + .3 * Math.sin(S.t * 10)); });
  }
}
function pkHolo(p){                                          // the nerve that failed and the muscles it works, turning
  var k = Math.min(1, (S.t - p.at) * 2.2), m = FIM["pn_" + p.q.k], im = m && m.b, small = cv.clientWidth < 500, r = (small ? 40 : 61) * (1 - Math.pow(1 - k, 3)), x = W / 2, y = small ? 78 : 100, c = PKC[CORDS[p.q.n][2]][0];
  g.fillStyle = "rgba(4,8,22," + .6 * k + ")"; g.fillRect(-8, -8, W + 16, H + 16); g.save(); var gr = g.createRadialGradient(x, y, 4, x, y, r + 6); gr.addColorStop(0, "rgba(14,30,56,.98)"); gr.addColorStop(1, "rgba(6,14,32,.97)"); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r + 5, 0, 7); g.fill(); g.clip();
  if (im){ var s = im.width / 5, u = REDUCED ? 0 : Math.sin((S.t - p.at) * .8), fr = clamp(Math.round(7 + u * 7), 0, 14); g.imageSmoothingEnabled = true; g.globalAlpha = k; g.drawImage(im, fr % 5 * s, Math.floor(fr / 5) * s, s, s, x - r, y - r, r * 2, r * 2); g.imageSmoothingEnabled = false; } g.restore();
  add_(function(){ for (var i = 0; i < 3; i++){ var F = []; for (var j = 0; j <= 60; j++){ var a = j / 60 * 6.283, R = r + 5 + 1.7 * Math.sin(a * 9 + i * 2.09 + S.t); F.push([x + Math.cos(a) * R, y + Math.sin(a) * R]); } strokeP(g, F, i === 1 ? "rgba(255,250,230,.85)" : "rgba(" + c + ",.9)", 1.2); } });
}
function markPlexus(){ return bake(16, 16, function(R){ R(7, 1, 2, 14, "#e8dcc4"); for (var i = 0; i < 4; i++) R(6, 2 + i * 3, 4, 2, "#fff6e0"); [[5, 4, 1], [4, 5, 1], [3, 6, 1], [2, 7, 1], [1, 8, 1]].forEach(function(q){ R(q[0], q[1], 1, 1, "#ffb63c"); R(15 - q[0], q[1], 1, 1, "#ffb63c"); }); [[5, 10], [4, 11], [4, 12], [3, 13], [3, 14]].forEach(function(q){ R(q[0], q[1], 1, 1, "#7cc4ff"); R(15 - q[0], q[1], 1, 1, "#7cc4ff"); }); R(7, 0, 2, 2, "#ffcf3a"); }); }
