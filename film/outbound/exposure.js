// Sample the same flight path at fractional frame times. Integrate the
// post-tone-map canvas in linear light and reduce 2x2 pixels in one pass.
const originalNear = lens.near;
const output = document.createElement('canvas');
output.width = 1920;
output.height = 800;
const dest = output.getContext('2d', {alpha:false});
const linear = Float32Array.from({length:256}, (_,i) => {
  const x = i/255;
  return x <= .04045 ? x/12.92 : ((x+.055)/1.055)**2.4;
});
const encoded = Uint8ClampedArray.from({length:65536}, (_,i) => {
  const x = i/65535;
  return 255*(x <= .0031308 ? 12.92*x : 1.055*x**(1/2.4)-.055);
});
const pixels = dest.createImageData(output.width,output.height);
const sum = new Float32Array(pixels.data.length);
function expose(frame, count) {
  const u = frame/(count-1);
  ctx.save();
  shoot('escort',u,frame/24,smooth(u));
  ctx.restore();
  const data = ctx.getImageData(0,0,screen.width,screen.height).data;
  const stride = 4*screen.width;
  for(let y=0,k=0; y<output.height; y++){
    for(let j=2*y*stride; j<(2*y+1)*stride; j+=8,k+=4){
      for(let c=0;c<3;c++){
        const a=j+c,b=a+stride;
        sum[k+c]+=linear[data[a]]+linear[data[a+4]]+linear[data[b]]+linear[data[b+4]];
      }
    }
  }
}
function resolve(samples) {
  const gain = 65535/(4*samples);
  const bytes = pixels.data;
  for(let i=0;i<bytes.length;i+=4){
    for(let c=0;c<3;c++)bytes[i+c]=encoded[Math.round(sum[i+c]*gain)];
    bytes[i+3]=255;
  }
  dest.putImageData(pixels,0,0);
  return output.toDataURL('image/png').split(',')[1];
}
