(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))s(r);new MutationObserver(r=>{for(const i of r)if(i.type==="childList")for(const c of i.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&s(c)}).observe(document,{childList:!0,subtree:!0});function a(r){const i={};return r.integrity&&(i.integrity=r.integrity),r.referrerPolicy&&(i.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?i.credentials="include":r.crossOrigin==="anonymous"?i.credentials="omit":i.credentials="same-origin",i}function s(r){if(r.ep)return;r.ep=!0;const i=a(r);fetch(r.href,i)}})();async function A(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function H(e,t){try{const a=localStorage.getItem(e);if(!a)return t;const s=JSON.parse(a);return typeof s=="object"&&s!==null?{...t,...s}:t}catch{return t}}function C(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}const _=window.matchMedia("(prefers-reduced-motion: reduce)");class L{constructor(t,a,s,r){this.steps=t,this.intervalMs=a,this.onStep=s,this.onState=r,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(_.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function R(e,t,a,s){const r={schema:1,package_version:a.package_version,data_sha256:a.data_sha256,claim_ids:s,exported_at:new Date().toISOString(),...t},i=new Blob([JSON.stringify(r,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(i),c.download=e,c.click(),URL.revokeObjectURL(c.href)}const k="swip-twin-viewer",x=document.querySelector("#status"),P=document.querySelector("#error"),E=document.querySelector("#app"),T=document.querySelector("footer"),D="http://www.w3.org/2000/svg",j=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),$=e=>e.toFixed(4);function m(e,t){const a=e.claims.find(s=>s.id===t);if(!a)throw new Error(`claim ${t} missing`);return`<p class="claim" data-claim="${t}">${j(a.text)} <span class="cid">${t}</span></p>`}function N(e,t){const a=new Set,s=[t];for(;s.length;){const r=s.pop();for(const[i,c]of e.edges)i===r&&!a.has(c)&&(a.add(c),s.push(c))}return a}function W(e,t){const a=new Map;for(const[o,d]of e.edges)o<t&&d<t&&a.set(o,[...a.get(o)??[],d]);const s=new Map;let r=0,i=0;const c=(o,d)=>{i=Math.max(i,d);const p=(a.get(o)??[]).sort((f,w)=>f-w),b=p.length?p.map(f=>c(f,d+1)).reduce((f,w)=>f+w,0)/p.length:r++;return s.set(o,{x:b,y:d}),b};c(e.root,0);const v=[...new Set(e.edges.map(o=>o[1]).filter(o=>o>=t&&o!==e.goal))].sort((o,d)=>o-d),l=Math.max(r-1,1);v.forEach((o,d)=>s.set(o,{x:l*(d+1)/(v.length+1),y:i+1})),s.set(e.goal,{x:l/2,y:i+2});const u=200/l;for(const[o,d]of s)s.set(o,{x:20+d.x*u,y:22+d.y*46});return s}function g(e,t,a){const s=document.createElementNS(D,e);for(const[r,i]of Object.entries(t))s.setAttribute(r,String(i));return a!==void 0&&(s.textContent=a),s}function M(e,t,a,s,r,i){const c=W(t,s),v=r?N(t,a.intervened):new Set;for(const[l,u]of t.edges){const o=c.get(l),d=c.get(u),p=r&&u===a.intervened;e.append(g("line",{x1:o.x,y1:o.y,x2:d.x,y2:d.y,class:p?"edge cut":v.has(u)?"edge below":"edge"}))}for(const[l,u]of c){const o=["node"];v.has(l)&&o.push("below"),r&&l===a.intervened&&o.push("do"),l===t.goal&&o.push("goal"),e.append(g("circle",{cx:u.x,cy:u.y,r:9,class:o.join(" ")}));const d=l===t.goal?"g":l>=s?`e${l-s+1}`:String(l);e.append(g("text",{x:u.x,y:u.y+3.5,class:"nlabel"},d)),i&&l===a.evidence&&e.append(g("circle",{cx:u.x,cy:u.y,r:14,class:"ring"}))}}function I(e,t,a,s){const r=e.structures[String(t.seed)],i=document.createElement("figure");i.className="trees";const c=Math.max(...[...W(r,e.tree_nodes).values()].map(p=>p.y))+22,v=g("svg",{viewBox:`0 0 500 ${c}`,role:"img","aria-labelledby":`cap-${t.seed}-${a}`}),l=g("g",{}),u=g("g",{transform:"translate(260 0)"});M(l,r,t,e.tree_nodes,!1,a!=="swip"),M(u,r,t,e.tree_nodes,!0,a!=="tn"),v.append(l,g("line",{x1:250,y1:6,x2:250,y2:c-6,class:"divider"}),u);const o=document.createElement("p");o.className="worlds",o.textContent=`Left: factual world. Right: intervened world, do(r(${t.intervened}) = false).`,i.append(v,o);const d=document.createElement("figcaption");return d.id=`cap-${t.seed}-${a}`,d.textContent=s,i.append(d),i}function B(){return`<ul class="legend" aria-label="Drawing key">
    <li><span class="key ring-key" aria-hidden="true"></span>evidence r(v) = false, ringed in the world it is read in</li>
    <li><span class="key do-key" aria-hidden="true"></span>intervened node, its incoming edges cut</li>
    <li><span class="key below-key" aria-hidden="true"></span>below the intervened node: can differ between the worlds</li>
    <li><span class="key goal-key" aria-hidden="true"></span>g, the goal node queried in the intervened world; e1 and e2 are the extra nodes</li>
  </ul>`}function U(e,t){const c=[[!0,"below"],[!1,"not below"]];let v="";return c.forEach(([l,u],o)=>{const d=40+o*70;v+=`<text x="80" y="${d+4}" class="clabel" text-anchor="end">${u}</text><line x1="90" x2="580" y1="${d}" y2="${d}" class="track"/>`,e.cases.filter(p=>p.descendant===l&&p.excluded===void 0).forEach((p,b)=>{const f=Math.abs(p.p_swip-p.p_tn),w=90+f/.1746*490,S=(b%5-2)*4,y=t&&t.seed===p.seed&&t.descendant===l;v+=`<circle cx="${w.toFixed(1)}" cy="${d+S}" r="${y?6:3.5}" class="${y?"dot on":"dot"}"><title>seed ${p.seed}: ${$(f)}</title></circle>`})}),v+=`<line x1="90" x2="580" y1="150" y2="150" class="axis"/><text x="90" y="168" class="tick">0</text><text x="580" y="168" class="tick" text-anchor="end">0.1746</text><text x="${670/2}" y="190" class="tick" text-anchor="middle">|P_SWIP minus P_TN| per query</text>`,`<div class="scroll-region" role="region" aria-label="Chart of the difference per query" tabindex="0"><svg viewBox="0 0 600 200" class="chart" role="img" aria-labelledby="chart-cap">${v}</svg></div>`}function F(e){const t=n=>e.cases.filter(h=>h.descendant===n&&h.excluded===void 0),a=e.cases.find(n=>n.seed===e.saved_example_seed&&!n.descendant&&n.excluded===void 0)??t(!1)[0],s=H(k,{descendant:!0,reader:"tn"});typeof s.descendant!="boolean"&&(s.descendant=!0),s.reader!=="tn"&&s.reader!=="swip"&&(s.reader="tn");let r=t(s.descendant)[0];document.querySelector("#hero-claims").innerHTML=`
      <h2 class="h-small">The paper's width ordering, Fig. 5 development slice</h2>
      ${m(e,"C10")}
      <h2 class="h-small">Control: evidence not below the intervened node</h2>
      ${m(e,"C2")}
      <p><a class="action" href="#viewer">Inspect a saved query</a></p>`,E.innerHTML=`

  <section aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: what it set out to do</h2>
    <p>A counterfactual query asks: given what we saw, what would have happened had we forced an atom to a value? The twin network of Kiesel et al. 2023 answers it with two copies of the program that share every random choice: the evidence is read in the factual copy, the intervention and the query sit in the counterfactual copy. SWIP removes the rules of the intervened atom, replaces its uses with a fixed value and evaluates evidence and query in that one program. The paper's experiments report treewidth and compile time on random reachability programs, not query probabilities.</p>
    <h3>What we reproduced: the width ordering on a development slice</h3>
    ${m(e,"C10")}
    <h3>Why we rebuilt the benchmark instead of running the upstream code</h3>
    ${m(e,"C12")}
    ${m(e,"C11")}
  </section>

  <section aria-labelledby="study-h">
    <h2 id="study-h">Our study: where the evidence is read</h2>
    <p>We asked both methods for the probability that the goal is reached under do(r(v') = false), given the evidence r(v) = false, on 48 programs. Each program gives one query where v sits below v' and one where it does not.</p>
    ${m(e,"C13")}
    <h3>Evidence not below the intervened node (non-descendant stratum)</h3>
    ${m(e,"C2")}
    <h3>Evidence below the intervened node (descendant stratum)</h3>
    ${m(e,"C1")}
    ${m(e,"C4")}
    <h3>Both strata: SWIP against a twin network with the evidence moved</h3>
    ${m(e,"C3")}
  </section>

  <section aria-labelledby="viewer-h" id="viewer">
    <h2 id="viewer-h">Inspect one saved query</h2>
    <p>Pick a query from the run, choose which method's reading of the evidence to draw, compare the two answers, and download the case. The values are the saved rows of the run, checked by the validator.</p>
    <div class="controls">
      <fieldset>
        <legend>Stratum</legend>
        <label><input type="radio" name="stratum" value="d"> Evidence below the intervened node</label>
        <label><input type="radio" name="stratum" value="n"> Evidence not below</label>
      </fieldset>
      <label class="select">Query (program seed)
        <select id="case"></select>
      </label>
      <fieldset>
        <legend>Draw the evidence as read by</legend>
        <label><input type="radio" name="reader" value="tn"> Twin network: factual world</label>
        <label><input type="radio" name="reader" value="swip"> SWIP: intervened world</label>
      </fieldset>
    </div>
    <div class="viewer-body">
      <div id="viewer-figure"></div>
      <div class="readout">
        <dl class="pair-list" id="values"></dl>
        <p id="verdict" class="verdict" aria-live="polite"></p>
        <div class="buttons">
          <button type="button" id="play">Step through this stratum</button>
          <button type="button" id="pause" hidden>Pause</button>
          <span id="playstate" class="muted">paused</span>
          <button type="button" id="export">Download this case</button>
        </div>
        <p class="muted small">The download carries the data hash and claim ids; website/tools/check_export.py accepts it only if every value matches the saved row.</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="chart-h">
    <h2 id="chart-h">Measured difference per query, both strata</h2>
    <div id="chart"></div>
    <p id="chart-cap" class="muted">Each dot is one evaluated query. Top row: evidence below the intervened node (descendant stratum); bottom row: evidence not below it. The larger green dot is the query open in the viewer. ${j(e.claims.find(n=>n.id==="C4").text)}</p>
  </section>

  <section aria-labelledby="more-h">
    <h2 id="more-h">Methods, checks, limits and sources</h2>
    <details><summary>Checks on this run</summary>${m(e,"C6")}${m(e,"C7")}${m(e,"C8")}${m(e,"C9")}${m(e,"C5")}</details>
    <details><summary>Methods</summary><p>Exact inference with ProbLog and the SDD backend on three programs per query: SWIP, the twin network with the evidence in the factual copy, and the twin network with the evidence in the counterfactual copy. Every probabilistic choice is a named fact, so both copies share noise exactly. Two answers count as different when they differ by more than 1e-9. The generator, SWIP and the twin network are our reimplementation from the paper's text and the upstream code.</p></details>
    <details><summary>Limits and what was not run</summary>${m(e,"C14")}<p>The disagreement rate depends on how often a descendant evidence atom changes value, so it is specific to this generator and size. We read part of the paper at quick depth and did not check whether the correctness theorem's assumptions exclude evidence below the intervened atom.</p></details>
    <details><summary>Sources and licenses</summary><ul>
      <li>Paper: Habib, Belle, He, "Efficient Counterfactual Reasoning in ProbLog via Single World Intervention Programs", <a href="https://arxiv.org/abs/2603.20505">arXiv 2603.20505v1</a>.</li>
      <li>Upstream code read, not copied: <a href="https://github.com/EVIEHub/swip">github.com/EVIEHub/swip</a> at commit 8d4b799, MIT license.</li>
      <li>Reference method: the twin network of Kiesel et al. 2023.</li>
      <li>Design review list: unslop by Damir Sokolovsky, CC BY 4.0.</li>
    </ul></details>
  </section>`,document.querySelector("#saved").replaceChildren(I(e,a,"both",`Saved example, seed ${a.seed}: evidence r(${a.evidence}) is not below the intervened node ${a.intervened}, so it has the same value in both worlds. Twin network ${$(a.p_tn)}, SWIP ${$(a.p_swip)}.`));const i=document.createElement("div");i.innerHTML=B(),document.querySelector("#saved").append(i.firstElementChild);const c=document.querySelector("#case"),v=document.querySelector("#viewer-figure"),l=document.querySelector("#values"),u=document.querySelector("#verdict"),o=document.querySelector("#chart"),d=document.querySelector("#play"),p=document.querySelector("#pause"),b=document.querySelector("#playstate");_.matches&&(d.hidden=!0,b.hidden=!0);const f=()=>{const n=t(s.descendant);c.innerHTML=n.map(h=>`<option value="${h.seed}">seed ${h.seed}: v' = ${h.intervened}, v = ${h.evidence}</option>`).join(""),n.includes(r)||(r=n[0]),c.value=String(r.seed)},w=()=>{const n=r,h=Math.abs(n.p_swip-n.p_tn);v.replaceChildren(I(e,n,s.reader,`Seed ${n.seed}: intervened node ${n.intervened}, evidence node ${n.evidence}, ${n.descendant?"below":"not below"} the intervened node. Ringed: where ${s.reader==="tn"?"the twin network":"SWIP"} reads the evidence.`)),l.innerHTML=`
      <dt>Twin network, evidence in the factual world</dt><dd class="num ${s.reader==="tn"?"lead":""}">${$(n.p_tn)}</dd>
      <dt>SWIP, evidence in the intervened world</dt><dd class="num ${s.reader==="swip"?"lead":""}">${$(n.p_swip)}</dd>
      <dt>Twin network with the evidence moved to the intervened world</dt><dd class="num">${$(n.p_tn_cf_evidence)}</dd>
      <dt>|SWIP minus twin network|</dt><dd class="num">${$(h)}</dd>`,u.textContent=n.disagree?`The two answers differ (by more than 1e-9) for seed ${n.seed}. SWIP ${n.mechanism_match?"equals":"does not equal"} the twin network with the evidence moved.`:`The two answers agree to 1e-9 for seed ${n.seed}.`,o.innerHTML=U(e,n)},S=()=>{document.querySelectorAll("input[name=stratum]").forEach(n=>{n.checked=n.value==="d"===s.descendant}),document.querySelectorAll("input[name=reader]").forEach(n=>{n.checked=n.value===s.reader})};let y=new L(t(s.descendant).length,900,()=>{},()=>{});const q=()=>{const n=t(s.descendant);y=new L(n.length,900,h=>{r=n[h],c.value=String(r.seed),w()},h=>{b.textContent=h,d.hidden=h==="playing"||_.matches,p.hidden=h!=="playing"})};q(),document.querySelectorAll("input[name=stratum]").forEach(n=>n.addEventListener("change",()=>{y.pause(),s.descendant=n.value==="d",C(k,s),f(),q(),w()})),document.querySelectorAll("input[name=reader]").forEach(n=>n.addEventListener("change",()=>{s.reader=n.value,C(k,s),w()})),c.addEventListener("change",()=>{y.pause(),r=t(s.descendant).find(n=>String(n.seed)===c.value),w()}),d.addEventListener("click",()=>{const n=t(s.descendant),h=n.indexOf(r);h>=n.length-1?y.jump(0):y.jump(h),y.play()}),p.addEventListener("click",()=>y.pause()),document.querySelector("#export").addEventListener("click",()=>{const n=r,h=n.descendant?["C1","C3","C4","C13"]:["C2","C3","C4"];R(`swip-twin-case-seed-${n.seed}-${n.descendant?"descendant":"non-descendant"}.json`,{case:{seed:n.seed,descendant:n.descendant,intervened:n.intervened,evidence:n.evidence,p_swip:n.p_swip,p_tn:n.p_tn,p_tn_cf_evidence:n.p_tn_cf_evidence,disagree:n.disagree,mechanism_match:n.mechanism_match,abs_difference:Math.abs(n.p_swip-n.p_tn)},rows_sha256:e.rows_sha256,reader_drawn:s.reader},e,h)}),S(),f(),w()}async function O(){x.setAttribute("aria-busy","true"),x.textContent="Loading saved results",x.hidden=!1,P.hidden=!0;try{const e=await A();if(!Array.isArray(e.cases)||!e.structures)throw new Error("unexpected data shape");F(e),E.hidden=!1,E.setAttribute("data-ready",""),x.setAttribute("aria-busy","false"),x.textContent="Saved results loaded",T.hidden=!1}catch{x.setAttribute("aria-busy","false"),x.textContent="",P.hidden=!1,T.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{O()});O();
