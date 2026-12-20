'use strict';

// Same linear-light transforms and 8-bit output as color_metrics.views.
(() => {
  const matrices = JSON.parse(document.getElementById('cvd-matrices').textContent);
  const picker = document.getElementById('local-figure');
  const preview = document.getElementById('vision-preview');
  const status = document.getElementById('image-state');
  const buttons = Array.from(preview.querySelectorAll('[data-model]'));
  const canvas = preview.querySelector('canvas');
  const context = canvas.getContext('2d', { willReadFrequently: true });
  const linear = Array.from({length: 256}, (_, i) => {
    const x = i / 255;
    return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4;
  });
  function encode(x) {
    return 255 * (x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055);
  }

  let original;
  let request = 0;
  function render(button) {
    if (!original) return;
    const mode = button.dataset.model;
    const image = new ImageData(original.data.slice(), canvas.width, canvas.height);
    const d = image.data;
    if (mode !== 'original') {
      const matrix = matrices[mode];
      for (let i = 0; i < d.length; i += 4) {
        const r = linear[d[i]], g = linear[d[i + 1]], b = linear[d[i + 2]];
        if (mode === 'gray') {
          d[i] = d[i + 1] = d[i + 2] = encode(0.2126 * r + 0.7152 * g + 0.0722 * b);
        } else {
          for (let j = 0; j < 3; j++) {
            const row = matrix[j];
            d[i + j] = encode(row[0] * r + row[1] * g + row[2] * b);
          }
        }
      }
    }
    context.putImageData(image, 0, 0);
    for (const choice of buttons) choice.setAttribute('aria-pressed', String(choice === button));
    canvas.setAttribute('aria-label', 'Local figure · ' + button.textContent);
    status.textContent = `${button.textContent} · ${canvas.width} × ${canvas.height} pixel preview`;
    preview.hidden = false;
  }
  function clearPreview(resetFile = true) {
    request++;
    original = undefined;
    preview.hidden = true;
    canvas.width = canvas.height = 0;
    if (resetFile) picker.value = '';
    status.textContent = '';
  }
  preview.querySelector('.reset').addEventListener('click', () => {
    clearPreview();
    picker.focus();
  });
  for (const btn of buttons) btn.addEventListener('click', () => render(btn));
  picker.addEventListener('change', async () => {
    const file = picker.files[0];
    clearPreview(false);
    if (!file) return;
    if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type)) {
      status.textContent = 'Select a PNG, JPEG or WebP image.';
      return;
    }
    status.textContent = 'Preparing local preview…';
    const current = request;
    const img = new Image();
    const url = URL.createObjectURL(file);
    try {
      img.src = url;
      await img.decode();
      if (current !== request) return;
      const factor = Math.min(1, 1600 / Math.max(img.naturalWidth, img.naturalHeight));
      canvas.width = Math.max(1, Math.round(img.naturalWidth * factor));
      canvas.height = Math.max(1, Math.round(img.naturalHeight * factor));
      context.fillStyle = 'white';
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.drawImage(img, 0, 0, canvas.width, canvas.height);
      original = context.getImageData(0, 0, canvas.width, canvas.height);
      render(buttons[0]);
    } catch {
      if (current === request) status.textContent = 'Could not read this image. Try another PNG, JPEG or WebP.';
    } finally {
      URL.revokeObjectURL(url);
    }
  });
  window.addEventListener('pagehide', () => clearPreview());
  document.getElementById('vision-tool').hidden = false;
})();
