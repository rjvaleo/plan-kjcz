// Track to video prototype. Everything here is local to the page.
// Nothing is read from disk, stored, sent or generated. The "track" is a made-up structure, not a recording.
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  var BPM = 128, BAR = 60 / BPM * 4;          // 1.875 seconds a bar
  var RATE = 1;                                // draft credits per second at 480p, from Pika's public H3 Flex page (about 5 credits for 5 s)
  var TYPES = {
    intro: { label: 'Intro', e: 1, dir: 'slow push-in, almost still' },
    verse: { label: 'Verse', e: 2, dir: 'steady drift, one subject held in frame' },
    build: { label: 'Build', e: 2, dir: 'motion quickens every bar, light rising' },
    drop: { label: 'Drop', e: 3, dir: 'hard cut on the downbeat, full motion, light pulsing on the beat' },
    'break': { label: 'Break', e: 1, dir: 'everything stops, hold on one detail' },
    outro: { label: 'Outro', e: 1, dir: 'pull back slowly, fade to black' }
  };
  var ORDER = ['intro', 'verse', 'build', 'drop', 'break', 'outro'];
  // Made-up looks. The pictures are CSS gradients, drawn in the page.
  var LOOKS = [
    { name: 'Ink in water', note: 'Slow blooms, macro lens', base: 'ink blooming in dark water, macro lens, soft light' },
    { name: 'Night drive', note: 'Wet road, sodium lights', base: 'an empty road at night through a windscreen, sodium lights, light rain' },
    { name: 'Paper city', note: 'Cut paper, stop motion', base: 'a city made of cut paper, stop motion, daylight' },
    { name: 'Signal', note: 'Scan lines, scope traces', base: 'oscilloscope traces on an old monitor, scan lines, phosphor glow' }
  ];
  var STEPS = ['Track', 'Map', 'Look', 'Shots', 'Export'];
  var S, uid = 0;

  function fresh() {
    return { loaded: false, reading: false, step: 0, sections: [], shots: [], look: 0, ar: '16:9', cut: 'energy', pendingCut: null,
      selSec: null, selShot: null, t: 0, playing: false, last: 0, beat: -1, shotAt: null,
      fixes: 0, aside: 0, credits: 0, exported: false, seen: {}, timers: [], click: false, ctx: S ? S.ctx : null,
      out: { vert: true, teaser: false }, finish: '1080p' };
  }
  function sampleTrack() {
    return [['intro', 8], ['verse', 16], ['build', 8], ['drop', 16], ['break', 8], ['verse', 16], ['build', 8], ['drop', 16], ['outro', 8]]
      .map(function (x) { return { id: ++uid, type: x[0], bars: x[1] }; });
  }
  function bars() { return S.sections.reduce(function (n, s) { return n + s.bars; }, 0); }
  function total() { return bars() * BAR; }
  function clock(s) { s = Math.max(0, Math.floor(s + 0.0001)); return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); }
  function secs(b) { var v = b * BAR; return (Math.round(v * 10) / 10).toFixed(1); }
  function names() {            // "Verse", "Verse 2", and so on
    var seen = {}, out = {};
    S.sections.forEach(function (s) { seen[s.type] = (seen[s.type] || 0) + 1; out[s.id] = TYPES[s.type].label + (seen[s.type] > 1 ? ' ' + seen[s.type] : ''); });
    return out;
  }
  function secStart(id) { var b = 0; for (var i = 0; i < S.sections.length; i++) { if (S.sections[i].id === id) return b; b += S.sections[i].bars; } return 0; }
  function secById(id) { return S.sections.filter(function (s) { return s.id === id; })[0]; }
  function promptFor(shot) { var sec = secById(shot.secId); return LOOKS[S.look].base + ', ' + TYPES[sec.type].dir; }

  // ---- the shot plan: every shot starts and ends on a bar line
  function plan() {
    var old = {}, out = [], start = 0;
    S.shots.forEach(function (s) { (old[s.key] = old[s.key] || []).push(s); });
    S.sections.forEach(function (sec) {
      var max = S.cut === '4' ? 4 : S.cut === '8' ? 8 : (sec.type === 'build' || sec.type === 'drop' ? 4 : 8);
      var count = Math.ceil(sec.bars / max), base = Math.floor(sec.bars / count), extra = sec.bars % count, b = start;
      for (var i = 0; i < count; i++) {
        var len = base + (i < extra ? 1 : 0), key = sec.id + ':' + sec.type + ':' + b + ':' + len;
        var prev = old[key] && old[key].shift();
        out.push(prev || { key: key, secId: sec.id, bars: len, start: b, prompt: '', edited: false, state: 'plan', take: 0, kept: false, look: S.look, hue: 0 });
        b += len;
      }
      start += sec.bars;
    });
    Object.keys(old).forEach(function (k) { old[k].forEach(function (s) { S.aside += s.take; s.gone = true; }); });
    out.forEach(function (s, i) { s.n = i + 1; if (!s.edited) s.prompt = promptFor(s); });
    S.shots = out;
    if (S.selShot && S.shots.indexOf(S.selShot) < 0) S.selShot = null;
  }
  function drafted() { return S.shots.filter(function (s) { return s.take > 0 && s.state !== 'plan'; }); }
  function covered() { return S.shots.reduce(function (n, s) { return n + (s.take > 0 ? s.bars : 0); }, 0) * BAR; }
  function todo() { return S.shots.filter(function (s) { return s.take === 0 && s.state !== 'busy'; }); }

  function draft(shot) {
    if (shot.state === 'busy' || shot.gone) return;
    if (shot.take) S.aside++;
    shot.state = 'busy'; shot.kept = false; render();
    S.timers.push(setTimeout(function () {
      if (shot.gone) return;
      shot.state = 'draft'; shot.take++; shot.look = S.look; shot.hue = (shot.n * 47 + shot.take * 83) % 360;
      S.credits += shot.bars * BAR * RATE;
      S.shotAt = null; render();
    }, 420 + (shot.n % 4) * 110));
  }
  function draftAll() {
    var d = 0;
    todo().forEach(function (s) {
      S.timers.push(setTimeout(function () { if (!s.gone && s.take === 0) draft(s); }, d)); d += 130;
    });
  }

  // ---- the drawn waveform: one column a beat, from the track as recorded, so it never changes when the map is edited
  function drawWave() {
    var seed = 20261122, cols = [], i, x = '';
    function rnd() { seed |= 0; seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }
    sampleTrack().forEach(function (sec) {
      var n = sec.bars * 4;
      for (i = 0; i < n; i++) {
        var p = i / n, env = { intro: 0.25 + 0.2 * p, verse: 0.55, build: 0.45 + 0.45 * p, drop: 0.95, 'break': 0.22, outro: 0.5 - 0.38 * p }[sec.type];
        cols.push(env * (0.6 + 0.4 * rnd()) * (i % 4 === 0 ? 1 : 0.82));
      }
    });
    cols.forEach(function (a, k) { var h = Math.max(2, a * 60); x += '<rect x="' + (k + 0.18) + '" y="' + (32 - h / 2).toFixed(1) + '" width="0.64" height="' + h.toFixed(1) + '" fill="currentColor"/>'; });
    $('wave').innerHTML = x;
    var r = '', tot = cols.length / 4 * BAR;
    for (i = 0; i * 30 < tot - 20; i++) r += '<span style="left:' + (100 * i * 30 / tot).toFixed(2) + '%">' + clock(i * 30) + '</span>';
    r += '<span style="right:0">' + clock(tot) + '</span>';
    $('ruler').innerHTML = r;
  }

  // ---- playback: a playhead and, if switched on, a click made in the page
  function seek(t) { S.t = Math.max(0, Math.min(total() - 0.001, t)); S.beat = -1; S.shotAt = null; tick(); }
  function stop() { S.playing = false; $('play').textContent = 'Play'; }
  function frame(ts) {
    if (!S.playing) return;
    var dt = (ts - S.last) / 1000; S.last = ts; if (dt > 0.25 || dt < 0) dt = 0.016;
    S.t += dt;
    if (S.t >= total()) { S.t = 0; S.beat = -1; stop(); tick(); return; }
    tick(); window.requestAnimationFrame(frame);
  }
  function blip(accent) {
    if (!S.click || !S.ctx) return;
    try {
      var c = S.ctx, o = c.createOscillator(), g = c.createGain(), t = c.currentTime;
      o.type = 'sine'; o.frequency.setValueAtTime(accent ? 230 : 150, t); o.frequency.exponentialRampToValueAtTime(48, t + 0.09);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(accent ? 0.32 : 0.18, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.13);
      o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + 0.15);
    } catch (e) { /* sound is optional */ }
  }
  function at() {             // the section and shot under the playhead
    var bar = S.t / BAR, b = 0, sec = S.sections[S.sections.length - 1], i;
    for (i = 0; i < S.sections.length; i++) { if (bar < b + S.sections[i].bars) { sec = S.sections[i]; break; } b += S.sections[i].bars; }
    var shot = null;
    for (i = 0; i < S.shots.length; i++) { if (bar >= S.shots[i].start && bar < S.shots[i].start + S.shots[i].bars) { shot = S.shots[i]; break; } }
    return { bar: Math.floor(bar), sec: sec, shot: shot };
  }
  function tick() {
    if (!S.loaded) return;
    var here = at(), nm = names(), mon = $('mon');
    $('head').style.left = (100 * S.t / total()).toFixed(3) + '%';
    $('time').textContent = clock(S.t);
    $('where').textContent = 'of ' + clock(total()) + '. Bar ' + (here.bar + 1) + ', ' + nm[here.sec.id] + '.';
    var beat = Math.floor(S.t / (BAR / 4));
    if (S.playing && beat !== S.beat) {
      S.beat = beat; mon.classList.add('hit'); blip(beat % 4 === 0);
      window.setTimeout(function () { mon.classList.remove('hit'); }, 90);
    }
    var sig = (here.shot ? here.shot.key + here.shot.take + here.shot.state : 'none') + S.ar + here.sec.type;
    if (sig !== S.shotAt) {
      S.shotAt = sig;
      var sh = here.shot, has = sh && sh.take > 0 && sh.state !== 'busy';
      mon.className = 'tv-mon' + (has ? ' has lk' + sh.look : ' plan') + (mon.classList.contains('hit') ? ' hit' : '');
      mon.dataset.ar = S.ar; mon.dataset.e = TYPES[here.sec.type].e;
      mon.style.setProperty('--h', has ? sh.hue : 230);
      $('monTag').textContent = nm[here.sec.id] + (sh ? ', shot ' + sh.n : '');
      $('monCap').textContent = !sh ? '' : has ? 'Placeholder for shot ' + sh.n + ', take ' + sh.take + '. No video is generated.'
        : sh.state === 'busy' ? 'Drafting shot ' + sh.n + '. A placeholder will appear here.' : 'Shot ' + sh.n + ' is planned and not drafted yet.';
    }
  }

  // ---- drawing the page from the state
  function steps() {
    var done = [S.loaded, !!S.seen[1] && S.step > 1, !!S.seen[2] && S.step > 2, S.loaded && covered() >= total() - 0.01, S.exported];
    [].forEach.call($('steps').querySelectorAll('button'), function (b, i) {
      b.disabled = i > 0 && !S.loaded;
      if (i === S.step) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
      b.className = done[i] && i !== S.step ? 'done' : '';
    });
  }
  function lanes() {
    var nm = names(), a = '', b = '';
    S.sections.forEach(function (s) {
      a += '<button type="button" class="t-' + s.type + '" style="flex-grow:' + s.bars + '" data-sec="' + s.id + '" aria-pressed="' + (S.selSec === s.id) + '" title="' + nm[s.id] + ', ' + s.bars + ' bars">' + nm[s.id] + '</button>';
    });
    S.shots.forEach(function (s) {
      var has = s.take > 0 && s.state !== 'busy';
      b += '<button type="button" class="' + (s.state === 'busy' ? 'busy' : has ? 'art lk' + s.look : '') + (s.kept ? ' kept' : '') + '" style="flex-grow:' + s.bars + (has ? ';--h:' + s.hue : '') + '" data-shot="' + s.n +
        '" aria-pressed="' + (S.selShot === s) + '" title="Shot ' + s.n + ', ' + s.bars + ' bars">' + s.n + '</button>';
    });
    $('laneSec').innerHTML = a; $('laneShot').innerHTML = b;
  }
  function seg(name, opts, val) {
    return '<div class="seg" role="group" aria-label="' + name + '">' + opts.map(function (o) {
      return '<button type="button" data-act="' + name + '" data-val="' + o[0] + '" aria-pressed="' + (o[0] === val) + '">' + o[1] + '</button>';
    }).join('') + '</div>';
  }
  function panel() {
    var h = '', nm = names(), n = S.shots.length, left = todo().length;
    if (S.step === 0) {
      if (S.reading) h = '<h3>Reading the track</h3><p id="readMsg">Finding the tempo.</p>';
      else if (!S.loaded) h = '<h3>Bring a track</h3><p>In the real thing your file goes here: WAV, MP3 or FLAC, up to six minutes. Then the page reads its tempo, bars and sections.</p>' +
        '<div class="tv-box"><h4>What a creator would read at this step</h4><p class="hint" style="margin-top:0">One sentence on how the uploaded file is used, and a box to tick to confirm the rights are theirs. Pika Music asks for the same confirmation today. The wording is Pika&rsquo;s to write, so this prototype leaves it out.</p></div>';
      else h = '<h3>The track is in</h3><p>The map below is what the reading found. It will not always be right, so the next step is yours.</p>' +
        '<div class="tv-box"><div class="tv-facts"><span><b>Sample track</b> (made-up)</span><span><b>' + clock(total()) + '</b> long</span><span><b>' + BPM + '</b> beats per minute</span><span><b>' + bars() + '</b> bars</span><span><b>' + S.sections.length + '</b> sections</span></div></div>' +
        '<button class="btn" type="button" data-act="go" data-val="1">Next: check the map</button>';
    } else if (S.step === 1) {
      var sec = secById(S.selSec) || S.sections[0], i = S.sections.indexOf(sec), st = secStart(sec.id), prev = S.sections[i - 1];
      h = '<h3>Check the map</h3><p>Click a section on the timeline to select it. If the reading got it wrong, fix it here. Changing a section re-plans its shots.</p>' +
        '<div class="tv-box"><h4>' + nm[sec.id] + '</h4><div class="tv-facts" style="margin-bottom:12px"><span>Starts at <b>' + clock(st * BAR) + '</b>, bar <b>' + (st + 1) + '</b></span><span><b>' + sec.bars + '</b> bars</span><span><b>' + secs(sec.bars) + '</b> seconds</span></div>' +
        '<div class="srow"><label for="secType">This section is a</label><select id="secType" data-act="type">' + ORDER.map(function (t) { return '<option value="' + t + '"' + (t === sec.type ? ' selected' : '') + '>' + TYPES[t].label + '</option>'; }).join('') + '</select></div>' +
        '<div class="srow"><button class="btn sm ghost" type="button" data-act="earlier"' + (!prev || prev.bars <= 2 ? ' disabled' : '') + '>Start one bar earlier</button>' +
        '<button class="btn sm ghost" type="button" data-act="later"' + (!prev || sec.bars <= 2 ? ' disabled' : '') + '>Start one bar later</button>' +
        '<button class="btn sm ghost" type="button" data-act="split"' + (sec.bars < 8 ? ' disabled' : '') + '>Split in two</button>' +
        '<button class="btn sm ghost" type="button" data-act="merge"' + (i >= S.sections.length - 1 ? ' disabled' : '') + '>Merge with the next</button></div>' +
        '<p class="hint">' + (i === 0 ? 'The first section starts the track, so its start cannot move.' : 'A section can shrink to two bars and no further.') + '</p></div>' +
        '<div class="tv-box"><div class="tv-facts"><span><b>' + BPM + '</b> beats per minute</span><span><b>' + bars() + '</b> bars</span><span><b>' + S.sections.length + '</b> sections</span><span><b>' + S.fixes + '</b> ' + (S.fixes === 1 ? 'correction' : 'corrections') + ' so far</span></div></div>' +
        '<button class="btn" type="button" data-act="go" data-val="2">Next: pick a look</button>';
    } else if (S.step === 2) {
      h = '<h3>Pick a look</h3><p>A look writes the starting prompt for every shot. These four are made up, and their pictures are placeholders drawn in the page.</p><div class="tv-looks">' +
        LOOKS.map(function (l, k) { return '<button type="button" data-act="look" data-val="' + k + '" aria-pressed="' + (k === S.look) + '"><span class="sw art lk' + k + '" style="--h:' + [215, 15, 150, 95][k] + '"></span>' + l.name + '<small>' + l.note + '</small></button>'; }).join('') + '</div>' +
        '<div class="tv-box" style="margin-top:12px"><h4>Shape</h4>' + seg('ar', [['16:9', 'Wide, 16:9'], ['9:16', 'Vertical, 9:16'], ['1:1', 'Square']], S.ar) + '</div>' +
        '<div class="tv-box"><h4>How often to cut</h4>' + seg('cut', [['8', 'Every 8 bars'], ['4', 'Every 4 bars'], ['energy', 'Follow the energy']], S.pendingCut || S.cut) +
        '<p class="hint">' + (S.cut === 'energy' ? 'Eight-bar shots where the track is calm, four-bar shots in the builds and drops.' : 'Every shot is ' + S.cut + ' bars, about ' + secs(+S.cut) + ' seconds.') + ' That makes <b style="color:var(--paper)">' + n + ' shots</b>. No shot is longer than 15 seconds, the longest clip Pika H3 Flex makes.</p></div>' + warn() +
        '<button class="btn" type="button" data-act="go" data-val="3">Next: the shot plan</button>';
    } else if (S.step === 3) {
      var cost = Math.round(total() * RATE);
      h = '<h3>The shot plan</h3><p>One row for each shot. Edit a prompt, draft a shot, take it again, or mark it as a keeper. Click a shot on the timeline to find its row.</p>' +
        '<div class="tv-cost"><p>A draft of all ' + n + ' shots at 480p: about <b>' + cost + ' credits</b>. At 768p: about ' + cost * 2 + '.<small>From the rate on Pika&rsquo;s public H3 Flex page, about 5 credits for five seconds at 480p. An estimate, not a quote.</small></p>' +
        '<button class="btn sm" type="button" data-act="all"' + (left ? '' : ' disabled') + '>' + (left === n ? 'Draft every shot' : left ? 'Draft the remaining ' + left : 'Every shot is drafted') + '</button></div>' +
        '<div class="tv-shots" id="shotList">' + S.shots.map(function (s) {
          var has = s.take > 0 && s.state !== 'busy', sc = secById(s.secId);
          return '<div class="tv-shot' + (S.selShot === s ? ' sel' : '') + '" data-row="' + s.n + '"><div class="th' + (has ? ' art lk' + s.look : '') + '"' + (has ? ' style="--h:' + s.hue + '"' : '') + ' title="' + (has ? 'Placeholder, not generated video' : 'Not drafted') + '"></div>' +
            '<div class="mid"><b>Shot ' + s.n + ' <span>in ' + nm[sc.id] + ', ' + s.bars + ' bars, ' + secs(s.bars) + ' s' + (s.take ? ', take ' + s.take : '') + '</span></b>' +
            '<label class="sr" for="p' + s.n + '">Prompt for shot ' + s.n + '</label><input id="p' + s.n + '" data-prompt="' + s.n + '" value="' + esc(s.prompt) + '" autocomplete="off"></div>' +
            '<div class="acts"><button class="btn xs' + (s.take ? ' ghost' : '') + '" type="button" data-act="draft" data-val="' + s.n + '"' + (s.state === 'busy' ? ' disabled' : '') + '>' + (s.state === 'busy' ? 'Drafting' : s.take ? 'New take' : 'Draft') + '</button>' +
            '<button class="btn xs ghost keep" type="button" data-act="keep" data-val="' + s.n + '" aria-pressed="' + s.kept + '"' + (has ? '' : ' disabled') + '>' + (s.kept ? 'Keeper' : 'Keep') + '</button></div></div>';
        }).join('') + '</div><div class="next" style="margin-top:14px"><button class="btn" type="button" data-act="go" data-val="4">Next: export</button></div>';
    } else {
      var drop = S.sections.filter(function (s) { return s.type === 'drop'; })[0], ds = drop ? secStart(drop.id) : 0;
      h = '<h3>Export</h3><p>Choose what to make from this one plan. The picture is laid over your own audio file, unchanged.</p>' +
        (left || S.shots.some(function (s) { return s.state === 'busy'; }) ? '<div class="tv-warn"><span>' + (left ? left + (left === 1 ? ' shot has' : ' shots have') + ' no draft yet. The export needs every shot.' : 'Drafts are still coming in.') + '</span>' + (left ? '<button class="btn sm" type="button" data-act="all">Draft the remaining ' + left + '</button>' : '') + '</div>' : '') +
        '<div class="tv-box"><label class="tv-check"><input type="checkbox" checked disabled><span>The full length, ' + S.ar + '<small>' + clock(total()) + ', all ' + n + ' shots, cut on the bar.</small></span></label>' +
        '<label class="tv-check"><input type="checkbox" data-act="vert"' + (S.out.vert && drop ? ' checked' : '') + (drop ? '' : ' disabled') + '><span>A vertical cut of the first drop<small>' + (drop ? secs(drop.bars) + ' seconds, bars ' + (ds + 1) + ' to ' + (ds + drop.bars) + ', reframed to 9:16.' : 'No section is marked as a drop.') + '</small></span></label>' +
        '<label class="tv-check"><input type="checkbox" data-act="teaser"' + (S.out.teaser && drop ? ' checked' : '') + (drop ? '' : ' disabled') + '><span>A 15-second teaser<small>The last four bars before the first drop, and the first four bars of it.</small></span></label></div>' +
        '<div class="tv-box"><h4>Finish at</h4>' + seg('finish', [['1080p', '1080p'], ['4K', '4K']], S.finish) + '<p class="hint">Finishing upscales only the takes that are in the export. Its cost is not estimated in this prototype.</p></div>' +
        '<button class="btn" type="button" data-act="export"' + (covered() >= total() - 0.01 ? '' : ' disabled') + '>Export</button>';
    }
    // keep the cursor where it was if the list is redrawn while someone is typing
    var act = document.activeElement, keep = act && act.dataset && act.dataset.prompt, pos = keep ? act.selectionStart : 0, list = $('shotList'), top = list ? list.scrollTop : 0;
    $('panel').innerHTML = h;
    if ($('shotList')) $('shotList').scrollTop = top;
    if (keep && $('p' + keep)) { var el = $('p' + keep); el.focus(); try { el.setSelectionRange(pos, pos); } catch (e) { /* not every browser allows it */ } }
  }
  function warn() {
    if (!S.pendingCut) return '';
    var d = drafted().length;
    return '<div class="tv-warn"><span>Cutting differently re-plans the shots. ' + d + (d === 1 ? ' draft' : ' drafts') + ' would be set aside.</span><span><button class="btn sm" type="button" data-act="recut">Recut</button> <button class="btn sm ghost" type="button" data-act="nocut">Leave it</button></span></div>';
  }
  function aside() {
    var cov = S.loaded ? covered() : 0, tot = S.loaded ? total() : 0, d = drafted().length, ready = S.loaded && cov >= tot - 0.01 && tot > 0;
    $('cov').textContent = clock(cov); $('tot').textContent = clock(tot);
    $('meter').style.width = (tot ? 100 * cov / tot : 0) + '%';
    $('fShots').textContent = d + ' of ' + S.shots.length; $('fCred').textContent = Math.round(S.credits);
    $('fFix').textContent = S.fixes; $('fGone').textContent = S.aside; $('fEd').textContent = 0;
    $('fKept').textContent = S.shots.filter(function (s) { return s.kept; }).length;
    $('export').disabled = !ready;
    $('phint').textContent = !S.loaded ? 'Load the track to begin.' : S.exported ? 'Exported. Change anything and export again.' : ready ? 'Every bar has a shot. Ready to export.' :
      d ? (S.shots.length - d) + ' of ' + S.shots.length + ' shots still need a draft.' : 'Plan the shots, then draft them.';
  }
  function render() {
    $('tl').classList.toggle('on', S.loaded);
    $('wave').setAttribute('class', 'tv-wave' + (S.loaded ? ' on' : ''));
    $('empty').hidden = S.loaded; $('tlBody').hidden = !S.loaded;
    $('play').disabled = $('rewind').disabled = $('click').disabled = !S.loaded;
    $('tempo').textContent = S.loaded ? BPM : '–';
    if (!S.loaded) { var m = $('mon'); m.className = 'tv-mon'; $('monTag').textContent = ''; $('monCap').textContent = S.reading ? 'Reading the track.' : 'No track yet. Load the sample track to begin.'; $('time').textContent = '0:00'; $('where').textContent = 'of 0:00'; }
    steps(); if (S.loaded) lanes(); panel(); aside();
    if (S.loaded) { S.shotAt = null; tick(); }
  }

  // ---- what each click does
  function go(n) { S.step = n; S.seen[n] = true; if (n === 1 && !S.selSec && S.sections[0]) S.selSec = S.sections[0].id; render(); }
  function load() {
    if (S.loaded || S.reading) return;
    S.reading = true; render();
    var msgs = ['Counting the bars.', 'Marking the sections.'];
    msgs.forEach(function (m, i) { S.timers.push(setTimeout(function () { var el = $('readMsg'); if (el) el.textContent = m; }, 380 * (i + 1))); });
    S.timers.push(setTimeout(function () {
      S.reading = false; S.loaded = true; S.sections = sampleTrack(); S.selSec = S.sections[0].id; plan(); render();
    }, 380 * (msgs.length + 1)));
  }
  function fixMap(fn) { fn(); S.fixes++; plan(); render(); }
  function act(a, v, el) {
    var sec = secById(S.selSec) || S.sections[0], i = S.sections.indexOf(sec), prev = S.sections[i - 1], shot;
    if (a === 'go') go(+v);
    else if (a === 'type') fixMap(function () { sec.type = el.value; });
    else if (a === 'earlier' && prev && prev.bars > 2) fixMap(function () { prev.bars--; sec.bars++; });
    else if (a === 'later' && prev && sec.bars > 2) fixMap(function () { prev.bars++; sec.bars--; });
    else if (a === 'split' && sec.bars >= 8) fixMap(function () { var half = Math.floor(sec.bars / 2); S.sections.splice(i + 1, 0, { id: ++uid, type: sec.type, bars: sec.bars - half }); sec.bars = half; });
    else if (a === 'merge' && S.sections[i + 1]) fixMap(function () { sec.bars += S.sections[i + 1].bars; S.sections.splice(i + 1, 1); });
    else if (a === 'look') { S.look = +v; S.shots.forEach(function (s) { if (!s.edited) s.prompt = promptFor(s); }); render(); }
    else if (a === 'ar') { S.ar = v; render(); }
    else if (a === 'finish') { S.finish = v; render(); }
    else if (a === 'cut') { if (v === S.cut) S.pendingCut = null; else if (drafted().length) S.pendingCut = v; else { S.cut = v; plan(); } render(); }
    else if (a === 'recut') { S.cut = S.pendingCut; S.pendingCut = null; plan(); render(); }
    else if (a === 'nocut') { S.pendingCut = null; render(); }
    else if (a === 'all') draftAll();
    else if (a === 'draft') { shot = S.shots[+v - 1]; if (shot) { S.selShot = shot; draft(shot); } }
    else if (a === 'keep') { shot = S.shots[+v - 1]; if (shot && shot.take) { shot.kept = !shot.kept; render(); } }
    else if (a === 'vert' || a === 'teaser') { S.out[a] = el.checked; }
    else if (a === 'export') exportIt();
  }
  function exportIt() {
    if (!S.loaded || covered() < total() - 0.01) return;
    var drop = S.sections.filter(function (s) { return s.type === 'drop'; })[0], files = ['The full length, ' + S.ar + ', ' + clock(total())];
    if (S.out.vert && drop) files.push('A vertical cut of the first drop, ' + secs(drop.bars) + ' seconds');
    if (S.out.teaser && drop) files.push('A 15-second teaser');
    $('doneP').textContent = 'Sample track, ' + S.shots.length + ' shots in the look called ' + LOOKS[S.look].name + ', finished at ' + S.finish + '.';
    $('doneL').innerHTML = files.map(function (f) { return '<li><b>' + f + '</b><span>Over the uploaded audio file, unchanged.</span></li>'; }).join('') +
      '<li><b>' + Math.round(S.credits) + ' credits of drafts, estimated</b><span>' + S.aside + (S.aside === 1 ? ' take' : ' takes') + ' set aside, ' + S.fixes + (S.fixes === 1 ? ' correction' : ' corrections') + ' to the map, no other editor opened.</span></li>';
    S.exported = true; render();
    var d = $('done'); if (d.showModal) d.showModal(); else d.setAttribute('open', '');
  }

  $('load').addEventListener('click', load);
  $('steps').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b && !b.disabled) go(+b.dataset.step); });
  $('panel').addEventListener('click', function (e) { var b = e.target.closest('button[data-act]'); if (b && !b.disabled) act(b.dataset.act, b.dataset.val, b); });
  $('panel').addEventListener('change', function (e) { var el = e.target; if (el.dataset && el.dataset.act && el.tagName !== 'BUTTON') act(el.dataset.act, el.value, el); });
  $('panel').addEventListener('input', function (e) { var n = e.target.dataset && e.target.dataset.prompt; if (n && S.shots[n - 1]) { S.shots[n - 1].prompt = e.target.value; S.shots[n - 1].edited = true; } });
  $('laneSec').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; S.selSec = +b.dataset.sec; seek(secStart(S.selSec) * BAR); render(); });
  $('laneShot').addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    S.selShot = S.shots[+b.dataset.shot - 1]; seek(S.selShot.start * BAR); render();
    var row = document.querySelector('[data-row="' + b.dataset.shot + '"]'), list = $('shotList');
    if (row && list) list.scrollTop = row.offsetTop - list.offsetTop - 60;
  });
  $('wave').addEventListener('click', function (e) { if (!S.loaded) return; var r = $('wave').getBoundingClientRect(); seek(total() * (e.clientX - r.left) / r.width); });
  $('play').addEventListener('click', function () {
    if (!S.loaded) return;
    if (S.playing) { stop(); return; }
    S.playing = true; S.last = window.performance.now(); $('play').textContent = 'Pause'; window.requestAnimationFrame(frame);
  });
  $('rewind').addEventListener('click', function () { seek(0); });
  $('click').addEventListener('click', function () {
    S.click = !S.click;
    if (S.click && !S.ctx) { try { var AC = window.AudioContext || window.webkitAudioContext; S.ctx = new AC(); } catch (e) { S.click = false; } }
    if (S.click && S.ctx && S.ctx.state === 'suspended') { try { S.ctx.resume(); } catch (e) { /* ignore */ } }
    $('click').setAttribute('aria-pressed', S.click); $('click').textContent = 'Click track: ' + (S.click ? 'on' : 'off');
  });
  $('export').addEventListener('click', exportIt);
  $('doneX').addEventListener('click', function () { var d = $('done'); if (d.close) d.close(); else d.removeAttribute('open'); });
  $('reset').addEventListener('click', function () {
    S.timers.forEach(clearTimeout); S.shots.forEach(function (s) { s.gone = true; }); stop();
    S = fresh(); $('click').setAttribute('aria-pressed', 'false'); $('click').textContent = 'Click track: off'; render();
  });

  S = fresh(); drawWave(); render();
})();
