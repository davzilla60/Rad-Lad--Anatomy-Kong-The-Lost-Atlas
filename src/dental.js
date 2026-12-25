/* ======================================================================
   FOSSIL FALLS 1-7 "OPEN WIDE": inside the giant's mouth
   Teeth stand in the gums with their roots showing in the cut face of the jaw. Upper teeth hang down (roll under them)
   and some bite (kind "chomp"). Baby teeth wobble and fall out, toothbrushes carry the player, a brace wire is a bridge.
   Jasper's lesson: a tooth number is said one digit at a time (FDI), so 37 is "three seven".
   ====================================================================== */
var DENTV = /*__DENT_VOICE__*/null;                       // assets/audio/dent_voice.json (cinematic/voice/dent_gen.py)
// every ramp runs dark to light; [0] is the outline
var ENAMEL = ["#4e3a5c", "#76658a", "#9d92b2", "#c3bccc", "#dfdad9", "#f1ebdf", "#fbf7ec", "#ffffff"], DENTIN = ["#4a2a34", "#7a5040", "#9e7250", "#be9466", "#d6b182", "#e8cb9f", "#f5e0ba", "#fff2d8"],
    BACKTOOTH = ["#46305c", "#5d4270", "#775684", "#926e95", "#ae8aa5", "#c9a7b2", "#e2c5c0", "#fff0d8"], GUMS = ["#7c2444", "#ffd0ce", "#fb9fa8", "#ee7688", "#d65873", "#b8425f"],
    GUM8 = ["#5e1a3c", "#8e2c50", "#b64262", "#d65c76", "#eb7c8c", "#f79ea3", "#ffc4be", "#fff2ea"], BACKGUM = ["#2c0f30", "#46183c", "#64264c", "#83385c", "#a24e6c", "#bf6a7e", "#db9094", "#f8c4b8"],
    TONGUE = ["#2c0e2c", "#431638", "#5a2044", "#722c50", "#8c3c5c", "#a8506a", "#c66c7c", "#eca49c"], CLOUD = ["#93bcdc", "#a6c9e2", "#bed8ea", "#d6e6ee", "#ecf0ec", "#fbf4e4", "#fffaf0", "#ffffff"];
function dental(){ return LV.theme === "dental"; }
// a smooth, wet surface: like sculpt() but with no grain, and with gloss, bounced light and light from behind.
// o.r dome radius, o.b blur passes, o.H(i,j,d,row) a height of its own, o.add(i,j) extra relief, o.gl gloss, o.rim bounced colour, o.back lit from behind, o.tint(i,j) -> [colour, amount]
function glaze(w, h, draw, o){
  if (o.cut){ var q4 = o.cut, o2 = Object.assign({}, o, { cut:null }), big = glaze(w + q4[0] + q4[2], h + q4[1] + q4[3], function(c){ c.translate(q4[0], q4[1]); draw(c); }, o2), out = mk(w, h); out.getContext("2d").drawImage(big, -q4[0], -q4[1]); return out; }
  w = Math.ceil(w); h = Math.ceil(h); var N = w * h, c = mk(w, h), x = c.getContext("2d", { willReadFrequently:true }), i, j, p; x.fillStyle = x.strokeStyle = "#fff"; x.lineCap = x.lineJoin = "round"; draw(x);
  var im = x.getImageData(0, 0, w, h), A = im.data, a = new Uint8Array(N); for (p = 0; p < N; p++) a[p] = A[p * 4 + 3] > 120 ? 1 : 0;
  var d = edt(a, w, h), Z = new Float32Array(N), R = o.r || 9, pal = hexs(o.ramp || ENAMEL), n = pal.length - 1, ox = o.ox || 0, oy = o.oy || 0, line = o.line === undefined ? 1.3 : o.line;
  for (j = 0; j < h; j++){ var lo = 0, hi = w - 1; while (lo < w && !a[j * w + lo]) lo++; while (hi > lo && !a[j * w + hi]) hi--;
    for (i = lo; i <= hi; i++){ p = j * w + i; if (!a[p]) continue; var u = 1 - Math.min(1, d[p] / R); Z[p] = o.H ? o.H(i, j, d[p], lo, hi) : R * Math.sqrt(1 - u * u); } }
  for (var b = 0; b < (o.b === undefined ? 4 : o.b); b++) [1, w].forEach(function(st){ var G = Z.slice(); for (p = st; p < N - st; p++) if (a[p]){ var s = G[p] * 2, k = 2; if (a[p - st]){ s += G[p - st]; k++; } if (a[p + st]){ s += G[p + st]; k++; } Z[p] = s / k; } });
  if (o.add) for (j = 0; j < h; j++) for (i = 0; i < w; i++){ p = j * w + i; if (a[p]) Z[p] += o.add(i, j, d[p]); }
  for (j = 0; j < h; j++) for (i = 0; i < w; i++){ p = j * w + i; if (!a[p]){ A[p * 4 + 3] = 0; continue; }
    var by = (BAYER[((j + oy) & 3) * 4 + ((i + ox) & 3)] / 16 - .47) * (o.back ? .55 : 1), col, v;
    if (d[p] <= line) col = pal[0];
    else { var z = Z[p], zl = i && a[p - 1] ? Z[p - 1] : z - 1, zr = i < w - 1 && a[p + 1] ? Z[p + 1] : z - 1, zu = j && a[p - w] ? Z[p - w] : z - 1, zd = j < h - 1 && a[p + w] ? Z[p + w] : z - 1;
      if (!i) zl = z; if (i === w - 1) zr = z; if (!j) zu = z; if (j === h - 1) zd = z;
      var nx = (zl - zr) * .5, ny = (zu - zd) * .5, q = 1 / Math.sqrt(nx * nx + ny * ny + 1); nx *= q; ny *= q;                         // the way it faces
      v = (o.amb === undefined ? .3 : o.amb) + .72 * Math.max(0, nx * -.46 + ny * -.68 + q * .57); var sp = Math.pow(Math.max(0, nx * -.26 + ny * -.385 + q * .886), o.gn || 34) * (o.gl || 0);
      if (o.back){ v = v * .62 + (o.lift ? o.lift(i, j) : 0); if (d[p] < 5) v += (5 - d[p]) / 5 * .5 * o.back; }
      if (o.shade) v += o.shade(i, j);
      v = clamp(v, 0, .999); col = pal[clamp(1 + Math.floor(v * n + by * .5), 1, n)];
      if (o.tint){ var tt = o.tint(i, j), m = tt ? Math.round((tt[1] + by * .12) * 6) / 6 : 0; if (m > 0) col = mix3(col, tt[0], Math.min(1, m)); }
      if (o.rim && nx > .5 && d[p] < 5 && by > -.3) col = mix3(col, o.rim, .4);
      if (sp > .8) col = [255, 255, 255]; else if (sp > .5 && by > -.2) col = mix3(col, [255, 255, 255], .55); }
    A[p * 4] = col[0]; A[p * 4 + 1] = col[1]; A[p * 4 + 2] = col[2]; A[p * 4 + 3] = 255; }
  x.putImageData(im, 0, 0); return c;
}
function wnoise(X, w, f, y){ var k = clamp((X - w + 70) / 70, 0, 1); return vnoise(X * f, y) * (1 - k) + vnoise((X - w) * f, y) * k; }          // noise that joins up every w pixels
function mix3(a, b, k){ return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; }
function tinted(im, col){ var c = mk(im.width, im.height), x = c.getContext("2d"); x.drawImage(im, 0, 0); x.globalCompositeOperation = "source-in"; x.fillStyle = col; x.fillRect(0, 0, c.width, c.height); return c; }
// one tooth, crown up (or down, for the upper jaw). The crown's top edge is 4 px below the top of the picture, so the cusps stand proud of it.
// o.kind: incisor, canine, premolar or molar (by width if not given); o.back: seen against the daylight; o.sock: the root sits in bone
function toothArt(w, crown, root, o){
  o = o || {}; var P = 5, W2 = w + P * 2, H2 = crown + root + 6, kind = o.kind || (w >= 40 ? "molar" : "premolar"), mol = kind === "molar", cus = mol ? Math.max(2, Math.round(w / 20)) : 1, neck = kind === "incisor" ? .17 : kind === "molar" ? .09 : .14;
  function flip(f){ return function(c){ c.save(); if (o.up){ c.translate(0, H2); c.scale(1, -1); } c.translate(P, 4); f(c); c.restore(); }; }
  function ty(j){ return (o.up ? H2 - 1 - j : j) - 4; }
  var out = mk(W2, H2), x = out.getContext("2d"), ox = o.ox || 0, k;
  if (root){
    var rp = function(c, x0, x1, tip){ c.beginPath(); c.moveTo(x0, crown - 6); c.bezierCurveTo(x0 + 1, crown + root * .4, tip - 5, crown + root * .8, tip - 2, crown + root); c.quadraticCurveTo(tip, crown + root + 2, tip + 2, crown + root - 1); c.bezierCurveTo(tip + 6, crown + root * .75, x1 - 1, crown + root * .4, x1, crown - 6); c.fill(); };
    var rt = glaze(W2, H2, flip(function(c){ if (mol){ rp(c, w * .1, w * .47, w * .2); rp(c, w * .53, w * .9, w * .84); c.fillRect(w * .12, crown - 6, w * .76, 12); } else rp(c, w * .14, w * .86, w * .56); }),
      { r:9, b:5, ramp:DENTIN, ox:ox, add:function(i, j){ return Math.sin(i * .9 + vnoise(i * .1, j * .05) * 5) * .16; }, shade:function(i, j){ return -.3 * clamp((ty(j) - crown) / Math.max(1, root), 0, 1) - .22 * clamp(1 - (ty(j) - crown) / 7, 0, 1); }, tint:function(i, j){ return [[214, 120, 120], .22 * clamp((ty(j) - crown) / root, 0, 1)]; } });
    if (o.sock){ var l1 = tinted(rt, "#fff0cf"), l2 = tinted(rt, "#7a2a48"); for (k = 0; k < 12; k++) x.drawImage(l1, Math.round(Math.cos(k * .524) * 3), Math.round(Math.sin(k * .524) * 3)); for (k = 0; k < 8; k++) x.drawImage(l2, Math.round(Math.cos(k * .786) * 1.5), Math.round(Math.sin(k * .786) * 1.5)); }          // the socket: a line of hard bone, then the ligament
    x.drawImage(rt, 0, 0);
  }
  var tops = [], rise = Math.min(3, crown * .3);
  function crownPath(c){
    var s = kind === "canine" ? crown * .26 : kind === "premolar" ? Math.min(3, crown * .12) : kind === "molar" ? 1.5 : .5, cr = kind === "incisor" ? 4 : 6;
    c.beginPath(); c.moveTo(w * neck, crown + 2); c.bezierCurveTo(w * neck * .35, crown * .84, 0, crown * .62, 0, Math.min(crown * .4, 14) + s); c.quadraticCurveTo(0, s, cr, s);
    if (mol) for (var i = 0; i < cus; i++){ var a = cr + (w - cr * 2) * i / cus, b = cr + (w - cr * 2) * (i + 1) / cus, e = i < cus - 1 ? 2.4 : s; c.bezierCurveTo(a + (b - a) * .22, -rise - 1, a + (b - a) * .78, -rise - 1, b, e); }
    else if (kind === "incisor") c.quadraticCurveTo(w * .5, -.8, w - cr, s);
    else { c.quadraticCurveTo(w * .36, -rise * .8, w * .5, -rise); c.quadraticCurveTo(w * .64, -rise * .8, w - cr, s); }
    c.quadraticCurveTo(w, s, w, Math.min(crown * .4, 14) + s); c.bezierCurveTo(w, crown * .62, w - w * neck * .35, crown * .84, w - w * neck, crown + 2); c.quadraticCurveTo(w / 2, crown - 2, w * neck, crown + 2); c.fill(); }
  var opt = { ramp:o.ramp || (o.back ? BACKTOOTH : ENAMEL), ox:ox, b:3, gl:o.back ? 0 : 1, gn:46, back:o.back ? 1 : 0, rim:o.back ? null : [244, 150, 160],
    lift:function(i, j){ return .22 * (1 - clamp(ty(j) / crown, 0, 1)) - .06; },
    H:function(i, j, d, lo, hi){ var y = ty(j), u = Math.abs((i - lo) / Math.max(1, hi - lo) * 2 - 1), t = clamp((d) / Math.min(10, crown * .4), 0, 1), f = clamp(y / crown, 0, 1), z = Math.min(w, 60) * .3 * Math.pow(1 - Math.pow(u, 2.5), .5) * (.35 + .65 * Math.sqrt(1 - (1 - t) * (1 - t))) + Math.sin(clamp(f * 1.05, 0, 1) * Math.PI) * Math.min(4, crown * .1);
      var X = i - P; if (mol) for (var q = 1; q < cus; q++) z -= Math.min(4.5, crown * .16) * Math.exp(-Math.pow((X - w * q / cus) / 3.4, 2)) * Math.pow(1 - f, 1.4);
      else if (kind === "incisor") z -= 1.3 * (Math.exp(-Math.pow((X - w * .34) / 3.6, 2)) + Math.exp(-Math.pow((X - w * .67) / 3.6, 2))) * (1 - f);
      else z += Math.min(3, w * .08) * Math.exp(-Math.pow((X - w * .5) / (w * .14), 2)) * (1 - f * .7);
      return z; },
    tint:function(i, j){ var f = ty(j) / crown; return f > .62 ? [o.back ? [150, 70, 110] : [240, 208, 160], (f - .62) * (o.back ? 1.5 : 1.05)] : kind === "incisor" && !o.back && f < .16 ? [[176, 206, 236], (.16 - f) * 3] : null; } };
  if (mol && !o.back && rise >= 2) x.drawImage(glaze(W2, H2, flip(function(c){ var m = cus + 1; c.beginPath(); c.moveTo(4, 9); c.lineTo(5, 2); for (var i = 0; i < m; i++){ var a = 5 + (w - 10) * i / m, b = 5 + (w - 10) * (i + 1) / m; c.bezierCurveTo(a + (b - a) * .25, -rise - 1.6, a + (b - a) * .75, -rise - 1.6, b, 1); } c.lineTo(w - 4, 9); c.fill(); }), { r:5, b:2, ramp:["#4e3a5c", "#6c5c80", "#8c80a2", "#aaa1b8", "#c6bfcb", "#dcd6d8", "#eae5e0", "#f6f2ea"], ox:ox }), 0, 0);                    // the far cusps, behind the near ones
  x.drawImage(glaze(W2, H2, flip(crownPath), opt), 0, 0);
  if (!o.back && crown > 14){ var hx = P + Math.round(w * .17), hy = Math.round(crown * .24), hh = Math.round(Math.min(crown * .3, 15)); for (k = 0; k < hh; k++){ var sw = k < 1 || k > hh - 2 ? 2 : 3; x.fillStyle = "rgba(255,255,255,.95)"; if (k !== Math.round(hh * .68)) x.fillRect(hx + (k < 1 ? 1 : 0), (o.up ? H2 - 4 - Math.round(crown * .72) : 4 + hy) + k, sw, 1); } }          // a window's shine
  return out;
}
// the gums and jaw, cut across: wet gum on every open face, a rind of hard bone, then the honeycomb inside
function gumGround(x){
  var w = LV.cols * T, h = LV.rows * T, top = h, i, j, PADB = 44, G = hexs(GUM8), B = hexs(["#4a2038", "#643044", "#7c4450", "#946050", "#bd8e68", "#dcb688", "#f2d9ae", "#fff3d6"]); for (i = 0; i < LV.cols; i++) for (j = 0; j < LV.rows; j++) if (LV.g[j * LV.cols + i] === 1) top = Math.min(top, j * T);
  for (var x0 = 0; x0 < w; x0 += 768){                                          // in strips, so the canvas stays small
    var sw = Math.min(768, w - x0), ex = 24, ww = sw + ex * 2, hh = h - top + PADB, a = new Uint8Array(ww * hh), Z = new Float32Array(ww * hh), F = new Float32Array(ww * hh), gm = new Float32Array(ww * hh), p, e, X, Y;
    for (j = 0; j < hh; j++) for (i = 0; i < ww; i++){ var tx = clamp(Math.floor((x0 - ex + i) / T), 0, LV.cols - 1), ty = Math.min(LV.rows - 1, Math.floor((top + j) / T)); a[j * ww + i] = LV.g[ty * LV.cols + tx] === 1 ? 1 : 0; }
    var d = edt(a, ww, hh);
    for (j = 0; j < hh; j++) for (i = 0; i < ww; i++){ p = j * ww + i; if (!a[p]) continue; X = x0 - ex + i; Y = top + j; e = d[p]; gm[p] = 11.5 + vnoise(X * .05, Y * .05) * 5 + vnoise(X * .19, 4) * 1.6;
      var u = 1 - Math.min(1, e / (gm[p] * .62)), v = clamp((e - gm[p] * .72) / (gm[p] * .34), 0, 1); Z[p] = 8 * Math.sqrt(1 - u * u) - v * v * 4.5 + (vnoise(X * .45, Y * .45) - .5) * .45 + (vnoise(X * .045, Y * .07) - .5) * 5;            // a rounded lip, faintly stippled
      if (e > gm[p]){ var f1 = 9, f2 = 9, gx = X / 7.4 + vnoise(X * .08, Y * .08) * .8, gy = Y / 6.6; for (var m = -1; m < 2; m++) for (var n = -1; n < 2; n++){ var cx = Math.floor(gx) + m, cy = Math.floor(gy) + n, z = Math.hypot(cx + .15 + hash2(cx, cy) * .7 - gx, cy + .15 + hash2(cy + 9, cx) * .7 - gy); if (z < f1){ f2 = f1; f1 = z; } else if (z < f2) f2 = z; } F[p] = 1 - clamp((f2 - f1) / .34, 0, 1); } }
    var c = mk(sw, h - top), q = c.getContext("2d"), D = q.createImageData(sw, h - top), A = D.data;
    for (i = 0; i < sw; i++) for (j = 0; j < h - top; j++){ p = j * ww + i + ex; if (!a[p]) continue; X = x0 + i; Y = top + j; e = d[p]; var by = BAYER[(Y & 3) * 4 + (X & 3)] / 16 - .47, C, g0 = gm[p], below = e - g0;
      if (e <= 1.1) C = G[1];
      else if (below < 0){ var nx = (Z[p - 1] - Z[p + 1]) * .5, ny = ((j ? Z[p - ww] : 0) - Z[p + ww]) * .5, s = 1 / Math.sqrt(nx * nx + ny * ny + 1); nx *= s; ny *= s; var L = .26 + .78 * Math.max(0, nx * -.46 + ny * -.68 + s * .57); C = G[clamp(1 + Math.floor(L * 7 + by * .55), 1, 6)];
        var wt = vnoise(X * .06, 5) * .65 + vnoise(X * .31, 8) * .35; if (e > 2.4 && e < 2.6 + (wt - .56) * 14 && ny < -.2 && wt > .6) C = G[7]; else if (e > 2.4 && e < 3.6 && wt > .5 && ny < -.2) C = G[6];                                        // wet shine
        if (below > -1.3) C = G[0]; }
      else if (below < 4.6){ var cv = .86 - below * .05 + (vnoise(X * .05, Y * .7) - .5) * .3 - (below < 1.4 ? .3 : 0); C = B[clamp(Math.floor(cv * 8 + by * .6), 3, 7)]; }                       // hard bone
      else { var f = F[p], sl = f - F[p + ww + 1] , dk = clamp((below - 5) / 90, 0, .22); if (f > .3){ C = B[clamp(Math.floor((.5 + f * .3 - sl * .9 - dk) * 8 + by * .5), 3, 7)]; } else C = B[f - (F[p - ww] || 0) < -.12 ? 0 : clamp(Math.floor((.2 + (.3 - f) * .22 - dk * .5) * 8 + by * .6), 0, 2)]; }
      var k = (j * sw + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; }
    q.putImageData(D, 0, 0); setPx(x, c, x0, top); }
}
// the cuff of gum round the neck of a tooth: it dips across the middle and rises to a point at each side
function gumCuff(w, up){ var k = "cuff" + w + (up ? "u" : ""); return BG[k] || (BG[k] = glaze(w + 14, 22, function(c){ if (up){ c.translate(0, 22); c.scale(1, -1); }
  c.beginPath(); c.moveTo(0, 44); c.lineTo(0, 22); c.quadraticCurveTo(1, 13, 5, 3); c.quadraticCurveTo(8, 1, 10, 6); c.quadraticCurveTo(w * .28 + 7, 13, w / 2 + 7, 13); c.quadraticCurveTo(w * .72 + 7, 13, w + 4, 6); c.quadraticCurveTo(w + 6, 1, w + 9, 3); c.quadraticCurveTo(w + 13, 13, w + 14, 22); c.lineTo(w + 14, 44); c.fill(); }, { r:6, b:3, ramp:GUM8, gl:1, gn:30, line:1.1, cut:[0, up ? 14 : 0, 0, up ? 0 : 14] })); }
// a bulge of gum hanging from the roof, with a tooth in the end of it
function gumLobe(w, h){ return glaze(w, h, function(c){ c.beginPath(); c.moveTo(-4, -30); c.lineTo(w + 4, -30); c.bezierCurveTo(w + 2, h * .3, w - 5, h * .5, w - 2, h - 8); c.quadraticCurveTo(w - 3, h, w / 2, h); c.quadraticCurveTo(3, h, 2, h - 8); c.bezierCurveTo(5, h * .5, -2, h * .3, -4, -30); c.fill(); },
  { r:Math.min(16, w * .45), b:6, ramp:GUM8, gl:.8, gn:30, amb:.1, rim:[255, 190, 170], add:function(i, j){ return (vnoise(i * .45, j * .45) - .5) * .4 + (vnoise(i * .1, j * .03) - .5) * 5; }, shade:function(i, j){ return -.34 * Math.pow(1 - clamp(j / h, 0, 1), 1.5); } }); }
function dentArt(x){
  gumGround(x);
  LV.teeth.forEach(function(q){ var w = q.n * T, crown = q.h * T, X = q.x * T, Y = q.row * T;
    if (q.up){ var gum = Math.max(20, Y - 74); setPx(x, gumLobe(w + 16, gum + 4), X - 8, 0); setPx(x, toothArt(w, Y - gum + 4, 0, { up:true, ox:X }), X - 5, gum - 6); setPx(x, gumCuff(w, true), X - 7, gum - 13); return; }
    if (q.deep){ setPx(x, toothArt(w, crown, LV.rows * T - Y - crown + 20, { ox:X }), X - 5, Y - 4); return; }
    setPx(x, toothArt(w, crown, 34, { ox:X, sock:true }), X - 5, Y - 4); x.save(); x.beginPath(); x.rect(X - 7, Y + crown - 12, w + 14, 16); x.clip(); setPx(x, gumCuff(w), X - 7, Y + crown - 12); x.restore(); });
  var r = mulberry(31), last = -9;
  for (var tx = 6; tx < LV.cols - 16; tx++){ var ty = 1; while (ty < LV.rows && !solidAt(tx, ty)) ty++; if (ty >= LV.rows || tileAt(tx, ty) !== 1 || tileAt(tx + 1, ty) !== 1) continue; var z = r(), k = z < .1 ? 0 : z < .15 ? 1 : z < .19 ? 2 : z < .215 ? 3 : z < .24 ? 4 : z < .27 ? 5 : z < .3 ? 6 : -1; if (k < 0 || (k && tx - last < 4)) continue; if (k) last = tx; dentProp(x, k, tx * T, ty * T, r); }
}
function dentProp(x, k, X, Y, r){
  var i, OL = "#4a2a48"; x.save(); x.translate(X + 8, Y + 1);
  if (k === 0){ ell(x, 0, 0, 9, 1.8, "rgba(90,16,50,.4)"); for (i = 0; i < 7; i++){ var a = -Math.PI / 2 + (i - 3) * .38, L = 9 - Math.abs(i - 3) * .9; x.save(); x.rotate(a + Math.PI / 2); x.translate(0, -1); function leaf(s, f){ x.beginPath(); x.moveTo(0, s); x.bezierCurveTo(-3.6 - s, -L * .4, -2.4 - s, -L, 0, -L - 2 - s); x.bezierCurveTo(2.4 + s, -L, 3.6 + s, -L * .4, 0, s); x.fillStyle = f; x.fill(); } leaf(.7, "#1c5a50"); leaf(0, i % 2 ? "#3fae88" : "#62d0a4"); x.fillStyle = "rgba(220,255,236,.65)"; x.fillRect(-1.5, -L * .85, 1, L * .5); x.fillStyle = "rgba(20,90,76,.6)"; x.fillRect(-.25, -L, .6, L); x.restore(); } }          // mint
  else if (k === 1){ ell(x, 0, 0, 14, 1.8, "rgba(90,16,50,.4)"); x.beginPath(); x.moveTo(-13, -9.6); x.lineTo(-10, -9.6); x.bezierCurveTo(0, -9.6, 4, -8.6, 7, -7.6); x.lineTo(7, -1.4); x.bezierCurveTo(4, -.6, 0, 0, -13, 0); x.closePath(); x.fillStyle = OL; x.fill(); x.beginPath(); x.moveTo(-12, -8.8); x.bezierCurveTo(0, -8.8, 3, -7.8, 6.2, -6.8); x.lineTo(6.2, -2.2); x.bezierCurveTo(3, -1.4, 0, -.8, -12, -.8); x.closePath(); x.fillStyle = lin(x, 0, -9, 0, 0, [[0, "#ffffff"], [.45, "#e2eef4"], [1, "#94a8c4"]]); x.fill(); x.save(); x.clip(); x.fillStyle = "#22a894"; x.beginPath(); x.moveTo(-9, 0); x.quadraticCurveTo(-3, -8, 7, -5.4); x.lineTo(7, 0); x.fill(); x.fillStyle = "#ff6a94"; x.fillRect(-9, -7, 6, 1.3); x.fillRect(-9, -5, 4, 1.1); x.restore(); x.fillStyle = "#8a9ab8"; x.fillRect(-13, -9.2, 1.6, 8.8); x.fillStyle = OL; x.fillRect(6.6, -7, 5, 5.2); x.fillStyle = "#ff8aac"; x.fillRect(7.2, -6.4, 3.8, 4); x.fillStyle = "#ffd0de"; x.fillRect(7.2, -6.2, 3.8, 1); }          // toothpaste
  else if (k === 2) setPx(x, babyTooth(1), -9, -14);
  else if (k === 3){ x.rotate(.15); var sh = function(m){ x.beginPath(); x.moveTo(-2.4 - m, 1); x.bezierCurveTo(-3.4 - m, -14, -1.4 - m, -18, -1.7 - m, -39 - m); x.lineTo(1.7 + m, -39 - m); x.bezierCurveTo(1.6 + m, -18, 3.6 + m, -14, 2.4 + m, 1); x.fill(); }; x.fillStyle = OL; sh(.9); x.fillRect(1, -40, 8, 14); x.fillStyle = lin(x, -3, 0, 3, 0, [[0, "#ffc890"], [.4, "#ff8a4a"], [1, "#c04c34"]]); sh(0); x.fillStyle = "#fff3e0"; x.fillRect(-1.2, -19, 2.4, 9); for (i = 0; i < 4; i++){ x.fillStyle = "#ff8a4a"; x.fillRect(-1.2, -18 + i * 2.3, 2.4, .8); } for (i = 0; i < 6; i++){ x.fillStyle = i % 2 ? "#ffffff" : "#7fdcf0"; x.fillRect(1.8, -39 + i * 2.05, 6.2, 1.75); x.fillStyle = "rgba(60,70,120,.3)"; x.fillRect(1.8, -37.9 + i * 2.05, 6.2, .6); } }          // a toothbrush, planted
  else if (k === 4){ x.rotate(-.14); x.fillStyle = OL; x.fillRect(-1.9, -30, 3.8, 31); x.fillStyle = lin(x, -1.4, 0, 1.4, 0, [[0, "#f4f8ff"], [.5, "#a4b0c8"], [1, "#5c6888"]]); x.fillRect(-1.2, -30, 2.4, 31); x.fillStyle = "#5c6888"; for (i = 0; i < 5; i++) x.fillRect(-1.2, -14 + i * 2, 2.4, .8); ell(x, 0, -36, 8.6, 8.6, OL); ell(x, 0, -36, 7.8, 7.8, "#c8d2e4"); ell(x, 0, -36, 6.4, 6.4, lin(x, -5, -41, 5, -31, [[0, "#e8fbff"], [.5, "#8fd0ea"], [1, "#4c86b8"]])); x.save(); x.beginPath(); x.arc(0, -36, 6.2, 0, 7); x.clip(); x.fillStyle = "rgba(255,255,255,.75)"; poly(x, [[-5, -30], [-1.5, -43], [1, -43], [-2.5, -30]], "rgba(255,255,255,.7)"); poly(x, [[1, -30], [4, -43], [5, -43], [2, -30]], "rgba(255,255,255,.5)"); x.restore(); }          // a dentist's mirror
  else if (k === 5){ ell(x, 0, 0, 11, 1.7, "rgba(90,16,50,.4)"); poly(x, [[-5, -5], [-12, -9.5], [-11, -1]], OL); poly(x, [[5, -5], [12, -9.5], [11, -1]], OL); poly(x, [[-5.6, -5], [-11, -8.2], [-10.3, -2]], "#ff9ac0"); poly(x, [[5.6, -5], [11, -8.2], [10.3, -2]], "#ff9ac0"); ell(x, 0, -5.4, 6.6, 6, OL); ell(x, 0, -5.4, 5.8, 5.2, "#fff4f4"); x.save(); x.beginPath(); x.ellipse(0, -5.4, 5.8, 5.2, 0, 0, 7); x.clip(); for (i = 0; i < 5; i++){ x.beginPath(); x.moveTo(0, -5.4); x.arc(0, -5.4, 8, i * 1.257, i * 1.257 + .62); x.fillStyle = "#f0486c"; x.fill(); } x.restore(); ell(x, -2, -8, 1.8, 1, "rgba(255,255,255,.9)"); }          // a sweet
  else { [[-5, 0, 7], [3, 0, 7], [-1, -7, 7]].forEach(function(q){ x.fillStyle = OL; x.fillRect(q[0] - 4.2, q[1] - 7.4, q[2] + .8, 7.8); x.fillStyle = "#cfd8ee"; x.fillRect(q[0] - 3.6, q[1] - 6.8, 6.6, 6.6); x.fillStyle = "#ffffff"; x.fillRect(q[0] - 3.6, q[1] - 6.8, 5, 4.6); x.fillStyle = "#a8b4d4"; x.fillRect(q[0] - 1, q[1] - 2.4, 1, 1); x.fillRect(q[0] - 3, q[1] - 1.4, .9, .9); }); }          // sugar lumps
  x.restore();
}
function babyTooth(n){ var k = "baby" + n; return BG[k] || (BG[k] = toothArt(n * T - 6 + (n > 1 ? 6 : 0), 10, n > 1 ? 9 : 5, {})); }
/* --- backdrops: looking out to sea through the giant's teeth --- */
var DSUN = [250, 84];
function buildDental(){
  var rnd = mulberry(707), px, i, j;
  BG.dSky = (function(){ var c = mk(W, H), x = c.getContext("2d"), D = x.createImageData(W, H), A = D.data, S0 = hexs(["#2a6cbc", "#3f88d0", "#5ca6de", "#82c2e8", "#aedaec", "#d6ebe4", "#f8f0d0", "#ffe6b4"]), S1 = hexs(["#e8f4dc", "#9fdcd8", "#5cbccc", "#3a9cbc", "#2c80a8", "#256a96"]), HZ = 106;
    for (j = 0; j < H; j++) for (i = 0; i < W; i++){ var by = BAYER[(j & 3) * 4 + (i & 3)] / 16 - .47, C, sd = Math.hypot((i - DSUN[0]) * .8, j - DSUN[1]);
      if (j < HZ){ C = S0[clamp(Math.floor(Math.max(0, j - 34) / (HZ - 34) * 5.4 + Math.max(0, 1 - sd / 75) * 1.8 + by), 0, 7)]; if (sd < 11.5) C = [255, 255, 246]; else if (sd < 15 + by * 4) C = [255, 246, 206]; }
      else { var t = (j - HZ) / 40; C = S1[clamp(Math.floor(.5 + t * 5 + by), 0, 5)]; var spread = 7 + (j - HZ) * .9, gl = hash2(Math.floor(i / (2 + t * 4)), j); if (Math.abs(i - DSUN[0]) < spread * (.5 + gl) && gl > .45 && j % 2 === 0) C = [255, 250, 220]; else if (gl > .94 && j % 3 === 0) C = [190, 236, 236]; }
      var k = (j * W + i) * 4; A[k] = C[0]; A[k + 1] = C[1]; A[k + 2] = C[2]; A[k + 3] = 255; }
    x.putImageData(D, 0, 0); return c; })();
  BG.dCloud = layer(700, 130, function(x){ [[70, 92, 1], [250, 74, .7], [400, 98, 1.15], [590, 80, .8]].forEach(function(q, m){ var cw = 110 * q[2], ch = 40 * q[2]; setPx(x, glaze(cw, ch, function(c){ var r = mulberry(m + 5); c.beginPath(); c.rect(0, 0, cw, ch * .8); c.clip(); for (var n = 0; n < 13; n++){ var u = n / 12, rr = (5 + Math.sin(u * Math.PI) * 11 + r() * 3) * q[2]; c.beginPath(); c.arc(8 + u * (cw - 16), ch * .84 - Math.sin(u * Math.PI) * ch * .28 - r() * 4, rr, 0, 7); c.fill(); } }, { r:12 * q[2], b:3, ramp:CLOUD, line:0, amb:.36 }), Math.round(q[0] - cw / 2), Math.round(q[1] - ch * .6)); }); });
  BG.dFar = layer(620, H, function(x){                       // the island, out past the giant's lips
    function hill(f, ramp, seed){ setPx(x, glaze(620 + 40, 90, function(c){ c.beginPath(); c.moveTo(0, 90); for (var q = 0; q <= 660; q += 2) c.lineTo(q, f((q - 20) / 620 * 6.2832) - 80 + wnoise((q - 20 + 620) % 620, 620, .22, seed) * 3); c.lineTo(660, 90); c.fill(); }, { r:20, b:5, ramp:ramp, line:0, amb:.34, add:function(a, b){ var q = (a - 20 + 620) % 620; return wnoise(q, 620, .09, b * .1 + seed) * 5 + wnoise(q, 620, .4, b * .4) * .6; } }), -20, 80); }
    hill(function(a){ var u = Math.sin(a * 2 + .4); return 107 - Math.max(0, u) * 15 - Math.max(0, u) * Math.max(0, Math.sin(a * 5 + 2)) * 8 + Math.max(0, -u) * 30; }, ["#5a90b4", "#5488ae", "#5f98b6", "#70aabe", "#86bcc6", "#a0cdd0", "#bfdfd8", "#dcecdc"], 3);
    [92, 128, 170, 408, 446, 474].forEach(function(cx, m){ palm(x, cx, 118, 26 + rnd() * 12, m % 2 ? 6 : -5, ["#3a5c5c", "#6c8c78"], "#3f9478", "#2c7468"); });
    hill(function(a){ var u = Math.sin(a * 2 - 1.9); return 121 - Math.max(0, u) * 9 + Math.max(0, -u) * 34; }, ["#24605c", "#286a60", "#347e68", "#469470", "#62aa78", "#86c284", "#b0d890", "#dcecaa"], 9); });
  // the arch of teeth from behind, against the light: two halves that mirror each other, as a real mouth does
  var HALF = [["molar", 74], ["premolar", 50], ["premolar", 48], ["canine", 48], ["incisor", 46], ["incisor", 56]], row = []; HALF.concat(HALF.slice().reverse()).forEach(function(q){ row.push({ k:q[0], w:q[1], X:0 }); }); px = 4; row.forEach(function(q){ q.X = px; px += q.w + 1.6; }); var RW = Math.round(px - 4); row.forEach(function(q){ q.X = Math.round(q.X); });
  function lipU(X){ var u = Math.cos((X - RW / 2) / RW * 6.2832); return 32 - u * 7; } function lipL(X){ var u = Math.cos((X - RW / 2) / RW * 6.2832); return 160 + u * 5; }          // the gum line, bowed like the arch
  function band(up){ var EX = 90, all = []; [-1, 0, 1].forEach(function(s){ row.forEach(function(q){ all.push({ X:q.X + s * RW, w:q.w }); }); }); var hh = up ? 62 : 80, y0 = up ? 0 : 144;
    var im = glaze(RW + EX * 2, hh, function(c){ c.translate(EX, -y0); c.beginPath(); c.moveTo(-EX - 200, up ? -40 : 300); var first = true; all.forEach(function(q){ var m = q.X + q.w / 2, e = (up ? lipU : lipL)(m), s = up ? 1 : -1, a = q.X - 1; if (first){ c.lineTo(a, e); first = false; } c.lineTo(a, e + s * 9); c.quadraticCurveTo(q.X + q.w * .2, e - s * 3, m, e - s * 3); c.quadraticCurveTo(q.X + q.w * .8, e - s * 3, q.X + q.w + .6, e + s * 9); }); c.lineTo(RW + EX + 200, up ? -40 : 300); c.fill(); },
      { r:12, b:5, ramp:BACKGUM, gl:.62, gn:30, line:1, amb:.2, add:function(i, j){ var X = ((i - EX) % RW + RW) % RW, z = 0; for (var n = 0; n < row.length; n++){ var m = X - row[n].X - row[n].w / 2; m = (m > RW / 2 ? m - RW : m < -RW / 2 ? m + RW : m) / (row[n].w * .3); if (m * m < 9) z += 5 * Math.exp(-m * m); } return z + (wnoise(X, RW, .4, j * .4) - .5) * .3; }, shade:function(i, j){ return up ? -.4 * (1 - clamp(j / 34, 0, 1)) : -.5 * clamp((j - 10) / 26, 0, 1); } });
    var o2 = mk(RW, hh); o2.getContext("2d").drawImage(im, -EX, 0); return { im:o2, y:y0 }; }
  BG.dMid = layer(RW, H, function(x){
    x.fillStyle = lin(x, 0, 20, 0, 66, [[0, "rgba(44,14,48,1)"], [.55, "rgba(70,24,60,.95)"], [1, "rgba(110,44,80,0)"]]); x.fillRect(0, 0, RW, 66); x.fillStyle = lin(x, 0, 136, 0, 166, [[0, "rgba(90,34,72,0)"], [1, "rgba(60,20,54,1)"]]); x.fillRect(0, 136, RW, H - 136);          // the lips, in shadow behind the teeth
    row.forEach(function(q){ var m = q.X + q.w / 2, a = lipU(m), b = lipL(m), hu = q.k === "molar" ? 34 : q.k === "canine" ? 48 : q.k === "incisor" ? (q.w > 50 ? 48 : 42) : 38, hl = q.k === "molar" ? 32 : q.k === "canine" ? 42 : q.k === "incisor" ? 38 : 35;
      setPx(x, toothArt(q.w, hu, 0, { up:true, back:true, kind:q.k, ox:q.X }), q.X - 5, Math.round(a - 6)); setPx(x, toothArt(q.w - 4, hl, 0, { back:true, kind:q.k, ox:q.X + 9 }), q.X - 3, Math.round(b - hl + 2)); });
    [band(true), band(false)].forEach(function(b){ setPx(x, b.im, 0, b.y); }); });
  BG.dNear = (function(){ var w = 600, hh = 66, EX = 30, im = glaze(w + EX * 2, hh, function(c){ c.beginPath(); c.moveTo(0, hh); for (var q = 0; q <= w + EX * 2; q += 2){ var a = (q - EX) / w * 6.2832; c.lineTo(q, 14 - Math.sin(a) * 7 - Math.sin(a * 3 + 1) * 3); } c.lineTo(w + EX * 2, hh); c.fill(); },          // the tongue, with its taste buds
      { r:26, b:6, ramp:TONGUE, line:0, gl:.62, gn:40, amb:.16, add:function(a, b){ var X = ((a - EX) % w + w) % w, gx = X / 5, gy = b / 4.2, z = 0; for (var m = -1; m < 2; m++) for (var n = -1; n < 2; n++){ var cx = Math.floor(gx) + m, cy = Math.floor(gy) + n, wx = (cx + 120) % 120, q = Math.hypot(cx + .2 + hash2(wx, cy) * .6 - gx, cy + .2 + hash2(cy + 5, wx) * .6 - gy); z = Math.max(z, 1 - q * 1.7); } return z * 1.5 + (wnoise(X, w, .03, b * .05) - .5) * 9; }, shade:function(a, b){ return -.5 * clamp((b - 10) / 50, 0, 1); } });
    return layer(w, H, function(x){ setPx(x, im, -EX, H - hh); }); })();
  BG.dTop = layer(560, 40, function(x){                      // the ridged roof of the mouth, wet and in shadow
    setPx(x, glaze(620, 34, function(c){ c.beginPath(); c.moveTo(0, -10); for (var q = 0; q <= 620; q += 2){ var a = (q - 30) / 560 * 6.2832; c.lineTo(q, 11 + Math.abs(Math.sin(a * 7 + Math.sin(a * 2))) * 7 + Math.sin(a * 3) * 2.5); } c.lineTo(620, -10); c.fill(); },
      { r:11, b:4, ramp:["#1e0a26", "#33102f", "#4a1a3c", "#64284a", "#823a5a", "#a2526c", "#c67480", "#f0b0a4"], gl:.9, gn:20, amb:.1, add:function(a, b){ var q = ((a - 30 + 560) % 560) / 560 * 6.2832; return Math.sin(q * 14 + b * .16 + Math.sin(q * 5)) * 2.2; }, shade:function(a, b){ return -.3 * (1 - clamp(b / 14, 0, 1)); } }), -30, 0); });
  BG.dRays = layer(W, H, function(x){ var sx = DSUN[0], sy = DSUN[1], r = mulberry(12); for (var n = 0; n < 15; n++){ var a = n / 15 * 6.2832 + r() * .25, b = .035 + r() * .07, gr = rad(x, sx, sy, 8, 250, [[0, "rgba(255,226,170,.13)"], [.4, "rgba(255,214,160,.07)"], [1, "rgba(255,225,170,0)"]]); x.beginPath(); x.moveTo(sx, sy); x.lineTo(sx + Math.cos(a - b) * 300, sy + Math.sin(a - b) * 300); x.lineTo(sx + Math.cos(a + b) * 300, sy + Math.sin(a + b) * 300); x.fillStyle = gr; x.fill(); }
    x.fillStyle = rad(x, sx, sy, 6, 105, [[0, "rgba(255,232,170,.3)"], [.35, "rgba(255,196,130,.1)"], [1, "rgba(255,210,160,0)"]]); x.fillRect(0, 0, W, H); });
  SPR.sugar = [sugarSpr(0), sugarSpr(1)]; buildDentFoes();
}
function drawDentBack(){ g.drawImage(BG.dSky, 0, 0, W, H); tileBg(BG.dCloud, .04); tileBg(BG.dFar, .1);
  if (!REDUCED) for (var i = 0; i < 9; i++){ var tw = Math.sin(S.t * 2.2 + i * 1.9); if (tw > .2){ g.fillStyle = "rgba(255,252,226," + tw * .9 + ")"; g.fillRect(snap(DSUN[0] - 14 + (i * 37 % 29)), 109 + (i * 5 % 16), 3 + i % 3, .8); } }
  tileBg(BG.dMid, .32);
  g.globalCompositeOperation = "lighter"; g.globalAlpha = .8 + (REDUCED ? 0 : Math.sin(S.t * .7) * .16); g.drawImage(BG.dRays, 0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
  tileBg(BG.dNear, .6); }
function drawDentFront(cam){                                   // drips from the roof of the mouth, falling to whatever is below
  if (REDUCED) return;
  for (var n = Math.floor(cam / 130); n <= (cam + W) / 130; n++){ var wx = n * 130 + 20 + hash2(n, 3) * 90, u = (S.t / (3.4 + hash2(n, 8) * 2.6) + hash2(n, 1)) % 1, x = wx - cam, y0 = 19, ty = 2, tx = Math.floor(wx / T); if (hash2(n, 6) > .7) continue; while (ty < LV.rows && !solidAt(tx, ty)) ty++; var y1 = Math.min(H + 10, ty * T), fall = clamp((u - .62) / .2, 0, 1), y = y0 + fall * fall * (y1 - y0), k = Math.min(1, u / .6);
    if (u < .82){ var st = fall > 0 ? 1.6 : 0; ell(g, x, y + k, 1.5 * k + .3, 1.9 * k + .4 + st, "rgba(150,205,232,.8)"); ell(g, x - .5, y + k - .6, .5, .8 * k, "#ffffff"); }
    else if (y1 < H){ var s = (u - .82) / .18; g.strokeStyle = "rgba(225,245,255," + (1 - s) * .8 + ")"; g.lineWidth = .8; g.beginPath(); g.ellipse(x, y1 - .4, 1 + s * 7, .4 + s * 1.2, 0, 0, 7); g.stroke(); for (var q = -1; q < 2; q++){ g.fillStyle = "rgba(225,245,255," + (1 - s) + ")"; g.fillRect(x + q * s * 7, y1 - Math.sin(s * Math.PI) * (6 - Math.abs(q) * 2), 1, 1); } } }
}
// Sugar Bug: a sticky green blob of plaque with a sweet on its back. Walks like the Knuckle Crab
function sugarSpr(f){
  return paint(17, 15, function(x){
    x.fillStyle = "#6a9a3a"; [3, 7, 11].forEach(function(q, i){ x.fillRect(q + ((i + f) % 2 ? 0 : 1), 12, 2.4, 2.6); });
    ell(x, 8, 9.4, 7, 4.8, lin(x, 0, 4, 0, 14, [[0, "#d8f07a"], [.5, "#9ccc48"], [1, "#5f8f34"]])); ell(x, 5, 8, 1.6, 1, "#f2ffc0");
    ell(x, 11, 4, 3, 3, "#ff6a94"); ell(x, 10.2, 3.2, 1.1, .8, "#ffd0de"); poly(x, [[14, 4], [16.6, 2], [16.6, 6]], "#ffd35a"); poly(x, [[8, 4], [5.6, 2], [5.6, 6]], "#ffd35a");
    ell(x, 4.6, 9.4, 1.7, 1.9, "#fff"); ell(x, 9, 9.4, 1.7, 1.9, "#fff"); ell(x, 4.2, 9.8, .8, 1, "#2a1a30"); ell(x, 8.6, 9.8, .8, 1, "#2a1a30"); poly(x, [[4.6, 11.8], [9, 11.8], [6.8, 13.2]], "#3a2a20");
  });
}
function markTooth(){ return bake(16, 16, function(R){ R(3, 2, 4, 2, "#fff"); R(9, 2, 4, 2, "#fff"); R(2, 3, 12, 6, "#fff"); R(3, 9, 10, 2, "#ebe3de"); R(3, 11, 3, 4, "#e7cda6"); R(10, 11, 3, 4, "#e7cda6"); R(12, 4, 2, 5, "#c4b6bc"); R(4, 4, 1, 3, "#8fe0f0"); R(6, 6, 4, 1, "#d65873"); }); }
/* --- the moving things --- */
function drawBrush(e, x, y, w){                                // a toothbrush to ride on
  g.fillStyle = "#3a2440"; g.beginPath(); g.roundRect(x - 1, y - .5, w + 2, 9, 4); g.fill(); g.fillRect(x + 1, y + 7, w * .5 + 1, 9);
  for (var i = 0; i < w * .5 - 1; i += 3){ g.fillStyle = (i / 3) % 3 === 1 ? "#6fd0ec" : "#ffffff"; g.fillRect(x + 2 + i, y + 8, 2.4, 6.6 + (i % 2)); }
  g.fillStyle = lin(g, 0, y, 0, y + 8, [[0, "#8ff0d8"], [.35, "#34b8a4"], [1, "#1c7472"]]); g.beginPath(); g.roundRect(x, y + .4, w, 7.2, 3.4); g.fill(); g.fillStyle = "rgba(255,255,255,.75)"; g.fillRect(x + 4, y + 1.4, w - 10, 1);
}
function drawWire(e, cam){                                     // a brace wire, with its brackets
  function path(o){ g.beginPath(); for (var i = -8; i <= e.w + 8; i += 4){ var y = ribY(e, e.x + i) + (i < 0 ? -i * .9 : i > e.w ? (i - e.w) * .9 : 0) + o; if (i === -8) g.moveTo(e.x + i - cam, y); else g.lineTo(e.x + i - cam, y); } g.stroke(); }
  g.lineCap = "round"; g.strokeStyle = "#2c2a40"; g.lineWidth = 6; path(2.6); g.strokeStyle = "#8a92aa"; g.lineWidth = 4; path(2.6); g.strokeStyle = "#eef4fc"; g.lineWidth = 1.2; path(1.4);
  for (var i = 12; i < e.w - 4; i += 24){ var bx = snap(e.x + i - cam), by = snap(ribY(e, e.x + i)); g.fillStyle = "#2c2a40"; g.fillRect(bx - 5.5, by + 1.5, 11, 10); g.fillStyle = "#b4bccf"; g.fillRect(bx - 4.5, by + 2.5, 9, 8); g.fillStyle = "#f4f8ff"; g.fillRect(bx - 4.5, by + 2.5, 9, 1.4); g.fillStyle = (i / 24 | 0) % 2 ? "#ff6a94" : "#5fd0e8"; g.fillRect(bx - 4.5, by + 5.4, 9, 2.4); }
}
var CHOMP = 3.3;                                                // seconds from one bite to the next
function chompStep(e, dt){                                      // hangs, trembles, bites, holds, lifts
  var u = e.t % CHOMP, k = u < 1.7 ? 0 : u < 2.25 ? 0 : u < 2.37 ? (u - 2.25) / .12 : u < 2.75 ? 1 : 1 - (u - 2.75) / .55; k = clamp(k, 0, 1); e.k = k; e.sh = u > 1.7 && u < 2.25;
  var near = Math.abs(P.x - e.x) < 150; if (near) tipOnce("chomp", "CHOMP!", "Wait for the tooth to lift, then run");
  if (u >= 2.37 && !e.hit){ e.hit = true; if (near){ SFX.play("stomp"); for (var i = 0; i < 9; i++) puff(e.x + (Math.random() - .5) * 34, e.y, "#ffe0dc"); } } if (u < 2) e.hit = false;
  e.by = e.y - 82 + 81 * (k * k);
  if (k > .1 && Math.abs(P.x - e.x) < 19 && e.by > P.y - ph() + 2 && P.y > e.y - 70 && P.inv <= 0 && S.mode === "play") hurt(e.x);
}
function drawChomp(e, cam){
  var x = snap(e.x - cam + (e.sh ? Math.sin(S.t * 70) * 1.2 : 0)), y = snap(e.by === undefined ? e.y - 82 : e.by), im = BG.chomp || (BG.chomp = toothArt(32, 44, 0, { up:true })), lb = BG.chompG || (BG.chompG = gumLobe(40, 190)), cf = gumCuff(32, true);
  g.fillStyle = "rgba(90,10,40," + (.16 + .2 * (e.k || 0) + (e.sh ? .16 : 0)) + ")"; g.beginPath(); g.ellipse(e.x - cam, e.y - .5, 17, 2.4, 0, 0, 7); g.fill();
  g.drawImage(lb, x - 20, y - 230, 40, 190); g.drawImage(im, x - 21, y - im.height + 4, im.width, im.height); g.drawImage(cf, x - 23, y - 53, cf.width, cf.height);
}
/* --- Jasper's lesson, and the chart he conjures up --- */
async function dentTalk(lines, x, face, chart){
  var k = S.trick = { t:0, skip:false }, go = function(){ return S.trick === k && !k.skip; };
  await waitFor(function(){ return P.ground || S.trick !== k; }); if (S.trick !== k) return;
  loadVO(); S.mode = "intro"; P.vx = 0; P.roll = 0; P.face = -face; KEY = {}; $("bSkip").textContent = "Skip ▸▸"; $("bSkip").hidden = false;
  $("edBar").style.visibility = "hidden"; jasPuff(x, P.y, face, true); await after(.8); await waitFor(function(){ return !S.bark || !go(); });
  for (var i = 0; i < lines.length && go(); i++){ if (chart) S.chart = { id:lines[i], on:i >= 2 && i < lines.length - 1, a:S.chart ? S.chart.a : 0 }; await bark(lines[i]); }
  $("edBar").style.visibility = "";
  if (S.trick !== k) return;                                    // back to the menu part-way
  S.chart = null; S.trick = null; $("bSkip").hidden = true; jasPuff(0, 0, 0, false);
  if (S.mode === "intro") S.mode = "play";
}
function dentLesson(){ return dentTalk(["dl_1", "dl_2", "dl_3", "dl_4", "dl_5", "dl_6", "dl_7", "dl_8", "dl_9", "dl_10", "dl_11"], P.x + 46, -1, true); }
function dentStep(){                                            // called each step of play in 1-7
  if (!DENTV || S.trick || S.mode !== "play") return;
  if (!LV.taught && P.x > 7 * T && P.ground){ LV.taught = true; dentLesson(); }
  else if (!LV.ended && P.x > LV.hutX - 62 && P.ground){ LV.ended = true; dentTalk(["de_1", "de_2", "de_3", "de_4"], P.x - 34, 1, false); }
}
function dentFrac(id, word){ var t = DENTV[id].text; return Math.max(0, t.indexOf(word)) / t.length; }
function drawDentChart(){
  var c = S.chart; if (!c) return; c.a = clamp((c.a || 0) + (c.on ? .06 : -.08), 0, 1); if (!c.a) return;
  var b = S.bark, u = b ? Math.min(1, b.t / Math.max(.1, b.d)) : 1, id = c.id, q = 0, n = 0, baby = false, cap = "Every tooth has two digits", i;
  if (id === "dl_4"){ cap = "First digit: the quadrant"; [["One,", 1], ["Two,", 2], ["Three,", 3], ["Four,", 4]].forEach(function(w){ if (u >= dentFrac(id, w[0]) - .02) q = w[1]; }); }
  else if (id === "dl_5") cap = "Always the patient’s right and left";
  else if (id === "dl_6"){ cap = "Second digit: count from the middle"; q = 3; var f1 = dentFrac(id, "One's"), f8 = dentFrac(id, "eight's"); n = u < f1 ? 1 + Math.min(7, Math.floor(u / f1 * 8)) : u < f8 ? 1 : 8; }
  else if (id === "dl_7"){ cap = "Lower left, seventh back"; q = 3; n = 7; }
  else if (id === "dl_8" || id === "dl_9"){ cap = "37 is said “three seven”"; q = 3; n = 7; }
  else if (id === "dl_10"){ baby = u > dentFrac(id, "baby") - .03; cap = baby ? "Baby teeth: quadrants 5 to 8" : "37 is said “three seven”"; if (!baby){ q = 3; n = 7; } }
  var X = 62, Y = 8 - (1 - c.a) * 20, WD = 260, cx = X + WD / 2, N = baby ? 5 : 8; g.save(); g.globalAlpha = c.a;
  g.fillStyle = "#2a1404"; g.fillRect(X - 2, Y - 2, WD + 4, 112); g.fillStyle = "#c99a30"; g.fillRect(X - 1, Y - 1, WD + 2, 110); g.fillStyle = "#1c2f3a"; g.fillRect(X + 1, Y + 1, WD - 2, 106);
  g.textAlign = "center"; g.fillStyle = "#ffe08a"; g.font = "700 9px Verdana, 'DejaVu Sans', sans-serif"; g.fillText(cap, cx, Y + 13);
  g.strokeStyle = "rgba(200,230,240,.35)"; g.lineWidth = .8; g.setLineDash([3, 3]); g.beginPath(); g.moveTo(cx, Y + 19); g.lineTo(cx, Y + 104); g.moveTo(X + 6, Y + 61); g.lineTo(X + WD - 6, Y + 61); g.stroke(); g.setLineDash([]);
  g.font = "700 5.4px Verdana, 'DejaVu Sans', sans-serif"; [["PATIENT’S RIGHT", X + 34], ["PATIENT’S LEFT", X + WD - 34]].forEach(function(w){ g.fillStyle = "#9ec8d8"; g.fillText(w[0], w[1], Y + 25); });
  for (var Q = 1; Q <= 4; Q++) for (i = 1; i <= N; i++){
    var left = Q === 1 || Q === 4, up = Q < 3, wd = baby ? 15 : 13.6, tx = cx + (left ? -1 : 1) * (2 + (i - .5) * wd), ww = [0, 9, 8, 9, 9.6, 10, 12, 12, 11][baby && i > 3 ? i + 2 : i], ty = Y + (up ? 57 : 65), dir = up ? -1 : 1, on = q === Q && (!n || n === i), num = String((baby ? Q + 4 : Q)) + i;
    if (on){ g.fillStyle = "rgba(255,207,58,.3)"; g.fillRect(tx - wd / 2, up ? Y + 28 : Y + 63, wd, 32); }
    g.fillStyle = on ? "#ffcf3a" : "#f3ede4"; g.beginPath(); g.roundRect(tx - ww / 2, up ? ty - 9 : ty, ww, 9, 2.4); g.fill(); g.fillStyle = on ? "#e0a020" : "#cbb795";
    if (i > 5 || (baby && i > 3)){ g.fillRect(tx - ww * .36, up ? ty - 17 : ty + 9, ww * .26, 8); g.fillRect(tx + ww * .1, up ? ty - 17 : ty + 9, ww * .26, 8); } else poly(g, [[tx - ww * .3, ty + dir * 9], [tx + ww * .3, ty + dir * 9], [tx, ty + dir * 19]], g.fillStyle);
    g.fillStyle = on ? "#fff4c0" : "#b8d4de"; g.font = "700 " + (on ? 7.2 : 6) + "px Verdana, 'DejaVu Sans', sans-serif"; g.fillText(num, tx, up ? Y + 36 : Y + 92); }
  if (q && !n){ g.fillStyle = "#ffcf3a"; g.font = "700 20px Verdana, 'DejaVu Sans', sans-serif"; g.fillText(String(q), cx + (q === 1 || q === 4 ? -119 : 119), Y + (q < 3 ? 52 : 78)); }
  g.restore();
}
// questions the enemies ask in here
var DBANK = [
  { prompt:"How do you say tooth 37 out loud?", options:["Three seven", "Thirty-seven", "Seventy-three", "Seven three"], answer:"Three seven", explain:"Each digit is said by itself: quadrant three, tooth seven." },
  { prompt:"How do you say tooth 11 out loud?", options:["One one", "Eleven", "Double one", "Eleventh"], answer:"One one", explain:"One for the upper right quadrant, one for the first tooth from the middle." },
  { prompt:"How many teeth are in a full adult set, wisdom teeth included?", options:["32", "20", "28", "36"], answer:"32", explain:"Eight in each of the four quadrants. Without the wisdom teeth it’s 28." },
  { prompt:"How many baby teeth does a child have in a full set?", options:["20", "32", "24", "16"], answer:"20", explain:"Five in each quadrant: two incisors, a canine and two molars." },
  { prompt:"In a tooth number, what does the first digit tell you?", options:["The quadrant", "The number of roots", "The patient’s age", "The type of tooth"], answer:"The quadrant", explain:"1 is upper right, 2 upper left, 3 lower left and 4 lower right. Baby teeth use 5 to 8." },
  { prompt:"In a tooth number, what does the second digit tell you?", options:["How far it is from the middle", "The quadrant", "The number of roots", "Its size"], answer:"How far it is from the middle", explain:"1 is the front tooth, beside the midline. 8 is the wisdom tooth, at the back." },
  { prompt:"Which quadrant is the upper left, in an adult?", options:["2", "1", "3", "4"], answer:"2", explain:"Start at the patient’s upper right, then go round: upper left is 2, lower left is 3, lower right is 4." },
  { prompt:"Tooth 48 is which tooth?", options:["Lower right wisdom tooth", "Upper left wisdom tooth", "Lower right canine", "Lower left first molar"], answer:"Lower right wisdom tooth", explain:"Four for the lower right, eight for the wisdom tooth. Say it “four eight”." },
  { prompt:"Which numbers are used for the quadrants of baby teeth?", options:["5 to 8", "1 to 4", "9 to 12", "A to D"], answer:"5 to 8", explain:"They run in the same order: 5 upper right, 6 upper left, 7 lower left, 8 lower right." },
  { prompt:"What is the hardest substance in the body?", options:["Enamel", "Dentine", "Bone", "Cartilage"], answer:"Enamel", explain:"Enamel is almost all mineral, so it looks the brightest part of a tooth on an X-ray." },
  { prompt:"Which part of a tooth holds its nerve and blood vessels?", options:["Pulp", "Enamel", "Crown", "Dentine"], answer:"Pulp", explain:"The pulp is soft, so it looks dark on an X-ray. It runs down each root in the root canal." },
  { prompt:"Which bone holds the lower teeth?", options:["Mandible", "Maxilla", "Zygoma", "Hyoid"], answer:"Mandible", explain:"The mandible is the lower jaw. It moves at the joint in front of each ear." },
  { prompt:"Which bone holds the upper teeth?", options:["Maxilla", "Mandible", "Nasal bone", "Sphenoid"], answer:"Maxilla", explain:"The right and left maxillae make the upper jaw and most of the hard palate." },
  { prompt:"What is another name for a wisdom tooth?", options:["Third molar", "First molar", "Second premolar", "Canine"], answer:"Third molar", explain:"It’s the eighth tooth from the middle, and usually the last to come through, if it comes at all." },
  { prompt:"What does an OPG show?", options:["Both jaws in one wide image", "One tooth, close up", "Only the front teeth", "The tongue and throat"], answer:"Both jaws in one wide image", explain:"The X-ray tube and detector turn round the head, so the curved jaws are laid out flat." },
  { prompt:"Which adult teeth sit between the canine and the molars?", options:["Premolars", "Incisors", "Wisdom teeth", "Baby molars"], answer:"Premolars", explain:"There are two in each quadrant, numbers 4 and 5. They replace the baby molars." }
];
