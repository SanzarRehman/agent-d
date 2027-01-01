const TAU=Math.PI*2;const CAM=(x,y,z,r=0,f=1500)=>cam={x,y,z,r,f};
const DUR=50;
// scene list: [start, draw(t = seconds in video)]
const SC=[
[0,t=>{ // head with a closed door, a small man walking up to it
  const p=ss(0,3.9,t);CAM(mix(-120,10,p),mix(150,40,p),mix(-2350,-1330,p),mix(-.05,.0,p));
  put(BIG,C,{z:900,sh:0});put(poly([-1900,-2200],[1900,-2200],[1900,-780],[-1900,560]),N,{z:620});rays(620,-760,760,18,R,t*.05,2600,1,{a:.0});
  put(circ(330),O,{x:470,y:-620,z:760});headDoor(t,0,0);
  put(poly([-2200,2200],[-2200,520],[2200,80],[2200,2200]),O,{z:-20,sh:34});put(poly([-70,306],[70,292],[360,2200],[-360,2200]),C,{x:-10,z:-26,sh:14});
  const w=ss(0,3.7,t);man(-10,mix(900,600,w),mix(-380,-40,w),mix(1.15,.98,w),N,{walk:t*6.2});
}],
[3.45,t=>{ // not because they're lying: the nose grows, then snaps back
  const u=t-3.45,p=ss(0,2,u);CAM(mix(150,250,p),mix(-60,-20,p),mix(-1180,-1280,p),.03);
  put(BIG,O,{z:600,sh:0});rays(-100,-100,520,14,R,.1+u*.06,3000);put(circ(560),C,{x:-60,y:-60,z:330});
  const g=pop(.55,1.15,u)*(1-inn(1.35,1.6,u));put(`M905 720L${1000+g*900} ${800+g*40}Q${1030+g*910} ${842+g*40} ${990+g*900} ${868+g*40}L930 890Z`,C,{x:0,y:0,z:-6,px:540,py:830,sh:22});
  put(HEAD,N,{x:0,y:0,z:0,px:540,py:830,sh:34});put(circ(34),C,{x:190,y:-150,z:-10,sh:5});put(circ(15),N,{x:198,y:-148,z:-12,sh:2});
  put('M0 0Q60 26 130 6L128 20Q60 44 0 14Z',O,{x:268,y:150,z:-10,sh:3});
}],
[5.3,t=>{ // because they don't know: into the keyhole
  const u=t-5.3,p=inn(.9,2.65,u),q=ss(0,1.2,u);CAM(mix(0,0,q),mix(-40,-60,p),mix(mix(-1700,-1480,q),1500,p),mix(-.03,.10,p));
  put(BIG,K,{z:3300,sh:0});type('?',O,{x:0,y:-50,z:2700+0,size:900,s:mix(.9,1.15,p),rz:Math.sin(u*2)*.08,sh:40});
  for(let i=6;i>=0;i--){const c=[O,N,C,D,O,N,C][i],z=330+i*330;put(BIG+hole(1+i*.10),c,{y:-60,z,sh:60,rz:(i%2?1:-1)*(.05+.10*p),rough:3.5})}
  put(BIG+hole(.96),N,{z:120,y:-60,sh:40});put(HEADF+hole(.92),C,{y:-60,z:0,sh:46});
}],
[7.9,t=>{ // a fast-food chain wanted to sell more milkshakes
  const u=t-7.9,p=ss(0,3.3,u);CAM(mix(-300,160,p),mix(-60,10,p),mix(-1950,-1500,p),mix(.05,-.02,p));
  put(BIG,N,{z:900,sh:0});rays(0,-300,820,16,D,u*.10,2800);put(circ(430),O,{y:-430,z:640,s:pop(0,.6,u)});
  for(let r=3;r>=0;r--)for(let k=-4;k<=4;k++){const d=.15+Math.abs(k)*.07+(3-r)*.28,s=pop(d,d+.5,u);cup(k*300+(r%2)*150,330+(1-s)*260,r*240,s*.86,{rz:(1-s)*.5+Math.sin(u*2.4+k+r)*.02,body:(k+r)%3?C:O,band:(k+r)%3?O:N,lid:(k+r)%3?O:C})}
  for(let i=-7;i<=7;i++){const a=i%2?C:O;put('M-80 0L80 0L80 250A80 80 0 0 1 -80 250Z',a,{x:i*158,y:-1010+Math.min(0,(out(0,.5+.02*Math.abs(i),u)-1)*700),z:-60,sh:34,rx:Math.sin(u*1.6+i*.3)*.06})}
  put(rect(-2000,0,4000,1600),O,{y:640,z:-40,sh:40});put(rect(-2000,0,4000,60),C,{y:640,z:-50,sh:10});
}],
[11.0,t=>{ // so they asked customers what to improve
  const u=t-11,p=ss(0,2.6,u);CAM(0,mix(-120,-10,p),mix(-1750,-1350,p),mix(0,.03,p));
  put(BIG,O,{z:1500,sh:0});put(poly([-3000,-3000],[0,-240],[-3000,200]),N,{z:1400});put(poly([3000,-3000],[0,-240],[3000,200]),N,{z:1400});put(poly([-760,-3000],[760,-3000],[0,-240]),C,{z:1380});put(poly([0,-240],[1500,3000],[-1500,3000]),C,{z:1370});
  for(let r=7;r>=0;r--)for(let k=-5;k<=5;k++){const z=r*170-60,x=k*225+(r%2)*112;if(Math.abs(x)<50&&r<1)continue;const h=rnd(r*13+k*7+90),c=h<.22?C:h<.42?O:(r+k)%2?N:D,b=.25+rnd(r*31+k*17)*1.5;man(x,430+Math.sin(u*3+k*2+r)*5,z,1,c);if(h>.38){const s=pop(b,b+.35,u);bubble(x+62,215-rnd(k+r*9)*60,z-8,s*.62,c==C?N:C,rnd(r*3+k)>.5?'?':'!',{rz:(1-s)*-.6})}}
}],
[13.45,t=>{ // they improved it
  const u=t-13.45,p=ss(0,1.7,u);CAM(0,mix(60,-130,p),mix(-1350,-1700,p),mix(.0,-.02,p));
  put(BIG,O,{z:700,sh:0});rays(0,-60,600,18,C,u*.25,2800);[620,500].forEach((r,i)=>put(circ(r),[N,D][i],{y:-60,z:420-i*60,s:pop(0,.45+i*.1,u)}));
  cup(0,240,0,1.35);const st=(i,a)=>pop(.12+i*.15,.12+i*.15+.32,u);
  put('M-230 0Q-250 -80 -160 -96Q-130 -190 -20 -176Q70 -230 130 -140Q240 -140 222 -40Q226 10 180 14L-190 14Q-230 20 -230 0Z',C,{y:60-(1-st(0))*400,z:-30,s:st(0),sh:26});
  put(circ(66),O,{x:-20,y:-165-(1-st(1))*500,z:-50,s:st(1)});put('M-8 0Q10 -90 80 -120L88 -104Q34 -80 12 4Z',N,{x:-20,y:-220-(1-st(1))*500,z:-52,s:st(1),sh:6});
  const star='M0 -60L17 -19L60 -18L26 9L38 52L0 27L-38 52L-26 9L-60 -18L-17 -19Z';[[-330,-250],[330,-210],[-370,120],[372,150],[-220,-470],[230,-480]].forEach(([x,y],i)=>put(star,i%2?O:C,{x,y,z:-60-i*10,s:1.25*st(2+i*.55),rz:u*.7*(i%2?1:-1),sh:24}));
}],
[15.05,t=>{ // nothing changed: flat chart
  const u=t-15.05,p=ss(0,2.1,u);CAM(0,0,mix(-1330,-1560,p),0);
  put(BIG,C,{z:500,sh:0});put(rect(-3000,0,6000,3000),N,{y:470,z:120});for(let i=0;i<5;i++){const h=ss(.05+i*.07,.4+i*.07,u);put(rect(-62,-330,124,330),i==4?O:N,{x:(i-2)*178,y:470,z:60,sy:h,sh:22})}
  const L=ss(.35,1.15,u);put(rect(0,-9,980,18),R,{x:-490,y:40,z:0,sx:Math.max(.01,L),sh:18,rough:1.5});put(circ(30),R,{x:-490+980*L,y:40,z:-6,s:L>0?1:0});
  const f=inn(.0,.75,u);cup(mix(250,420,f),mix(-500,1500,f),-120,.62,{rz:f*2.4});
}],
[17.1,t=>{ // then a researcher stopped asking, and started watching: an eye opens
  const u=t-17.1,o=ss(1.15,2.15,u),p=ss(0,3.3,u);CAM(0,-60,mix(-1700,-1230,p),mix(-.06,0,p));
  put(BIG,O,{z:900,sh:0});rays(0,-60,820,20,N,-u*.05,3000);
  put(BIG,N,{z:500,a:0});const g=mix(6,330,o);const EY=`M-560 0Q-280 ${-g*1.25} 0 ${-g*1.25}Q280 ${-g*1.25} 560 0Q280 ${g*1.15} 0 ${g*1.15}Q-280 ${g*1.15} -560 0Z`;
  put('M-760 0Q-380 -560 0 -560Q380 -560 760 0Q380 520 0 520Q-380 520 -760 0Z',C,{y:-60,z:330,sh:40});put(circ(1),C,{z:320});
  const lx=Math.sin(u*1.7)*34*o;put('M-640 0Q-320 -450 0 -450Q320 -450 640 0Q320 420 0 420Q-320 420 -640 0Z',K,{y:-60,z:300,sh:10});put('M-600 0Q-300 -410 0 -410Q300 -410 600 0Q300 380 0 380Q-300 380 -600 0Z',C,{y:-60,z:280,sh:0});
  put(circ(250),O,{x:lx,y:-60,z:250,sh:22});for(let i=0;i<24;i++)put(rect(-7,-236,14,92),R,{x:lx,y:-60,z:246,rz:i/24*TAU+u*.15,sh:0});put(circ(142),K,{x:lx*1.1,y:-60,z:235,sh:10});cup(lx*1.15,10,222,.36,{sh:8,a:o});put(circ(26),C,{x:lx+70,y:-150,z:215,sh:0});
  const up=mix(18,-470,o),dn=mix(20,430,o);put(`M-900 -900L900 -900L900 0L640 0Q320 ${up} 0 ${up}Q-320 ${up} -640 0L-900 0Z`,N,{y:-60,z:120,sh:40});put(`M-900 900L900 900L900 0L640 0Q320 ${dn} 0 ${dn}Q-320 ${dn} -640 0L-900 0Z`,D,{y:-60,z:130,sh:40});
  for(let i=-4;i<=4;i++)put('M-16 0L16 0L0 -150Z',O,{x:i*120,y:-70+mix(0,-470*(1-(i/5.2)**2),o),z:110,rz:i*.17+(1-o)*Math.PI*0,sh:12,sy:mix(-.8,1,o)});
  const f=inn(.5,1.15,u);[[-330,-560,'?'],[20,-640,'!'],[350,-540,'?']].forEach(([x,y,g],i)=>bubble(x,y+f*(1900+i*200),-60-i*20,.95,i%2?C:O,g,{rz:f*(i-1)*1.3}));
}],
[20.35,t=>{ // in the morning, people bought a milkshake, then drove to work
  const u=t-20.35,p=ss(0,3.6,u),s=out(0,1.6,u);CAM(mix(-60,60,p),mix(-150,-60,p),mix(-1650,-1420,p),0);
  put(BIG,N,{z:2200,sh:0});rays(0,mix(200,-330,s)*1.6,2100,22,D,u*.08,4200,1);put(circ(520),O,{y:mix(900,-470,s),z:2000,sh:50});put(circ(390),C,{y:mix(900,-470,s),z:1990,sh:20});
  for(let i=-9;i<=9;i++){const h=420+rnd(i+40)*620;put(rect(-120,-h,240,h+900),i%2?D:M,{x:i*236,y:130,z:1500+Math.abs(i%3)*60});for(let a=0;a<6;a++)if(rnd(i*9+a)>.45)put(rect(-24,-20,48,40),O,{x:i*236+(a%2?50:-50),y:130-h+110+(a>>1)*110,z:1480,sh:0})}
  put(poly([-4000,0],[4000,0],[4000,4000],[-4000,4000]),R,{y:120,z:1300,sh:30});roadP(u,N,C);
  const cs=[[.2,0],[.9,1],[1.5,0],[2.0,1],[2.5,0],[-.5,1]];cs.forEach(([b,l],i)=>{const k=(u-b+.6)/2.4;if(k<0||k>1)return;const z=mix(-900,1250,out(0,1,k)*.55+k*.45);car((l?1:-1)*150,roadY(z)-60,z,1,[O,C,N][i%3]==N?C:[O,C][i%2])});
}],
[23.85,t=>{ // they weren't buying a drink: the paper cup tears in two
  const u=t-23.85,q=ss(.78,1.75,u);CAM(0,-40,mix(-1350,-1480,ss(0,1.8,u)),0);
  put(BIG,O,{z:600,sh:0});put(circ(560),N,{y:-40,z:300});put(circ(470),D,{y:-40,z:280,sh:10});
  const zig=[[0,-760],[38,-600],[-30,-470],[34,-330],[-36,-190],[30,-50],[-34,90],[36,230],[-28,370],[20,560]];
  for(const s of[-1,1]){const P=zig.map(([x,y])=>[x,y]);const far=s*420;const pg='M'+[...P,[far,560],[far,-760]].map(a=>a.join(' ')).join('L')+'Z';put(pg,C,{x:s*q*250,y:-40+q*q*420,z:s*4,rz:s*q*.5,ry:s*q*.35,px:0,py:400,sh:40,rough:3.2});
    // half of the printed cup, clipped by hand along the tear
    const H=s<0?['M-150 -60L34 -60L-34 90L36 230L10 430L-100 430Z','M-142 30L-8 30L10 150L-133 150Z','M-172 -60Q-165 -160 0 -184L-10 -130L34 -60Z']:['M36 -60L150 -60L100 430L12 430L38 230L-32 90Z','M-6 30L142 30L133 150L12 150Z','M2 -184Q165 -160 172 -60L36 -60L-8 -130Z'];H.forEach((d,i)=>put(d,[N,O,O][i],{x:s*q*250,y:-40+q*q*420,z:s*4-3-i,rz:s*q*.5,ry:s*q*.35,px:0,py:400,sh:5,rough:1.6}))
    if(s>0)put('M40 -190L92 -470L124 -464L74 -184Z',O,{x:s*q*250,y:-40+q*q*420,z:0,rz:s*q*.5,ry:s*q*.35,px:0,py:400,sh:5})}
}],
[25.65,t=>{ // they were buying company, for a long, boring road
  const u=t-25.65,p=ss(0,3.7,u);CAM(mix(-40,10,p),mix(40,-40,p),mix(-1180,-1500,p),0);
  put(BIG,C,{z:2400,sh:0});put(circ(300),O,{x:0,y:-560,z:2200});rays(0,-560,2300,16,'#e3cfa4',u*.05,3600,1,{sh:4});
  for(let i=-6;i<=6;i++)put('M-420 300L-160 -60L-40 20L120 -190L420 300Z',i%2?M:D,{x:i*520,y:20,z:1700-(i%2)*80,s:1.1+rnd(i+9)*.5});
  put(poly([-5000,0],[5000,0],[5000,4000],[-5000,4000]),R,{y:120,z:1300,sh:30});roadP(u*1.3,N,C,40);
  for(let i=0;i<9;i++){const z=1250-((u*520+i*240)%2160),s0=z>-40?1:0;for(const s of[-1,1]){put(rect(-9,-260,18,420),K,{s:s0,x:s*620,y:roadY(z)-120,z,sh:10});put(rect(-70,-250,140,16),K,{s:s0,x:s*620,y:roadY(z)-120,z:z-1,sh:6})}}
  // car frame seen from the back seat
  const F='M-2200 -2600L2200 -2600L2200 2600L-2200 2600Z'+'M-500 -520Q-470 -600 -380 -606L380 -606Q470 -600 500 -520L560 190Q560 250 490 250L-490 250Q-560 250 -560 190Z';put(F,N,{z:-60,y:-40,sh:60});put(rrect(-120,-590,240,74,26),K,{y:-40,z:-90,sh:20});
  put(poly([-2000,0],[2000,0],[2000,2000],[-2000,2000]),D,{y:232,z:-70,sh:30});const b=Math.sin(u*5)*5;
  put(circ(150)+circ(118),K,{x:-250,y:250,z:-100,rz:Math.sin(u*1.3)*.15});
  put('M-250 560Q-250 190 -90 176L-40 170L-40 120L40 120L40 170L90 176Q250 190 250 560Z',O,{x:-255,y:60+b,z:-168,sh:34});put('M-122 10Q-136 -136 0 -138Q136 -136 122 10Q112 104 60 118L-60 118Q-112 104 -122 10Z',K,{x:-255,y:50+b,z:-174,sh:24});put(circ(22,-126,14),O,{x:-255,y:50+b,z:-173,sh:4});put(circ(22,126,14),O,{x:-255,y:50+b,z:-173,sh:4});
  const lean=ss(1,2.2,u);cup(262-lean*14,330-b*.8,-172,1.12,{rz:-.10*lean+Math.sin(u*5+1)*.012});
  put('M-210 640L-190 -40Q-180 -110 -100 -112L100 -112Q180 -110 190 -40L210 640Z',M,{x:-255,y:470,z:-215,sh:40});put('M-210 640L-190 -40Q-180 -110 -100 -112L100 -112Q180 -110 190 -40L210 640Z',M,{x:262,y:620,z:-216,sh:40});
}],
[29.45,t=>{ // nobody buys the thing
  const u=t-29.45;CAM(0,mix(-20,-60,ss(0,2,u)),mix(-1900,-1500,ss(0,2,u)),0);
  put(BIG,K,{z:700,sh:0});put(poly([-260,-2400],[260,-2400],[620,560],[-620,560]),D,{z:420,sh:0});put(rect(-3000,0,6000,2400),N,{y:330,z:260});put('M-420 0A420 92 0 1 1 420 0A420 92 0 1 1 -420 0Z',M,{y:430,z:200,sh:0});
  put(rect(-210,0,420,1100),C,{y:240,z:60,sh:40});put(rect(-250,0,500,56),O,{y:220,z:40,sh:20});cup(0,-140,0,.86);
  put('M0 -40L40 0L0 40L-40 0Z',C,{x:0,y:0,z:0,a:0});const s=pop(.55,.95,u);put('M-96 -44L60 -44L60 44L-96 44L-136 0Z',O,{x:330,y:-190,z:-40,s:s*1.05,rz:-.12+Math.sin(u*2)*.05,sh:20});[[-62,8],[-46,14],[-24,6],[-10,18],[16,8],[32,12]].forEach(([q,w])=>put(rect(q,-26,w,52),N,{x:330,y:-190,z:-42,s:s*1.05,rz:-.12+Math.sin(u*2)*.05,sh:0,rough:.6}));put(circ(10,-98),N,{x:330,y:-190,z:-43,s:s*1.05,rz:-.12+Math.sin(u*2)*.05,sh:0});
}],
[31.25,t=>{ // they buy what the thing does to their day: a day unfolds from the cup
  const u=t-31.25,g=pop(.15,1.35,u),p=ss(0,2.9,u);CAM(0,-60,mix(-1480,-1750,p),mix(0,.05,p));
  put(BIG,N,{z:900,sh:0});rays(0,-60,700,18,O,u*.16,2600,Math.max(.01,out(.1,1.1,u)));rays(0,-60,690,18,R,u*.16+.087,2600,Math.max(.01,out(.25,1.3,u))*.001);
  [[560,C],[450,N],[345,O],[235,C]].forEach(([r,c],i)=>put(circ(r),c,{y:-60,z:420-i*90,s:pop(.05+i*.08,.75+i*.1,u),sh:36}));
  const it=[(o)=>{put(circ(58),O,o);for(let i=0;i<8;i++)put(rect(-9,-104,18,34),O,{...o,rz:i*.785+u})},(o)=>{put(circ(78),N,{...o});put(circ(62),C,{...o,z:o.z-1,sh:3});put(rect(-6,-46,12,50),N,{...o,z:o.z-2,sh:2,rz:u*.6});put(rect(-5,-34,10,38),O,{...o,z:o.z-3,sh:2,rz:u*3})},(o)=>put('M0 70C-120 -10 -90 -90 -36 -90C-14 -90 0 -70 0 -56C0 -70 14 -90 36 -90C90 -90 120 -10 0 70Z',O,o),(o)=>{put('M-95 40Q-110 -20 -50 -26Q-34 -84 24 -70Q70 -72 74 -20Q118 -10 96 40Z',N,o)},(o)=>{put(circ(34,-26,44)+'',N,o);put('M0 44L8 -84L20 -84L16 44Z',N,o);put('M8 -84Q60 -74 62 -20Q46 -46 14 -46Z',N,o)},(o)=>{put(rrect(-84,-52,168,112,16),N,o);put(rect(-34,-84,68,40),N,{...o,z:o.z+1});put(rect(-84,-4,168,14),C,{...o,z:o.z-1,sh:0})}];
  it.forEach((f,i)=>{const a=i/6*TAU-1.395+u*.18,s=pop(.55+i*.13,.95+i*.13,u);{put(circ(118),C,{x:Math.cos(a)*452,y:-60+Math.sin(a)*452,z:70,s,sh:30});put(ring(112,104),O,{x:Math.cos(a)*452,y:-60+Math.sin(a)*452,z:69,s,sh:0});f({x:Math.cos(a)*452,y:-60+Math.sin(a)*452,z:60,s:s*.80,rz:Math.sin(u+i)*.08,sh:12})}});cup(0,20,-60,.72);
}],
[34.15,t=>{ // so stop asking what your client wants: the questions fall away
  const u=t-34.15,f=u-.45,p=ss(0,3.2,u);CAM(0,-40,mix(-1420,-1620,p),mix(-.03,.02,p));
  put(BIG,O,{z:900,sh:0});put(poly([-3000,-3000],[3000,-3000],[3000,-900],[-3000,500]),C,{z:700});put(rect(-3000,0,6000,3000),R,{y:520,z:200});man(0,300,0,1.55,N,{sh:34});put('M-30 -95L30 -95L10 -60L16 40L0 62L-16 40L-10 -60Z',O,{x:0,y:300,z:-6,s:1.55,sh:3});
  for(let i=0;i<26;i++){const a=i/26*TAU*2.6,r=330+(i%4)*120+rnd(i)*60,x=Math.cos(a)*r,y=-60+Math.sin(a)*r*1.25-100,b=f-.1-rnd(i+5)*.35,d=b>0?b*b*1700:0,c=i%3?N:C;type('?',i%3==0?O:i%3==1?N:D,{x:x+Math.sin(u*2+i)*8*(b<0),y:y+d,z:-120+(i%5)*70,size:190+rnd(i+70)*190,rz:(rnd(i+33)-.5)*.9+(b>0?b*(rnd(i)-.5)*4:0),sh:22})}
}],
[36.95,t=>{ // ask what their morning feels like: curtains open
  const u=t-36.95,o=ss(.1,1.5,u),s=out(.2,2.6,u),p=ss(0,3.2,u);CAM(0,-60,mix(-1750,-1330,p),0);
  put(BIG,C,{z:2000,sh:0});rays(0,mix(500,-180,s),1900,20,'#f4a04e',u*.07,3600);put(circ(360),O,{y:mix(900,-190,s),z:1700,sh:40});put('M-3000 300Q-1500 -60 0 220Q1500 420 3000 60L3000 3000L-3000 3000Z',M,{z:1300});put('M-3000 420Q-1000 620 0 380Q1400 160 3000 460L3000 3000L-3000 3000Z',D,{z:1000});
  for(let i=0;i<3;i++){const x=-700+u*120+i*300;put('M-60 0Q-30 -34 0 0Q30 -34 60 0Q30 -14 0 14Q-30 -14 -60 0Z',N,{x,y:-430-i*70+Math.sin(u*3+i)*14,z:900,sy:1+.3*Math.sin(u*9+i*2),sh:10})}
  put('M-2600 -2600L2600 -2600L2600 2600L-2600 2600Z'+rect(-430,-640,408,520)+rect(22,-640,408,520)+rect(-430,-76,408,520)+rect(22,-76,408,520),N,{z:200,sh:60});put(rect(-540,0,1080,60),O,{y:470,z:150,sh:30});
  for(const s2 of[-1,1])for(let i=0;i<6;i++){const w=mix(96,30,o),x=s2*(mix(40,395,o)+i*w);put(`M-56 -760L56 -760Q${60} 0 ${50+i*2} 640L-${50} 640Q-60 0 -56 -760Z`,i%2?O:R,{x,y:-40,z:60-i*6,rz:Math.sin(u*2+i)*.008,sh:26})}
  man(-120,500,-60,1.5,C,{sh:34});put(rect(-3000,0,6000,2000),D,{y:780,z:-120,sh:40});
}],
[40.1,t=>{ // that is where every good brand begins: the door opens
  const u=t-40.1,p=ss(0,1.6,u),q=inn(1.5,3.15,u);CAM(mix(-90,-30,p)*(1-q)+q*-20,mix(40,-60,p)*(1-q)+q*-110,mix(mix(-1750,-1350,p),20,q),0);
  put(BIG,C,{z:900,sh:0});put(poly([-1900,-2200],[1900,-2200],[1900,-780],[-1900,560]),N,{z:620});put(circ(330),O,{x:470,y:-620,z:760});rays(-20,-110,500,20,O,u*.1,2200,Math.max(.01,ss(.5,1.6,u)));headDoor(t,ss(.35,1.5,u),1);const w=ss(.9,2.5,u);man(20,mix(40,-16,w),88,mix(.52,.34,w),N,{walk:t*6.2,a:1-ss(.85,1,w),sh:8});
  put(poly([-2200,2200],[-2200,600],[2200,160],[2200,2200]),O,{z:60});
}],
[43.2,t=>{ // inside: Hariken
  const u=t-43.2,p=ss(0,6.8,u);CAM(0,mix(0,-20,p),mix(-1180,-1420,out(0,1.6,u))-p*40,0);
  put(BIG,O,{z:900,sh:0});rays(0,-210,800,24,R,u*.05,3000,1,{sh:20});[[640,N,420],[548,C,330],[500,N,250]].forEach(([r,c,z],i)=>put(circ(r),c,{y:-210,z,s:pop(i*.07,.5+i*.09,u),sh:44}));
  for(let i=0;i<36;i++){const a=i/36*TAU+u*.05;put(rect(-8,-470,16,i%3?24:48),i%3?M:O,{y:-210,z:230,rz:a,s:pop(.3,.8,u),sh:6})}
  const s=pop(.28,.8,u);LOGO.forEach((g,i)=>{const b=.24+i*.045,k=pop(b,b+.4,u);put(g.d,i==LOGO.length-1?O:C,{x:g.cx,y:-215+(1-k)*120,z:60-i,px:g.px,py:g.py,s:g.s*k,sh:20/g.s*g.s,rough:g.r,rz:(1-k)*.5,th:.8})});
  const L=(w,y,sz,c,b)=>{const a=ss(b,b+.45,u);if(a>0){X.globalAlpha=1}type(w,c,{y:y+(1-a)*40,z:-30,size:sz,a,sh:12})};L('We start inside the mind.',545,76,N,1.75);L('hariken.bd',665,56,N,2.7);
}]];
const HEADF='M0 -560C250 -560 400 -380 400 -130C400 30 360 120 320 210C290 330 220 440 130 480L130 760L-130 760L-130 480C-220 440 -290 330 -320 210C-360 120 -400 30 -400 -130C-400 -380 -250 -560 0 -560Z';
function hole(s){return`M${-88*s} ${250*s}L${-46*s} ${20*s}A${112*s} ${112*s} 0 1 1 ${46*s} ${20*s}L${88*s} ${250*s}Z`}
function headDoor(t,o,lit){const h={px:540,py:830};put(HEAD+circ(226,560,720),N,{...h,z:0,sh:44});put(circ(300),lit?C:D,{x:20,y:-110,z:140,sh:20});
  if(lit)put(circ(205),O,{x:20,y:-110,z:136,sh:0});const A='M-118 200L-118 -10A118 118 0 0 1 118 -10L118 200Z';put(A,lit?C:K,{x:20,y:-90,z:110,sh:10});if(lit)put('M-90 200L-90 -10A90 90 0 0 1 90 -10L90 200Z','#fff3d6',{x:20,y:-90,z:106,sh:0});
  put(rect(-330,0,660,300),C,{x:20,y:92,z:90,sh:20});
  put(A,O,{x:20-118,y:-90,z:84,px:-118,ry:o*1.75,sh:24});put(circ(13),C,{x:20-118,y:-90,z:80,px:-118-78*0,ry:o*1.75,sh:6,px:-118-0,py:0,a:0});
  if(o<.05)put(circ(14),C,{x:100,y:-20,z:78,sh:6});
}
const roadY=z=>{const k=(1300-z)/1300;return 130+k*330};
function roadP(u,c,l,zn=-1100){const A=-1.322,L=(1300-Math.max(-1250,cam.z+140))/Math.sin(-A);put(rect(-430,0,860,L),c,{y:130,z:1300,rx:A,sh:0,rough:1});for(const q of[-392,380])put(rect(q,0,12,L),l,{y:130,z:1299,rx:A,sh:0,rough:1});
  for(let i=0;i<12;i++){const z=1280-((u*900+i*190)%2280);put(rect(-13,0,26,96),l,{s:z>zn?1:0,y:roadY(z),z,rx:A,sh:0,rough:1})}}
let LOGO=[];
function strips(k){ // paper strips crossing the screen; k 0..1, fully covered at .5
  if(k<=0||k>=1)return;const q=Q;Q=[];cam={x:0,y:0,z:-1500,r:0,f:1500};[N,O,C,N].forEach((c,i)=>{const e=k*1.5-i*.11,x=mix(-3050,3050,cl(e*.92));put(poly([-1000,-1500],[1000,-1500],[700,1500],[-1300,1500]),c,{x:mix(-2600,2600,ss(0,1,cl(k*1.25-i*.075))),z:-i*6,sh:60,rough:5})});flush();Q=q}
const WIPE=[11.0,15.05,20.35,29.45,34.15,36.95];
function draw(t){X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.fillStyle=K;X.fillRect(0,0,W,H);let i=SC.length-1;while(SC[i][0]>t)i--;SC[i][1](t);flush();
  for(const w of WIPE)strips((t-w+.30)/.60);
  X.fillStyle=VG;X.fillRect(0,0,W,H);
  const u=t-.6;if(t<43.2){let a=null;for(let j=0;j<WORDS.length;j++)if(WORDS[j][1]<=u+.03)a=j;if(a!=null){const n=WORDS[a+1],end=Math.min(n?n[1]:99,WORDS[a][2]+.38);if(u<end)caption(WORDS[a][0].toUpperCase().replace(/[.,]/g,''),u-WORDS[a][1]+.03)}}
  const b=1-ss(0,.35,t)+ss(49.55,49.98,t);if(b>0){X.fillStyle=`rgba(6,13,24,${b})`;X.fillRect(0,0,W,H)}}
