// node finish.js <in.mp4> <out.mp4> : adds the last line and logo (our own text, not AI text) over the lantern ending
const fs=require('fs'),{execFileSync}=require('child_process'),{chromium}=require('playwright');const [,,I,O]=process.argv,B=__dirname+'/../brand/';
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});const F=fs.readFileSync(B+'archivo-latin-700-normal.woff2').toString('base64');
const H=x=>`<style>@font-face{font-family:A;font-weight:700;src:url(data:font/woff2;base64,${F})}body{margin:0;width:1080px;height:1920px;position:relative;font:700 92px/1.08 A;color:#fff6e6;text-align:center;letter-spacing:-.02em}div{position:absolute;left:0;right:0;text-shadow:0 4px 30px #000c}svg{width:400px;height:auto}</style>${x}`;
const S=async(n,x)=>{await p.setContent(H(x));await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:n,omitBackground:true})};
await S(O+'.a.png','<div style="top:230px">No customer<br>will be <span style="color:#ff8a2b">missed.</span></div>');
await S(O+'.b.png',`<div style="top:1480px">${fs.readFileSync(B+'hariken-logo-dark.svg','utf8')}</div><div style="top:1640px;font-size:40px;letter-spacing:0">hariken.bd</div>`);await b.close();
const im=n=>['-loop','1','-framerate','24','-t','30.03','-i',n];
execFileSync('ffmpeg',['-v','error','-y','-i',I,...im(O+'.a.png'),...im(O+'.b.png'),'-filter_complex','[0:v]scale=1080:1920:flags=lanczos,fps=24[v];[1]format=rgba,fade=in:st=26.4:d=0.5:alpha=1[a];[2]format=rgba,fade=in:st=27.5:d=0.5:alpha=1[b];[v][a]overlay=0:0:enable=gte(t\\,26.4)[c];[c][b]overlay=0:0:enable=gte(t\\,27.5),format=yuv420p[o];[0:a]volume=2.5dB,aresample=192000,alimiter=limit=0.84:level=false,aresample=48000[s]','-map','[o]','-map','[s]','-t','30','-c:v','libx264','-crf','20','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',O],{stdio:'inherit'});
fs.unlinkSync(O+'.a.png');fs.unlinkSync(O+'.b.png')})();
