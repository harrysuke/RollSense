// Generate the RollSense mobile icon + splash asset set from the RS brand mark.
// Usage: node brand/src/mobile_assets.js
// Requires resvg-js (installed in brand/). cairosvg is unusable on this machine.

const fs = require('fs');
const path = require('path');
const { Resvg } = require('@resvg/resvg-js');

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'out', 'mobile');
const SVG = path.join(OUT, 'svg');
fs.mkdirSync(SVG, { recursive: true });

const favicon = fs.readFileSync(path.join(ROOT, 'out', 'favicon.svg'), 'utf8');
const markStart = favicon.indexOf('<g transform="translate(44.47');
const markEnd = favicon.lastIndexOf('</g>') + 4;
if (markStart < 0 || markEnd < 4) throw new Error('Could not extract RS mark from favicon.svg');
const mark = favicon.slice(markStart, markEnd);

// Use the outlined wordmark from the brand lockup, never a system text raster.
// resvg cannot resolve variable-font weight 800 reliably, and an outlined
// wordmark also guarantees the splash matches the shipped logo exactly.
const lockup = fs.readFileSync(path.join(ROOT, 'out', 'logo-light.svg'), 'utf8');
const wmStart = lockup.indexOf('<g transform="translate(1269.028');
const wmEnd = lockup.lastIndexOf('</g>') + 4;
if (wmStart < 0 || wmEnd < 4) throw new Error('Could not extract wordmark from logo-light.svg');
const wordmark = lockup.slice(wmStart, wmEnd);

// Wordmark alpha bbox measured in the lockup's 5430.98 x 772.02 viewBox.
// Placed at 480px wide, centred on (645,1440) in the 1290x2796 splash.
const wmS = (480 / 4055).toFixed(7);
const wordmarkPlaced = `<g transform="translate(645 1510) scale(${wmS}) translate(-3379.5 -431)">${wordmark}</g>`;

// Measured alpha bbox of the mark inside the 512 viewBox: 66,128 → 446,384.
// Centre is exactly (256,256). Keeping these as constants makes every export agree.
const MB = { x: 66, y: 128, w: 380, h: 256, cx: 256, cy: 256 };

const wrap = (tag, body) => `<svg xmlns="http://www.w3.org/2000/svg" ${tag}>${body}</svg>`;

/** Mark fitted to a target width in an arbitrary canvas, centred on (cx,cy). */
function fitMark(cx, cy, width) {
  const s = width / MB.w;
  const tx = cx - s * MB.cx;
  const ty = cy - s * MB.cy;
  return `<g transform="translate(${tx.toFixed(4)} ${ty.toFixed(4)}) scale(${s.toFixed(7)})">${mark}</g>`;
}

// Four equal vertical bands. These are the belt colours already used by the
// Belts screen, so the stripe palette is not a new set of brand hues.
const STRIPES = [
  { name: 'Blue',   hex: '#2563EB' },
  { name: 'Purple', hex: '#7C3AED' },
  { name: 'Brown',  hex: '#78350F' },
  { name: 'Black',  hex: '#111827' },
];

const stripeStops = () => STRIPES.map((s, i) => {
  const a = (i / STRIPES.length).toFixed(4);
  const b = ((i + 1) / STRIPES.length).toFixed(4);
  return `<stop offset="${a}" stop-color="${s.hex}"/><stop offset="${b}" stop-color="${s.hex}"/>`;
}).join('');

const stripes = `
<defs><linearGradient id="tile" x1="0" y1="0" x2="1" y2="0">
  ${stripeStops()}
</linearGradient></defs>`;

const sources = {
  // iOS wants an opaque square canvas; the OS applies the home-screen mask.
  'icon-ios.svg': wrap('viewBox="0 0 512 512"', `${stripes}<rect width="512" height="512" fill="url(#tile)"/>${fitMark(256, 256, 384)}`),

  // Square in-app logo tile. Same artwork as the launcher icon, sized for
  // Compose to load directly so the app bar, login and profile avatars match
  // the home-screen icon pixel-for-pixel.
  'logo-tile.svg': wrap('viewBox="0 0 512 512"', `${stripes}<rect width="512" height="512" fill="url(#tile)"/>${fitMark(256, 256, 384)}`),

  // Store listing / sharing preview: the brand squircle on a transparent field.
  'icon-android-store.svg': wrap('viewBox="0 0 512 512"', `${stripes}<rect width="512" height="512" rx="120.32" fill="url(#tile)"/>${fitMark(256, 256, 384)}`),

  // Adaptive foreground: 108dp canvas, 66dp safe zone. Mark is 60dp wide.
  'adaptive-foreground.svg': wrap('viewBox="0 0 108 108"', fitMark(54, 54, 60)),

  // Adaptive background: the four belt-colour bands.
  'adaptive-background.svg': wrap('viewBox="0 0 108 108"', `${stripes}<rect width="108" height="108" fill="url(#tile)"/>`),

  // Monochrome layer for Android 13 themed icons: alpha is all that matters.
  'adaptive-monochrome.svg': wrap('viewBox="0 0 108 108"', fitMark(54, 54, 60)),

  // Android 12+ splash icon. windowSplashScreenBackground is colour-only, so
  // the bands have to live inside the icon drawable on that platform.
  'splash-icon-striped.svg': wrap('viewBox="0 0 108 108"', `${stripes}<rect width="108" height="108" fill="url(#tile)"/>${fitMark(54, 54, 60)}`),

  // Full-bleed band field for the legacy windowBackground layer-list.
  'splash-stripes.svg': wrap('viewBox="0 0 108 192"', `${stripes}<rect width="108" height="192" fill="url(#tile)"/>`),

  // Android 12+ branding image: wordmark + tagline in the platform's bottom
  // slot. Transparent so the system splash field shows through.
  'splash-branding.svg': wrap('viewBox="0 0 600 150"', `
    <g transform="translate(-318 -1312.7) scale(0.958)">${wordmarkPlaced}</g>
    <text x="300" y="108" text-anchor="middle" font-family="Inter" font-weight="500"
          font-size="20" letter-spacing="1.1" fill="#FFFFFF" fill-opacity="0.85">SUBMISSION GRAPPLING, MAPPED</text>`),

  // Full-bleed composition used as the real splash window background. Reuses
  // the iOS lockup placement, scaled from its measured 1290x2796 bbox.
  'splash-full.svg': wrap('viewBox="0 0 1080 1920"', `
    ${stripes}
    <rect width="1080" height="1920" fill="url(#tile)"/>
    ${fitMark(540, 800, 300)}
    <g transform="translate(-24.4 -244.7) scale(0.875)">${wordmarkPlaced}</g>
    <text x="540" y="1065" text-anchor="middle" font-family="Inter" font-weight="500"
          font-size="22" letter-spacing="1.2" fill="#FFFFFF" fill-opacity="0.78">SUBMISSION GRAPPLING, MAPPED</text>`),

  // Reference renders of the two splash screens (implementation is XML/storyboard).
  'splash-android.svg': wrap('viewBox="0 0 1080 1920"',
    `${stripes}<rect width="1080" height="1920" fill="url(#tile)"/>${fitMark(540, 900, 300)}`),

  'splash-ios.svg': wrap('viewBox="0 0 1290 2796"', `
    ${stripes}
    <rect width="1290" height="2796" fill="url(#tile)"/>
    ${fitMark(645, 1190, 350)}
    ${wordmarkPlaced}
    <text x="645" y="1582" text-anchor="middle" font-family="Inter" font-weight="500"
          font-size="27" letter-spacing="1.4" fill="#FFFFFF" fill-opacity="0.78">SUBMISSION GRAPPLING, MAPPED</text>`),
};

for (const [name, svg] of Object.entries(sources)) {
  fs.writeFileSync(path.join(SVG, name), svg, 'utf8');
}

const fontFiles = [
  path.join(__dirname, 'Manrope-var.ttf'),
  path.join(ROOT, '..', 'apps', 'android', 'app', 'src', 'main', 'res', 'font', 'inter.ttf'),
];

function render(svgFile, outFile, width, background = 'transparent') {
  const svg = fs.readFileSync(path.join(SVG, svgFile), 'utf8');
  const r = new Resvg(svg, {
    fitTo: { mode: 'width', value: width },
    background,
    font: { loadSystemFonts: false, fontFiles, defaultFontFamily: 'Manrope' },
    shapeRendering: 2,
    textRendering: 2,
  });
  fs.writeFileSync(path.join(OUT, outFile), r.render().asPng());
  console.log('  ', outFile, width + 'px');
}

const densities = [['mdpi', 108], ['hdpi', 162], ['xhdpi', 216], ['xxhdpi', 324], ['xxxhdpi', 432]];

console.log('iOS / store / in-app tile:');
render('icon-ios.svg', 'icon-ios-1024.png', 1024, STRIPES[0].hex);
render('icon-android-store.svg', 'icon-android-store-512.png', 512, 'transparent');

console.log('In-app logo tile (app bar, login, profile):');
for (const [bucket, px] of densities) {
  render('logo-tile.svg', `logo_tile-${bucket}.png`, px);
}
render('logo-tile.svg', 'logo-tile-512.png', 512, STRIPES[0].hex);

console.log('Android adaptive foreground:');
for (const [bucket, px] of densities) {
  render('adaptive-foreground.svg', `ic_launcher_foreground-${bucket}.png`, px);
}
render('adaptive-foreground.svg', 'adaptive-foreground-preview.png', 432);

console.log('Android striped splash icon:');
for (const [bucket, px] of densities) {
  render('splash-icon-striped.svg', `splash_icon_striped-${bucket}.png`, px);
}

console.log('Android splash extras:');
render('splash-stripes.svg', 'splash-stripes-1080x1920.png', 1080, STRIPES[0].hex);
render('splash-full.svg', 'splash-full-1080x1920.png', 1080, STRIPES[0].hex);
render('splash-branding.svg', 'splash-branding-600x150.png', 600);

console.log('Splash references:');
render('splash-android.svg', 'splash-android-1080x1920.png', 1080, STRIPES[0].hex);
render('splash-ios.svg', 'splash-ios-1290x2796.png', 1290, STRIPES[0].hex);

console.log('Sources in', SVG);
