// speech_bubble.js - professional comic speech bubbles for the Boom Squad
// HTML/canvas engine (deterministic draw(t)). Standard: speech_bubble.md.
//
//   const g = drawBubble(ctx, {
//     text: "She wouldn't LISTEN! HA HA HA!",
//     mouth: [760, 1180],          // speaker's mouth (frame px)
//     prefer: [540, 520],          // preferred centre; moved toward the speaker if too far
//     font: "Bangers", fontSize: 56,
//     fill: "#d63cc8", textColor: "#fff", outline: "#0f0f0f",
//     t: secondsSinceBubbleAppeared  // pop-in 0.85 -> 1.0 over 150 ms
//   });
//   g.ok === true when it meets the standard; g.problems lists anything off.
//
// Bubble body and tail are ONE merged shape: both are stroked at 2x the
// outline width first, then both are filled, so the fill covers the inner
// half of every stroke and there is never a seam across the tail base.
(function (root) {
  function safeArea(W, H) {
    return { x0: Math.round(0.07 * W), y0: Math.round(220 * H / 1920),
             x1: W - Math.round(0.07 * W), y1: H - Math.round(420 * H / 1920) };
  }
  function balancedLines(ctx, words, maxW, maxLines, lh) {
    const n = words.length, opts = [];
    function* cuts(k, start) {
      if (k === 0) { yield []; return; }
      for (let i = start; i <= n - k; i++) for (const r of cuts(k - 1, i + 1)) yield [i, ...r];
    }
    for (let k = 1; k <= Math.min(maxLines, n); k++) {
      let best = null;
      for (const c of cuts(k - 1, 1)) {
        const idx = [0, ...c, n];
        const lines = [];
        for (let i = 0; i < k; i++) lines.push(words.slice(idx[i], idx[i + 1]).join(" "));
        const ws = lines.map(s => ctx.measureText(s).width);
        const mx = Math.max(...ws), mn = Math.min(...ws);
        if (mx > maxW) continue;
        if (!best || mx < best.mx || (mx === best.mx && mx - mn < best.spread)) best = { mx, spread: mx - mn, lines };
      }
      if (best) {
        const aspect = (best.mx + 1.5 * lh) / (k * lh + 1.2 * lh);
        opts.push({ score: Math.abs(aspect - 2.2) + (best.spread > 0.45 * best.mx ? 0.15 : 0), lines: best.lines });
      }
    }
    opts.sort((a, b) => a.score - b.score);
    return opts.length ? opts[0].lines : null;
  }
  function edgeDist(cx, cy, bw, bh, px, py) {
    const dx = Math.max(Math.abs(px - cx) - bw / 2, 0), dy = Math.max(Math.abs(py - cy) - bh / 2, 0);
    return Math.hypot(dx, dy);
  }
  function popScale(t) {
    if (t == null || t >= 0.15) return 1;
    if (t <= 0) return 0.85;
    const x = t / 0.15, e = 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2);
    return 0.85 + 0.15 * e;
  }
  function holdSeconds(text) { return Math.max(1.6, 0.6 + text.split(/\s+/).length / 2.6); }

  function drawBubble(ctx, o) {
    const W = ctx.canvas.width, H = ctx.canvas.height, sa = safeArea(W, H);
    const problems = [];
    let fs = o.fontSize || Math.round(0.052 * W);
    const ow = o.outlineW || Math.max(3, Math.round(0.0065 * W));
    const gap = o.gap != null ? o.gap : Math.round(0.018 * W);
    const maxBW = Math.min(0.86 * W, sa.x1 - sa.x0);
    let lines = null, lh = 0;
    while (true) {
      ctx.font = `${fs}px "${o.font || "Bangers"}"`;
      lh = Math.round(fs * 1.12);
      lines = balancedLines(ctx, o.text.split(/\s+/), maxBW - 1.5 * fs, o.maxLines || 3, lh);
      if (lines || fs <= 28) break;
      fs -= 2;
    }
    if (!lines) { lines = [o.text]; problems.push("text too long for 3 lines"); }
    const tw = Math.max(...lines.map(s => ctx.measureText(s).width));
    const bw = tw + 1.5 * fs, bh = lines.length * lh + 1.2 * fs;
    const r = Math.min(bh / 2, 0.42 * bh);
    const [mx, my] = o.mouth;
    const head = o.head || [mx - 0.12 * W, my - 0.26 * W, mx + 0.12 * W, my + 0.04 * W];
    const boxes = [head, [mx - 0.17 * W, my, mx + 0.17 * W, my + 0.55 * W], ...(o.avoid || [])];
    const [pcx, pcy] = o.prefer || [mx, my - 1.25 * bh];
    const hit = (cx, cy, b) => !(cx + bw / 2 + gap < b[0] || cx - bw / 2 - gap > b[2] || cy + bh / 2 + gap < b[1] || cy - bh / 2 - gap > b[3]);
    let best = null;
    const step = Math.max(8, Math.round(W / 90));
    for (let y = sa.y0 + bh / 2; y <= sa.y1 - bh / 2; y += step) {
      for (let x = sa.x0 + bw / 2; x <= sa.x1 - bw / 2; x += step) {
        if (boxes.some(b => hit(x, y, b))) continue;
        const tail = (edgeDist(x, y, bw, bh, mx, my) - gap) / bh;
        let cost = 0;
        if (tail > 0.8) cost += (tail - 0.8) * 1.5 + (tail > 1.2 ? 6 + (tail - 1.2) * 6 : 0);
        if (tail < 0.45) cost += (0.45 - tail) * 4;
        cost += Math.hypot(x - pcx, y - pcy) / (W * 1.5);
        if (y > my) cost += 2;
        if (!best || cost < best.cost) best = { cost, x, y, tail };
      }
    }
    let cx, cy;
    if (!best) {
      problems.push("no clear spot for the bubble: move the speaker or shorten the line");
      cx = Math.min(Math.max(pcx, sa.x0 + bw / 2), sa.x1 - bw / 2); cy = Math.min(Math.max(pcy, sa.y0 + bh / 2), sa.y1 - bh / 2);
    } else {
      cx = best.x; cy = best.y;
      if (best.tail > 1.2) problems.push("speaker too far from any clear spot: reposition the speaker");
    }
    // tail base on the edge facing the mouth, kept off the corners
    const inset = r + 0.13 * bh;
    let bx = Math.min(Math.max(mx, cx - bw / 2 + inset), cx + bw / 2 - inset);
    let by = Math.min(Math.max(my, cy - bh / 2 + inset * 0.6), cy + bh / 2 - inset * 0.6);
    let vertical = Math.abs(my - cy) / bh >= Math.abs(mx - cx) / bw, inward;
    if (vertical) { by = cy + (my > cy ? bh / 2 : -bh / 2); inward = [0, my > cy ? -1 : 1]; }
    else { bx = cx + (mx > cx ? bw / 2 : -bw / 2); inward = [mx > cx ? -1 : 1, 0]; }
    const dist = Math.hypot(mx - bx, my - by) || 1;
    let len = Math.min(Math.max(dist - gap, 0.5 * bh), 1.2 * bh);
    const ux = (mx - bx) / dist, uy = (my - by) / dist;
    { // stop just short of the face (head box padded 18% inward)
      const px = 0.18 * (head[2] - head[0]), py = 0.18 * (head[3] - head[1]);
      const hb = [head[0] + px, head[1] + py, head[2] - px, head[3] - py];
      let tmin = 0, tmax = 1e9, miss = false;
      [[bx, ux, hb[0], hb[2]], [by, uy, hb[1], hb[3]]].forEach(([o0, u, lo, hi]) => {
        if (Math.abs(u) < 1e-9) { if (o0 < lo || o0 > hi) miss = true; }
        else { const t1 = (lo - o0) / u, t2 = (hi - o0) / u; tmin = Math.max(tmin, Math.min(t1, t2)); tmax = Math.min(tmax, Math.max(t1, t2)); }
      });
      if (!miss && tmin <= tmax) len = Math.min(len, Math.max(tmin - gap * 0.5, 0.35 * bh));
    }
    const tip = [bx + ux * len, by + uy * len];
    const half = 0.14 * bh, sink = r * 0.9 + 4;
    let p1 = vertical ? [bx - half, by] : [bx, by - half];
    let p2 = vertical ? [bx + half, by] : [bx, by + half];
    p1 = [p1[0] + inward[0] * sink, p1[1] + inward[1] * sink];
    p2 = [p2[0] + inward[0] * sink, p2[1] + inward[1] * sink];
    const bow = 0.10 * len, nx = -uy, ny = ux;
    const c1 = [(p1[0] + tip[0]) / 2 + nx * bow * 0.5, (p1[1] + tip[1]) / 2 + ny * bow * 0.5];
    const c2 = [(p2[0] + tip[0]) / 2 + nx * bow * 0.5, (p2[1] + tip[1]) / 2 + ny * bow * 0.5];

    const s = popScale(o.t);
    ctx.save();
    ctx.translate(tip[0], tip[1]); ctx.scale(s, s); ctx.translate(-tip[0], -tip[1]);
    const body = () => {
      ctx.beginPath();
      if (o.shape === "oval") ctx.ellipse(cx, cy, bw / 2, bh / 2, 0, 0, Math.PI * 2);
      else ctx.roundRect(cx - bw / 2, cy - bh / 2, bw, bh, r);
    };
    const tail = () => {
      ctx.beginPath(); ctx.moveTo(p1[0], p1[1]);
      ctx.quadraticCurveTo(c1[0], c1[1], tip[0], tip[1]);
      ctx.quadraticCurveTo(c2[0], c2[1], p2[0], p2[1]); ctx.closePath();
    };
    ctx.lineJoin = "round"; ctx.lineCap = "round";
    ctx.strokeStyle = o.outline || "#0f0f0f"; ctx.lineWidth = 2 * ow;
    body(); ctx.stroke(); tail(); ctx.stroke();     // pass 1: outlines
    ctx.fillStyle = o.fill || "#fff";
    body(); ctx.fill(); tail(); ctx.fill();         // pass 2: fills hide the seam
    ctx.fillStyle = o.textColor || "#141414";
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.font = `${fs}px "${o.font || "Bangers"}"`;
    lines.forEach((ln, i) => ctx.fillText(ln, cx, cy + (i - (lines.length - 1) / 2) * lh));
    ctx.restore();

    const inside = cx - bw / 2 >= sa.x0 - 1 && cx + bw / 2 <= sa.x1 + 1 && cy - bh / 2 >= sa.y0 - 1 && cy + bh / 2 <= sa.y1 + 1;
    if (!inside) problems.push("outside safe area");
    if (bw / W > 0.86) problems.push("too wide");
    return { ok: problems.length === 0, problems, center: [cx, cy], size: [bw, bh], lines,
             tailLenRatio: +(len / bh).toFixed(2), tailBaseRatio: +((2 * half) / bh).toFixed(2), tip };
  }
  const api = { drawBubble, holdSeconds, popScale, safeArea };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.SpeechBubble = api;
})(typeof window !== "undefined" ? window : globalThis);
