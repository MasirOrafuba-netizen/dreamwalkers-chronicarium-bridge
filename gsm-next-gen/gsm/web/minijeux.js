/* G.S.M. v2.1 : modèle commun des mini-jeux (flash) + déclenchement par tags.
   Contrat d'un jeu : { id, nom, famille, ref, run(host, params, finish) }
   finish({ok, score, palier(0..3), donne:[tags], detail})
   Règle de déclenchement : { id, si:[tags présents], sinon:[tags absents], jeu, params, donne:[], retire:[], uneFois:true }
   Tout est local, sans dépendance (rot.js seulement pour le roguelike). Jeux écrits ici, références citées. */
(function (g) {
  'use strict';
  var GSMJ = g.GSMJ = { games: {}, tags: [], rules: [], fired: {}, journal: [], queue: [], onLog: null };
  var $ = function (t, c, h) { var e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; };
  var R = function (n) { return Math.floor(Math.random() * n); };
  function log(m) { GSMJ.journal.push(m); if (GSMJ.onLog) GSMJ.onLog(m); }
  function save() { try { localStorage.setItem('gsmj', JSON.stringify({ tags: GSMJ.tags, rules: GSMJ.rules, fired: GSMJ.fired })); } catch (e) {} }
  function load() { try { var s = JSON.parse(localStorage.getItem('gsmj')); if (s) { GSMJ.tags = s.tags || []; GSMJ.rules = s.rules || []; GSMJ.fired = s.fired || {}; } } catch (e) {} }

  GSMJ.register = function (gm) { GSMJ.games[gm.id] = gm; };
  GSMJ.has = function (t) { return GSMJ.tags.indexOf(t) >= 0; };
  GSMJ.addTag = function (t) { if (t && !GSMJ.has(t)) { GSMJ.tags.push(t); log('tag + ' + t); save(); GSMJ.check(); } };
  GSMJ.removeTag = function (t) { var i = GSMJ.tags.indexOf(t); if (i >= 0) { GSMJ.tags.splice(i, 1); log('tag - ' + t); save(); GSMJ.check(); } };
  GSMJ.addRule = function (r) { GSMJ.rules.push(r); save(); GSMJ.check(); };
  GSMJ.setRules = function (a) { GSMJ.rules = a; save(); GSMJ.check(); };
  GSMJ.reset = function () { GSMJ.tags = []; GSMJ.fired = {}; save(); };

  /* Une règle est satisfaite quand tous les tags 'si' sont présents et aucun tag 'sinon' ne l'est. */
  GSMJ.ruleOk = function (r) {
    return (r.si || []).every(GSMJ.has) && !(r.sinon || []).some(GSMJ.has);
  };
  /* Évalue les règles ; les jeux déclenchés sont mis en file, le MJ ou le joueur les lance. */
  GSMJ.check = function () {
    GSMJ.rules.forEach(function (r) {
      if (!GSMJ.games[r.jeu]) return;
      if (!GSMJ.ruleOk(r)) return;
      var key = r.id || JSON.stringify(r);
      if (r.uneFois !== false && GSMJ.fired[key]) return;
      if (GSMJ.queue.some(function (q) { return q.key === key; })) return;
      GSMJ.queue.push({ key: key, rule: r });
      log('déclenché : ' + r.jeu + (r.id ? ' (' + r.id + ')' : ''));
    });
    if (GSMJ.onQueue) GSMJ.onQueue(GSMJ.queue);
  };
  GSMJ.next = function (host) {
    var q = GSMJ.queue.shift(); if (!q) return Promise.resolve(null);
    GSMJ.fired[q.key] = 1; save();
    return GSMJ.launch(q.rule.jeu, q.rule.params || {}, host, q.rule);
  };
  /* Lancement (manuel par le MJ ou issu d'une règle). Retourne une promesse du résultat. */
  GSMJ.launch = function (id, params, host, rule) {
    var gm = GSMJ.games[id];
    if (!gm) return Promise.reject(new Error('jeu inconnu : ' + id));
    var own = !host; if (own) { host = $('div', 'gsmj-modal'); document.body.appendChild(host); }
    host.innerHTML = '';
    var box = $('div', 'gsmj-box', '<div class="gsmj-h">' + gm.nom + ' <small>' + gm.famille + '</small></div>');
    var body = $('div', 'gsmj-body'); box.appendChild(body); host.appendChild(box);
    log('lancé : ' + id);
    return new Promise(function (res) {
      var done = false;
      function finish(r) {
        if (done) return; done = true;
        r = r || {}; r.jeu = id; r.donne = (r.donne || []).concat(rule && rule.donne || []);
        var again = $('button', 'gsmj-b', 'Fermer');
        body.appendChild($('div', 'gsmj-res', (r.ok ? 'Réussi' : 'Raté') + ' · score ' + (r.score || 0) + ' · palier ' + (r.palier || 0)));
        again.onclick = function () { if (own) host.remove(); else host.innerHTML = ''; };
        body.appendChild(again);
        (rule && rule.retire || []).forEach(function (t) { var i = GSMJ.tags.indexOf(t); if (i >= 0) GSMJ.tags.splice(i, 1); });
        if (r.ok !== false) r.donne.forEach(function (t) { if (!GSMJ.has(t)) GSMJ.tags.push(t); });
        log('fin ' + id + ' : ' + (r.ok ? 'ok' : 'raté') + ' score ' + (r.score || 0) + ' palier ' + (r.palier || 0));
        save(); res(r); GSMJ.check();
      }
      GSMJ.lastFinish = finish;
      try { gm.run(body, params || {}, finish); } catch (e) { body.innerHTML = 'Erreur : ' + e.message; res({ ok: false, jeu: id, erreur: e.message }); }
    });
  };
  GSMJ.log = log; GSMJ.load = load; GSMJ.helpers = { $: $, R: R };

  /* ---------- 1. ALIGNEMENT (match-3), famille Crafts Match3 : match4 = qualité, match5 = +1 effet, match6 = +1 élément ---------- */
  function m3find(grid, n) {
    var hit = {}, best = 0, y, x, k, run, v;
    function scan(len, get) { run = 1; for (k = 1; k <= len; k++) { if (k < len && get(k) === get(k - 1) && get(k) != null) run++; else { if (run >= 3) { best = Math.max(best, run); for (var j = k - run; j < k; j++) hit[get(j, 1)] = 1; } run = 1; } } }
    for (y = 0; y < n; y++) (function (yy) { scan(n, function (i, p) { return p ? yy * n + i : grid[yy * n + i]; }); })(y);
    for (x = 0; x < n; x++) (function (xx) { scan(n, function (i, p) { return p ? i * n + xx : grid[i * n + xx]; }); })(x);
    return { cells: Object.keys(hit).map(Number), best: best };
  }
  GSMJ.helpers.m3find = m3find;
  GSMJ.register({ id: 'match3', nom: 'Alignement', famille: 'match-3 (récolte ou craft)', ref: 'principe Crafts Match3 / rembound Match-3 HTML5',
    run: function (host, p, finish) {
      var N = 6, G = ['🔥', '💧', '🌿', '⛏️', '✨', '🪵'], moves = p.coups || 15, goal = p.objectif || 300, score = 0, bestRun = 0, sel = -1, grid = [], busy = false;
      for (var i = 0; i < N * N; i++) grid.push(R(G.length));
      var info = $('div', 'gsmj-info'), board = $('div', 'gsmj-grid'); board.style.gridTemplateColumns = 'repeat(' + N + ',1fr)';
      host.appendChild(info); host.appendChild(board);
      function draw() { info.textContent = 'Coups ' + moves + ' · score ' + score + '/' + goal + (p.mode === 'craft' ? ' · aligne 4, 5, 6 pour monter de palier' : ''); board.innerHTML = '';
        grid.forEach(function (v, i) { var c = $('button', 'gsmj-c' + (i === sel ? ' on' : ''), v == null ? '' : G[v]); c.onclick = function () { tap(i); }; board.appendChild(c); }); }
      function resolve() { var f = m3find(grid, N); if (!f.cells.length) { busy = false; draw(); end(); return; }
        bestRun = Math.max(bestRun, f.best); score += f.cells.length * 10 + (f.best - 3) * 20; f.cells.forEach(function (c) { grid[c] = null; });
        for (var x = 0; x < N; x++) { var col = []; for (var y = N - 1; y >= 0; y--) if (grid[y * N + x] != null) col.push(grid[y * N + x]); for (y = N - 1; y >= 0; y--) grid[y * N + x] = col.length ? col.shift() : R(G.length); }
        draw(); setTimeout(resolve, 250); }
      function tap(i) { if (busy) return; if (sel < 0) { sel = i; draw(); return; }
        var a = sel, b = i; sel = -1; var d = Math.abs(a - b); if (!(d === 1 && Math.floor(a / N) === Math.floor(b / N)) && d !== N) { draw(); return; }
        var t = grid[a]; grid[a] = grid[b]; grid[b] = t;
        if (!m3find(grid, N).cells.length) { t = grid[a]; grid[a] = grid[b]; grid[b] = t; draw(); return; }
        moves--; busy = true; draw(); setTimeout(resolve, 200); }
      var ended = false;
      function end() { if (ended) return; if (score >= goal || moves <= 0) { ended = true; finish({ ok: score >= goal, score: score, palier: Math.min(3, Math.max(0, bestRun - 3)), detail: { plusLongAlignement: bestRun } }); } }
      GSMJ._m3 = { grid: function () { return grid; }, score: function () { return score; } };
      draw();
    } });

  /* ---------- 2. FUSION (2048) ---------- */
  GSMJ.register({ id: 'fusion', nom: 'Fusion', famille: 'fusion (2048)', ref: 'principe 2048 (gabrielecirulli, MIT)',
    run: function (host, p, finish) {
      var N = 4, goal = p.objectif || 128, b = [], score = 0, over = false, i;
      for (i = 0; i < 16; i++) b.push(0);
      function add() { var e = []; b.forEach(function (v, k) { if (!v) e.push(k); }); if (e.length) b[e[R(e.length)]] = Math.random() < .9 ? 2 : 4; }
      function line(a) { var t = a.filter(Boolean), o = []; for (var k = 0; k < t.length; k++) { if (t[k] === t[k + 1]) { o.push(t[k] * 2); score += t[k] * 2; k++; } else o.push(t[k]); } while (o.length < N) o.push(0); return o; }
      function mv(d) { if (over) return; var before = b.join(), x, y, l;
        for (x = 0; x < N; x++) { l = []; for (y = 0; y < N; y++) l.push(d === 0 ? b[y * N + x] : d === 1 ? b[(N - 1 - y) * N + x] : d === 2 ? b[x * N + y] : b[x * N + N - 1 - y]); l = line(l);
          for (y = 0; y < N; y++) { if (d === 0) b[y * N + x] = l[y]; else if (d === 1) b[(N - 1 - y) * N + x] = l[y]; else if (d === 2) b[x * N + y] = l[y]; else b[x * N + N - 1 - y] = l[y]; } }
        if (b.join() !== before) add(); draw();
        var mx = Math.max.apply(null, b); if (mx >= goal) { over = true; finish({ ok: true, score: score, palier: mx >= goal * 2 ? 2 : 1, detail: { max: mx } }); }
        else if (!canMove()) { over = true; finish({ ok: false, score: score, palier: 0, detail: { max: mx } }); } }
      function canMove() { for (var k = 0; k < 16; k++) { if (!b[k]) return true; if (k % N < N - 1 && b[k] === b[k + 1]) return true; if (k < 12 && b[k] === b[k + N]) return true; } return false; }
      var info = $('div', 'gsmj-info'), board = $('div', 'gsmj-grid'), pad = $('div', 'gsmj-pad'); board.style.gridTemplateColumns = 'repeat(4,1fr)';
      [['⬆', 0], ['⬅', 2], ['⬇', 1], ['➡', 3]].forEach(function (a) { var bt = $('button', 'gsmj-b', a[0]); bt.onclick = function () { mv(a[1]); }; pad.appendChild(bt); });
      host.appendChild(info); host.appendChild(board); host.appendChild(pad);
      var sx, sy; board.ontouchstart = function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; };
      board.ontouchend = function (e) { var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy; if (Math.max(Math.abs(dx), Math.abs(dy)) < 20) return; mv(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 3 : 2) : (dy > 0 ? 1 : 0)); };
      function draw() { info.textContent = 'Objectif ' + goal + ' · score ' + score; board.innerHTML = ''; b.forEach(function (v) { board.appendChild($('div', 'gsmj-c', v || '')); }); }
      GSMJ._fusion = { board: function () { return b; }, set: function (a) { b = a; draw(); mv(2); } };
      add(); add(); draw();
    } });

  /* ---------- 3. MÉMOIRE (paires) ---------- */
  GSMJ.register({ id: 'memoire', nom: 'Mémoire', famille: 'paires, cartes', ref: 'jeu de paires classique',
    run: function (host, p, finish) {
      var E = ['🗡️', '🛡️', '🪄', '🏹', '🧪', '📜', '👑', '🐸'], n = p.paires || 6, d = [], op = [], found = 0, moves = 0, lock = false, i;
      E.slice(0, n).forEach(function (e) { d.push(e, e); }); d.sort(function () { return Math.random() - .5; });
      var info = $('div', 'gsmj-info'), board = $('div', 'gsmj-grid'); board.style.gridTemplateColumns = 'repeat(4,1fr)'; host.appendChild(info); host.appendChild(board);
      var up = d.map(function () { return false; }), gone = d.map(function () { return false; });
      function draw() { info.textContent = 'Coups ' + moves; board.innerHTML = ''; d.forEach(function (v, k) { var c = $('button', 'gsmj-c' + (gone[k] ? ' ok' : ''), up[k] || gone[k] ? v : '❔'); c.onclick = function () { flip(k); }; board.appendChild(c); }); }
      function flip(k) { if (lock || up[k] || gone[k]) return; up[k] = true; op.push(k); if (op.length === 2) { moves++; lock = true; var a = op[0], b = op[1]; op = [];
          setTimeout(function () { if (d[a] === d[b]) { gone[a] = gone[b] = true; found++; } up[a] = up[b] = false; lock = false; draw(); if (found === n) finish({ ok: true, score: Math.max(0, 100 - (moves - n) * 8), palier: moves <= n + 2 ? 3 : moves <= n * 2 ? 2 : 1, detail: { coups: moves } }); }, 500); } draw(); }
      draw();
    } });

  /* ---------- 4. ALCHIMIE (Doodle God / Little Alchemy) : recherche, découverte ---------- */
  var RECETTES = { 'Feu+Eau': 'Vapeur', 'Feu+Terre': 'Lave', 'Eau+Terre': 'Boue', 'Air+Eau': 'Nuage', 'Air+Feu': 'Fumée', 'Air+Terre': 'Poussière', 'Boue+Feu': 'Brique', 'Lave+Eau': 'Pierre', 'Nuage+Eau': 'Pluie', 'Pierre+Feu': 'Métal', 'Métal+Feu': 'Acier', 'Boue+Air': 'Marais' };
  GSMJ.register({ id: 'alchimie', nom: 'Alchimie', famille: 'combinaison d\'éléments (recherche)', ref: 'principe Doodle God / Little Alchemy',
    run: function (host, p, finish) {
      var rec = p.recettes || RECETTES, goal = p.objectif || 'Acier', have = (p.base || ['Feu', 'Eau', 'Terre', 'Air']).slice(), sel = [], done = false;
      var info = $('div', 'gsmj-info'), box = $('div', 'gsmj-list'); host.appendChild(info); host.appendChild(box);
      function key(a, b) { var k1 = a + '+' + b, k2 = b + '+' + a; return rec[k1] ? k1 : rec[k2] ? k2 : null; }
      function draw() { info.textContent = 'Objectif : découvrir ' + goal + ' · découverts ' + (have.length); box.innerHTML = '';
        have.forEach(function (e) { var c = $('button', 'gsmj-b' + (sel.indexOf(e) >= 0 ? ' on' : ''), e); c.onclick = function () { pick(e); }; box.appendChild(c); }); }
      function pick(e) { if (done) return; sel.push(e); if (sel.length === 2) { var k = key(sel[0], sel[1]); if (k && have.indexOf(rec[k]) < 0) { have.push(rec[k]); GSMJ.log('découvert : ' + rec[k]); }
          sel = []; draw(); if (have.indexOf(goal) >= 0) { done = true; finish({ ok: true, score: have.length * 10, palier: have.length > 10 ? 2 : 1, donne: have.filter(function (x) { return (p.base || ['Feu', 'Eau', 'Terre', 'Air']).indexOf(x) < 0; }).map(function (x) { return 'decouverte:' + x; }) }); } } else draw(); }
      GSMJ._alch = { pick: pick, have: function () { return have; } };
      draw();
    } });

  /* ---------- 5. TIMING (pêche, cuisson, crochetage, forge) ---------- */
  GSMJ.register({ id: 'timing', nom: 'Timing', famille: 'pêche, cuisson, crochetage, forge', ref: 'principe jauge à curseur (pêche Zelda/Skyrim crochetage)',
    run: function (host, p, finish) {
      var rounds = p.manches || 3, zone = p.zone || 28, hit = 0, r = 0, pos = 0, dir = 1, z0 = 0, t;
      var info = $('div', 'gsmj-info'), bar = $('div', 'gsmj-bar'), zn = $('div', 'gsmj-zone'), cur = $('div', 'gsmj-cur'), bt = $('button', 'gsmj-b', 'Maintenant !');
      bar.appendChild(zn); bar.appendChild(cur); host.appendChild(info); host.appendChild(bar); host.appendChild(bt);
      function nr() { z0 = 5 + R(90 - zone); zn.style.left = z0 + '%'; zn.style.width = zone + '%'; info.textContent = 'Manche ' + (r + 1) + '/' + rounds + ' · réussies ' + hit; }
      function step() { pos += dir * 2.2; if (pos > 98 || pos < 0) dir = -dir; cur.style.left = pos + '%'; }
      t = setInterval(step, 16);
      bt.onclick = function () { if (pos >= z0 && pos <= z0 + zone) hit++; r++; zone = Math.max(10, zone - 4); if (r >= rounds) { clearInterval(t); finish({ ok: hit >= Math.ceil(rounds / 2), score: hit * 30, palier: hit === rounds ? 3 : hit >= rounds - 1 ? 2 : hit ? 1 : 0 }); } else nr(); };
      GSMJ._timing = { force: function () { pos = z0 + 1; bt.onclick(); } };
      nr();
    } });

  /* ---------- 6. SÉQUENCE (Simon) ---------- */
  GSMJ.register({ id: 'sequence', nom: 'Séquence', famille: 'Simon, rythme', ref: 'Simon classique',
    run: function (host, p, finish) {
      var C = ['🔴', '🟢', '🔵', '🟡'], len = p.longueur || 5, seq = [], inp = [], show = true, i;
      for (i = 0; i < len; i++) seq.push(R(4));
      var info = $('div', 'gsmj-info', 'Regarde puis répète'), pad = $('div', 'gsmj-grid'), btns = []; pad.style.gridTemplateColumns = 'repeat(2,1fr)'; host.appendChild(info); host.appendChild(pad);
      C.forEach(function (c, k) { var b = $('button', 'gsmj-c', c); b.onclick = function () { press(k); }; btns.push(b); pad.appendChild(b); });
      function flash(k) { btns[k].classList.add('on'); setTimeout(function () { btns[k].classList.remove('on'); }, 300); }
      function play(n) { show = true; info.textContent = 'Regarde'; var s = 0; var t = setInterval(function () { if (s >= n) { clearInterval(t); show = false; info.textContent = 'À toi'; inp = []; return; } flash(seq[s++]); }, 550); }
      var lvl = 1;
      function press(k) { if (show) return; flash(k); inp.push(k); var j = inp.length - 1; if (inp[j] !== seq[j]) { return finish({ ok: false, score: (lvl - 1) * 10, palier: 0 }); }
        if (inp.length === lvl) { if (lvl === len) return finish({ ok: true, score: len * 20, palier: len >= 7 ? 3 : len >= 5 ? 2 : 1 }); lvl++; setTimeout(function () { play(lvl); }, 600); } }
      GSMJ._seq = { seq: function () { return seq; }, press: press };
      play(lvl);
    } });

  /* ---------- 7. DÉMINEUR (pièges, fouille) ---------- */
  GSMJ.register({ id: 'pieges', nom: 'Pièges', famille: 'démineur, déduction', ref: 'démineur classique',
    run: function (host, p, finish) {
      var N = 7, M = p.pieges || 7, mine = [], open = [], flag = [], first = true, over = false, flagMode = false, i;
      for (i = 0; i < N * N; i++) { mine.push(false); open.push(false); flag.push(false); }
      var info = $('div', 'gsmj-info'), board = $('div', 'gsmj-grid'), tg = $('button', 'gsmj-b', '⛏️ Fouiller'); board.style.gridTemplateColumns = 'repeat(' + N + ',1fr)';
      host.appendChild(info); host.appendChild(board); host.appendChild(tg);
      tg.onclick = function () { flagMode = !flagMode; tg.textContent = flagMode ? '🚩 Marquer' : '⛏️ Fouiller'; };
      function nb(k) { var o = [], x = k % N, y = Math.floor(k / N); for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) { var xx = x + dx, yy = y + dy; if ((dx || dy) && xx >= 0 && yy >= 0 && xx < N && yy < N) o.push(yy * N + xx); } return o; }
      function cnt(k) { return nb(k).filter(function (q) { return mine[q]; }).length; }
      function flood(k) { if (open[k] || flag[k]) return; open[k] = true; if (!cnt(k)) nb(k).forEach(flood); }
      function draw() { info.textContent = 'Pièges ' + M; board.innerHTML = ''; open.forEach(function (o, k) { var t = o ? (mine[k] ? '💥' : (cnt(k) || '')) : (flag[k] ? '🚩' : ''); var c = $('button', 'gsmj-c' + (o ? ' ok' : ''), t); c.onclick = function () { tap(k); }; board.appendChild(c); }); }
      function tap(k) { if (over) return; if (flagMode) { if (!open[k]) flag[k] = !flag[k]; draw(); return; } if (flag[k]) return;
        if (first) { first = false; var placed = 0; while (placed < M) { var q = R(N * N); if (q !== k && nb(k).indexOf(q) < 0 && !mine[q]) { mine[q] = true; placed++; } } }
        if (mine[k]) { over = true; open[k] = true; draw(); return finish({ ok: false, score: 0, palier: 0 }); }
        flood(k); draw(); var safe = open.filter(function (o, q) { return !o && !mine[q]; }).length; if (!safe) { over = true; finish({ ok: true, score: 100, palier: 2 }); } }
      GSMJ._pieges = { mine: function () { return mine; }, tap: tap };
      draw();
    } });

  /* ---------- 8. COMBAT AUTO (La Brute) : résolution PvE / PvP ---------- */
  GSMJ.register({ id: 'brute', nom: 'Brute', famille: 'combat automatique', ref: 'principe La Brute (Motion Twin)',
    run: function (host, p, finish) {
      var A = p.a || { nom: 'Héros', pv: 30, att: 6, def: 2, vit: 3 }, B = p.b || { nom: 'Rival', pv: 28, att: 6, def: 2, vit: 2 };
      var a = { n: A.nom, pv: A.pv, m: A.pv, at: A.att, df: A.def, v: A.vit }, b = { n: B.nom, pv: B.pv, m: B.pv, at: B.att, df: B.def, v: B.vit };
      var log = $('div', 'gsmj-log'), info = $('div', 'gsmj-info', A.nom + ' contre ' + B.nom); host.appendChild(info); host.appendChild(log);
      var t = 0, who = a.v >= b.v ? 0 : 1, rng = p.graine != null ? mulberry(p.graine) : Math.random;
      function mulberry(s) { return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }
      var iv = setInterval(function () { var at = who ? b : a, df = who ? a : b, crit = rng() < .15, esq = rng() < .1 + df.v * .02;
        var d = esq ? 0 : Math.max(1, at.at + Math.floor(rng() * 4) - df.df) * (crit ? 2 : 1); df.pv -= d;
        log.insertBefore($('div', '', at.n + (esq ? ' rate' : ' frappe') + (crit ? ' (critique)' : '') + ' : ' + d + ' | ' + a.n + ' ' + Math.max(0, a.pv) + ' / ' + b.n + ' ' + Math.max(0, b.pv)), log.firstChild);
        who = 1 - who; t++; if (a.pv <= 0 || b.pv <= 0 || t > 80) { clearInterval(iv); var win = b.pv <= 0 || (a.pv > b.pv && t > 80); finish({ ok: win, score: Math.max(0, a.pv) * 3, palier: win ? (a.pv > a.m / 2 ? 2 : 1) : 0, detail: { gagnant: win ? a.n : b.n, tours: t } }); } }, p.vitesse || 120);
    } });

  /* ---------- 9. CLICKER / RÉCOLTE (idle) ---------- */
  GSMJ.register({ id: 'recolte', nom: 'Récolte', famille: 'clicker, idle, ferme', ref: 'principe clicker',
    run: function (host, p, finish) {
      var goal = p.objectif || 40, sec = p.secondes || 15, n = 0, left = sec;
      var info = $('div', 'gsmj-info'), bt = $('button', 'gsmj-c big', p.icone || '⛏️'); host.appendChild(info); host.appendChild(bt);
      function d() { info.textContent = 'Temps ' + left + ' s · ' + n + '/' + goal; } d();
      bt.onclick = function () { n++; d(); if (n >= goal) { clearInterval(t); finish({ ok: true, score: n * 5, palier: left > sec / 2 ? 2 : 1 }); } };
      var t = setInterval(function () { left--; d(); if (left <= 0) { clearInterval(t); finish({ ok: n >= goal, score: n * 5, palier: 0 }); } }, 1000);
      GSMJ._rec = { click: bt.onclick };
    } });

  /* ---------- 10. ROGUELIKE (quête personnelle de PNJ, base des DLC) : rot.js ---------- */
  GSMJ.register({ id: 'rogue', nom: 'Quête personnelle', famille: 'roguelike (rot.js)', ref: 'rot.js (BSD-3), principe roguelike classique',
    run: function (host, p, finish) {
      if (typeof ROT === 'undefined') { host.textContent = 'rot.js manquant (assets/vendor/rot.min.js).'; return; }
      var W = 31, H = 17, map = {}, floor = [], hp = p.pv || 20, atk = p.att || 4, depth = 1, maxDepth = p.etages || 3, mobs = [], items = {}, px, py, over = false, txt = $('div', 'gsmj-info'), cv = $('pre', 'gsmj-rogue'), lg = $('div', 'gsmj-log');
      var relics = p.reliques || ['relique'], got = 0, ennemis = p.ennemis || [{ n: 'gobelin', c: 'g', pv: 6, at: 2 }, { n: 'rat', c: 'r', pv: 3, at: 1 }];
      var emprise = 0, conflits = 0, captifs = 0, lameLeft = 0, forcedNow = false, kills = 0, dens = p.densite || 1, nPotions = p.potions || 1;
      host.appendChild(txt); host.appendChild(cv); host.appendChild(lg);
      var pad = $('div', 'gsmj-pad'); [['⬆', 0, -1], ['⬅', -1, 0], ['⬇', 0, 1], ['➡', 1, 0]].forEach(function (a) { var b = $('button', 'gsmj-b', a[0]); b.onclick = function () { go(a[1], a[2]); }; pad.appendChild(b); }); host.appendChild(pad);
      function say(m) { lg.insertBefore($('div', '', m), lg.firstChild); }
      function build() { map = {}; floor = []; mobs = []; items = {}; var dg = new ROT.Map.Digger(W, H); dg.create(function (x, y, v) { if (!v) { map[x + ',' + y] = '.'; floor.push([x, y]); } });
        var rooms = dg.getRooms(), c = rooms[0].getCenter(); px = c[0]; py = c[1]; var last = rooms[rooms.length - 1].getCenter();
        if (depth < maxDepth) map[last[0] + ',' + last[1]] = '>'; else { items[last[0] + ',' + last[1]] = relics[got % relics.length]; }
        var pool = (p.ennemisParEtage && p.ennemisParEtage[depth - 1]) || ennemis; lameLeft = p.lame ? (p.lameParEtage || 1) : 0;
        for (var i = 0; i < Math.round((3 + depth * 2) * dens); i++) { var f = floor[R(floor.length)]; if (f[0] === px && f[1] === py) continue; var e = pool[R(pool.length)]; mobs.push({ n: e.n, c: e.c, pv: e.pv + (p.ennemisParEtage ? 0 : depth), at: e.at, geant: !!e.geant, vu: false, x: f[0], y: f[1] }); }
        for (var pi = 0; pi < nPotions; pi++) { var f2 = floor[R(floor.length)]; items[f2[0] + ',' + f2[1]] = 'potion'; }
        if (p.etageNoms && p.etageNoms[depth - 1]) say(p.etageNoms[depth - 1]); draw(); }
      function draw() { txt.textContent = (p.pnj ? p.pnj + ' · ' : '') + 'étage ' + depth + '/' + maxDepth + ' · PV ' + hp + (p.lame ? ' · Lame ' + lameLeft + ' · emprise ' + emprise : '') + ' · ' + (p.quete || 'trouve la relique');
        var s = ''; for (var y = 0; y < H; y++) { for (var x = 0; x < W; x++) { var k = x + ',' + y, ch = ' '; if (map[k]) ch = map[k]; if (items[k]) ch = items[k] === 'potion' ? '!' : '*'; mobs.forEach(function (m) { if (m.x === x && m.y === y) ch = m.c; }); if (x === px && y === py) ch = '@'; s += ch; } s += '\n'; } cv.textContent = s; }
      function end(ok) { if (over) return; over = true; finish({ ok: ok, score: depth * 50 + hp * 2, palier: ok ? (hp > 10 ? 3 : 2) : 0, donne: (ok ? (p.donneFin || []) : []).concat(ok && p.lame && emprise >= (p.empriseSeuil || 3) && p.tagEmprise ? [p.tagEmprise] : [], ok && p.lame && conflits === 0 && p.tagMaitrise ? [p.tagMaitrise] : [], ok && p.lame && conflits > 0 && p.tagAssume ? [p.tagAssume] : []), detail: { emprise: emprise, conflits: conflits, captifs: captifs, kills: kills } }); }
      function go(dx, dy) { if (over) return; var nx = px + dx, ny = py + dy, k = nx + ',' + ny; if (!map[k]) return;
        var m = mobs.filter(function (q) { return q.x === nx && q.y === ny; })[0];
        if (m) { m.pv -= atk + R(3); say('Tu frappes le ' + m.n); if (m.pv <= 0) { mobs.splice(mobs.indexOf(m), 1); kills++; say(m.n + ' vaincu'); } } else { px = nx; py = ny;
          if (items[k] === 'potion') { hp += 6; delete items[k]; say('Potion : +6 PV'); } else if (items[k]) { var found = items[k]; delete items[k]; got++; say('Tu trouves : ' + found); return end(true); }
          if (map[k] === '>') { depth++; say('Tu descends'); return build(); } }
        mobs.forEach(function (q) { var d = Math.abs(q.x - px) + Math.abs(q.y - py); if (d === 1) { hp -= q.at; say(q.n + ' te mord : -' + q.at); } else if (d < 7) { var sx = Math.sign(px - q.x), sy = Math.sign(py - q.y), t1 = (q.x + sx) + ',' + q.y, t2 = q.x + ',' + (q.y + sy); if (map[t1] && !(q.x + sx === px && q.y === py)) q.x += sx; else if (map[t2] && !(q.x === px && q.y + sy === py)) q.y += sy; } });
        captifCheck(); draw(); if (hp <= 0) { say('Tu tombes.'); end(false); } }
      /* Défaut Captif (fiche Skipp) : à la vue d'un géant, la Lame prend le contrôle le temps d'une action, sans punition. */
      function captifCheck() { if (!p.captif || forcedNow || over) return;
        var g1 = mobs.filter(function (q) { return q.geant && !q.vu && Math.abs(q.x - px) + Math.abs(q.y - py) <= 4; })[0]; if (!g1) return;
        g1.vu = true; captifs++; say('Captif : ' + g1.n + ' en vue, la Lame prend le contrôle.'); forcedAction(g1); }
      function forcedAction(target) { forcedNow = true;
        var adj = mobs.filter(function (q) { return Math.abs(q.x - px) + Math.abs(q.y - py) === 1; })[0];
        if (adj) go(adj.x - px, adj.y - py); else if (target) go(Math.sign(target.x - px), 0) , (Math.sign(target.x - px) === 0 || !map[(px + Math.sign(target.x - px)) + ',' + py]) && go(0, Math.sign(target.y - py));
        forcedNow = false; }
      /* La Lame de Lang'pendu (Joker) : carte tirée, un 2 Maudit donne la main à la Lame ; sinon fureur et drain. */
      function lame() { if (over || !p.lame) return; if (lameLeft <= 0) { say('La Lame est rassasiée pour cet étage.'); return; }
        lameLeft--; var rk = 1 + R(13), names = { 1: 'As', 11: 'Valet', 12: 'Dame', 13: 'Roi' }; say('Carte tirée : ' + (names[rk] || rk));
        if (rk === 2) { conflits++; emprise++; say('2 Maudit : conflit d\'ego, la Lame prend le dessus une action.'); forcedAction(mobs.sort(function (a, b) { return Math.abs(a.x - px) + Math.abs(a.y - py) - Math.abs(b.x - px) - Math.abs(b.y - py); })[0]); draw(); return; }
        var adj = mobs.filter(function (q) { return Math.abs(q.x - px) + Math.abs(q.y - py) <= 1; }), dmg = 0;
        adj.forEach(function (q) { var d = atk * 2 + R(3) + (rk >= 11 ? 2 : 0); q.pv -= d; dmg += d; if (q.pv <= 0) { mobs.splice(mobs.indexOf(q), 1); kills++; say(q.n + ' vaincu par la Lame'); } });
        var heal = Math.floor(dmg / 2); hp += heal; emprise++; say('Fureur de la Lame : ' + dmg + ' dégâts, drain +' + heal + ' PV, emprise ' + emprise);
        mobs.forEach(function (q) { if (Math.abs(q.x - px) + Math.abs(q.y - py) === 1) { hp -= q.at; say(q.n + ' riposte : -' + q.at); } });
        draw(); if (hp <= 0) { say('Tu tombes.'); end(false); } }
      if (p.lame) { var lb = $('button', 'gsmj-b', 'Lame (L)'); lb.onclick = lame; pad.appendChild(lb); }
      GSMJ._rogue = { lame: lame, flags: function () { return { emprise: emprise, conflits: conflits, captifs: captifs, lameLeft: lameLeft, kills: kills }; }, mobs: function () { return mobs; }, setHp: function (v) { hp = v; draw(); }, go: go, pos: function () { return [px, py]; }, state: function () { return { hp: hp, depth: depth, mobs: mobs.length }; }, map: function () { return map; } };
      document.addEventListener('keydown', function kd(e) { if (over) { document.removeEventListener('keydown', kd); return; } if (e.key === 'l' || e.key === 'L') { lame(); return; } var d = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] }[e.key]; if (d) { e.preventDefault(); go(d[0], d[1]); } });
      build();
    } });

  /* ---------- Style commun ---------- */
  var st = document.createElement('style');
  st.textContent = '.gsmj-modal{position:fixed;inset:0;background:rgba(0,0,0,.8);display:flex;align-items:center;justify-content:center;z-index:99}.gsmj-box{background:#18181c;color:#f1f2f6;border:1px solid #2f3542;border-radius:10px;padding:12px;width:min(92vw,420px);max-height:92vh;overflow:auto;font-family:system-ui,sans-serif}.gsmj-h{color:#e2b041;font-weight:700;margin-bottom:6px}.gsmj-h small{color:#a4b0be;font-weight:400}.gsmj-info{margin:6px 0;font-size:.9rem}.gsmj-grid{display:grid;gap:4px}.gsmj-c{background:#2f3542;color:#fff;border:2px solid #2f3542;border-radius:6px;min-height:42px;font-size:1.3rem;cursor:pointer}.gsmj-c.on{border-color:#e2b041}.gsmj-c.ok{background:#1e5b3a}.gsmj-c.big{width:100%;min-height:120px;font-size:3rem}.gsmj-b{background:#2f3542;color:#fff;border:2px solid #2f3542;border-radius:6px;padding:8px 12px;margin:3px;cursor:pointer;font-weight:700}.gsmj-b.on{border-color:#e2b041}.gsmj-pad{display:flex;justify-content:center;gap:4px;margin-top:6px}.gsmj-list{display:flex;flex-wrap:wrap}.gsmj-bar{position:relative;height:26px;background:#2f3542;border-radius:6px;margin:10px 0}.gsmj-zone{position:absolute;top:0;bottom:0;background:#1e5b3a}.gsmj-cur{position:absolute;top:-3px;width:6px;height:32px;background:#e2b041}.gsmj-log{max-height:110px;overflow:auto;font-family:monospace;font-size:.78rem;color:#7bed9f}.gsmj-res{margin-top:8px;color:#e2b041;font-weight:700}.gsmj-rogue{font:16px/16px monospace;background:#000;color:#7bed9f;padding:6px;margin:6px 0;overflow:auto}';
  document.head.appendChild(st);
  load();
})(window);
