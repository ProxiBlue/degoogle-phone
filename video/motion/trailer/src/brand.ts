// Craft Ready brand (PdfToVec/brand_pack/README.md): dark cutting-mat green, cream text, pink accent, orange-red button.
import {continueRender, delayRender, staticFile} from 'remotion';

export const C = {green: '#1e4638', grid: '#254c3e', cream: '#f1f3ec', pink: '#ed93a1', orange: '#c6613f'};
export const FONT = 'Roboto Condensed';

// The service copies the brand font into public/fonts of every job.
const handle = delayRender('brand font');
const face = new FontFace(FONT, `url(${staticFile('fonts/RobotoCondensed-Bold.ttf')})`, {weight: '700'});
face.load().then((f) => {
  document.fonts.add(f);
  continueRender(handle);
}).catch(() => continueRender(handle));
