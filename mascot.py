"""Jecastaa, the sidebar owl. A small animated character that fills the free space above the clock.

It is drawn as inline SVG inside one tiny component iframe and animated with CSS and a little JavaScript, so poking it never
reruns the Streamlit page. It follows the mouse with its eyes, blinks, waves when you hover, hops and says something when you
click, gets dizzy if you poke it too fast and falls asleep when nobody is around. Colours are read from the app's own theme
variables once a second, so it always matches dark/light mode and a custom accent colour.

The speech lines live here (English and Bahasa Indonesia) instead of going through i18n.t, because they are picked in the browser.
"""
from __future__ import annotations
import json
import streamlit.components.v1 as components
import i18n

HEIGHT = 200

LINES = {
    "en": {
        "hello": "Hoot! I'm Jecastaa. Poke me!",
        "tips": [
            "Hoot! Need a hand with a case?",
            "Tip: add a deadline to every filing.",
            "Tip: log each client call as a note.",
            "I never forget a deadline.",
            "Try the Legal assistant for a quick summary.",
            "Psst, check today's Calendar.",
            "Brief long? Take a sip of water.",
            "Objection! ...just kidding.",
            "Back up your files. Twice.",
            "Poke me again, I dare you.",
            "My name is Jecastaa!",
        ],
        "dizzy": "Whoa, I'm dizzy!",
        "wake": "Oh! Just resting my eyes.",
        "aria": "Jecastaa the owl. Click to say hello.",
    },
    "id": {
        "hello": "Hu-hu! Aku Jecastaa. Colek aku!",
        "tips": [
            "Hu-hu! Butuh bantuan soal kasus?",
            "Tips: beri tenggat di setiap berkas.",
            "Tips: catat setiap telepon klien.",
            "Aku tidak pernah lupa tenggat.",
            "Coba Asisten hukum untuk ringkasan cepat.",
            "Psst, cek Kalender hari ini.",
            "Berkas panjang? Minum air dulu.",
            "Keberatan! ...bercanda.",
            "Cadangkan berkasmu. Dua kali.",
            "Colek lagi, kalau berani.",
            "Namaku Jecastaa!",
        ],
        "dizzy": "Wah, aku pusing!",
        "wake": "Oh! Cuma istirahat sebentar.",
        "aria": "Jecastaa si burung hantu. Klik untuk menyapa.",
    },
}

_PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;height:100%;background:transparent;overflow:hidden;user-select:none;-webkit-user-select:none}
:root{color-scheme:dark;--acc:#5bc5cf;--txt:#fff;--pan:#0e2626;--edge:rgba(148,220,210,.6);--ink:#0c1410;
  --belly:color-mix(in srgb,var(--acc) 28%,#fff);--dark:color-mix(in srgb,var(--acc) 55%,#000);
  --wood:color-mix(in srgb,var(--acc) 22%,#7a5230)}
/* only the owl itself (#hit) reacts to the mouse; the empty space around it is click-through */
#stage{position:absolute;inset:0;display:flex;justify-content:center;align-items:flex-end;outline:none;pointer-events:none}
svg{width:150px;height:160px;overflow:visible;margin-bottom:2px;pointer-events:none}
#hit{fill:transparent;pointer-events:all;cursor:pointer}
#stage:focus-visible #hit{stroke:var(--acc);stroke-width:2;stroke-dasharray:4 4}
/* the bubble is placed from JS inside the part of the frame that is actually visible, so its border never gets cut off */
.bubble{position:absolute;left:50%;top:6px;transform:translate(-50%,-6px) scale(.92);opacity:0;pointer-events:none;box-sizing:border-box;
  width:max-content;max-width:min(188px,calc(100% - 16px));padding:.42rem .65rem;border-radius:14px;background:var(--pan);color:var(--txt);
  border:1px solid var(--edge);font:600 12px/1.3 var(--font,system-ui,sans-serif);text-align:center;
  box-shadow:0 4px 14px rgba(0,0,0,.28);transition:opacity .18s ease,transform .18s ease}
.bubble.on{opacity:1;transform:translate(-50%,0) scale(1)}
.bubble::after{content:"";position:absolute;left:50%;bottom:-6px;width:10px;height:10px;background:var(--pan);
  border-right:1px solid var(--edge);border-bottom:1px solid var(--edge);transform:translateX(-50%) rotate(45deg)}
.fill-acc{fill:var(--acc)}.fill-dark{fill:var(--dark)}.fill-belly{fill:var(--belly)}.ink{fill:var(--ink)}
.line{stroke:var(--dark);fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.eyeline{stroke:var(--ink);fill:none;stroke-width:3;stroke-linecap:round}
.beak{fill:#FFB340}.foot{fill:#FFB340}
.perch{fill:none;stroke:var(--wood);stroke-width:6;stroke-linecap:round}
.perch-hi{fill:none;stroke:rgba(255,255,255,.22);stroke-width:1.6;stroke-linecap:round}
.leaf{fill:color-mix(in srgb,var(--acc) 60%,#3a8a4a)}
g{transform-box:fill-box}
#owl{transform-origin:50% 100%;animation:bob 3.2s ease-in-out infinite}
@keyframes bob{0%,100%{transform:translateY(0) scale(1,1)}50%{transform:translateY(-3px) scale(1.012,.99)}}
.eye{transform-origin:50% 50%;transition:transform .09s ease}
.blink .eye{transform:scaleY(.08)}
.arc,.zz,.spiral{display:none}
.happy .eye,.sleep .eye,.dizzy .eye{display:none}
.happy .arc.up,.sleep .arc.down{display:block}
.dizzy .spiral{display:block;transform-origin:50% 50%;animation:spin .5s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.wing{transition:transform .2s ease}
#wl{transform-origin:85% 10%}#wr{transform-origin:15% 10%}
/* hovering: both wings wave, one after the other */
.happy #wl{animation:wave .45s ease-in-out infinite alternate}
.happy #wr{animation:waveR .45s ease-in-out .22s infinite alternate}
@keyframes wave{from{transform:rotate(0)}to{transform:rotate(-38deg)}}
@keyframes waveR{from{transform:rotate(0)}to{transform:rotate(38deg)}}
/* tricks: one at a time, switched on with the a-* class */
.a-hop #owl{animation:hop .5s cubic-bezier(.3,1.6,.5,1) 1}
@keyframes hop{0%{transform:translateY(0) scale(1.06,.9)}35%{transform:translateY(-22px) scale(.95,1.06)}70%{transform:translateY(0) scale(1.05,.93)}100%{transform:translateY(0) scale(1)}}
.a-turn #owl{animation:turn .8s ease-in-out 1}
@keyframes turn{0%{transform:scaleX(1)}45%{transform:scaleX(-1) translateY(-12px)}55%{transform:scaleX(-1) translateY(-12px)}100%{transform:scaleX(1)}}
.a-flap #owl{animation:lift .9s ease-in-out 1}
@keyframes lift{0%,100%{transform:translateY(0)}40%{transform:translateY(-16px)}70%{transform:translateY(-6px)}}
.a-flap #wl{animation:flapL .15s ease-in-out 6 alternate}
.a-flap #wr{animation:flapR .15s ease-in-out 6 alternate}
@keyframes flapL{from{transform:rotate(0)}to{transform:rotate(-55deg)}}
@keyframes flapR{from{transform:rotate(0)}to{transform:rotate(55deg)}}
.a-puff #owl{animation:puff .9s ease-in-out 1}
@keyframes puff{0%,100%{transform:scale(1)}35%,65%{transform:scale(1.14,1.1)}}
.a-tilt #owl{animation:tilt 1.6s ease-in-out 1;transform-origin:50% 90%}
@keyframes tilt{0%,100%{transform:rotate(0)}25%,70%{transform:rotate(-9deg)}45%{transform:rotate(7deg)}}
.a-peck #owl{animation:peck .9s ease-in-out 1;transform-origin:50% 100%}
@keyframes peck{0%,100%{transform:rotate(0)}15%,45%{transform:rotate(9deg) translateY(2px)}30%,60%{transform:rotate(0)}}
.a-shake #owl{animation:shake .5s ease-in-out 1}
@keyframes shake{0%,100%{transform:translateX(0)}20%{transform:translateX(-4px) rotate(-3deg)}40%{transform:translateX(4px) rotate(3deg)}60%{transform:translateX(-3px) rotate(-2deg)}80%{transform:translateX(3px) rotate(2deg)}}
.dizzy #owl{animation:wob .35s ease-in-out infinite alternate}
@keyframes wob{from{transform:rotate(-7deg)}to{transform:rotate(7deg)}}
.sleep #owl{animation:snore 3.6s ease-in-out infinite}
@keyframes snore{0%,100%{transform:scale(1,1)}50%{transform:scale(1.03,.97)}}
.sleep .zz{display:block;font:700 13px system-ui;fill:var(--txt);animation:zz 2.4s ease-in-out infinite}
.sleep .zz.b{animation-delay:.8s}
@keyframes zz{0%{opacity:0;transform:translate(0,6px)}30%{opacity:.9}100%{opacity:0;transform:translate(8px,-16px)}}
.heart{position:absolute;font-size:16px;pointer-events:none;animation:rise 1s ease-out forwards;color:#ff6b81}
@keyframes rise{from{opacity:1;transform:translateY(0) scale(.7)}to{opacity:0;transform:translateY(-52px) scale(1.15)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style></head><body>
<div id="stage" role="button" tabindex="0" aria-label="__ARIA__">
<div class="bubble" id="bub"></div>
<svg id="svg" viewBox="0 0 140 150" aria-hidden="true">
 <path class="perch" d="M10 147Q70 129 130 147"/><path class="perch-hi" d="M24 142Q70 129.5 116 142"/>
 <path class="leaf" d="M112 143c2-9 9-12 15-11-1 7-7 12-15 11z"/><path class="leaf" d="M22 144c-1-7-7-10-12-9 1 6 6 10 12 9z"/>
 <g id="owl">
  <ellipse id="hit" cx="70" cy="90" rx="44" ry="54"/>
  <g id="wl" class="wing"><ellipse class="fill-dark" cx="29" cy="97" rx="10" ry="23" transform="rotate(14 29 97)"/></g>
  <g id="wr" class="wing"><ellipse class="fill-dark" cx="111" cy="97" rx="10" ry="23" transform="rotate(-14 111 97)"/></g>
  <ellipse class="foot" cx="57" cy="138" rx="9" ry="4.5"/><ellipse class="foot" cx="83" cy="138" rx="9" ry="4.5"/>
  <path class="fill-dark" d="M34 58 L28 26 L58 46 Z"/><path class="fill-dark" d="M106 58 L112 26 L82 46 Z"/>
  <ellipse class="fill-acc" cx="70" cy="88" rx="42" ry="47"/>
  <ellipse class="fill-belly" cx="70" cy="108" rx="27" ry="29"/>
  <path class="line" d="M70 96v24M60 100h20M60 100l-5 10h10zM80 100l-5 10h10z" opacity=".7"/>
  <circle class="fill-belly" cx="51" cy="62" r="20"/><circle class="fill-belly" cx="89" cy="62" r="20"/>
  <g class="eye" id="eL"><circle fill="#fff" cx="51" cy="62" r="14"/><circle class="ink" id="pL" cx="51" cy="62" r="7"/><circle fill="#fff" cx="53.5" cy="59" r="2.2"/></g>
  <g class="eye" id="eR"><circle fill="#fff" cx="89" cy="62" r="14"/><circle class="ink" id="pR" cx="89" cy="62" r="7"/><circle fill="#fff" cx="91.5" cy="59" r="2.2"/></g>
  <path class="arc up eyeline" d="M40 64q11-13 22 0M78 64q11-13 22 0"/>
  <path class="arc down eyeline" d="M40 60q11 11 22 0M78 60q11 11 22 0"/>
  <g class="spiral"><path class="eyeline" d="M51 62m-2 0a2 2 0 1 1 4 0a5 5 0 1 1-8 0a8 8 0 1 1 12 0"/></g>
  <g class="spiral"><path class="eyeline" d="M89 62m-2 0a2 2 0 1 1 4 0a5 5 0 1 1-8 0a8 8 0 1 1 12 0"/></g>
  <path class="beak" d="M63 74 L77 74 L70 87 Z"/>
  <text class="zz a" x="104" y="34">z</text><text class="zz b" x="112" y="22">Z</text>
 </g>
</svg></div>
<script>
const MSG=__MSG__;
const stage=document.getElementById('stage'),bub=document.getElementById('bub'),svg=document.getElementById('svg');
const root=document.documentElement,P=(()=>{try{return window.parent&&window.parent.document?window.parent:null}catch(e){return null}})();
/* --- theme: copy the app's colour variables so dark/light and the custom accent apply live --- */
function sync(){
  if(!P)return;
  try{
    const cs=P.getComputedStyle(P.document.documentElement),g=k=>cs.getPropertyValue(k).trim();
    const set=(k,v)=>{if(v)root.style.setProperty(k,v)};
    set('--acc',g('--lv-accent'));set('--txt',g('--lv-text'));set('--pan',g('--lv-pop')||g('--lv-surface-2'));
    set('--edge',g('--lv-edge'));
    /* same colour scheme as the page, otherwise the browser paints the iframe's canvas opaque white */
    const sch=cs.colorScheme&&cs.colorScheme!=='normal'?cs.colorScheme:'dark';
    if(root.style.colorScheme!==sch)root.style.colorScheme=sch;
    set('--font',P.getComputedStyle(P.document.body).fontFamily);
  }catch(e){}
}
sync();setInterval(sync,1000);
/* --- eyes follow the pointer, anywhere on the page --- */
const pL=document.getElementById('pL'),pR=document.getElementById('pR'),eL=document.getElementById('eL'),eR=document.getElementById('eR');
let darting=false;
function look(cx,cy){ // cx, cy in this iframe's own coordinates
  if(darting)return;
  [[pL,eL],[pR,eR]].forEach(([p,e])=>{
    const b=e.getBoundingClientRect(),ox=b.left+b.width/2,oy=b.top+b.height/2;
    const dx=cx-ox,dy=cy-oy,d=Math.hypot(dx,dy)||1,k=Math.min(d/30,1)*5;
    p.style.transform=`translate(${(dx/d*k).toFixed(2)}px,${(dy/d*k).toFixed(2)}px)`;
  });
}
if(P){try{P.document.addEventListener('mousemove',e=>{
  const f=window.frameElement&&window.frameElement.getBoundingClientRect();
  if(f)look(e.clientX-f.left,e.clientY-f.top);poke_alive();
},{passive:true})}catch(e){}}
document.addEventListener('mousemove',e=>{look(e.clientX,e.clientY)},{passive:true});
/* --- blinking --- */
(function blink(){setTimeout(()=>{if(!stage.classList.contains('sleep')){stage.classList.add('blink');setTimeout(()=>stage.classList.remove('blink'),140)}blink()},2200+Math.random()*3800)})();
/* --- speech --- */
let bt=0,order=[],idx=0;
/* the sidebar clips the top of this frame when there is little free room: keep the bubble inside what can be seen */
function place(){
  let clip=0;
  try{const w=P.document.querySelector('.st-key-side_mascot'),f=window.frameElement.getBoundingClientRect();
      clip=Math.max(0,w.parentElement.getBoundingClientRect().top-f.top)}catch(e){}
  bub.style.top=(clip+6)+'px';
}
function say(text,ms){bub.textContent=text;place();bub.classList.add('on');clearTimeout(bt);bt=setTimeout(()=>bub.classList.remove('on'),ms||3600)}
function nextTip(){if(idx>=order.length){order=MSG.tips.map((_,i)=>i).sort(()=>Math.random()-.5);idx=0}return MSG.tips[order[idx++]]}
/* --- moods --- */
let lastAct=Date.now(),clicks=[];
function poke_alive(){/* pointer moving over the page does not wake it; only touching it does */}
function wake(){lastAct=Date.now();if(stage.classList.contains('sleep')){stage.classList.remove('sleep');say(MSG.wake,2600);return true}return false}
function heart(){const h=document.createElement('div');h.className='heart';h.textContent='\\u2665';h.style.left=(52+Math.random()*44)+'%';h.style.bottom='112px';document.body.appendChild(h);setTimeout(()=>h.remove(),1000)}
/* tricks: one at a time */
const TRICKS={hop:520,turn:850,flap:950,puff:950,peck:950,shake:550,tilt:1650};
let actT=0,lastTrick='';
function act(n){
  Object.keys(TRICKS).forEach(a=>stage.classList.remove('a-'+a));void stage.offsetWidth;
  stage.classList.add('a-'+n);clearTimeout(actT);actT=setTimeout(()=>stage.classList.remove('a-'+n),TRICKS[n]+30);
}
function busy(){return stage.classList.contains('sleep')||stage.classList.contains('dizzy')}
function pick(list){let n;do{n=list[Math.floor(Math.random()*list.length)]}while(n===lastTrick&&list.length>1);lastTrick=n;return n}
function peek(){ // the eyes dart left, right, then back to following the pointer
  darting=true;
  [[-5,0],[5,-1],[-4,2],[0,0]].forEach(([x,y],i)=>setTimeout(()=>{
    [pL,pR].forEach(p=>p.style.transform=`translate(${x}px,${y}px)`);if(i===3)darting=false;
  },i*420));
}
function click(){
  if(wake())return;
  const now=Date.now();clicks=clicks.filter(t=>now-t<2600);clicks.push(now);
  if(clicks.length>=5){clicks=[];Object.keys(TRICKS).forEach(a=>stage.classList.remove('a-'+a));stage.classList.add('dizzy');say(MSG.dizzy,2200);setTimeout(()=>stage.classList.remove('dizzy'),2000);return}
  act(pick(['hop','hop','turn','flap','puff','peck','shake']));heart();say(nextTip());
}
/* only the owl's own shape (#hit) is clickable / hoverable, the empty space around it is not */
const hit=document.getElementById('hit');
hit.addEventListener('click',click);
stage.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();click()}});
hit.addEventListener('mouseenter',()=>{if(!wake())stage.classList.add('happy')});
hit.addEventListener('mouseleave',()=>stage.classList.remove('happy'));
/* now and then it does something on its own */
(function idle(){setTimeout(()=>{
  if(!busy()&&!stage.classList.contains('happy')){const n=pick(['tilt','flap','peck','look','turn','puff','look']);n==='look'?peek():act(n)}
  idle();
},7000+Math.random()*6000)})();
setInterval(()=>{if(Date.now()-lastAct>90000&&!stage.classList.contains('sleep')){stage.classList.add('sleep');stage.classList.remove('happy');bub.classList.remove('on')}},4000);
setTimeout(()=>say(MSG.hello,3800),900);
</script></body></html>"""


def render():
    """Draw Jecastaa in the sidebar. Its wrapper (container key 'side_mascot') is positioned by ui.py."""
    code = i18n.lang()
    msg = LINES.get(code, LINES["en"])
    page = _PAGE.replace("__MSG__", json.dumps(msg)).replace("__ARIA__", msg["aria"].replace('"', "&quot;"))
    components.html(page, height=HEIGHT)
