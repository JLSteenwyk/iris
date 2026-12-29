'use strict';

// Every case is a static document. Enhancement is local to this page.
const one = (q, el = document) => el.querySelector(q);
const all = (q, el = document) => Array.from(el.querySelectorAll(q));
// Keep offline copies self-contained. Read only the public badge label.
const installs = one('.install-count span');
if (installs && location.origin === 'https://jlsteenwyk.com') {
  fetch('https://www.skills.sh/b/jlsteenwyk/iris', { credentials: 'omit', referrerPolicy: 'no-referrer' })
    .then(response => response.ok ? response.text() : '')
    .then(svg => {
      const count = svg.match(/<svg\b[^>]*\baria-label=["']Skills: ([0-9][0-9,.]*[KMB]?)["']/i);
      if (count) installs.textContent = count[1] + (count[1] === '1' ? ' skill install' : ' skill installs');
    })
    .catch(() => {}); // The directory link remains usable if the badge is unavailable.
}
// Browsers can block sibling caption files when the kit opens from disk.
if (location.protocol === 'file:') {
  for (const track of all('track[data-offline]')) {
    track.src = 'data:text/vtt;base64,' + track.dataset.offline;
  }
}
const announce = (message) => {
  one('#status').textContent = message;
};
const select = (items, selected) => {
  for (const item of items) item.setAttribute('aria-pressed', String(item === selected));
};
if (location.protocol === 'file:') {
  // A directory URL resolves to a folder listing when the kit is opened from disk.
  for (const link of all('a[href="./"], a[href^="./#"]')) link.href = 'index.html' + link.hash;
  for (const link of all('[data-local]')) link.href = link.dataset.local;
}

const filters = one('.filters');
if (filters) {
  filters.hidden = false;
  const search = one('#search');
  const buttons = all('[data-filter]');
  const cards = all('li[data-section]');
  const normalize = (value) =>
    value
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLowerCase()
      .replace(/-/g, ' ');
  const update = () => {
    const category = one('[data-filter][aria-pressed=true]').dataset.filter;
    const terms = normalize(search.value).trim().split(/\s+/);
    let total = 0;
    for (const card of cards) {
      const text = normalize(card.dataset.search);
      card.hidden =
        (category !== 'All' && category !== card.dataset.section) ||
        !terms.every((term) => text.includes(term));
      if (!card.hidden) total++;
    }
    one('#empty').hidden = total > 0;
    const label = one('.atlas-grid') ? 'layout' : 'skill';
    announce(total + ' matching ' + label + (total === 1 ? '' : 's'));
  };
  for (const button of buttons) {
    button.addEventListener('click', () => {
      select(buttons, button);
      update();
    });
  }
  search.addEventListener('input', update);
  one('[data-reset]').addEventListener('click', () => {
    select(buttons, buttons[0]);
    search.value = '';
    update();
    search.focus();
  });
  window.addEventListener('pageshow', update);
}

for (const panel of all('[data-panel]')) {
  const buttons = all('[data-view]', panel);
  const views = all('.view', panel);
  const activate = (button) => {
    select(buttons, button);
    for (const view of views) {
      view.hidden = view.id !== button.getAttribute('aria-controls');
      if (!view.hidden) announce(one('img', view).alt);
    }
  };
  for (const [i, button] of buttons.entries()) {
    button.addEventListener('click', () => activate(button));
    button.addEventListener('keydown', (event) => {
      if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
      event.preventDefault();
      const next = buttons[(i + buttons.length + (event.key === 'ArrowLeft' ? -1 : 1)) % buttons.length];
      next.focus();
      activate(next);
    });
  }
  one('.switch', panel).hidden = false;
}
const client = one('#client');
if (client) {
  const updateInstall = () => {
    const option = client.selectedOptions[0];
    const key = option.value;
    const folder = option.dataset.folder;
    const check = option.dataset.discovery === '1' ? 'Install and discovery verified' : 'Install verified';
    one('#client-check').textContent = option.text + ' · ' + check;
    one('#client-path').textContent = folder;
    const code = one('#opencode .copybox code');
    code.replaceChildren();
    for (const part of [...client.dataset.install.split(' '), '-a ' + key, "--skill '*' -y"]) {
      const span = document.createElement('span');
      span.textContent = part;
      if (code.childNodes.length) code.append(' ');
      code.append(span);
    }
    one('.client-pip code').textContent = 'python -m pip install -r ' + folder + 'iris/requirements.txt';
    one('#client-prompt').textContent = key === 'codex' ? '$iris' : key === 'claude-code' ? '/iris' : '“Use the iris skill”';
    one('#opencode a').href = 'iris.html#' + (key === 'codex' ? 'prompt' : key === 'claude-code' ? 'claude-prompt' : 'opencode-prompt');
    for (const button of all('#opencode .copy, .client-pip .copy')) button.textContent = 'Copy';
  };
  client.disabled = false;
  client.addEventListener('change', updateInstall);
  updateInstall();
}
const promptBox = one('[data-skill]');
if (promptBox) {
  const { skill, command } = promptBox.dataset;
  const modes = all('[data-mode]');
  const code = one('code', promptBox);
  const variants = {
    codex: 'Use $' + skill + ' with my files. ' + command,
    claude: '/' + skill + ' ' + command,
    opencode: 'Use the ' + skill + ' skill with my files. ' + command,
    plugin: '/iris:' + skill + ' ' + command,
    plain: command,
  };
  const setMode = (button) => {
    select(modes, button);
    code.textContent = variants[button.dataset.mode];
    one('.copy', promptBox).textContent = 'Copy';
  };
  for (const button of modes) {
    button.addEventListener('click', () => {
      setMode(button);
      announce('Showing ' + button.textContent + ' prompt.');
    });
  }
  one('.prompt .switch').hidden = false;
  const initial = location.hash === '#claude-prompt' ? 'claude' : location.hash === '#prompt' ? 'codex' : 'opencode';
  setMode(one('[data-mode="' + initial + '"]'));
}

for (const button of all('.copy')) {
  button.hidden = false;
  let timer;
  button.addEventListener('click', async () => {
    const code = one('code', button.parentElement);
    let ok = false;
    try {
      await navigator.clipboard.writeText(code.textContent);
      ok = true;
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      try {
        ok = document.execCommand('copy');
      } catch {
        /* Keep the selection for manual copy. */
      }
      if (ok) selection.removeAllRanges();
    }
    button.textContent = ok ? 'Copied' : 'Selected';
    announce(ok ? 'Copied to clipboard.' : 'Text selected. Use the copy shortcut.');
    clearTimeout(timer);
    timer = setTimeout(() => {
      button.textContent = 'Copy';
    }, 2000);
  });
}

const viewer = one('#viewer');
if (typeof viewer.showModal === 'function') {
  const pane = one('.scroll', viewer);
  const image = one('#proof-image');
  const resize = (zoom) => {
    pane.classList.toggle('zoom', zoom);
    pane.scrollTo(0, 0);
    one('[data-size=large]').setAttribute('aria-pressed', String(zoom));
    one('[data-size=fit]').setAttribute('aria-pressed', String(!zoom));
  };
  for (const link of all('.enlarge')) {
    link.addEventListener('click', (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      image.src = link.href;
      image.alt = one('img', link).alt;
      one('#proof-title').textContent = link.dataset.label;
      viewer.showModal();
      resize(false);
      one('#close').focus();
    });
  }
  for (const button of all('[data-size]')) {
    button.addEventListener('click', () => {
      resize(button.dataset.size === 'large');
      pane.focus();
    });
  }
  one('#close').addEventListener('click', () => viewer.close());
  viewer.addEventListener('click', (event) => {
    if (event.target === viewer) viewer.close();
  });
}

// Keep the original SVG as the sole source for both the lens and the plate.
// The unenhanced document already contains the full illustration and every point.
const drawing = one('.botanical');
if (drawing) {
  const plate = one('.plate', drawing);
  const engraving = one('#iris-engraving', plate);
  const replay = one('.replay', drawing);
  const toggle = one('.magnify', drawing);
  const help = one('#glass-help', drawing);
  const lens = document.createElementNS(plate.namespaceURI, 'g');
  lens.setAttribute('aria-hidden', 'true');
  lens.setAttribute('class', 'glass');
  lens.innerHTML = `<clipPath id="glass-frame"><circle r="94"/></clipPath>
    <circle r="99" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.2"/>
    <g clip-path="url(#glass-frame)"><use href="#iris-engraving"/></g>
    <circle r="94" fill="none" stroke="var(--ink)" stroke-width=".8"/>`;
  const detail = one('use', lens);
  // WebKit dispatches a synthetic mouse click after a touch. Use pointerdown
  // to distinguish a tap to reposition from a second mouse click to dismiss.
  let x, y, frame, pointer;
  const directions = matchMedia('(pointer: coarse)').matches
    ? 'Tap a point to read its measurements.'
    : help.textContent;
  const chart = one('.mini', plate).transform.baseVal.getItem(0).matrix;
  const zoom = 2.4;
  const marks = all('.flower-point', plate).map((circle) => ({
    x: circle.cx.baseVal.value + chart.e,
    y: circle.cy.baseVal.value + chart.f,
    message: one('title', circle).textContent,
    shared: circle.dataset.ids === '073 124',
  }));
  const shared = marks.find((item) => item.shared);
  const marker = document.createElementNS(plate.namespaceURI, 'circle');
  marker.setAttribute('class', 'reading');
  marker.setAttribute('r', 6);
  lens.append(marker);
  function read(x, y) {
    let nearest,
      limit = 9;
    if (x > 445 && y > 380)
      for (const mark of marks) {
        const distance = Math.hypot(mark.x - x, mark.y - y);
        if (distance < limit) {
          limit = distance;
          nearest = mark;
        }
      }
    marker.style.display = nearest ? '' : 'none';
    if (nearest) {
      marker.setAttribute('cx', zoom * (nearest.x - x));
      marker.setAttribute('cy', zoom * (nearest.y - y));
    }
    const message = nearest ? nearest.message : directions;
    if (help.textContent !== message) help.textContent = message;
  }
  const clamp = (n, min, max) => Math.min(max, Math.max(min, n));
  function place(px, py) {
    x = clamp(px, 0, 680);
    y = clamp(py, 0, 578);
    read(x, y);
    // Clamp the rim to the viewBox while keeping the subject under the lens.
    const cx = clamp(x, 100, 580),
      cy = clamp(y, 100, 478);
    lens.setAttribute('transform', 'translate(' + cx + ' ' + cy + ')');
    detail.setAttribute('transform', 'scale(' + zoom + ') translate(' + -x + ' ' + -y + ')');
  }
  function follow(event) {
    if (!lens.isConnected) return;
    const pt = new DOMPoint(event.clientX, event.clientY).matrixTransform(
      plate.getScreenCTM().inverse(),
    );
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => place(pt.x, pt.y));
  }
  function magnify(on) {
    toggle.setAttribute('aria-pressed', String(on));
    toggle.title = on ? 'Close magnifier' : 'Magnify illustration';
    drawing.classList.toggle('examining', on);
    help.hidden = !on;
    if (on) {
      engraving.classList.add('still');
      plate.append(lens);
      place(305, 232);
    } else {
      cancelAnimationFrame(frame);
      lens.remove();
    }
  }
  toggle.hidden = replay.hidden = false;
  drawing.classList.add('interactive');
  toggle.addEventListener('click', () => {
    magnify(!lens.isConnected);
    toggle.focus({ preventScroll: true });
  });
  plate.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'touch') follow(e);
  });
  plate.addEventListener('pointerdown', (e) => {
    pointer = e.pointerType;
  });
  plate.addEventListener('mousedown', (e) => e.preventDefault());
  plate.addEventListener('click', (e) => {
    if (lens.isConnected && pointer === 'mouse') {
      magnify(false);
      return;
    }
    if (!lens.isConnected) magnify(true);
    follow(e);
    toggle.focus({ preventScroll: true });
  });
  toggle.addEventListener('keydown', (e) => {
    if (lens.isConnected && e.key === 'Home') {
      e.preventDefault();
      place(shared.x, shared.y);
      announce(shared.message);
      return;
    }
    const delta = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    if (!lens.isConnected || !delta) return;
    e.preventDefault();
    const step = e.shiftKey ? 2 : 25;
    const previous = help.textContent;
    place(x + delta[0] * step, y + delta[1] * step);
    if (help.textContent !== previous && help.textContent !== directions) announce(help.textContent);
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && lens.isConnected) magnify(false);
  });
  drawing.addEventListener('focusout', (e) => {
    if (lens.isConnected && e.relatedTarget && !drawing.contains(e.relatedTarget)) magnify(false);
  });
  document.addEventListener('pointerdown', (e) => {
    if (lens.isConnected && !drawing.contains(e.target)) magnify(false);
  });
  replay.addEventListener('click', () => {
    magnify(false);
    drawing.classList.add('reset');
    engraving.classList.remove('still');
    void drawing.offsetWidth;
    drawing.classList.remove('reset');
  });
}
