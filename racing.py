import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Turbo Racer 2.0", page_icon="🏎️", layout="centered")
st.title("🏎️ Streamlit Turbo Racer 2.0")

difficulty = st.sidebar.select_slider("Speed", ["Easy", "Medium", "Hard"], "Medium")
car_color = st.sidebar.color_picker("Car Color", "#FF2E2E")
sound_on = st.sidebar.toggle("Sound Effects", True)

base_speed = {"Easy": 4, "Medium": 6, "Hard": 9}[difficulty]

html_code = '''<!DOCTYPE html><html><head><style>
body{margin:0;display:flex;flex-direction:column;align-items:center;background:#0e1117;color:#fff;font-family:sans-serif;user-select:none}
canvas{background:#2b2b2b;border:4px solid #555;border-radius:8px;outline:none}
#ui{display:flex;justify-content:space-between;width:300px;margin-bottom:6px;font-weight:bold}
#btns{display:flex;width:308px;margin-top:8px;gap:10px}
button{flex:1;padding:12px;font-size:18px;font-weight:bold;background:#262730;color:#fff;border:2px solid #555;border-radius:8px;cursor:pointer}
button:active,#rst{background:#ff4b4b;border-color:#ff4b4b}
#rst{margin-top:8px;width:308px;display:none}
</style></head><body>
<div id="ui"><span>Score: <b id="sc">0</b></span><span id="sh" style="color:#00e5ff;visibility:hidden">🛡️ SHIELD</span><span>Best: <b id="bs">0</b></span></div>
<canvas id="c" width="300" height="420" tabindex="0"></canvas>
<div id="btns"><button onpointerdown="mv(-1)">◀ LEFT</button><button onpointerdown="mv(1)">RIGHT ▶</button></div>
<button id="rst" onclick="reset()">Play Again</button>
<script>
const c=document.getElementById("c"),ctx=c.getContext("2d"),scEl=document.getElementById("sc"),bsEl=document.getElementById("bs"),shEl=document.getElementById("sh"),rst=document.getElementById("rst");
const lanes=new Array(30,130,230),divs=new Array(100,200),dash=new Array(20,20),nodash=new Array(),cols=new Array("#3498db","#f1c40f","#2ecc71","#9b59b6","#e67e22");
let lane=1,sc=0,bs=0,shield=false,over=false,spd=__SPD__,off=0,obs=new Array(),pks=new Array(),frm=0,actx=null;

function beep(f1,f2,t,d){
  if(!__SND__)return;
  if(!actx)actx=new(window.AudioContext||window.webkitAudioContext)();
  if(actx.state==="suspended")actx.resume();
  const o=actx.createOscillator(),g=actx.createGain(),n=actx.currentTime;
  o.type=t;o.frequency.setValueAtTime(f1,n);o.frequency.exponentialRampToValueAtTime(f2,n+d);
  g.gain.setValueAtTime(0.12,n);g.gain.exponentialRampToValueAtTime(0.001,n+d);
  o.connect(g);g.connect(actx.destination);o.start(n);o.stop(n+d);
}
function mv(d){if(!over&&lane+d>=0&&lane+d<=2){lane+=d;beep(240,340,"triangle",0.06);}}
window.onload=()=>c.focus();c.onclick=()=>c.focus();
document.onkeydown=e=>{if(e.key==="ArrowLeft"||e.key==="a")mv(-1);if(e.key==="ArrowRight"||e.key==="d")mv(1);};

function car(x,y,col,p){
  if(p&&shield){ctx.strokeStyle="#00e5ff";ctx.lineWidth=3;ctx.strokeRect(x-5,y-5,50,80);}
  ctx.fillStyle=col;ctx.fillRect(x,y,40,70);
  ctx.fillStyle="#1a1a1a";ctx.fillRect(x+6,p?y+14:y+42,28,14);
  ctx.fillStyle=p?"#ff9":"#f33";ctx.fillRect(x+5,p?y+2:y+64,8,4);ctx.fillRect(x+27,p?y+2:y+64,8,4);
}
function reset(){
  lane=1;sc=0;shield=false;shEl.style.visibility="hidden";spd=__SPD__;obs=new Array();pks=new Array();frm=0;over=false;
  scEl.innerText=0;rst.style.display="none";c.focus();requestAnimationFrame(loop);
}
function loop(){
  if(over)return;
  ctx.clearRect(0,0,300,420);
  off=(off+spd)%40;ctx.strokeStyle="#fff";ctx.lineWidth=4;ctx.setLineDash(dash);ctx.lineDashOffset=-off;
  divs.forEach(x=>{ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,420);ctx.stroke();});
  ctx.setLineDash(nodash);
  const px=lanes.at(lane),py=330;car(px,py,"__COL__",true);
  if(++frm%Math.max(28,Math.floor(95-spd*5))===0){
    const ol=Math.floor(Math.random()*3);
    obs.push({l:ol,y:-80,c:cols.at(Math.floor(Math.random()*5))});
    if(Math.random()<0.45){
      const fl=new Array(0,1,2).filter(l=>l!==ol);
      pks.push({l:fl.at(Math.floor(Math.random()*2)),y:-70,t:Math.random()<0.25?"s":"c"});
    }
  }
  for(let i=pks.length-1;i>=0;i--){
    let p=pks.at(i);p.y+=spd;
    const cx=lanes.at(p.l)+20,cy=p.y+15;
    ctx.beginPath();ctx.arc(cx,cy,13,0,6.28);ctx.fillStyle=p.t==="c"?"#ffd700":"#00e5ff";ctx.fill();ctx.stroke();
    ctx.fillStyle="#111";ctx.font="bold 13px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText(p.t==="c"?"$":"S",cx,cy);
    if(p.l===lane&&p.y+26>py&&p.y<py+70){
      if(p.t==="c"){sc+=50;scEl.innerText=sc;beep(660,990,"sine",0.15);}
      else{shield=true;shEl.style.visibility="visible";beep(330,780,"sine",0.25);}
      pks.splice(i,1);continue;
    }
    if(p.y>420)pks.splice(i,1);
  }
  for(let i=obs.length-1;i>=0;i--){
    let o=obs.at(i);o.y+=spd;car(lanes.at(o.l),o.y,o.c,false);
    if(o.l===lane&&o.y+65>py&&o.y<py+65){
      if(shield){shield=false;shEl.style.visibility="hidden";beep(420,120,"sawtooth",0.2);obs.splice(i,1);continue;}
      beep(150,40,"sawtooth",0.35);over=true;if(sc>bs){bs=sc;bsEl.innerText=bs;}
      ctx.fillStyle="rgba(0,0,0,0.8)";ctx.fillRect(0,0,300,420);
      ctx.fillStyle="#ff4b4b";ctx.font="bold 30px sans-serif";ctx.textAlign="center";ctx.fillText("CRASHED!",150,190);
      ctx.fillStyle="#fff";ctx.font="18px sans-serif";ctx.fillText("Final Score: "+sc,150,230);
      rst.style.display="block";return;
    }
    if(o.y>420){obs.splice(i,1);sc+=10;scEl.innerText=sc;if(sc%150===0)spd+=0.5;}
  }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
</script></body></html>'''

html_code = html_code.replace("__SPD__", str(base_speed)).replace("__COL__", car_color).replace("__SND__", "true" if sound_on else "false")
components.html(html_code, height=560)
st.caption("🏎️ Designed and developed by **RK Gupta**")
