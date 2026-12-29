/* Eclipse • a rolling, relief-shaded lunar globe, with a short-lived particle field.
   Runs only on interaction or resize. No animation loop while reading. */
(() => {
  'use strict';
  const script = document.currentScript;
  const root = document.documentElement;
  const button = document.getElementById('theme-toggle');
  if (!button || button.classList.contains('eclipse')) return;
  const large = button.hasAttribute('data-showcase');
  const key = script.dataset.storage || 'theme';
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const night = matchMedia('(prefers-color-scheme: dark)');
  const clamp = x => Math.min(1, Math.max(0, x));
  const mix = (x, y, t) => x + (y - x) * t;
  function smooth(a, b, t) {
    const u = clamp((t - a) / (b - a));
    return u * u * (3 - 2 * u);
  }
  function random(seed) {
    return () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
  }
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx || !window.ResizeObserver || !window.Path2D || !Path2D.prototype.roundRect) {
    // Lessons have a text fallback in site.js. The landing page has no other handler.
    if (!document.getElementById('sidebar')) {
      button.addEventListener('click', () => {
        const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
        root.dataset.theme = next;
        try { localStorage.setItem(key,next); } catch { /* Session only. */ }
      });
    }
    return;
  }
  if (!document.getElementById('eclipse-style')) {
    const sheet = document.createElement('link');
    sheet.id = 'eclipse-style';
    sheet.rel = 'stylesheet';
    sheet.href = new URL('eclipse.css', script.src).href;
    document.head.append(sheet);
  }
  const head = document.querySelector('#sidebar .site-head');
  if (head) {
    const title = head.querySelector('.site-title');
    head.classList.add('eclipse-head');
    if (title && title.textContent.trim().length > 7) title.classList.add('eclipse-long');
    if (title) title.after(button);
    else head.append(button);
  }
  canvas.setAttribute('aria-hidden', 'true');
  button.replaceChildren(canvas);
  button.classList.add('eclipse');
  button.setAttribute('role', 'switch');
  button.setAttribute('aria-label', '夜间模式');
  let saved;
  try { saved = localStorage.getItem(key); } catch { /* Offline reading can block storage. */ }
  let dark = saved === 'dark' || (saved !== 'light' && night.matches);
  function setTheme(on) {
    root.dataset.theme = on ? 'dark' : 'light';
    button.setAttribute('aria-checked', String(on));
    button.title = on ? '切换到浅色主题' : '切换到深色主题';
  }
  setTheme(dark);

  // A small unwrapped height map. The gradient supplies changing crater lighting
  // as the globe rolls; longitude is sampled on a sphere, not translated in 2D.
  function lunarSurface(size) {
    const rand = random(844);
    const stride = 2 * size;
    const count = stride * size;
    const rock = new Float32Array(count), relief = new Float32Array(count);
    for (let f = 5, amp = 0.22; f < size; f *= 2, amp *= .63) {
      const row = 2 * f + 2;
      const field = Float32Array.from({length: row * (f + 2)}, () => rand() - .5);
      for (let j = 0; j < size; j++) {
        const y = j * f / size, v = smooth(0, 1, y % 1);
        for (let i = 0; i < stride; i++) {
          const x = i * f / size, k = Math.floor(x) + Math.floor(y) * row;
          const u = smooth(0, 1, x % 1);
          const n = mix(mix(field[k], field[k + 1], u), mix(field[k + row], field[k + row + 1], u), v);
          rock[i + j * stride] += amp * n;
          relief[i + j * stride] += amp * n * size * .017;
        }
      }
    }
    function crater(lon, lat, r) {
      const x = (lon / Math.PI + .5) * size, y = (lat / Math.PI + .5) * size;
      const ry = Math.max(.85, r * size / Math.PI), rx = ry / Math.cos(lat);
      for (let j = Math.max(1, Math.floor(y - ry * 1.5)); j < Math.min(size - 1, y + ry * 1.5); j++) {
        for (let i = Math.max(1, Math.floor(x - rx * 1.5)); i < Math.min(stride - 1, x + rx * 1.5); i++) {
          const d = ((i - x) / rx) ** 2 + ((j - y) / ry) ** 2;
          const bowl = Math.max(0, 1 - d);
          const rim = Math.exp(-8 * (d - .94) ** 2);
          const k = i + j * stride;
          relief[k] += ry * (.045 * rim - .22 * bowl * bowl);
          rock[k] += .055 * rim - .10 * bowl;
        }
      }
    }
    for (let i = 0; i < 355; i++) {
      crater(5.6 * rand() - 1.43, (rand() - .5) * 2.8, .006 + .053 * rand() ** 5);
    }
    [[.56,-.36,.092],[.43,-.27,.038],[.46,-.22,.02],[-.53,.04,.073],[-.25,.1,.044],
      [-.33,.59,.073],[-.11,.82,.09],[.75,.3,.039],[.71,.36,.023],[-.9,.22,.042],
      [1.86,-.31,.1],[2.13,.2,.07],[2.48,-.09,.033],[2.6,.48,.09]].forEach(c => crater(...c));

    const sphere = document.createElement('canvas');
    sphere.width = sphere.height = size;
    const surface = sphere.getContext('2d');
    const frame = surface.createImageData(size, size);
    const data = frame.data;
    const grid = new Float32Array(size * size * 5);
    let used = 0;
    for (let j = 0; j < size; j++) {
      const y = (2 * j + 1) / size - 1;
      const row = Math.round((Math.asin(y) / Math.PI + .5) * (size - 1)) * stride;
      for (let i = 0; i < size; i++) {
        const x = (2 * i + 1) / size - 1;
        const r = Math.hypot(x, y);
        if (r >= 1) continue;
        const z = Math.sqrt(1 - r*r);
        const k = (j * size + i) * 4;
        data[k + 3] = 255 * clamp((1 - r) * size);
        grid[used++] = k;
        grid[used++] = row + Math.round((.5 + Math.atan2(x, z) / Math.PI) * size);
        grid[used++] = x;
        grid[used++] = y;
        grid[used++] = z;
      }
    }
    let lastRoll, lastShade;
    return (roll, shade) => {
      const angle = Math.round(roll * size * .784);
      if (lastRoll === angle && lastShade === shade) return sphere;
      lastRoll = angle;
      lastShade = shade;
      const cool = 38 * Math.sin(shade * Math.PI);
      for (let i = 0; i < used; i += 5) {
        const k = grid[i], p = grid[i+1] + angle, x = grid[i+2], y = grid[i+3], z = grid[i+4];
        const dx = (relief[p-1] - relief[p+1]) * .5;
        const dy = (relief[p-stride] - relief[p+stride]) * .5;
        const albedo = rock[p];
        const bump = (dx * .59 - dy * .55) * (.5 + z);
        const dust = 143 + 44*z - 31*y - 10*x + 245*albedo + 84*bump;
        const side = x - .37*z - .05*y + .85*dx - .2*dy;
        const light = smooth(-.035, .52, side);
        const sun = light * 115 + smooth(-.10, .20, side) * 19;
        const shadow = 5 + 19*z - 8*y - 6*x + albedo*38 + bump*15;
        data[k]   = mix(dust + sun, shadow, shade) - cool * .51;
        data[k+1] = mix(dust + sun * .87, shadow + 2, shade) - cool * .34;
        data[k+2] = mix(dust + 3 + sun * .61, shadow + 8, shade) + cool * .25;
      }
      surface.putImageData(frame, 0, 0);
      return sphere;
    };
  }

  // Coordinates use a 300 x 142 recess with the sun fixed at the right.
  const sunX = 229, cy = 71, radius = 62;
  const rand = random(121);
  const seeds = Array.from({length: large ? 2300 : 390}, (_, i) => ({
    a: rand() * Math.PI * 2, d: rand(), spin: .52 + rand() * .92,
    phase: rand(), tail: .25 + rand() * .75, bright: i % (large ? 63 : 19) === 0
  }));
  const tones = ['#fff9c7', '#ffdb93', '#ffae70', '#fc8761', '#ff91ac', '#a59aff', '#9fb4ff', '#ceddff'];
  let width, height, reach, globe, size;
  function glow(x, y, r, colors) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    for (let i = 0; i < colors.length; i += 2) g.addColorStop(colors[i], colors[i + 1]);
    disk(x, y, r, g);
  }
  function disk(x, y, r, fill) {
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, 2 * Math.PI);
    ctx.fill();
  }
  function track(shade) {
    ctx.save();
    const track = new Path2D();
    track.roundRect(0, 0, 300, 142, 71);
    ctx.fillStyle = large ? '#e4e4e5' : '#e3e0da';
    ctx.fill(track);
    ctx.clip(track);
    ctx.globalAlpha = shade;
    ctx.fillStyle = '#0b0e14';
    ctx.fill(track);
    ctx.globalAlpha = 1;
    const cut = new Path2D(track);
    cut.rect(-120, -120, 540, 382);
    ctx.fillStyle = '#000';
    ctx.shadowColor = 'rgba(0,0,0,.36)';
    ctx.shadowBlur = 9 * ctx.getTransform().a;
    ctx.shadowOffsetY = 6 * ctx.getTransform().a;
    ctx.shadowOffsetX = 4 * ctx.getTransform().a;
    ctx.fill(cut, 'evenodd');
    ctx.shadowColor = 'rgba(255,255,255,' + mix(.92,.068,shade) + ')';
    ctx.shadowOffsetY *= -.72;
    ctx.shadowOffsetX *= -1;
    ctx.fill(cut, 'evenodd');
    ctx.restore();
  }
  function flare(x, y, r, alpha, blue) {
    ctx.save();
    ctx.globalAlpha *= alpha;
    glow(x,y,r,[0,'#fffffe',.06,'#fffdec',.15,blue?'#9ec6ff62':'#ffcb9663',.35,blue?'#94afff18':'#ffd69020',1,'#ffdcaa00']);
    ctx.fillStyle = '#fffefb70';
    ctx.beginPath();
    ctx.moveTo(x-r,y);ctx.lineTo(x-r*.04,y-r*.026);ctx.lineTo(x,y-r*.52);
    ctx.lineTo(x+r*.04,y-r*.026);ctx.lineTo(x+r,y);ctx.lineTo(x+r*.04,y+r*.026);
    ctx.lineTo(x,y+r*.52);ctx.lineTo(x-r*.04,y+r*.026);ctx.fill();
    ctx.restore();
  }
  function trails(progress, reverse) {
    const settle = smooth(.5, 1, progress);
    const heat = smooth(0,.10,progress) * (1 - smooth(.55,1,progress));
    const visible = reverse ? (1 - smooth(.76,1,progress)) : 1;
    if (!visible || !progress) return;
    ctx.save();
    ctx.lineCap = 'round';
    if (!reverse && progress < .64) ctx.globalCompositeOperation = 'lighter';
    for (const s of seeds) {
      const q = clamp((progress - s.phase*.18) / .82);
      if (!q) continue;
      const expand = 1 - (1 - q) ** 2.44;
      const end = Math.sqrt(s.d) * reach;
      const d = mix(radius + 2 + s.phase*4, end, reverse ? 1 - q*q : expand);
      const turn = (1 - q) ** 2 * (s.spin * .45 + .3);
      const a = s.a + (reverse ? -turn * 3.3 : turn * 4.5)
        + Math.sin(s.a*3) * (1-settle)*.29 + (d-radius) * .0035 * (1-settle);
      const x = sunX + Math.cos(a) * d, y = cy + Math.sin(a) * d;
      if (Math.abs(x-150) > width*.5+36 || Math.abs(y-cy) > height*.5+36) continue;
      const edge = large ? 1 : (1 - smooth(115,reach*.86,d)) * smooth(-4,85,x);
      if (!edge || d < radius || (large && settle === 1 && Math.hypot(x - Math.max(71, Math.min(x,229)), y-cy) < 68)) continue;
      const twinkle = settle * (s.bright ? .91 : s.tail * .6);
      ctx.globalAlpha = clamp((heat * (.13 + s.tail*.73) + (reverse ? 0 : twinkle)) * edge * visible);
      if (ctx.globalAlpha < .025) continue;
      if (!reverse && settle > .89 && s.bright) flare(x,y,6*s.spin,settle*.76,s.a<4);
      const length = heat * s.tail * (9 + d * .078) * s.spin;
      const arc = length/d;
      const warm = reverse ? 1 - q : q;
      ctx.strokeStyle = tones[Math.round(clamp(warm * 1.25 + s.phase*.48 - .18) * 7)];
      ctx.lineWidth = (large ? .37 : 1.25) * (.5 + s.tail + (s.bright ? .8 : 0)) * (1 + heat*.75);
      ctx.beginPath();
      ctx.moveTo(x,y);
      const r = d - length * (1 - settle) * (.22 + s.phase*.71);
      if (large && heat > .1 && s.tail > .55) {
        ctx.save();
        ctx.lineWidth *= 3.2;
        ctx.globalAlpha *= .18;
        ctx.lineTo(sunX + r*Math.cos(a+arc),cy + r*Math.sin(a+arc));
        ctx.stroke();
        ctx.restore();
        ctx.beginPath();
        ctx.moveTo(x,y);
      }
      ctx.lineTo(sunX + r*Math.cos(a+arc+.0002),cy + r*Math.sin(a+arc+.0002));
      ctx.stroke();
    }
    ctx.restore();
  }
  let position = dark ? 1 : 0, frame = 0, drag = null;
  function draw(pos, sky, sparks, reverse = false) {
    if (!globe) return;
    ctx.clearRect(150 - width/2, cy - height/2, width, height);
    const x = mix(71, sunX, pos);
    if (large) {
      // The enlarged preview lets the whole sky pass through twilight.
      const dusk = Math.sin(Math.PI * sky);
      const channel = (a,b,c) => Math.round(mix(a,b,sky) + c*dusk);
      ctx.fillStyle = 'rgb(' + channel(230,14,-22) + ',' + channel(229,16,-10) + ',' + channel(228,20,20) + ')';
      ctx.fillRect(150 - width/2, cy - height/2, width, height);
    }
    const shade = Math.max(smooth(.37,1,pos), sky);
    const flash = sparks > 0 ? Math.max(0, 1 - Math.abs(sparks - .1) / .11) : 0;
    const covered = smooth(.955, 1, pos);
    const radiance = (1 - shade) * (1 - covered);
    track(sky);
    if (radiance) {
      ctx.save();
      ctx.globalAlpha = radiance;
      glow(sunX,cy,large ? 310 : 145,[0,'#fffff7',.24,'#fffdf4cc',.48,'#fff5e09c',.82,'#ffeedb29',1,'#ffeede00']);
      ctx.restore();
    }
    ctx.save();
    if (reverse && !covered && shade > 0) {
      ctx.globalAlpha = shade * .86;
      glow(sunX,cy,215,[0,'#ff9c3f',.29,'#fc924684',.54,'#f0914f33',1,'#eb7b3900']);
    }
    ctx.globalAlpha = (1 - covered);
    glow(sunX,cy,164,[0,'#fff8e4',.33,'#ffe79b18',.56,'#ffb24809',1,'#ff802000']);
    disk(sunX,cy,58.5,'#efa44f');
    ctx.globalAlpha = (1 - covered) * (1 - smooth(reverse ? .23 : .84,1,shade));
    glow(sunX,cy,59,[0,'#fffff5',.64,'#ffffec',.86,'#fffed7',.97,'#fff7a9',1,'#f3cb5a']);
    ctx.restore();
    const corona = (large ? .58 : .92) + flash * .32;
    if (shade > 0) {
      ctx.save();
      ctx.globalAlpha = clamp(corona * shade);
      glow(sunX,cy,132,[0,'#fffefb',.461,'#fff9e4',.47,'#ffefdeea',.486,'#fff4e85a',.535,'#ffe3be22',.68,'#fff0cc0c',1,'#fff7ea00']);
      ctx.restore();
    }
    if (sparks > 0) trails(sparks, reverse);
    ctx.save();
    ctx.globalAlpha = 1 - shade;
    glow(x+3,cy+7,88,[0,'#493c279a',.6,'#4635235b',.77,'#43301820',1,'#45352300']);
    ctx.restore();
    ctx.drawImage(globe(pos, shade), x-radius, cy-radius, 2*radius, 2*radius);
    if (flash) {
      flare(sunX+radius,cy,48,flash*flash,false);
    }
  }
  function resize() {
    const w = button.getBoundingClientRect().width;
    if (!w) return;
    const scale = w / 300;
    const ratio = large ? Math.min(devicePixelRatio, 1.6, Math.sqrt(3600000 / (innerWidth * innerHeight)))
      : Math.min(3, Math.max(2, devicePixelRatio));
    const px = scale * ratio;
    width = large ? innerWidth/scale : 812;
    height = large ? innerHeight/scale : 530;
    reach = large ? Math.hypot(width/2+86, height/2) : 319;
    canvas.width = Math.ceil(width*px);
    canvas.height = Math.ceil(height*px);
    canvas.style.width = width*scale+'px';
    canvas.style.height = height*scale+'px';
    ctx.setTransform(px,0,0,px,canvas.width/2 - 150*px,canvas.height/2 - cy*px);
    const resolution = Math.min(420,Math.max(96,Math.ceil(124*px)));
    if (resolution !== size) {
      size = resolution;
      globe = lunarSurface(size);
    }
    draw(position, position, dark ? 1 : 0);
  }
  const observer = new ResizeObserver(resize);
  observer.observe(button);
  if (large) window.addEventListener('resize',resize);
  function finish() {
    cancelAnimationFrame(frame);
    frame = 0;
    position = +dark;
    setTheme(dark);
    root.classList.remove('eclipse-changing');
    draw(position,position,dark ? 1 : 0);
  }
  function move(on, persist) {
    cancelAnimationFrame(frame);
    dark = on;
    if (persist) {
      saved = on ? 'dark' : 'light';
      try { localStorage.setItem(key,saved); } catch { /* Session only. */ }
    }
    if (reduced.matches || !persist) { finish(); return; }
    const from = position, start = performance.now();
    const travel = Math.abs(from - +on);
    const duration = (large ? (on ? 1060 : 1510) : 425) * Math.max(.26,travel);
    const tail = large ? 1900 : 770;
    const release = duration * (on ? .74 : 0);
    const end = Math.max(duration, release + tail);
    root.classList.add('eclipse-changing');
    button.setAttribute('aria-checked',String(on));
    function tick(now) {
      const elapsed = Math.max(0, now-start);
      if (elapsed >= end) { finish(); return; }
      const u = clamp(elapsed/duration);
      position = mix(from,+on,smooth(0,1,u));
      const sky = smooth(large && !on ? .12 : .39, large && !on ? .89 : .98,position);
      const stars = clamp((elapsed-release)/tail);
      if (u >= (on ? .59 : .41) && root.dataset.theme !== (on ? 'dark' : 'light')) setTheme(on);
      draw(position,sky,stars,!on);
      frame = requestAnimationFrame(tick);
    }
    frame = requestAnimationFrame(tick);
  }
  let dragged = false;
  button.addEventListener('click', event => {
    if (event.detail && dragged) { dragged = false; return; }
    move(!dark,true);
  });
  button.addEventListener('pointerdown', event => {
    if (event.button !== 0 || !event.isPrimary) return;
    dragged = false;
    drag = { id:event.pointerId, x:event.clientX, start:position };
    button.setPointerCapture(event.pointerId);
  });
  button.addEventListener('pointermove',event => {
    if (!drag || drag.id !== event.pointerId) return;
    const delta = event.clientX - drag.x;
    if (!dragged && Math.abs(delta) < 5) return;
    dragged = true;
    cancelAnimationFrame(frame);
    const distance = button.getBoundingClientRect().width * .527;
    position = clamp(drag.start + delta/distance);
    draw(position, smooth(.39,.98,position), dark && position > .96 ? 1 : 0);
  });
  button.addEventListener('pointerup',event => {
    if (!drag || drag.id !== event.pointerId) return;
    drag = null;
    if (dragged) {
      if ((position >= .5) === dark) finish();
      else move(!dark,true);
    }
  });
  button.addEventListener('lostpointercapture',() => {
    if (drag) { drag = null; finish(); }
  });
  reduced.addEventListener('change',finish);
  night.addEventListener('change', () => {
    if (saved !== 'light' && saved !== 'dark') move(night.matches,false);
  });
  window.addEventListener('storage',event => {
    if (event.key !== key && event.key !== null) return;
    saved = event.newValue;
    move(saved === 'dark' || (saved !== 'light' && night.matches),false);
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden && frame) finish(); });
})();
