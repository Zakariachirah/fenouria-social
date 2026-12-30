// Dessine un carrousel FENOURIA. Entrée : window.POST. Une section de 1080 x 1350 par diapositive.
// Espaces insécables avant la ponctuation française ; les mots à trait d'union ne se coupent pas.
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/ ([:;?!»])/g,'\u00a0$1').replace(/« /g,'«\u00a0').replace(/[^\s<>]+-[^\s<>]+/g,'<span style="white-space:nowrap">$&</span>');
const FOND={encre:INK,bleu:BLUE,blanc:WHITE,corail:CORAL};
const sombre=f=>f==='encre';
const lettre=(l,x,y,s,c,q=0)=>`<svg class="g" style="left:${x}px;top:${y}px" width="${s}" height="${s}" viewBox="0 0 100 100"><path fill="${c}" fill-rule="evenodd" transform="rotate(${q*90} 50 50)" d="${LETTERS[l]}"/></svg>`;
// Chaque figure a été dessinée pour certains fonds : on recolore ce qui disparaîtrait.
const figure=(id,L,cy,fond)=>{const f=FIGURES[id],k=L/f.w,X=x=>540+(x-f.w/2)*k,Y=y=>cy+(y-f.h/2)*k,bg=FOND[fond];let h='';
  const plaque=p=>{let c=p.c;if(fond==='bleu')c=c===BLUE?WHITE:(id==='web'?BLUE:WHITE);if(fond==='blanc'&&id!=='web')c=BLUE;return `<rect x="${X(p.x-p.w/2)}" y="${Y(p.y-p.h/2)}" width="${p.w*k}" height="${p.h*k}" rx="${p.r*k}" fill="${c}"/>`};
  if(f.links)h+=f.links.map(([a,b])=>`<line x1="${X(f.mods[a].x)}" y1="${Y(f.mods[a].y)}" x2="${X(f.mods[b].x)}" y2="${Y(f.mods[b].y)}" stroke="${sombre(fond)?'#5d5370':INK}" stroke-width="6"/>`).join('');
  if(f.plates)h+=f.plates.map(plaque).join('');
  for(const l of WORD){const o=f.mods[l];let c=o.c;if(!f.plates){if(sombre(fond)&&c===INK)c=WHITE;if(!sombre(fond)&&c!==CORAL)c=INK}if(c===bg)c=INK;
    if(f.links&&l==='O')h+=`<circle cx="${X(o.x)}" cy="${Y(o.y)}" r="${o.s*k*.5}" fill="${c}"/><circle cx="${X(o.x)}" cy="${Y(o.y)}" r="${o.s*k*.16}" fill="${bg}"/>`;
    else h+=`<g transform="translate(${X(o.x)} ${Y(o.y)}) rotate(${o.q*90}) scale(${o.s*k/100}) translate(-50 -50)"><path fill="${c}" fill-rule="evenodd" d="${LETTERS[l]}"/></g>`}
  return `<svg class="g" style="left:0;top:0" width="1080" height="1350">${h}</svg>`};
const ar=x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const bloc=(cl,x,y,w,size,txt,max,min)=>`<div class="${cl}" data-max="${max}" data-min="${min}" style="left:${x}px;top:${y}px;width:${w}px;font-size:${size}px">${/\bar\b/.test(cl)?ar(txt):esc(txt)}</div>`;
const logo=f=>`<div class="logo">${sombre(f)||f==='corail'&&0?LOGO.sombre:LOGO.clair}</div>`;
const suite=['F','E','N','O','U','R','I','A'];
// Français en haut, arabe en bas, séparés par une lettre du logo.
const trait=(f,i)=>`<div class="trait"><svg viewBox="0 0 100 100"><path fill="${CORAL}" fill-rule="evenodd" d="${LETTERS[suite[(i*3+POST.graine)%8]]}"/></svg></div>`;
const pile=h=>`<div class="pile" data-max="1058" data-min="0.8">${h}</div>`;
const accent=f=>f==='encre'?BLUE:INK;
const GENRES={
  idee:(d,f,i,cl='',st='')=>pile(`<div class="moitie"><div class="t">${esc(d.titre)}</div><div class="p ${cl}" style="${st}">${esc(d.texte)}</div></div>${trait(f,i)}<div class="moitie" style="color:${accent(f)}"><div class="t ar">${ar(d.titre_ar)}</div><div class="p ar ${cl}" style="${st}">${ar(d.texte_ar)}</div></div>`),
  exemple:(d,f,i)=>GENRES.idee(d,f,i,'bulle',`background:${f==='blanc'?BLUE:WHITE};color:${INK}`),
  liste:(d,f)=>pile(`<div class="duo"><div class="t">${esc(d.titre)}</div><div class="t ar" style="color:${accent(f)}">${ar(d.titre_ar)}</div>${d.lignes.map((l,j)=>`<div class="ligne">${esc(l)}</div><div class="ligne ar" style="color:${accent(f)}">${ar(d.lignes_ar[j])}</div>`).join('')}</div>`),
};
const S=[];const ORDRE=POST.fonds;
const vif=f=>f==='encre'?CORAL:INK;
S.push([ORDRE[0],bloc('t',96,196,888,110,POST.titre,350,72)+`<div style="left:0;top:0;color:${vif(ORDRE[0])}">${bloc('t ar abs',96,570,888,88,POST.titre_ar,250,58)}</div>`+figure(POST.figure,560,1060,ORDRE[0])]);
POST.diapos.forEach((d,i)=>{const f=ORDRE[(i+1)%ORDRE.length];S.push([f,GENRES[d.genre](d,f,i)])});
const ff=ORDRE[(POST.diapos.length+1)%ORDRE.length];
S.push([ff,bloc('t',96,196,888,92,POST.fin,POST.source?230:300,60)+`<div style="left:0;top:0;color:${vif(ff)}">${bloc('t ar abs',96,POST.source?450:520,888,76,POST.fin_ar,POST.source?210:230,52)}</div>`+(POST.source?bloc('p',96,680,888,34,`Source : ${POST.source.nom}, ${POST.source.date_fr}`,100,28):'')+figure('mot',POST.source?760:820,POST.source?975:960,ff)+
  bloc('t',96,1205,440,58,'06 63 54 55 08',90,58)+`<div class="p" style="right:96px;top:1203px;font-size:46px">fenouria.com</div>`]);
document.body.innerHTML=S.map(([f,h],i)=>`<section id="d${i+1}" style="background:${FOND[f]};color:${sombre(f)?WHITE:INK}">${logo(f)}${h}</section>`).join('');
// Ajuste chaque texte à sa place ; signale ce qui ne tient pas.
window.pret=document.fonts.ready.then(async()=>{await Promise.all(['800 90px SG','700 46px SG','500 46px SG','800 90px AL','700 46px AL','500 46px AL'].map(f=>document.fonts.load(f,f.endsWith('AL')?'سلام':undefined)));const err=[];
  for(const e of document.querySelectorAll('[data-max]')){if(e.classList.contains('pile')){let z=1.32;const haut=()=>[...e.children].reduce((n,c)=>n+c.offsetHeight+parseFloat(getComputedStyle(c).marginTop)+parseFloat(getComputedStyle(c).marginBottom),0);while(haut()>+e.dataset.max&&z>+e.dataset.min){z-=.02;e.style.setProperty('--z',z)}if(haut()>+e.dataset.max||[...e.querySelectorAll('.t,.p,.ligne')].some(c=>c.scrollWidth>c.clientWidth+2))err.push(e.closest('section').id+' : '+e.textContent.slice(0,60));continue}
    const cible=[e];let s=parseFloat(getComputedStyle(cible[0]).fontSize);
    const trop=()=>e.offsetHeight>+e.dataset.max||e.scrollWidth>e.clientWidth+1;
    while(trop()&&s>+e.dataset.min){s-=2;cible.forEach(c=>c.style.fontSize=s+'px')}
    if(trop())err.push(e.closest('section').id+' : '+e.textContent.slice(0,60))}
  return err});
