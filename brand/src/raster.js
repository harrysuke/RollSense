// Rasterize an SVG file to PNG using resvg.
// usage: node raster.js <in.svg> <out.png> <width>
const fs = require('fs');
const { Resvg } = require('@resvg/resvg-js');

const [, , inPath, outPath, widthArg] = process.argv;
const width = parseInt(widthArg || '512', 10);

const svg = fs.readFileSync(inPath, 'utf8');
const bg = process.argv[5] || 'white';
const resvg = new Resvg(svg, {
  fitTo: { mode: 'width', value: width },
  background: bg === 'transparent' ? 'rgba(0,0,0,0)' : bg,
});
fs.writeFileSync(outPath, resvg.render().asPng());
console.log('rasterized', inPath, '->', outPath, width + 'px');
