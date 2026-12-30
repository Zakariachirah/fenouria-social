// Reel FENOURIA de 20 s : accroche (0-4), trois scènes de 4 s, signature (16-20). Entrée : window.POST.
const DUREE=20,FPS=30,cv=document.getElementById('c'),g0=cv.getContext('2d'),off=new OffscreenCanvas(1080,1920),g=off.getContext('2d');
const P=Object.fromEntries(Object.entries(LETTERS).map(([k,d])=>[k,new Path2D(d)]));
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lp=(a,b,k)=>a+(b-a)*k,out=x=>1-Math.pow(1-cl(x),4),io=x=>{x=cl(x);return x<.5?8*x**4:1-Math.pow(-2*x+2,4)/2},back=x=>{x=cl(x);const c=1.4;return 1+(c+1)*(x-1)**3+c*(x-1)**2};
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),mix=(a,b,k)=>{a=rgb(a);b=rgb(b);return '#'+a.map((v,i)=>Math.round(lp(v,b[i],k)).toString(16).padStart(2,'0')).join('')};
const FONDS={marque:INK,web:WHITE,ia:INK,image:BLUE,com:CORAL,mot:BLUE},LARGE={marque:640,web:640,ia:620,image:580,com:640},CY=1290;
const place=(id,W,cy,t0,tout)=>(l,t)=>{const f=FIGURES[id],k=W/f.w,o=f.mods[l];let x=(o.x-f.w/2)*k,y=(o.y-f.h/2)*k;
  if(f.orbit&&l!=='O'){const a=(t-t0)*.4-.25,c=Math.cos(a),s=Math.sin(a);[x,y]=[x*c-y*s,x*s+y*c]}
  return{x:540+x,y:cy+y,s:o.s*k,r:o.q*Math.PI/2,c:tout&&o.c===INK?tout:o.c}};
let DEC=0;   // accroche longue : les lettres descendent
const seed=[[-290,-170,.9,1],[150,-220,-.7,2],[-40,60,.6,3],[330,-10,-1,4],[-310,210,-.8,5],[70,340,1.1,6],[330,280,.7,7],[-210,480,-.6,8]];
const vrac=(l,t,i)=>{const[a,b,w,n]=seed[i],e=lp(.55,1,back((t+.12)/.45));return{x:540+a*e+Math.sin(n*2+t*1.6)*40,y:1260+DEC+b*e*(DEC>200?.62:DEC?.8:1)+Math.cos(n+t*1.4)*46,s:(190+n%3*34)*e,r:w*(1.2+t*1.3),c:[INK,WHITE,INK,WHITE,INK,INK,WHITE,INK][i]}};
const sc=POST.scenes;
const ET=[[0,vrac,0,0],...sc.map((s,i)=>[4+i*4,place(s.figure,LARGE[s.figure],CY,4+i*4),.025,.55]),[16,place('mot',820,640,16,WHITE),.03,.6]];
const at=(n,l,t,i)=>{const[s,f,st,d]=ET[n];if(!n)return f(l,t,i);const u=(t-s-i*st)/d;if(u<=0)return at(n-1,l,t,i);const b=f(l,t,i);if(u>=1)return b;const a=at(n-1,l,t,i),k=io(u),kc=cl(u*7),v=i%2?1:-1;
  return{x:lp(a.x,b.x,k),y:lp(a.y,b.y,k)+Math.sin(Math.PI*cl(k))*70*-v,s:lp(a.s,b.s,k),r:lp(a.r%(Math.PI*2),b.r,k)+v*Math.PI/2*(1-k)*.9,c:mix(a.c,b.c,kc)}};
const mod=(l,o)=>{if(o.s<=0)return;g.save();g.translate(o.x,o.y);g.rotate(o.r);g.scale(o.s/100,o.s/100);g.translate(-50,-50);g.fillStyle=o.c;g.fill(P[l],'evenodd');g.restore()};
const font=(s,w)=>{g.font=`${w} ${s}px SG`;g.letterSpacing=w>600?(-.028*s)+'px':'0px'};
const lier=x=>x.replace(/ ([:;?!»])/g,'\u00a0$1').replace(/« /g,'«\u00a0');
const couper=(txt,s,w,L)=>{font(s,w);txt=lier(txt);const r=[];let c='';for(const m of txt.split(' ')){const n=c?c+' '+m:m;if(g.measureText(n).width>L&&c){r.push(c);c=m}else c=n}r.push(c);return r};
const erreurs=[];
const ajuster=(txt,max,min,w,L,lignes)=>{for(let s=max;s>=min;s-=4){const r=couper(txt,s,w,L);if(r.length<=lignes&&r.every(x=>g.measureText(x).width<=L)){let e=r;for(let l=L-20;l>L*.5;l-=20){const q=couper(txt,s,w,l);if(q.length>r.length||q.some(x=>g.measureText(x).width>l))break;e=q}return[e,s]}}erreurs.push(txt);return[couper(txt,min,w,L),min]};
// Chaque mot monte derrière un masque.
const ecrire=(L,y,s,c,t,w=800,x0=96,lh=1.04,vite=.045)=>{font(s,w);g.textAlign='left';g.fillStyle=c;let n=0;const sp=g.measureText(' ').width;L.forEach((ligne,j)=>{let x=x0;for(const m of ligne.split(' ')){const k=out((t-n*vite)/.34);n++;const wd=g.measureText(m).width;if(k>0){g.save();g.beginPath();g.rect(x-20,y+j*s*lh-s*.94,wd+50,s*1.24);g.clip();g.fillText(m,x,y+j*s*lh+(1-k)*s*1.2);g.restore()}x+=wd+sp}})};
// Arabe : ligne entière, de droite à gauche, qui monte derrière un masque.
const fontAr=(s,w)=>{g.font=`${w} ${s}px AL,SG`;g.letterSpacing='0px'};
const couperAr=(txt,s,w,L)=>{fontAr(s,w);const r=[];let c='';for(const m of txt.split(' ')){const n=c?c+' '+m:m;if(g.measureText(n).width>L&&c){r.push(c);c=m}else c=n}r.push(c);return r};
const ajusterAr=(txt,max,min,w,L,lignes)=>{for(let s=max;s>=min;s-=4){const r=couperAr(txt,s,w,L);if(r.length<=lignes&&r.every(x=>g.measureText(x).width<=L)){let e=r;for(let l=L-20;l>L*.5;l-=20){const q=couperAr(txt,s,w,l);if(q.length>r.length||q.some(x=>g.measureText(x).width>l))break;e=q}return[e,s]}}erreurs.push(txt);return[couperAr(txt,min,w,L),min]};
const ecrireAr=(L,y,s,c,t,w=800,lh=1.34)=>{g.save();fontAr(s,w);g.direction='rtl';g.textAlign='right';g.fillStyle=c;L.forEach((ligne,j)=>{const k=out((t-j*.1)/.4);if(k<=0)return;g.save();g.beginPath();g.rect(60,y+j*s*lh-s*1.05,960,s*1.55);g.clip();g.fillText(ligne,984,y+j*s*lh+(1-k)*s*1.4);g.restore()});g.restore()};
const rr=(x,y,w,h,r,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,Math.min(r,w/2,h/2));g.fill()};
const plaques=(id,W,cy,t,bg)=>{const f=FIGURES[id],k=W/f.w;(f.plates||[]).forEach((p,j)=>{const e=back((t-.1-j*.05-(id==='com'&&j>1?.3:0))/.36);if(e<=0)return;const x=540+(p.x-f.w/2)*k,y=cy+(p.y-f.h/2)*k;rr(x-p.w*k*e/2,y-p.h*k*e/2,p.w*k*e,p.h*k*e,p.r*k,p.c===bg?WHITE:p.c)})};
let T,TA,TX;
const fond=c=>{g.fillStyle=c;g.fillRect(0,0,1080,1920)};
function draw(t){
  const n=t>=16?4:Math.floor(t/4),u=t-n*4,s=n>0&&n<4?sc[n-1]:null,bg=n===0?CORAL:n===4?INK:FONDS[s.figure],enc=bg===INK?WHITE:INK;fond(bg);
  if(s)plaques(s.figure,LARGE[s.figure],CY,u,bg);
  const M=Object.fromEntries(WORD.map((l,i)=>[l,at(n,l,t,i)]));
  // Rebond léger sur chaque temps, d'une lettre à l'autre.
  if(u>.9)WORD.forEach((l,i)=>{const b=((u*2-i*.09)%2+2)%2;M[l].s*=1+.07*Math.exp(-b*4.5)*(b<.02?b/.02:1)});
  if(s&&s.figure==='ia'){const e=cl((u-.45)/.3);FIGURES.ia.links.forEach(([a,b],j)=>{const B=M[b],O=M[a],d=Math.hypot(B.x-O.x,B.y-O.y)||1,A={x:O.x+(B.x-O.x)/d*O.s*.5,y:O.y+(B.y-O.y)/d*O.s*.5};g.strokeStyle='#5d5370';g.lineWidth=7;g.beginPath();g.moveTo(A.x,A.y);g.lineTo(lp(A.x,B.x,e),lp(A.y,B.y,e));g.stroke();const q=(u*1.2+j*.31)%1;if(u>.6){g.fillStyle=CORAL;g.beginPath();g.arc(lp(A.x,B.x,q),lp(A.y,B.y,q),13,0,7);g.fill()}})}
  (s&&s.figure==='ia'?['F','E','N','U','R','I','A','O']:WORD).forEach(l=>mod(l,M[l]));
  if(n===0){const y=300,z=y+(T[0].length-1)*T[1]*1.04;ecrire(T[0],y,T[1],INK,t+.14);ecrireAr(TA[0],z+T[1]*.35+TA[1]*1.35,TA[1],WHITE,t+.02)}
  else if(s){const[a,b,c,d]=TX[n-1];let y=300;ecrire(a[0],y,a[1],enc,u-.02);y+=(a[0].length-1)*a[1]*1.04+b[1]*1.55;ecrire(b[0],y,b[1],enc,u-.3,500,98,1.26,.03);y+=(b[0].length-1)*b[1]*1.26+c[1]*1.4+64;
    const e2=bg===INK?BLUE:INK;ecrireAr(c[0],y,c[1],e2,u-.12);y+=(c[0].length-1)*c[1]*1.34+d[1]*1.75;ecrireAr(d[0],y,d[1],e2,u-.4,500,1.5)}
  else{ecrire(['fenouria.com'],1010,112,CORAL,u-.5);ecrire(TX[3][0],1120,TX[3][1],WHITE,u-.75,500,98,1.3,.03);ecrireAr(TX[3][2],1120+(TX[3][0].length-1)*TX[3][1]*1.3+110,TX[3][3],BLUE,u-.85,500,1.5)}
}
window.pret=(async()=>{await Promise.all(['800 90px SG','500 50px SG','800 90px AL','500 50px AL'].map(f=>document.fonts.load(f,f.endsWith('AL')?'سلام':undefined)));T=ajuster(POST.titre,124,84,800,888,3);TA=ajusterAr(POST.titre_ar,100,68,800,888,3);DEC=[0,0,0,0,0,130,250][T[0].length+TA[0].length]||0;
  // Les quatre textes d'une scène grandissent ensemble tant qu'ils restent au-dessus de la figure.
  const hauteur=([a,b,c,d])=>a[0].length*a[1]*1.04+b[0].length*b[1]*1.26+c[0].length*c[1]*1.34+d[0].length*d[1]*1.5+190;
  TX=sc.map(s=>{for(let k=1.3;;k-=.05){const n=erreurs.length,r=[ajuster(s.titre,96*k,60,800,888,2),ajuster(s.texte,52*k,40,500,880,2),ajusterAr(s.titre_ar,84*k,54,800,888,2),ajusterAr(s.texte_ar,48*k,36,500,880,2)];if(erreurs.length>n)return r;if(hauteur(r)<=760)return r;if(k<.75){erreurs.push(s.titre);return r}}});
  TX.push([...ajuster(POST.fin,54,42,500,880,3),...ajusterAr(POST.fin_ar,50,38,500,880,3)]);return erreurs})();
// Flou de mouvement : moyenne de plusieurs instants dans la demi-image.
window.image=(f,N=5)=>{g0.globalAlpha=1;for(let i=0;i<N;i++){draw(f/FPS+i/N*.55/FPS);g0.globalAlpha=1/(i+1);g0.drawImage(off,0,0)}};
