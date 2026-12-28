'use strict';

// This exercise runs in memory. There is no persistence or network access.
(() => {
  const root = document.querySelector('#memory');
  const one = (q) => root.querySelector(q);
  const all = (q) => [...root.querySelectorAll(q)];
  const styles = all('input[name=memory-style]');
  const scope = one('#mem-scope');
  const reason = one('#mem-reason');
  const actions = all('[data-decision]');
  const summary = one('#mem-summary');
  const undo = one('#mem-undo');
  const download = one('#mem-download');
  const names = { key: 'a shared key', direct: 'direct labels' };
  const scopes = { personal: 'my paired figures', lab: 'this lab’s paired figures', manuscript: 'paired figures in this manuscript' };
  const prior = [];
  let state = { value: null, scope: 'personal', reason: 'preference', decision: null };

  function paint() {
    for (const radio of styles) {
      radio.hidden = false;
      radio.checked = state.value === radio.value;
    }
    scope.value = state.scope;
    reason.value = state.reason;
    const { decision, value } = state;
    for (const button of actions) {
      button.setAttribute('aria-pressed', String(button.dataset.decision === decision));
      button.disabled = !value && !['both', 'skip'].includes(button.dataset.decision);
    }
    undo.disabled = !prior.length;
    const save = ['once', 'prefer', 'avoid'].includes(decision);
    download.hidden = !save;
    let message = value
      ? 'You selected ' + names[value] + '. Choose how to use it.'
      : 'Choose A or B, then decide when Iris should use it.';
    if (decision === 'once') message = 'Use ' + names[value] + ' for this figure only. No rule will be saved.';
    if (decision === 'prefer') message = 'Proposed change · Use ' + names[value] + ' for ' + scopes[state.scope] + '.';
    if (decision === 'avoid') {
      const alternative = value === 'direct' ? 'key' : 'direct';
      message = 'Proposed change · Avoid ' + names[value] + '. Use ' + names[alternative] + ' for ' + scopes[state.scope] + '.';
    }
    if (decision === 'both') message = 'Both styles work. No preference recorded.';
    if (decision === 'skip') message = 'Skipped. No preference recorded.';
    summary.textContent = message;
  }

  function change(delta) {
    prior.push(state);
    state = { ...state, ...delta };
    paint();
  }

  one('.mem-tools').hidden = false;
  root.classList.add('mem-ready');
  for (const radio of styles) {
    radio.addEventListener('change', () => change({ value: radio.value, decision: null }));
  }
  scope.addEventListener('change', () => change({ scope: scope.value, decision: null }));
  reason.addEventListener('change', () => change({ reason: reason.value }));
  for (const button of actions) {
    button.addEventListener('click', () => change({ decision: button.dataset.decision }));
  }
  undo.addEventListener('click', () => {
    if (prior.length) {
      state = prior.pop();
      paint();
      if (!prior.length) styles[0].focus();
    }
  });
  download.addEventListener('click', () => {
    if (download.hidden) return;
    const { value, decision, reason } = state;
    const scope = decision === 'once' ? 'figure' : state.scope;
    const data = { format: 'iris-comparison/1', task: 'paired', key: 'labels', value, decision, reason, scope };
    const blob = new Blob([JSON.stringify(data, null, 2) + '\n'], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'iris-decision.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    summary.textContent = 'Decision downloaded. Preview it with Iris before applying. Undo here affects only this page.';
  });

  // Only the single labeling convention exported by the CLI belongs in this proof.
  const input = one('#mem-upload');
  const response = one('#mem-upload-status');
  input.addEventListener('change', async () => {
    const [file] = input.files;
    if (!file) return;
    try {
      if (file.size > 4096) throw Error();
      const text = await file.text();
      // The format is flat and ASCII with six fixed keys and no escaped strings.
      if (text.includes('\\') || (text.match(/"\s*:/g) || []).length !== 6) throw Error();
      const data = JSON.parse(text);
      if (data.format !== 'iris-guide/1' || Object.keys(data).length !== 2 ||
          !Array.isArray(data.rules) || data.rules.length !== 1) throw Error();
      const [item] = data.rules;
      if (Object.keys(item).length !== 4 || item.task !== 'paired' || item.key !== 'labels' ||
          !['key', 'direct'].includes(item.value) || ![...reason.options].some((o) => o.value === item.reason)) throw Error();
      change({ value: item.value, reason: item.reason, decision: null });
      response.textContent = 'Previewing ' + names[item.value] + '. No changes saved.';
    } catch {
      response.textContent = 'Choose an Iris guide containing only one paired labeling convention. No changes made.';
    }
    input.value = '';
  });
  paint();

  const switcher = one('.mem-switch');
  const buttons = [...switcher.querySelectorAll('button')];
  function show(selected) {
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button === selected));
      document.getElementById(button.getAttribute('aria-controls')).hidden = button !== selected;
    }
  }
  switcher.hidden = false;
  for (const button of buttons) button.addEventListener('click', () => show(button));
  show(buttons[1]);
})();
