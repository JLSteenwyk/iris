'use strict';

// Every case is a static document. Enhancement is local to this page.
const one = (q, el = document) => el.querySelector(q);
const all = (q, el = document) => Array.from(el.querySelectorAll(q));
const announce = (message) => {
  one('#status').textContent = message;
};
const select = (items, selected) => {
  for (const item of items) item.setAttribute('aria-pressed', String(item === selected));
};
if (location.protocol === 'file:') {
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
    announce(total + (total === 1 ? ' matching skill' : ' matching skills'));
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
const promptBox = one('[data-skill]');
if (promptBox) {
  const { skill, command } = promptBox.dataset;
  const modes = all('[data-mode]');
  const variants = {
    codex: 'Use $' + skill + ' with my files. ' + command,
    claude: '/sciviz:' + skill + ' ' + command,
    plain: command,
  };
  for (const button of modes) {
    button.addEventListener('click', () => {
      select(modes, button);
      one('code', promptBox).textContent = variants[button.dataset.mode];
      one('.copy', promptBox).textContent = 'Copy';
      announce('Showing ' + button.textContent + ' prompt.');
    });
  }
  one('.prompt .switch').hidden = false;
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
