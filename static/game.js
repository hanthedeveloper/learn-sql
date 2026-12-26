// SQL Quest front-end. Confetti rule: 'game' = only when EVERY task of EVERY level is done, 'level' = after each level.
const CONFETTI_SCOPE = 'game';
let L = [], P = {}, cur = null, lv = 0, lastSchema = null;
const $ = s => document.querySelector(s);
const mk = (t, x, c) => { const e = document.createElement(t); if (x != null) e.textContent = x; if (c) e.className = c; return e };
const J = (u, b) => fetch(u, b ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(b) } : {}).then(r => r.json());
const done = id => P[id] && P[id].done;
const all = () => L.flatMap(l => l.tasks);
const lvDone = l => L[l].tasks.every(t => done(t.id));
const SP = ["...KKKKKK...", "..KBBBBBBK..", ".KBBBBBBBBK.", ".KSSSSSSSSK.", ".KSKSSSSKSK.", ".KSSSSSSSSK.", "..KSSRRSSK..", "...KKKKKK...", "..KBBBBBBK..", ".KBBYBBYBBK.", ".KBBBBBBBBK.", "..KK....KK.."],
  PAL = { K: '#000', S: '#ffcc99', B: '#4cc9f0', R: '#ff5c7a', Y: '#ffd23f', P: '#7b2cbf', W: '#f4f0ff', O: '#9d4edd', C: '#e63946' },
  HAT = [".......KK.......", "......KPPK......", "......KPYK......", ".....KPPPPK.....", "...KPPPPPPPPK...", "...KKKKKKKKKK..."],
  BOOK = ["KKKK", "KOOK", "KOYK", "KWWK", "KKKK"],
  GIFTS = ['🕶️ glasses', '📖 book', '🧣 cape', '🧙 wizard hat'];   // one gift for each cleared level
// the hero grows with every cleared level: L1 glasses, L2 book, L3 cape, L4 wizard hat
function hero(cv, g) {
  cv.width = 16; cv.height = 16; const x = cv.getContext('2d');
  const put = (r0, c0, a) => a.forEach((r, dy) => [...r].forEach((ch, dx) => { if (ch != '.') { x.fillStyle = PAL[ch]; x.fillRect(c0 + dx, r0 + dy, 1, 1) } }));
  const dot = (px, py, ch) => put(py, px, [ch]);
  if (g[2]) for (let y = 12; y < 16; y++) { dot(2, y, 'C'); dot(13, y, 'C'); if (y > 13) { dot(1, y, 'C'); dot(14, y, 'C') } }
  put(4, 2, SP);
  if (g[0]) { [[4, 7], [5, 7], [6, 7], [4, 8], [6, 8], [4, 9], [5, 9], [6, 9], [9, 7], [10, 7], [11, 7], [9, 8], [11, 8], [9, 9], [10, 9], [11, 9], [7, 8], [8, 8]].forEach(p => dot(p[0], p[1], 'R')) }
  if (g[1]) put(11, 0, BOOK);
  if (g[3]) put(0, 0, HAT);
}
const gifts = () => L.map((_, i) => lvDone(i));
const RANK = ['ROOKIE', 'INTERN', 'TABLE BUILDER', 'QUERY HUNTER', 'JOIN MASTER', 'DATABASE KING'];

function confetti() {
  const c = ['#ffd23f', '#6dff8a', '#4cc9f0', '#ff5c7a'];
  for (let i = 0; i < 90; i++) {
    const d = mk('div', null, 'cf'); d.style.left = Math.random() * 100 + 'vw'; d.style.background = c[i % 4];
    d.style.animationDelay = Math.random() * .8 + 's'; document.body.append(d); setTimeout(() => d.remove(), 3600);
  }
}

function master() {
  const ov = mk('div', '', 'ov'), bx = mk('div', '', 'px ovb'), cv = mk('canvas', '', 'bob'); hero(cv, [true, true, true, true]); cv.style.cssText = 'width:160px;height:160px';
  const bt = mk('button', 'CLOSE', 'b'); bt.onclick = () => ov.remove(); ov.onclick = e => { if (e.target == ov) ov.remove() };
  bx.append(cv, mk('div', 'ALL LEVELS COMPLETE!', 'pf ok'), mk('div', 'SQL MASTER', 'pf mast'), mk('div', L.map(l => l.name).join(' · '), 'mut'), bt);
  ov.append(bx); document.body.append(ov); confetti();
}

function side() {
  const s = $('#side'); s.innerHTML = '';
  const a = all(), n = a.filter(t => done(t.id)).length, nx = L[lv].tasks.find(t => !done(t.id));
  const cv = mk('canvas', '', 'bob'); hero(cv, gifts());
  const hd = mk('div'); hd.style.cssText = 'display:flex;gap:10px;align-items:center';
  const inf = mk('div'); inf.append(mk('div', 'SQL QUEST', 'pf'), mk('div', n == a.length ? 'SQL MASTER' : RANK[Math.min(5, Math.floor(n / a.length * 6))], 'pf ok'), mk('div', `XP ${n * 10} · ${n}/${a.length}`, 'mut'));
  hd.append(cv, inf);
  const bar = mk('div', '', 'bar'), f = mk('div', '', 'fill'); bar.append(f); setTimeout(() => f.style.width = (n / a.length * 100) + '%', 50);
  const tabs = mk('div', '', 'lvtabs');
  L.forEach((l, i) => { const b = mk('button', (l.short || 'L' + (i + 1)) + (lvDone(i) ? ' ★' : ''), (i == lv ? 'on ' : '') + (lvDone(i) ? 'd' : '')); b.title = l.name; b.onclick = () => openLevel(i); tabs.append(b) });
  s.append(hd, bar, tabs);
  if (n == a.length) { const mb = mk('button', '🏆 SQL MASTER', 'b s'); mb.onclick = master; s.append(mb) }
  s.append(mk('div', L[lv].name.toUpperCase() + ' – ' + L[lv].tag, 'lvname'));
  L[lv].tasks.forEach(t => {
    const d = done(t.id), b = mk('button', (d ? '★ ' : nx && nx.id == t.id ? '▶ ' : t.boss ? '🎮 ' : '□ ') + t.id + ' ' + (d || t.boss ? t.title : '???'), 'tk' + (cur == t.id ? ' on' : d ? ' d' : ''));
    b.onclick = () => show(t.id); s.append(b);
  });
  const fb = mk('button', '🧪 SANDBOX', 'b g s'); fb.onclick = free; s.append(fb);
  const rb = mk('button', '↺ RESET SAVE', 'b r s'); rb.onclick = async () => { if (confirm('Delete all progress?')) { await J('/api/reset', {}); P = {}; openLevel(0) } }; s.append(rb);
}

function openLevel(i) { lv = i; const t = L[i].tasks.find(t => !done(t.id)) || L[i].tasks[0]; show(t.id) }

/* ---------- database diagram (fixed layout, not draggable) ---------- */
async function refreshDB() { lastSchema = await J('/api/schema/' + lv + (cur ? '?cur=' + cur : '')); drawDB(lastSchema) }
function drawDB(s) {
  const box = $('#dbbox'); box.innerHTML = '';
  const isDemo = cur && all().find(t => t.id == cur && t.boss);
  $('#dbtitle').textContent = isDemo ? 'DEMO DATABASE (fresh & empty at start)' : 'YOUR DATABASE';
  if (!s || !s.tables.length) { box.append(mk('div', isDemo ? 'Clean slate! Write some SQL and press Ctrl+Enter to see it appear.' : 'Empty. Write a CREATE TABLE and press Ctrl+Enter: your table appears here even before the task is finished.', 'mut')); box.style.height = 'auto'; return }
  const W = box.clientWidth, PADL = 44, PADR = 2, cw = W - PADL - PADR; let y = 0; const pos = {};
  s.tables.forEach(t => {
    const el = mk('div', '', 'tbl'); el.style.width = cw + 'px'; el.style.left = PADL + 'px'; el.style.top = y + 'px'; el.append(mk('div', t.name, 'th'));
    t.cols.forEach(c => {
      const fk = t.fks.some(f => f.frm == c.name), r = mk('div', '', 'cl'); r.dataset.col = c.name;
      r.append(mk('span', c.pk ? 'PK' : fk ? 'FK' : '', 'k' + (fk && !c.pk ? ' f' : '')), mk('span', c.name, 'n'), mk('span', (c.type || '').toLowerCase(), 't')); el.append(r);
    });
    if (t.data && t.data.length) {   // the rows, so INSERT / UPDATE / DELETE are visible
      const wrap = mk('div', '', 'dg'), g = mk('table'), hr = mk('tr'); t.cols.forEach(c => hr.append(mk('th', c.name))); g.append(hr);
      t.data.forEach(row => { const tr = mk('tr'); row.forEach(v => { const td = mk('td', v === null ? 'NULL' : v); if (v === null) td.className = 'nl'; tr.append(td) }); g.append(tr) });
      wrap.append(g); el.append(wrap);
    }
    el.append(mk('div', t.rows + ' row' + (t.rows == 1 ? '' : 's') + (t.rows > t.data.length ? ' (showing ' + t.data.length + ')' : ''), 'ft')); box.append(el);
    pos[t.name] = { el, t }; y += el.offsetHeight + 22;
  });
  const H = y; box.style.height = H + 'px';
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'); svg.setAttribute('width', W); svg.setAttribute('height', H);
  const COLS = ['#ffd23f', '#ff5c7a', '#6dff8a', '#c77dff', '#ff9f1c', '#4cc9f0', '#f72585', '#b8f400'];
  svg.innerHTML = '<defs>' + COLS.map((c, i) => `<marker id="ar${i}" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L5,2.5 L0,5 z" fill="${c}"/></marker>`).join('') + '</defs>';
  const anchor = (o, col) => { const r = o.el.querySelector(`[data-col="${col}"]`); return o.el.offsetTop + (r ? r.offsetTop + r.offsetHeight / 2 : 14) };
  const arrows = [], grp = {};
  Object.values(pos).forEach(a => a.t.fks.forEach(f => {
    const b = pos[f.table]; if (!b) return;
    const r = { a, b, f, bcol: f.to || (b.t.cols.find(c => c.pk) || b.t.cols[0]).name }; arrows.push(r); (grp[b.t.name + '.' + r.bcol] = grp[b.t.name + '.' + r.bcol] || []).push(r);
  }));
  arrows.forEach((r, i) => {          // every arrow: own colour, own bulge, own landing spot
    const col = COLS[i % COLS.length], g2 = grp[r.b.t.name + '.' + r.bcol], j2 = g2.indexOf(r);
    const ay = anchor(r.a, r.f.frm), by = anchor(r.b, r.bcol) + (j2 - (g2.length - 1) / 2) * 5, bulge = 12 + (i % 4) * 8, X = PADL;
    const p = document.createElementNS(NS, 'path'); p.setAttribute('d', `M${X - 1},${ay} C${X - bulge},${ay} ${X - bulge},${by} ${X - 5},${by}`);
    p.setAttribute('fill', 'none'); p.setAttribute('stroke', col); p.setAttribute('stroke-width', '2.5'); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('marker-end', `url(#ar${i % COLS.length})`); svg.append(p);
    const dt = document.createElementNS(NS, 'circle'); dt.setAttribute('cx', X - 1); dt.setAttribute('cy', ay); dt.setAttribute('r', 3.5); dt.setAttribute('fill', col); svg.append(dt);
    const k = r.a.el.querySelector(`[data-col="${r.f.frm}"] .k`); if (k) k.style.color = col;   // the FK label gets the arrow colour
  });
  box.append(svg);
}
window.addEventListener('resize', () => lastSchema && drawDB(lastSchema));

function table(r, d) {
  d.innerHTML = ''; if (!r.cols || !r.cols.length) return;
  const t = mk('table'), h = mk('tr'); r.cols.forEach(c => h.append(mk('th', c))); t.append(h);
  r.rows.forEach(x => { const tr = mk('tr'); x.forEach(v => tr.append(mk('td', v === null ? 'NULL' : v))); t.append(tr) }); d.append(t);
}

function show(id) {
  const li = L.findIndex(l => l.tasks.some(t => t.id == id)); lv = li; cur = id; side(); refreshDB();
  const l = L[li], t = l.tasks.find(t => t.id == id), m = $('#main'); m.innerHTML = '';
  const h2 = mk('h2', 'TASK ' + id + (done(id) || t.boss ? ' — ' + t.title : ' — ???'), 'pf'); h2.style.color = 'var(--ac)';
  const st = mk('details'); st.append(mk('summary', '🎬 LEVEL STORY'), mk('p', l.story));
  const dt = mk('details'); dt.append(mk('summary', '📖 CHEAT SHEET'), mk('p', l.note));
  const q = mk('div', '', 'box px'); q.append(mk('div', t.boss ? '🎮 FINAL DEMO' : '📜 TASK', 'pf'), mk('p', t.story));
  const ta = mk('textarea'); ta.spellcheck = false; ta.placeholder = '-- write your code here (Ctrl+Enter = run)'; ta.value = (P[id] && P[id].code) || '';
  const out = mk('div'), tb = mk('div'), hint = mk('div', '💡 ' + (t.h || 'Re-read the task, name the tables you need, and build the command piece by piece.'), 'box px'); hint.style.display = 'none';
  const run = mk('button', '▶ RUN', 'b');
  run.onclick = async () => {
    const r = await J('/api/check', { id, code: ta.value }), was = done(id), wasAll = all().every(t => done(t.id)), wasLv = lvDone(li);
    P = await J('/api/progress'); out.innerHTML = ''; const bx = mk('div', '', 'box px');
    if (r.ok) { bx.append(mk('div', '★ TASK COMPLETE! ' + (was ? '' : '+10 XP'), 'pf ok')); h2.textContent = 'TASK ' + id + ' — ' + t.title }
    else bx.append(mk('div', '✖ NOT YET — WHY?', 'pf bad'));
    r.msgs.forEach(x => bx.append(mk('div', '• ' + x, r.ok ? 'ok' : 'bad')));
    (r.warns || []).forEach(x => bx.append(mk('div', '⚠ ' + x, 'warn')));
    if (r.ok) {
      const next = L[li].tasks.find(t => !done(t.id)) || L.flatMap(l => l.tasks).find(t => !done(t.id));
      if (next) { const nb = mk('button', 'NEXT TASK ▶', 'b g'); nb.onclick = () => show(next.id); bx.append(nb) }
      if (!wasLv && lvDone(li)) bx.append(mk('div', '🏁 LEVEL ' + (li + 1) + ' CLEARED: ' + l.name + (li < GIFTS.length ? '  — NEW ITEM: ' + GIFTS[li] : ''), 'pf warn'));
      const allNow = all().every(t => done(t.id));
      if ((CONFETTI_SCOPE == 'game' && allNow && !wasAll) || (CONFETTI_SCOPE == 'level' && !wasLv && lvDone(li))) { bx.append(mk('div', '🏆 YOU FINISHED SQL QUEST!', 'pf ok')); master() }
    }
    out.append(bx);
    if (r.steps && r.steps.length) { const b2 = mk('div', '', 'box px'); b2.append(mk('div', '🔍 WHAT DOES YOUR CODE DO?', 'pf')); r.steps.forEach(x => b2.append(mk('div', x[0] + ' ' + x[1], x[0] == '✔' ? 'ok' : x[0] == '⚠' ? 'warn' : x[0] == '✖' ? 'bad' : 'mut'))); out.append(b2) }
    table(r, tb); side(); refreshDB();
  };
  const hb = mk('button', '💡 HINT', 'b g'); hb.onclick = () => hint.style.display = 'block';
  const sol = mk('pre'); sol.style.cssText = 'display:none;color:var(--ac);white-space:pre-wrap';
  const sb = mk('button', '👀 SOLUTION', 'b r'); sb.onclick = async () => { if (!confirm('Try on your own first! Show it anyway?')) return; sol.textContent = (await J('/api/solution/' + id)).sol; sol.style.display = 'block' };
  ta.onkeydown = e => { if (e.key == 'Enter' && e.ctrlKey) run.click(); if (e.key == 'Tab') { e.preventDefault(); document.execCommand('insertText', false, '  ') } };
  m.append(h2, st, dt, q, ta, run, hb, sb, hint, out, tb, sol);
}

function free() {
  cur = null; side(); refreshDB();
  const m = $('#main'); m.innerHTML = '';
  const h = mk('h2', '🧪 SANDBOX – ' + L[lv].name, 'pf'); h.style.color = 'var(--ac)';
  m.append(h, mk('p', 'A finished copy of this level\'s database, with data. Experiment freely; changes stay until you reset.', 'mut'));
  const ta = mk('textarea'); ta.value = 'SELECT * FROM sqlite_master;'; ta.spellcheck = false; const out = mk('div'), tb = mk('div');
  const go = async reset => { const r = await J('/api/free', { code: ta.value, reset, level: lv }); out.innerHTML = ''; r.msgs.forEach(x => out.append(mk('div', '• ' + x, r.ok ? 'ok' : 'bad'))); table(r, tb) };
  const b = mk('button', '▶ RUN', 'b'); b.onclick = () => go(false); const r = mk('button', '↺ RESET', 'b g'); r.onclick = () => go(true);
  ta.onkeydown = e => { if (e.key == 'Enter' && e.ctrlKey) b.click() }; m.append(ta, b, r, out, tb);
}

(async () => { L = await J('/api/levels'); P = await J('/api/progress'); const n = all().find(t => !done(t.id)) || all()[0]; show(n.id) })();
