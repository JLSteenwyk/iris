'use strict';

// Round only for display. Keep enough precision for thin labels.
function formattedSize(x) {
  if (x < 0.01) return x.toPrecision(2);
  return x.toLocaleString('en-US', { maximumFractionDigits: x < 1 ? 2 : 1 });
}

for (const tool of document.querySelectorAll('.size-tool')) {
  const inputs = Array.from(tool.querySelectorAll('input'));
  const [answer, note, advice] = tool.querySelectorAll('.size-output strong, .size-output p');
  function calculate() {
    const bad = inputs.find((field) => !field.validity.valid);
    if (bad) {
      answer.textContent = '—';
      note.textContent = 'Check ' + bad.labels[0].firstChild.textContent.trim().toLowerCase() + '.';
      const unit = bad.parentNode.lastChild.textContent;
      const kind = bad.step === '1' ? 'a whole number' : 'a value';
      advice.textContent = `Use ${kind} between ${bad.min} and ${bad.max} ${unit}.`;
      return;
    }
    const { original, placed, type, target, pixels, width, ppi } =
      Object.fromEntries(inputs.map((i) => [i.name, i.valueAsNumber]));
    if (pixels !== undefined) {
      const effective = pixels * 25.4 / width;
      const minimum = Math.ceil(ppi * width / 25.4 - 1e-9);
      answer.textContent = formattedSize(effective) + ' ppi';
      note.textContent = `Minimum width for ${ppi} ppi at ${width} mm is ${minimum.toLocaleString('en-US')} ${minimum === 1 ? 'pixel' : 'pixels'}.`;
      advice.textContent = pixels >= minimum ? 'This image meets the chosen target.' :
        'Use a higher resolution source or reduce the print width.';
    } else {
      const ratio = placed / original;
      const size = type * ratio;
      answer.textContent = formattedSize(size) + ' pt';
      note.textContent = formattedSize(100 * ratio) + '% of the original size';
      advice.textContent = `For ${target} pt at ${placed} mm, start with about ${formattedSize(target / ratio)} pt at ${original} mm.` +
        (size + 1e-9 < target ? ' You can also recompose the panels at the final width.' :
          ' Your labels meet your chosen target.');
    }
  }
  tool.addEventListener('input', calculate);
  tool.querySelector('.reset').addEventListener('click', () => {
    for (const field of inputs) field.value = field.defaultValue;
    calculate();
  });
  calculate();
}
