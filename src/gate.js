/* ======================================================================
   THE NERVE GATE: the film at the end of 1-10, and the choice it ends on.
   The film (cinematic/anim/gate3d.py) stops asking questions at NG_TIMING.loop and
   repeats its last few seconds while the player decides. Skipping it goes to the choice.
   ====================================================================== */
// The optional boss is the Wild Warden: gateFight() is in src/warden.js.
// The gate closes when Katrina is beaten: the scene after the Warden is set before her fight. If that scene has been seen, it stays open for rematches.
// The editor always has it open.
function gateShut(){ return !ED && !!S.unlocked.marrow && !S.lieutSeen; }
function gatePanel(on){ $("gate").classList.toggle("on", !!on); }
// the choice on its own: resolves "fight" or "walk"
function gateChoice(){
  return new Promise(function(res){
    var yes = $("gYes"), no = $("gNo");
    $("gT").textContent = "Challenge the optional boss?"; $("gP").innerHTML = "<span>It is a harder fight, all about the nerves of the skull. You can leave it and carry on. </span>" + (S.lieutSeen ? "" : "The gate closes for good once Katrina is beaten.");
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
    if (SFX.ctx) MUS.track("foramen");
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
async function gateCutscene(){
  loadVO(); loadForam(); S.mode = "intro"; P.vx = 0; hidePrompt(); $("edBar").hidden = true; if (SFX.ctx) MUS.track(false);
  var film = ASSETS.ng_video, r = "fail";
  if (film && !/^https?:/.test(film)) try{ film = URL.createObjectURL(await (await fetch(film)).blob()); }catch(e){}      // the preview's little server can't jump about in a film
  if (NG_TIMING && film) r = await videoCutscene(NG_TIMING, film, false);
  if (/^blob:/.test(film || "")) URL.revokeObjectURL(film);
  if (r === "fail"){ S.mode = "intro"; S.fade = S.fadeTo = .6; r = await gateChoice(); }      // the film would not load: the question still comes
  if (SFX.ctx) MUS.track(false);
  if (r === "fight" && await gateFight() === "quit") return "quit";
  return r;
}
