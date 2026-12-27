/* ======================================================================
   THE GATES: the film at the end of 1-10 (the Nerve Gate) and at the end of 2-5 (the Plexus Gate), and the choice each ends on.
   The film (cinematic/anim/gate3d.py) stops asking questions at NG_TIMING.loop and
   repeats its last few seconds while the player decides. Skipping it goes to the choice.
   ====================================================================== */
// The optional bosses are the Wild Warden (src/warden.js) and the Plexus Keeper (src/plexus.js). GATE is the gate being shown.
// The gate closes when Katrina is beaten: the scene after the Warden is set before her fight. If that scene has been seen, it stays open for rematches.
// The editor always has it open.
function gateShut(){ return !ED && !!S.unlocked.marrow && !S.lieutSeen; }
var GATES = {
  ng:{ T:NG_TIMING, film:"ng_video", music:"foramen", load:function(){ loadForam(); }, fight:function(){ return gateFight(); }, t:"Challenge the optional boss?", p:function(){ return "<span>It is a harder fight, all about the nerves of the skull. You can leave it and carry on. </span>" + (S.lieutSeen ? "" : "The gate closes for good once Katrina is beaten."); } },
  pg:{ T:PG_TIMING, film:"pg_video", music:"calf", load:function(){ loadPlex(); }, fight:function(){ return keeperGate(); }, t:"Challenge the Plexus Keeper?", p:function(){ return "<span>It is a harder fight, all about the nerves of the arms and legs. You can leave it and carry on. </span>The gate stays open: you can come back to it from the title screen."; } }
}, GATE = GATES.ng;
function gatePanel(on){ $("gate").classList.toggle("on", !!on); }
// the choice on its own: resolves "fight" or "walk"
function gateChoice(){
  return new Promise(function(res){
    var yes = $("gYes"), no = $("gNo");
    $("gT").textContent = GATE.t; $("gP").innerHTML = GATE.p();
    yes.textContent = "Challenge the boss"; no.textContent = "Not now"; no.hidden = false; $("gate").classList.add("ask");
    gatePanel(true); say_live($("gT").textContent + " " + $("gP").textContent);
    setTimeout(function(){ yes.focus({ preventScroll:true }); }, 30);
    function done(r){ yes.onclick = no.onclick = null; gatePanel(false); res(r); }
    no.onclick = function(){ SFX.play("select"); done("walk"); };
    yes.onclick = function(){ SFX.play("select"); done("fight"); };
  });
}
// given to videoCutscene for a film that ends on the choice
function gateAsk(v, T, finish){
  var open = false, last = T.lines[T.lines.length - 1].t1 + .4;
  function ask(){
    if (open) return; open = true; $("bSkip").hidden = true;
    if (SFX.ctx) MUS.track(GATE.music);
    gateChoice().then(function(r){ finish(r); });
  }
  function back(){                                       // a host that can't jump about in a film: hold the picture instead
    v.muted = true; var k = v.seekable; if (!k.length || k.end(k.length - 1) < T.loop + 1){ v.pause(); return; }
    v.currentTime = T.loop; var p = v.play(); if (p && p.catch) p.catch(function(){});
  }
  return {
    skip:function(){ if (open) return; if (v.currentTime < T.loop) back(); ask(); },
    ended:function(){ ask(); back(); },
    tick:function(t){ if (t >= last) ask(); if (open && t >= T.length - .09) back(); }
  };
}
async function gateCutscene(k){
  GATE = GATES[k === "pg" ? "pg" : "ng"]; loadVO(); GATE.load(); S.mode = "intro"; P.vx = 0; hidePrompt(); $("edBar").hidden = true; if (SFX.ctx) MUS.track(false);
  var film = ASSETS[GATE.film], r = "fail";
  if (film && !/^https?:/.test(film)) try{ film = URL.createObjectURL(await (await fetch(film)).blob()); }catch(e){}      // the preview's little server can't jump about in a film
  if (GATE.T && film) r = await videoCutscene(GATE.T, film, false);
  if (/^blob:/.test(film || "")) URL.revokeObjectURL(film);
  if (r === "fail"){ S.mode = "intro"; S.fade = S.fadeTo = .6; r = await gateChoice(); }      // the film would not load: the question still comes
  if (SFX.ctx) MUS.track(false);
  if (r === "fight" && await GATE.fight() === "quit") return "quit";
  return r;
}
