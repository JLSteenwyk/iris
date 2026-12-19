'use strict';

// This layer is optional. It never moves or changes the marks in the export.
(() => {
  const get = (id) => document.getElementById(id);
  const trace = get('record-viewer');
  const records = JSON.parse(get('measurements').textContent);
  const species = get('species');
  const sample = get('sample');
  const panel = document.querySelector('[data-panel]');
  const details = trace.querySelector('details');
  const name = (r) => (r.s === 'Adelie' ? 'Adélie' : r.s);
  const key = (r) => name(r) + ' ' + r.id;
  const fmt = (n) => n.toFixed(1);
  const set = (id, value) => {
    get(id).textContent = value;
  };
  const groups = new Map();
  const index = new Map();
  for (const row of records) {
    if (!groups.has(row.s)) groups.set(row.s, []);
    groups.get(row.s).push(row);
    index.set(row.s + '-' + row.id, row);
  }
  for (const [s, items] of groups) {
    items.sort((a, b) => Number(a.id) - Number(b.id));
    species.add(new Option(name(items[0]), s));
  }
  let current = index.get('Gentoo-22');

  // Crosshairs use the actual SVG centers in the final PDF's aspect ratio.
  function highlight() {
    for (const old of panel.querySelectorAll('.pin')) old.remove();
    if (!details.open || !current.both) return;
    const view = panel.querySelector('.view:not([hidden])');
    const mark = view.querySelector('.enlarge');
    const img = mark.querySelector('img');
    const box = img.getBoundingClientRect();
    const outer = mark.getBoundingClientRect();
    const ratio = img.getAttribute('width') / img.getAttribute('height');
    const w = Math.min(box.width, box.height * ratio);
    const h = w / ratio;
    const coords = view.id === 'view-0' ? [current.pooled] : current.both;
    for (const [x, y] of coords) {
      const el = document.createElement('i');
      el.className = 'pin';
      el.setAttribute('aria-hidden', 'true');
      el.style.left = box.left - outer.left + (box.width - w) / 2 + x * w + 'px';
      el.style.top = box.top - outer.top + (box.height - h) / 2 + y * h + 'px';
      mark.appendChild(el);
    }
  }

  // A local frame in recorded millimetres makes near coincidences inspectable.
  function detailPlot(row) {
    const pane = get('lens');
    pane.replaceChildren();
    if (!row.both) return;
    const ns = 'http://www.w3.org/2000/svg';
    const node = (tag, attrs, text) => {
      const n = document.createElementNS(ns, tag);
      for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
      if (text !== undefined) n.textContent = text;
      return n;
    };
    const svg = node('svg', {
      viewBox: '0 0 320 200',
      role: 'img',
      'aria-label':
        'Same-species detail. Selected ' +
        key(row) +
        ' has length ' +
        fmt(row.x) +
        ' and depth ' +
        fmt(row.y) +
        ' millimetres. Markers with 2 represent two samples.',
    });
    const line = (x, y, a, b, c) =>
      svg.append(node('line', { x1: x, y1: y, x2: a, y2: b, stroke: c, 'stroke-width': 1 }));
    const text = (x, y, t, anchor = 'middle') =>
      svg.append(node('text', { x, y, 'text-anchor': anchor, fill: '#30485f', 'font-size': 11 }, t));
    text(12, 14, 'Bill depth (mm) · ' + name(row) + ' only', 'start');
    const shades = { Adelie: '#041840', Chinstrap: '#993052', Gentoo: '#BD820E' };
    const byPosition = new Map();
    const x0 = Math.round(row.x * 10),
      y0 = Math.round(row.y * 10);
    for (const item of groups.get(row.s)) {
      if (!item.both) continue;
      const dx = Math.round(item.x * 10) - x0,
        dy = Math.round(item.y * 10) - y0;
      if (Math.abs(dx) > 6 || Math.abs(dy) > 3) continue;
      const pos = dx + ',' + dy;
      if (!byPosition.has(pos)) byPosition.set(pos, { x: 174 + dx * 20, y: 87 - dy * 20, items: [] });
      byPosition.get(pos).items.push(item);
    }
    for (const k of [-3, 0, 3]) {
      const y = 87 - 20 * k;
      line(41, y, 306, y, '#c9d4de');
      text(34, y + 4, fmt((y0 + k) / 10), 'end');
    }
    for (const k of [-6, -3, 0, 3, 6]) {
      const x = 174 + 20 * k;
      line(x, 24, x, 155, '#e1e7ec');
      text(x, 171, fmt((x0 + k) / 10));
    }
    text(174, 191, 'Bill length (mm)');
    for (const { x, y, items } of byPosition.values()) {
      const active = items.includes(row);
      const mark = node('g', { 'data-sample': items[0].id });
      mark.append(
        node(
          'title',
          {},
          items.map(key).join(' and ') + ' · ' + fmt(items[0].x) + ' × ' + fmt(items[0].y) + ' mm',
        ),
      );
      if (active)
        mark.append(
          node('circle', { cx: x, cy: y, r: 9.1, stroke: '#0f2c46', 'stroke-width': 1.6, fill: '#fff' }),
        );
      mark.append(
        node('circle', {
          cx: x,
          cy: y,
          r: items.length > 1 ? 6.8 : 5.2,
          fill: shades[row.s],
          stroke: '#0f2c46',
          'stroke-width': 0.8,
        }),
      );
      if (items.length > 1)
        mark.append(
          node(
            'text',
            {
              x,
              y: y + 3.8,
              'font-size': 10.5,
              'font-weight': 'bold',
              'text-anchor': 'middle',
              fill: row.s === 'Gentoo' ? '#142c40' : '#fff',
            },
            items.length,
          ),
        );
      mark.append(node('circle', { cx: x, cy: y, r: 9.8, fill: 'transparent' }));
      mark.addEventListener('click', () => choose(items[(items.indexOf(current) + 1) % items.length]));
      svg.append(mark);
    }
    pane.append(svg);
  }

  function choose(row) {
    current = row;
    if (species.value !== row.s || !sample.options.length || sample.dataset.species !== row.s) {
      species.value = row.s;
      sample.replaceChildren();
      for (const item of groups.get(row.s)) sample.add(new Option(item.id, item.id));
      sample.dataset.species = row.s;
    }
    sample.value = row.id;
    set('sample-name', key(row) + ' · ' + row.season);
    set(
      'sample-values',
      row.both
        ? 'Length ' + fmt(row.x) + ' mm · Depth ' + fmt(row.y) + ' mm'
        : 'Bill measurements unavailable',
    );
    const note = get('sample-note');
    note.replaceChildren();
    if (row.both) {
      const others = records.filter((r) => r !== row && r.x === row.x && r.y === row.y);
      if (others.length) {
        note.append('Shares this position with ');
        for (const other of others) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.textContent = key(other);
          btn.addEventListener('click', () => {
            choose(other);
            sample.focus();
          });
          note.append(btn);
        }
        note.append('. Both records contribute to the fits.');
      } else {
        note.append('One record at these coordinates.');
      }
      if (row.s === 'Gentoo' && [22, 33, 53].includes(Number(row.id))) {
        note.append(' Record 53 is 0.1 mm shallower than 22 and 33.');
      }
      note.append(' The ring in the detail marks your selection. A 2 indicates a tie.');
    } else {
      note.append(
        'One of two records with no measured pair. It is excluded from both plots and all four fits. The table retains it.',
      );
    }
    detailPlot(row);
    highlight();
  }
  species.addEventListener('change', () => choose(groups.get(species.value)[0]));
  sample.addEventListener('change', () => choose(index.get(species.value + '-' + sample.value)));
  function advance(step) {
    const items = groups.get(current.s);
    choose(items[(items.indexOf(current) + step + items.length) % items.length]);
  }
  get('back').addEventListener('click', () => advance(-1));
  get('forward').addEventListener('click', () => advance(1));
  for (const el of trace.querySelectorAll('[data-example]'))
    el.addEventListener('click', () => choose(index.get(el.dataset.example)));
  // Defer until the comparison control has switched the active proof.
  for (const btn of panel.querySelectorAll('[data-view]')) btn.addEventListener('click', highlight);
  panel.addEventListener('keydown', () => requestAnimationFrame(highlight));
  details.addEventListener('toggle', () => {
    highlight();
    if (details.open) get('trace').scrollIntoView({ block: 'start' });
  });
  if (window.ResizeObserver) new ResizeObserver(highlight).observe(panel);
  else window.addEventListener('resize', highlight);
  trace.hidden = false;
  get('trace-link').hidden = false;
  get('trace-link').addEventListener('click', () => {
    details.open = true;
  });
  function openFromLink() {
    if (location.hash === '#trace') details.open = true;
  }
  window.addEventListener('hashchange', openFromLink);
  openFromLink();
  choose(current);
})();
