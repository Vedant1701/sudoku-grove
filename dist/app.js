import {new_game,related,play,undo,hint} from "./engine.mjs";

const $=id=>document.getElementById(id), levels=[...document.querySelectorAll(".levels button")];
const names=["Easy","Medium","Hard"], fields=[], numbers=[], modal=$("modal");
const hearts=$("hearts").innerHTML;
let g,code,pencil,practice,started,elapsed=0,running=null,dismiss,kind,audio,toastTimer;
function read(key,def=null){
  try{return JSON.parse(localStorage.getItem("grove:"+key))??def;}catch{return def;}
}
function write(key,value){
  try{localStorage.setItem("grove:"+key,JSON.stringify(value));}catch{}
}
let sound=read("sound",true);
function chime(freq=560,duration=.12,offset=0){
  if(!sound)return;
  try{
    audio??=new AudioContext();
    if(audio.state==="suspended")audio.resume().catch(()=>{});
    const tone=audio.createOscillator(),vol=audio.createGain(),t=audio.currentTime+offset;
    tone.frequency.value=freq;
    vol.gain.setValueAtTime(.0001,t);vol.gain.exponentialRampToValueAtTime(.075,t+.012);
    vol.gain.exponentialRampToValueAtTime(.0001,t+duration);
    tone.connect(vol).connect(audio.destination);tone.start(t);tone.stop(t+duration+.02);
  }catch{}
}
function syncSound(){
  $("sound").setAttribute("aria-pressed",sound);
  $("sound").title=sound?"Mute sound":"Turn on sound";
  $("sound").querySelector("use").setAttribute("href",sound?"#i-volume":"#i-mute");
}
function decode(hash){
  const m=/^#?g1-([emh])-([a-z0-9]{1,7})$/.exec(hash);
  if(!m)return null;
  const n=parseInt(m[2],36);
  return n>0&&n<2147483647?["emh".indexOf(m[1]),n]:null;
}
function randomSeed(){
  let n;
  do{n=1+crypto.getRandomValues(new Uint32Array(1))[0]%2147483646;}while(n===g?.seed);
  return n;
}
const now=()=>elapsed+(running===null?0:performance.now()-running);
function start(){
  if(started&&running===null&&!modal.open&&!document.hidden&&!g.won)running=performance.now();
}
function stop(){elapsed=now();running=null;}
function time(){
  const s=Math.floor(now()/1000);
  return [Math.floor(s/60),s%60].map(n=>String(n).padStart(2,"0")).join(":");
}
function tick(){if($("time").textContent!==time())$("time").textContent=time();}
function save(){
  const {cells,notes,selected,mistakes,hints,won,history}=g;
  write(code,{cells,notes,selected,mistakes,hints,won,history:history.slice(-48),started,ms:Math.round(now()),pencil,practice});
}
const grid=(a,max)=>Array.isArray(a)&&a.length===81&&a.every((d,i)=>Number.isInteger(d)&&d>=0&&d<=max&&(max!==9||!g.given[i]||g.given[i]===d));
const validIndex=n=>Number.isInteger(n)&&n>=0&&n<81;
function restore(){
  const p=read(code);
  if(!p||!grid(p.cells,9)||!grid(p.notes,1022)||!validIndex(p.selected)||!Number.isInteger(p.mistakes)
    ||!Number.isInteger(p.hints)||!Number.isFinite(p.ms)||p.ms<0)return;
  for(const k of ["cells","notes","selected","mistakes","hints"])g[k]=p[k];
  g.won=g.cells.every((v,i)=>v===g.answer[i]);
  if(Array.isArray(p.history))g.history=p.history.filter(h=>Array.isArray(h)&&grid(h[0],9)&&grid(h[1],1022)&&validIndex(h[2])).slice(-48);
  started=!!p.started;pencil=!!p.pencil;practice=!!p.practice;elapsed=p.ms;
}
function load(level,seed,resume=false){
  if(modal.open)modal.close();
  kind=null;running=null;elapsed=0;pencil=false;started=false;practice=false;
  g=new_game(level,seed);
  code="g1-"+"emh"[level]+"-"+seed.toString(36);
  if(resume)restore();
  let recent=read("recent",[]);
  recent=Array.isArray(recent)?recent.filter(k=>k!==code&&decode(k)):[];
  recent.unshift(code);
  for(const item of recent.splice(16)){try{localStorage.removeItem("grove:"+item);}catch{}}
  write("recent",recent);
  try{history.replaceState(null,"","#"+code);}catch{}
  $("toast").classList.remove("show");render();tick();save();start();
  if(g.won)victory();
  else if(!practice&&g.mistakes>=3)outOfLives();
}
function launch(){
  const linked=decode(location.hash), recent=read("recent",[])[0],last=decode(recent);
  if(linked)load(...linked,true);
  else if(last&&!read(recent)?.won)load(...last,true);
  else load(0,last?randomSeed():1899);
}
function toast(text){
  clearTimeout(toastTimer);$("toast").textContent=text;$("toast").classList.add("show");
  toastTimer=setTimeout(()=>$("toast").classList.remove("show"),2100);
}
function makeBoard(){
  for(let r=0;r<9;r++){
    const row=document.createElement("div");row.className="row";row.setAttribute("role","row");
    for(let c=0;c<9;c++){
      const i=9*r+c,b=document.createElement("button");
      b.setAttribute("role","gridcell");b.onclick=()=>select(i);
      row.append(b);fields.push(b);
    }
    $("board").append(row);
    const k=document.createElement("button");k.className="key";k.textContent=r+1;
    k.setAttribute("aria-label","Enter "+(r+1));k.onclick=()=>enter(r+1);
    numbers.push(k);$("keys").append(k);
  }
}
function select(i,focus=false){
  if(modal.open||g.won)return;
  g.selected=i;started=true;start();render();
  if(focus)fields[i].focus({preventScroll:true});
}
function render(effect=false){
  const {cells,given,selected,notes,answer,mistakes,level,won}=g;
  const counts=Array(10).fill(0);
  fields.forEach((b,i)=>{
    const v=cells[i],wrong=v&&v!==answer[i];
    if(v&&!wrong)counts[v]++;
    const cls=["cell"];
    if(i===selected)cls.push("selected",effect?"pop":"");
    else if(v&&v===cells[selected])cls.push("match");
    else if(related(i,selected))cls.push("peer");
    if(wrong)cls.push("wrong");
    else if(v&&!given[i])cls.push("entered");
    b.className=cls.join(" ");b.tabIndex=i===selected?0:-1;
    b.setAttribute("aria-selected",i===selected);b.setAttribute("aria-readonly",!!given[i]);
    let html="",label=v?String(v)+(given[i]?", clue":wrong?", incorrect":", entered"):"empty";
    if(v)html="<span>"+v+"</span>";
    else if(notes[i]){
      const marks=numbers.map((_,n)=>notes[i]&(1<<(n+1))?n+1:"");
      html='<span class="marks">'+marks.map(m=>"<span>"+m+"</span>").join("")+'</span>';
      label="notes "+marks.filter(Boolean).join(", ");
    }
    if(b.innerHTML!==html)b.innerHTML=html;
    b.setAttribute("aria-label","Row "+(1+Math.floor(i/9))+", column "+(1+i%9)+", "+label);
  });
  numbers.forEach((b,i)=>{
    b.classList.toggle("finished",counts[i+1]===9);
    b.title=counts[i+1]===9?"All 9 placed":(9-counts[i+1])+" left";
  });
  levels.forEach((b,n)=>b.setAttribute("aria-pressed",n===level));
  $("level").selectedIndex=level;$("notes").setAttribute("aria-pressed",pencil);
  $("undo").disabled=!g.history.length||won;$("pause").disabled=won;
  const left=Math.max(0,3-mistakes),info=practice?"Practice mode":left+(left===1?" life":" lives")+" left";
  $("hearts").setAttribute("aria-label",info);$("hearts").title=info;
  if(practice)$("hearts").textContent="Practice";
  else{
    if($("hearts").childElementCount!==3)$("hearts").innerHTML=hearts;
    [...$("hearts").children].forEach((h,n)=>h.classList.toggle("empty",n>=left));
  }
}
function enter(d,isHint=false){
  if(modal.open||g.won)return;
  const result=isHint?hint(g):play(g,g.selected,d,pencil);
  if(result==="given"){toast("Choose a square without a clue.");return;}
  if(result==="occupied"){toast("Erase the number first to add notes.");return;}
  if(result==="same"||result==="blocked")return;
  started=true;start();
  if(isHint)pencil=false;
  if(result==="mistake")chime(175,.24);
  else if(isHint)chime(870,.25);
  else if(result==="correct")chime(555+28*d,.2);
  else if(result!=="won")chime(405,.075);
  render(true);save();
  if(g.won){stop();tick();victory(true);}
  else if(g.mistakes>=3&&!practice)outOfLives();
}
function takeBack(){
  if(!modal.open&&undo(g)){render();save();chime(354,.11);}
}
function toggleNotes(){
  if(modal.open||g.won)return;
  pencil=!pencil;render();save();chime(pencil?640:410);
}
function resume(){modal.close();kind=null;start();}
function show(type,title,body,buttons,onClose=resume){
  stop();save();kind=type;dismiss=onClose;
  $("heading").textContent=title;$("message").innerHTML=body;
  $("actions").replaceChildren();$("close").hidden=!onClose;
  for(const [label,act] of buttons){
    const b=document.createElement("button");
    b.className=$("actions").childElementCount?"secondary":"primary";
    b.textContent=label;b.onclick=act;$("actions").append(b);
  }
  if(!modal.open)modal.showModal();
  $("actions").firstChild.focus({preventScroll:true});
}
function pause(){
  if(g.won)return;
  show("pause","Game paused","<p>"+names[g.level]+" · "+time()+"</p>",
    [["Resume game",resume],["Restart puzzle",()=>confirmNew(g.level,true)]]);
}
function confirmNew(level,restart=false){
  const action=()=>load(level,restart?g.seed:randomSeed());
  if(!restart&&(!g.history.length&&!g.mistakes&&!g.hints||g.won)){action();return;}
  const cancel=kind==="pause"?pause:resume;
  show("new",restart?"Restart puzzle?":"New "+names[level].toLowerCase()+" game?",
    restart?"This clears your answers and resets the timer.":"Start a new puzzle with a fresh timer and three lives?",
    [[restart?"Restart puzzle":"Start new game",action],["Cancel",cancel]],cancel);
}
function outOfLives(){
  show("lives","Out of lives","Keep solving in practice mode, or try the same puzzle again with three lives.",
    [["Keep practicing",()=>{practice=true;resume();render();save();}],["Try again",()=>load(g.level,g.seed)],
    ["New game",()=>load(g.level,randomSeed())]],null);
}
function victory(celebrate=false){
  if(celebrate)[523,659,784,1047].forEach((f,n)=>chime(f,.44,n*.13));
  show("won","Puzzle solved!",'<p><b>'+names[g.level]+' · '+time()+(practice?" · Practice":"")+'</b></p><p>'+
    g.mistakes+(g.mistakes===1?" mistake":" mistakes")+" · "+g.hints+(g.hints===1?" hint":" hints")+"</p>",
    [["New game",()=>load(g.level,randomSeed())],["Share puzzle",sharePuzzle],["View board",resume]]);
}
function sharePuzzle(){
  const back=kind==="won"?()=>victory():resume;
  show("share","Share puzzle","<p>Send this link to a friend to play the same "+names[g.level].toLowerCase()+
    " puzzle. Everyone gets their own board and timer.</p>"+(g.won?"<p>Your time was <b>"+time()+"</b>.</p>":"")+
    '<input readonly id="link" aria-label="Puzzle link"><p role="status" id="copyStatus"></p>',
    [["Copy link",copyLink],...(navigator.share?[["Share via…",nativeShare]]:[])],back);
  $("link").value=location.origin+location.pathname+"#"+code;
  $("link").onclick=()=>$("link").select();
}
async function copyLink(){
  const field=$("link");let copied=false;
  try{await navigator.clipboard.writeText(field.value);copied=true;}catch{
    field.focus();field.select();try{copied=document.execCommand("copy");}catch{}
  }
  if(kind==="share")$("copyStatus").textContent=copied?"Link copied!":"Select the link above and copy it.";
}
async function nativeShare(){
  try{await navigator.share({title:"Sudoku Grove",text:g.won?
    "I solved this Sudoku in "+time()+". Can you beat my time?":"Try this Sudoku with me!",url:$("link").value});}
  catch(e){if(e.name!=="AbortError"&&kind==="share")copyLink();}
}
function help(){
  show("help","How to play",'<div class="rules"><p>Fill each row, column and 3 × 3 box with the numbers <b>1 to 9</b>, using each number once.</p>'+
    '<p>Select an empty square and choose a number. The shaded squares show its row, column and box.</p>'+
    '<p><b>Notes</b> toggles pencil marks. <b>Hint</b> reveals a number. A wrong answer costs a heart, even if you undo it. After three mistakes you can keep practicing.</p>'+
    '<p>Use arrow keys to move, <b>1–9</b> to enter, <b>Backspace</b> to erase, <b>N</b> for notes, <b>H</b> for a hint and <b>Esc</b> to pause.</p></div>',
    [["Got it",resume]]);
}
modal.oncancel=e=>{e.preventDefault();dismiss?.();};
modal.onclick=e=>{
  if(e.target!==modal)return;
  const b=modal.getBoundingClientRect();
  if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dismiss?.();
};
$("close").onclick=()=>dismiss?.();
$("pause").onclick=pause;$("share").onclick=sharePuzzle;$("help").onclick=help;
$("new").onclick=()=>confirmNew(g.level);$("undo").onclick=takeBack;$("notes").onclick=toggleNotes;
$("hint").onclick=()=>enter(0,true);$("erase").onclick=()=>enter(0);
$("sound").onclick=()=>{sound=!sound;write("sound",sound);syncSound();chime(650,.21);};
levels.forEach((b,n)=>b.onclick=()=>{if(n!==g.level)confirmNew(n);});
$("level").onchange=e=>{
  const n=e.target.selectedIndex;e.target.selectedIndex=g.level;
  if(n!==g.level)confirmNew(n);e.target.blur();
};
document.addEventListener("keydown",e=>{
  if(modal.open||e.target.tagName==="SELECT"||e.altKey||g.won)return;
  const k=e.key.toLowerCase(),i=g.selected;
  if(e.metaKey||e.ctrlKey){if(k!=="z")return;takeBack();}
  else if(/^[1-9]$/.test(k))enter(Number(k));
  else if(["backspace","delete","0"].includes(k))enter(0);
  else if(k==="n"&&!e.repeat)toggleNotes();
  else if(k==="h"&&!e.repeat)enter(0,true);
  else if(k==="escape"||k===" "&&(e.target===document.body||$("board").contains(e.target)))pause();
  else if(k.startsWith("arrow")){
    const next={arrowleft:i%9?i-1:i,arrowright:i%9===8?i:i+1,arrowup:i>=9?i-9:i,arrowdown:i<72?i+9:i}[k];
    if(next!==undefined)select(next,true);
  }else return;
  e.preventDefault();
});
window.addEventListener("hashchange",()=>{save();launch();});
document.addEventListener("visibilitychange",()=>{if(document.hidden){stop();save();}else start();});
window.addEventListener("pagehide",()=>{stop();save();});
window.addEventListener("pageshow",start);
makeBoard();syncSound();launch();
setInterval(tick,250);
setInterval(()=>{if(running!==null)save();},10000);
