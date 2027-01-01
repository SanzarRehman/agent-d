// Small paper-cut engine: flat pieces placed in 3D, drawn back to front on a canvas.
const W=1080,H=1920,N='#0c1828',D='#172b47',O='#ee7f1e',C='#ecdcb9',R='#b9530f',M='#2c4a70',K='#060d18';
const cv=document.getElementById('c'),X=cv.getContext('2d');let PAT,cam,Q=[];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lin=(a,b,t)=>cl((t-a)/(b-a)),ss=(a,b,t)=>{const x=lin(a,b,t);return x*x*x*(x*(6*x-15)+10)},mix=(a,b,k)=>a+(b-a)*k;
const pop=(a,b,t)=>{const x=lin(a,b,t);if(x<=0)return 0;const s=1.5,y=x-1;return 1+(s+1)*y*y*y+s*y*y};          // small overshoot
const out=(a,b,t)=>1-Math.pow(1-lin(a,b,t),3),inn=(a,b,t)=>Math.pow(lin(a,b,t),3);
const rnd=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const nz=x=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return mix(rnd(i),rnd(i+1),u)*2-1};
const cache={};const NS='http://www.w3.org/2000/svg';
function shape(d,rough=2.6){ // svg path -> rough cut contours
  const key=d+'|'+rough;if(cache[key])return cache[key];
  const out=[];let seed=d.split(/[A-Z]/).length*3.7;for(const part of d.split(/(?=M)/)){const p=document.createElementNS(NS,'path');p.setAttribute('d',part);const L=p.getTotalLength(),n=Math.max(8,Math.min(900,Math.ceil(L/9))),c=[];
    for(let i=0;i<n;i++){const s=i/n*L,a=p.getPointAtLength(s),b=p.getPointAtLength(Math.min(L,s+1));let nx=-(b.y-a.y),ny=b.x-a.x,m=Math.hypot(nx,ny)||1;const fade=Math.min(1,i/4,(n-i)/4),e=rough*fade*(nz(s/42+seed)*.9+nz(s/13+seed*2)*.55);c.push([a.x+nx/m*e,a.y+ny/m*e])}
    out.push(c);seed+=17}
  return cache[key]=out}
const circ=(r,x=0,y=0)=>`M${x-r} ${y}A${r} ${r} 0 1 1 ${x+r} ${y}A${r} ${r} 0 1 1 ${x-r} ${y}Z`,rect=(x,y,w,h)=>`M${x} ${y}L${x+w} ${y}L${x+w} ${y+h}L${x} ${y+h}Z`,rrect=(x,y,w,h,r)=>`M${x+r} ${y}L${x+w-r} ${y}Q${x+w} ${y} ${x+w} ${y+r}L${x+w} ${y+h-r}Q${x+w} ${y+h} ${x+w-r} ${y+h}L${x+r} ${y+h}Q${x} ${y+h} ${x} ${y+h-r}L${x} ${y+r}Q${x} ${y} ${x+r} ${y}Z`,poly=(...p)=>'M'+p.map(q=>q.join(' ')).join('L')+'Z',ring=(r,q)=>circ(r)+circ(q);
const BIG=rect(-4000,-4000,8000,8000);
// queue a piece. o: x,y,z position, s scale, rx ry rz turns, px py pivot, sh shadow depth, a opacity, dark 0..1
const put=(d,c,o={})=>Q.push({d,c,x:0,y:0,z:0,s:1,sx:1,sy:1,rx:0,ry:0,rz:0,px:0,py:0,sh:26,a:1,dark:0,rough:2.6,...o,i:Q.length});
const type=(t,c,o={})=>Q.push({t,c,x:0,y:0,z:0,s:1,sx:1,sy:1,rx:0,ry:0,rz:0,px:0,py:0,sh:20,a:1,dark:0,size:300,...o,i:Q.length});
function xf(o){const cx=Math.cos(o.rx),sx=Math.sin(o.rx),cy=Math.cos(o.ry),sy=Math.sin(o.ry),cz=Math.cos(o.rz),sz=Math.sin(o.rz),cr=Math.cos(cam.r),sr=Math.sin(cam.r);
  return (x,y)=>{x=(x-o.px)*o.s*o.sx;y=(y-o.py)*o.s*o.sy;let a=x*cz-y*sz,b=x*sz+y*cz,z=0;let y2=b*cx,z2=b*sx;let x3=a*cy+z2*sy,z3=-a*sy+z2*cy;const px=x3+o.x-cam.x,py=y2+o.y-cam.y,pz=z3+o.z-cam.z,k=cam.f/Math.max(pz,1);const u=px*k,v=py*k;return[540+u*cr-v*sr,960+u*sr+v*cr,pz,k]}}
function flush(){Q.sort((a,b)=>b.z-a.z||a.i-b.i);for(const o of Q){const zc=o.z-cam.z;if(zc<60||o.a<=.01||o.s<=.002)continue;const T=xf(o),o0=T(0,0),ox=T(100,0),oy=T(0,100),k=cam.f/zc,near=ss(60,260,zc);
    const aff=[(ox[0]-o0[0])/100,(ox[1]-o0[1])/100,(oy[0]-o0[0])/100,(oy[1]-o0[1])/100,o0[0],o0[1]];
    X.save();X.globalAlpha=o.a*near;const q=o.sh*k*.8;X.shadowColor='rgba(3,7,14,.55)';X.shadowBlur=Math.min(90,q*.9);X.shadowOffsetX=Math.min(70,q*.45);X.shadowOffsetY=Math.min(110,q*.8);
    const sd=cl(o.dark+.55*Math.abs(Math.sin(o.ry))+.3*Math.abs(Math.sin(o.rx)));
    if(o.t){X.setTransform(...aff);X.font=`700 ${o.size}px A`;X.textAlign='center';X.textBaseline='middle';X.fillStyle=o.c;X.fillText(o.t,0,0);X.shadowColor='transparent';X.globalCompositeOperation='source-atop';X.restore();continue}
    const cs=shape(o.d,o.rough),p=new Path2D(),e=new Path2D(),th=cl(2.2*k*(o.th||1),0,7);for(const c of cs){let f=1;for(const[x,y]of c){const s=T(x,y);f?p.moveTo(s[0],s[1]):p.lineTo(s[0],s[1]);f?e.moveTo(s[0]+th*.5,s[1]+th):e.lineTo(s[0]+th*.5,s[1]+th);f=0}p.closePath();e.closePath()}
    X.fillStyle=shade(o.c,-.38-.3*sd);X.fill(e,'evenodd');X.shadowColor='transparent';X.fillStyle=shade(o.c,-.6*sd);X.fill(p,'evenodd');
    PAT.setTransform(new DOMMatrix(aff).translate(o.i*137%900,o.i*71%900).scale(Math.max(.5,1/Math.max(k*o.s,.2)*.8)));X.globalAlpha*=.9;X.fillStyle=PAT;X.fill(p,'evenodd');
    X.globalAlpha=.16*o.a*near;X.strokeStyle='#fff';X.lineWidth=1.3;X.stroke(p);X.restore()}Q=[]}
const shade=(h,k)=>{const n=parseInt(h.slice(1),16);return`rgb(${[n>>16,n>>8&255,n&255].map(v=>Math.round(k<0?v*(1+k):v+(255-v)*k)).join()})`};
let GR,VG;
async function setup(){const img=s=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src='data:image/svg+xml;base64,'+btoa(s)});
  const tx=await img(`<svg xmlns="${NS}" width="1024" height="1024"><filter id="a" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".0049" numOctaves="6" seed="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 .07  0 0 0 0 .05  0 0 0 0 .03  1.5 0 0 0 -.58"/></filter><filter id="b" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" seed="8" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.3 0 0 0 -.66"/></filter><filter id="d" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".5 .9" numOctaves="3" seed="5" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.5 0 0 0 -.68"/></filter><rect width="1024" height="1024" filter="url(#a)" opacity=".26"/><rect width="1024" height="1024" filter="url(#b)" opacity=".5"/><rect width="1024" height="1024" filter="url(#d)" opacity=".7"/></svg>`);
  const t=document.createElement('canvas');t.width=t.height=1024;t.getContext('2d').drawImage(tx,0,0);PAT=X.createPattern(t,'repeat');
  VG=X.createRadialGradient(540,900,500,540,960,1250);VG.addColorStop(0,'rgba(0,0,0,0)');VG.addColorStop(1,'rgba(3,6,14,.62)');await document.fonts.load('700 50px A')}
// ---- reusable paper things ----
const HEAD='M330 1330L330 1130C190 1040 130 880 160 700C195 470 400 330 620 350C820 368 940 500 945 660L1010 830C1022 860 1005 880 965 884L955 960C966 985 955 1000 938 1006C955 1030 945 1046 930 1052C940 1130 900 1170 800 1160L735 1152L745 1330Z';
const BODY='M-50 -95L50 -95L62 60L30 60L26 200L-26 200L-30 60L-62 60Z';
function man(x,y,z,s,c,o={}){const h={x,y,z,s,sh:16,...o};if(o.walk!=null){const a=Math.sin(o.walk)*.34;put('M-24 -6L24 -6L16 150L-16 150Z',c,{...h,y:y+50*s,rz:a,dark:.25});put('M-24 -6L24 -6L16 150L-16 150Z',c,{...h,y:y+50*s,rz:-a});put('M-50 -95L50 -95L62 66L-62 66Z',c,h)}else put(BODY,c,h);put(circ(42),c,{...h,y:y-150*s,sh:10})}
function cup(x,y,z,s,o={}){const q=(d,c,e={})=>put(d,c,{x,y,z,s,sh:20,...o,...e});q('M-8 -130L62 -430L94 -422L34 -130Z',O,{dark:.05});q('M-150 -100L-100 420L100 420L150 -100Z',o.body||C);q('M-142 -10L142 -10L133 90L-133 90Z',o.band||O,{sh:4});q('M-172 -100A172 124 0 0 1 172 -100Z',o.lid||O)}
function rays(x,y,z,n,c,rot,len=2600,k=1,o={}){for(let i=0;i<n;i++){const a=i/n*6.2832,w=3.1416/n*.98;put(poly([0,0],[Math.cos(-w/2)*len,Math.sin(-w/2)*len],[Math.cos(w/2)*len,Math.sin(w/2)*len]),c,{x,y,z,s:k,rz:a+rot,sh:12,...o})}}
function car(x,y,z,s,c,o={}){const q=(d,k,e={})=>put(d,k,{x,y,z,s,sh:14,...o,...e});q(rect(-120,60,54,66),K);q(rect(66,60,54,66),K);q('M-150 90L-150 -6Q-148 -34 -112 -38L-82 -128Q-76 -146 -54 -146L54 -146Q76 -146 82 -128L112 -38Q148 -34 150 -6L150 90Z',c);q('M-92 -46L-68 -120L68 -120L92 -46Z',c==N?M:N,{sh:3});q(rect(-132,2,46,24),c==O?C:O,{sh:3});q(rect(86,2,46,24),c==O?C:O,{sh:3});q(circ(19,-30,-76),C,{sh:2});q('M-52 -46Q-52 -60 -30 -60Q-8 -60 -8 -46Z',C,{sh:2});q('M18 -88L56 -88L50 -46L24 -46Z',O,{sh:2});q('M38 -88L46 -114L52 -112L44 -88Z',O,{sh:0})}
const bubble=(x,y,z,s,c,g,o={})=>{put('M-90 -70Q-90 -110 -50 -110L50 -110Q90 -110 90 -70L90 10Q90 50 50 50L10 50L-34 104L-30 50L-50 50Q-90 50 -90 10Z',c,{x,y,z,s,sh:18,...o});if(g)type(g,c==C?N:C,{x,y:y-26*s,z:z-.5,s,size:118,sh:0,...o})};
function caption(w,age,col='#fff'){const s=w.length>11?76:w.length>8?88:98,k=.9+.1*out(0,.09,age);X.save();X.translate(540,1225);X.scale(k,k);X.font=`700 ${s}px A`;X.textAlign='center';X.lineJoin='round';X.letterSpacing='2px';X.shadowColor='rgba(3,7,14,.6)';X.shadowBlur=22;X.shadowOffsetY=8;X.lineWidth=17;X.strokeStyle=N;X.strokeText(w,0,0);X.shadowColor='transparent';X.fillStyle=col;X.fillText(w,0,0);X.restore()}
