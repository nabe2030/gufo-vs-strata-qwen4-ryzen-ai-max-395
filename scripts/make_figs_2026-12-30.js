// Draws fig1-5 as SVG inside HTML and renders PNG with headless Chrome (2x). usage: node make_figs_2026-12-30.js (set CHROME to your Chrome/Chromium binary)
const fs=require("fs"),path=require("path"),os=require("os"),{execFileSync}=require("child_process");
const CH=process.env.CHROME||"google-chrome",OUT=path.join(__dirname,"..","figs","2026-12-30"),DATA=path.join(__dirname,"..","data","2026-12-30"),TMP=fs.mkdtempSync(path.join(os.tmpdir(),"figs-"));
const G="#ee7fac",S="#257de0",OLD="#c2c2c2",INK="#191919",SUB="#666666",GRID="#e7e7e7",AXIS="#c2c2c2";
const W=1000,f=n=>n.toLocaleString("en-US");
const t=(x,y,s,o={})=>`<text x="${x}" y="${y}" font-size="${o.z||14}" fill="${o.c||INK}" text-anchor="${o.a||"start"}" font-weight="${o.b?700:400}">${s}</text>`;
const bar=(x,y,w,h,c)=>{const r=Math.min(4,w/2,h/2);return `<path d="M${x} ${y}h${w-r}a${r} ${r} 0 0 1 ${r} ${r}v${h-2*r}a${r} ${r} 0 0 1 -${r} ${r}h-${w-r}z" fill="${c}"/>`};
const rect=(x,y,c)=>`<rect x="${x}" y="${y}" width="16" height="10" rx="2" fill="${c}"/>`;
function save(name,h,body){
  const html=`<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#fff}svg{display:block;font-family:"Noto Sans","Segoe UI","DejaVu Sans",sans-serif}text{paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round}</style><svg width="${W}" height="${h}" viewBox="0 0 ${W} ${h}" xmlns="http://www.w3.org/2000/svg"><rect width="${W}" height="${h}" fill="#fff"/>${body}</svg>`;
  const p=path.join(TMP,name+".html");fs.writeFileSync(p,html);
  execFileSync(CH,["--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=2",`--user-data-dir=${path.join(TMP,"prof")}`,`--window-size=${W},${h}`,`--screenshot=${path.join(OUT,name+".png")}`,"file:///"+p.replace(/\\/g,"/")],{stdio:"ignore"});
}
// [label, previous 0.42.0/0.2.30, now, colour] ; null row = group heading
function bars(name,title,unit,max,step,rows,notes,dec){
  const L=300,R=930,X=v=>L+(R-L)*v/max;let y=112,b="",marks="";
  for(const r of rows){
    if(typeof r==="string"){y+=8;marks+=t(24,y+16,r,{z:14,b:1});y+=28;continue}
    const [lab,o,n,c]=r,mid=y+18;marks+=t(L-14,mid+5,lab,{a:"end"});
    if(o==null){marks+=bar(L,mid-9,X(n)-L,18,c)+t(X(n)+8,mid+5,dec?n.toFixed(1):f(n),{b:1})}
    else{marks+=bar(L,y+1,X(o)-L,10,OLD)+t(X(o)+8,y+9,dec?o.toFixed(1):f(o),{z:12,c:SUB})+bar(L,y+13,X(n)-L,18,c)+t(X(n)+8,y+28,dec?n.toFixed(1):f(n),{b:1})}
    y+=42}
  const bot=y+4;
  for(let v=0;v<=max;v+=step)b+=`<line x1="${X(v)}" x2="${X(v)}" y1="100" y2="${bot}" stroke="${v?GRID:AXIS}"/>`+t(X(v),bot+20,f(v),{z:12,a:"middle",c:SUB});
  b+=t((L+R)/2,bot+42,unit,{z:13,a:"middle",c:SUB});
  let h=t(24,38,title,{z:21});
  let x=24;for(const [c,s,w] of [[G,"Gufo 0.45.0",130],[S,"Strata 0.2.46",140],[OLD,"Dec 13 (Gufo 0.42.0, Strata 0.2.30)",0]]){h+=rect(x,62,c)+t(x+24,72,s,{z:13});x+=w}
  notes.forEach((s,i)=>h+=t(24,bot+72+i*20,s,{z:12,c:SUB}));
  save(name,bot+72+notes.length*20,h+b+marks);
}
const rows=(p)=>["Gufo",["GGUF",...p[0],G],"Strata GGUF",["Default (EXACT, KV int8)",...p[1],S],["Off",...p[2],S],["EXACT",...p[3],S],["FAST (output changes)",...p[4],S],"Strata Compact (.strata)",["Default (EXACT, KV int8)",...p[5],S],["EXACT",...p[6],S],["FAST (output changes)",...p[7],S]];
const env="Ryzen AI Max+ 395 (GMKtec EVO-X2), Qwen4-35B-A3B, GGUF = UD-Q4_K_XL, 262K context, thinking off. ";
bars("fig1_generation","Token generation speed (one request at a time)","Output tok/s (longer is faster)",120,20,
 rows([[82.9,98.5],[null,67.1],[60.7,63.4],[58.5,65.2],[62.9,69.6],[null,60.5],[63.4,60.1],[71.7,62.0]]),
 [env+"200 ShareGPT prompts, one run.","Strata rows other than Default use KV fp16. Default was not measured on Dec 13. Compact ran with --spec 2 on Dec 13 and --spec 4 now (each version’s default)."],1);
bars("fig2_prompt","Prompt processing speed (~13K-token prompt)","Input tok/s (longer is faster)",4000,1000,
 rows([[3196,3525],[null,2047],[722,681],[738,1461],[1610,2040],[null,1934],[770,1399],[1491,1907]]),
 [env+"Median of 3.","Strata rows other than Default use KV fp16. Default was not measured on Dec 13. Compact ran with --spec 2 on Dec 13 and --spec 4 now (each version’s default)."],0);
// fig 3
{const D=JSON.parse(fs.readFileSync(path.join(DATA,"mixed.json"),"utf8"));
 const L1=190,R1=440,L2=540,R2=970,top=96,rh=92,X1=v=>L1+(R1-L1)*v/1500,X2=v=>L2+(R2-L2)*(Math.log10(v)+1)/4.3;
 const bot=top+rh*4;let g="",m=t(L1,46,"Time to finish a 515K-token request",{z:17,a:"start"}).replace(`x="${L1}"`,'x="24"')+t(L2-20,46,"Short queries sent meanwhile: time to first token",{z:17})+t(L2-20,70,"One dot per query (overlapping dots look darker)",{z:13,c:SUB});
 for(const v of [0,500,1000,1500])g+=`<line x1="${X1(v)}" x2="${X1(v)}" y1="${top-10}" y2="${bot}" stroke="${v?GRID:AXIS}"/>`+t(X1(v),bot+20,f(v),{z:12,a:"middle",c:SUB});
 for(const v of [0.1,1,10,100,1000])g+=`<line x1="${X2(v)}" x2="${X2(v)}" y1="${top-10}" y2="${bot}" stroke="${GRID}"/>`+t(X2(v),bot+20,f(v),{z:12,a:"middle",c:SUB});
 g+=t((L1+R1)/2,bot+42,"Seconds",{z:13,a:"middle",c:SUB})+t((L2+R2)/2,bot+42,"Seconds, log scale (left is faster)",{z:13,a:"middle",c:SUB});
 D.forEach((d,i)=>{const y=top+rh*i,c=d.engine==="gufo"?G:S,mid=y+52;
  m+=t(L1-14,mid-4,d.name[0],{a:"end"})+t(L1-14,mid+15,d.name[1],{a:"end",z:13,c:SUB});
  m+=bar(L1,mid-11,X1(d.long)-L1,22,c)+t(X1(d.long)+8,mid+5,f(Math.round(d.long))+" s",{b:1});
  m+=t(L2+6,y+25,d.note,{z:13});
  for(const v of d.short)m+=`<circle cx="${X2(v).toFixed(1)}" cy="${mid}" r="5.5" fill="${c}" fill-opacity="0.45"/>`;});
 const n=["Gufo 0.45.0 and Strata 0.2.46, both set up for 2 concurrent requests, 524K context, Strata with KV fp16. In the Compact run, 24% of the experts were in system RAM.","A short query was sent 5 s after the long request and then every 30 s. Only queries sent while the long prompt was being read are shown."];
 n.forEach((s,i)=>m+=t(24,bot+72+i*20,s,{z:12,c:SUB}));
 save("fig3_mixed",bot+72+40,g+m)}
// fig 4: two panels, same rows
{const rows=["Default settings (EXACT, KV int8)",["GGUF",null,67.1,null,2047],["Compact",null,60.5,null,1934],["Balanced",null,57.1,null,1854],["Ultra",null,55.6,null,1860],"Compact, Dec 13 vs now (KV fp16)",["EXACT",63.4,60.1,770,1399],["FAST (output changes)",71.7,62.0,1491,1907]];
 const P=[[280,560,80,20,"Token generation","Output tok/s",1],[640,950,2400,600,"Prompt processing (~13K tokens)","Input tok/s",0]];
 let y=136,m="",g="";
 for(const w of rows){if(typeof w==="string"){y+=8;m+=t(24,y+16,w,{b:1});y+=28;continue}
  const mid=y+18;m+=t(P[0][0]-14,mid+5,w[0],{a:"end"});
  P.forEach(([L,R,max,,,,dec],i)=>{const o=w[1+2*i],n=w[2+2*i],X=v=>L+(R-L)*v/max,q=v=>dec?v.toFixed(1):f(v);
   if(o==null)m+=bar(L,mid-9,X(n)-L,18,S)+t(X(n)+8,mid+5,q(n),{b:1});
   else m+=t(X(o)+8,y+9,q(o),{z:12,c:SUB})+bar(L,y+1,X(o)-L,10,OLD)+bar(L,y+13,X(n)-L,18,S)+t(X(n)+8,y+28,q(n),{b:1})});
  y+=42}
 const bot=y+4;
 for(const [L,R,max,step,ti,un] of P){for(let v=0;v<=max;v+=step){const x=L+(R-L)*v/max;g+=`<line x1="${x}" x2="${x}" y1="124" y2="${bot}" stroke="${v?GRID:AXIS}"/>`+t(x,bot+20,f(v),{z:12,a:"middle",c:SUB})}
  g+=t(L,110,ti,{z:16})+t((L+R)/2,bot+42,un+" (longer is faster)",{z:13,a:"middle",c:SUB})}
 g+=t(24,38,"Speed of Strata’s own .strata formats",{z:21})+rect(24,62,S)+t(48,72,"Strata 0.2.46",{z:13})+rect(164,62,OLD)+t(188,72,"Strata 0.2.30 (Dec 13)",{z:13});
 ["Ryzen AI Max+ 395 (GMKtec EVO-X2), Qwen4-35B-A3B, 262K context, thinking off. Generation: 200 ShareGPT prompts, one run. Prompt processing: median of 3.","GGUF (UD-Q4_K_XL) is shown for comparison. Compact ran with --spec 2 on Dec 13 and --spec 4 now (each version’s default)."].forEach((s,i)=>g+=t(24,bot+72+i*20,s,{z:12,c:SUB}));
 save("fig4_tiers",bot+112,g+m)}
// fig 5: accuracy, axis from 0, chance level marked
{const L=300,R=900,X=v=>L+(R-L)*v/80;let y=108,m="",g="";
 for(const w of ["Strata GGUF",["Default (EXACT, KV int8)",null,54.31],["Off (KV fp16)",54.01,53.96],"Strata Compact (.strata)",["Default (EXACT, KV int8)",null,52.10],["Off (KV fp16)",53.01,null],"Gufo (reference)",["GGUF, 0.42.0",53.44,null]]){
  if(typeof w==="string"){y+=8;m+=t(24,y+16,w,{b:1});y+=28;continue}
  const [lab,o,n]=w,mid=y+18;m+=t(L-14,mid+5,lab,{a:"end"});
  if(o!=null&&n!=null)m+=t(X(o)+8,y+9,o.toFixed(2)+"%",{z:12,c:SUB})+bar(L,y+1,X(o)-L,10,OLD)+bar(L,y+13,X(n)-L,18,S)+t(X(n)+8,y+28,n.toFixed(2)+"%",{b:1});
  else if(n!=null)m+=bar(L,mid-9,X(n)-L,18,S)+t(X(n)+8,mid+5,n.toFixed(2)+"%",{b:1});
  else m+=bar(L,mid-5,X(o)-L,10,OLD)+t(X(o)+8,mid+4,o.toFixed(2)+"%",{z:12,c:SUB});
  y+=42}
 const bot=y+4;
 for(let v=0;v<=80;v+=20)g+=`<line x1="${X(v)}" x2="${X(v)}" y1="112" y2="${bot}" stroke="${v?GRID:AXIS}"/>`+t(X(v),bot+20,v+"%",{z:12,a:"middle",c:SUB});
 m+=`<line x1="${X(25)}" x2="${X(25)}" y1="112" y2="${bot}" stroke="${SUB}" stroke-width="1.5" stroke-dasharray="6 4"/>`+t(X(25)+6,124,"Chance: 25%",{z:12,c:SUB});
 g+=t(24,38,"Accuracy on JamC-QA (Japanese, 4-choice, 2,309 questions)",{z:21})+rect(24,62,S)+t(48,72,"Dec 30 (Strata 0.2.46)",{z:13})+rect(220,62,OLD)+t(244,72,"Dec 13 (Strata 0.2.30, Gufo 0.42.0)",{z:13});
 g+=t((L+R)/2,bot+42,"Accuracy (longer is better)",{z:13,a:"middle",c:SUB});
 ["Qwen4-35B-A3B, 3-shot, thinking off. Gray-only rows were not re-measured; blue-only rows were not measured on Dec 13."].forEach((s,i)=>g+=t(24,bot+72+i*20,s,{z:12,c:SUB}));
 save("fig5_jamcqa",bot+92,g+m)}
fs.rmSync(TMP,{recursive:true,force:true});
