// Shared by the three static study pages and the self-contained reader.
function exploreStudy(current, study) {
  const el = (s) => document.querySelector(s);
  const records = study.records;
  let index;
  const frame = el('#scroll');
  const fmt = (x) => Number(x).toLocaleString('en-US');
  function description(d) {
    if (current === 'yeast')
      return [
        d.species,
        `Worksheet row ` +
          d.row +
          ' · Strain ' +
          d.strain +
          ' · ' +
          d.breadth +
          ' of 18 carbon sources. Assigned class ' +
          d.class.toLowerCase() +
          '.' +
          (d.strain === 'yHAB162' ? ' This label occurs in rows 832 and 833.' : ''),
      ];
    if (current === 'flight')
      return [
        'Bird ' + d.id + ' · ' + fmt(d.km) + ' km in ' + d.days + ' days',
        d.departure +
          ' · ' +
          (d.sex === 'F' ? 'Female' : 'Male') +
          ' · ' +
          (d.tag === 'external' ? 'External tag' : 'Implanted tag') +
          '. ' +
          (d.report === 'landfall' ? 'First landfall' : 'Last signal') +
          ' at ' +
          d.endpoint +
          '.',
      ];
    let low = (+d.rho_earth - d.rho_minus).toFixed(3),
      high = (+d.rho_earth + +d.rho_plus).toFixed(3);
    return [
      'Planet ' + d.planet + ' · ' + d.duration_min + ' min',
      d.depth_pct +
        '% transit depth. Density is ' +
        d.rho_earth +
        ' times Earth’s, with a reported range of ' +
        low +
        ' to ' +
        high +
        '.',
    ];
  }
  function show(i, center = true) {
    index = (i + records.length) % records.length;
    const d = records[index];
    el('#record').selectedIndex = index;
    const [title, body] = description(d);
    const strong = document.createElement('strong'),
      span = document.createElement('span');
    strong.textContent = title;
    span.textContent = body;
    el('#info').replaceChildren(strong, span);
    const jump = el('#compare');
    let opposite, action;
    if (current === 'yeast') {
      const target = d.breadth === '5' && d.class === 'Specialist' ? 'Standard' : 'Specialist';
      opposite = records.findIndex((r) => r.breadth === '5' && r.class === target);
      action = 'See a ' + target.toLowerCase() + ' record at five sources';
    } else if (current === 'flight') {
      const target = d.id === 'E7' ? 'E8' : 'E7';
      opposite = records.findIndex((r) => r.id === target);
      action = target === 'E8' ? 'See E8, the longest duration' : 'See E7, the longest track';
    } else {
      const target = d.planet === 'c' ? 'h' : 'c';
      opposite = records.findIndex((r) => r.planet === target);
      action =
        target === 'h'
          ? 'See h, the lowest density estimate'
          : 'See c, the closest estimate to Earth';
    }
    jump.textContent = action + ' →';
    jump.onclick = () => show(opposite);
    el('#rings').replaceChildren(
      ...d.points.map(([x, y]) => {
        const ring = document.createElement('i');
        ring.style.left = x + '%';
        ring.style.top = y + '%';
        return ring;
      }),
    );
    if (center && frame.classList.contains('big')) {
      const [x, y] = d.points[0];
      frame.scrollLeft = (x * frame.scrollWidth) / 100 - frame.clientWidth / 2;
      frame.scrollTop = (y * frame.scrollHeight) / 100 - frame.clientHeight / 2;
    }
  }
  function zoom(active) {
    frame.classList.toggle('big', active);
    el('.zoom').setAttribute('aria-pressed', String(active));
    el('.zoom').setAttribute('aria-label', active ? 'Fit figure' : 'Enlarge figure');
    el('#plus').style.display = active ? 'none' : '';
    if (active) show(index);
  }
  el('#record').onchange = (e) => show(e.target.selectedIndex);
  el('#prev').onclick = () => show(index - 1);
  el('#next').onclick = () => show(index + 1);
  el('.zoom').onclick = () => zoom(!frame.classList.contains('big'));
  document.onkeydown = (e) => {
    if (e.key === 'Escape' && frame.classList.contains('big')) zoom(false);
  };
  el('#img').onclick = (e) => {
    const b = e.target.getBoundingClientRect(),
      mx = e.clientX - b.left,
      my = e.clientY - b.top;
    let best = null,
      distance = 17;
    records.forEach((r, i) =>
      r.points.forEach(([x, y]) => {
        const d = Math.hypot((x * b.width) / 100 - mx, (y * b.height) / 100 - my);
        if (d < distance) {
          best = i;
          distance = d;
        }
      }),
    );
    if (best !== null) show(best, false);
  };
  el('#record').replaceChildren(...records.map((r, i) => new Option(r.label, String(i))));

  zoom(false);
  show(study.initial);
}
const studyData = document.querySelector('#study-data');
if (studyData) {
  const study = JSON.parse(studyData.textContent);
  exploreStudy(study.key, study);
  document.querySelectorAll('[data-explorer]').forEach((node) => (node.hidden = false));
}
