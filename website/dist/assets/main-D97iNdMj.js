(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))i(s);new MutationObserver(s=>{for(const a of s)if(a.type==="childList")for(const o of a.addedNodes)o.tagName==="LINK"&&o.rel==="modulepreload"&&i(o)}).observe(document,{childList:!0,subtree:!0});function n(s){const a={};return s.integrity&&(a.integrity=s.integrity),s.referrerPolicy&&(a.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?a.credentials="include":s.crossOrigin==="anonymous"?a.credentials="omit":a.credentials="same-origin",a}function i(s){if(s.ep)return;s.ep=!0;const a=n(s);fetch(s.href,a)}})();async function C(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const e=await t.json();if(e.schema!==1||!Array.isArray(e.claims))throw new Error("unexpected data shape");return e}function E(t,e){try{const n=localStorage.getItem(t);if(!n)return e;const i=JSON.parse(n);return typeof i=="object"&&i!==null?{...e,...i}:e}catch{return e}}function A(t,e){try{localStorage.setItem(t,JSON.stringify(e))}catch{}}const v=window.matchMedia("(prefers-reduced-motion: reduce)");class R{constructor(e,n,i,s){this.steps=e,this.intervalMs=n,this.onStep=i,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(v.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(e){this.step=Math.max(0,Math.min(e,this.steps-1)),this.onStep(this.step)}stop(e){window.clearInterval(this.timer),this.timer=void 0,this.onState(e)}}function N(t,e,n,i){const s={schema:1,package_version:n.package_version,data_sha256:n.data_sha256,claim_ids:i,exported_at:new Date().toISOString(),...e},a=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),o=document.createElement("a");o.href=URL.createObjectURL(a),o.download=t,o.click(),URL.revokeObjectURL(o.href)}const S="study-103-pair",p=document.querySelector("#status"),_=document.querySelector("#error"),c=document.querySelector("#app"),b=t=>t.replace(/[&<>"]/g,e=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[e]);function j(t,e){const a=o=>(o-.12)/.1*100;return t.map(o=>{const h=a(o.rebrac_mse),u=a(o.fql_mse);return`<li class="rail-row${o.seed===e?" is-selected":""}" data-seed="${o.seed}">
      <span class="rail-seed mono">Seed ${o.seed}</span>
      <span class="rail" aria-hidden="true">
        <span class="rail-gap" style="left:${h}%;width:${u-h}%"></span>
        <span class="peg peg-rebrac" style="left:${h}%"></span>
        <span class="peg peg-fql" style="left:${u}%"></span>
      </span>
      <span class="rail-values mono">${o.show.fql_mse} vs ${o.show.rebrac_mse}</span>
    </li>`}).join("")}function $(t,e,n){return`<div class="card">
    <h4>${b(n)}: seed pair ${t.seed}</h4>
    <dl class="pair-list">
      <dt>FQL action MSE</dt><dd class="mono">${t.show.fql_mse}</dd>
      <dt>ReBRAC action MSE</dt><dd class="mono">${t.show.rebrac_mse}</dd>
      <dt>FQL over ReBRAC</dt><dd class="mono">${t.show.ratio} times</dd>
      <dt>L against the cut -0.223</dt><dd class="mono">${t.show.log_ratio}, ${t.log_ratio<e.threshold?"below: ReBRAC closer":"not below"}</dd>
      <dt>FQL distillation term</dt><dd class="mono">${t.show.fql_distill_mse}, below 0.9036</dd>
      <dt>Task success</dt><dd class="mono">FQL ${Math.round(t.fql_success*e.episodes)} of ${e.episodes}, ReBRAC ${Math.round(t.rebrac_success*e.episodes)} of ${e.episodes}</dd>
      <dt>Saved results</dt><dd class="mono path">${b(t.fql_result)}<br>${b(t.rebrac_result)}</dd>
    </dl>
  </div>`}function x(t){const e=t,n=e.rows.map(r=>r.seed),i=E(S,{seed:1,compare:0});let s=n.includes(Number(i.seed))?Number(i.seed):1,a=n.includes(Number(i.compare))&&Number(i.compare)!==s?Number(i.compare):0;c.innerHTML=`
    <div class="inspector">
      <div class="controls">
        <fieldset class="seeds">
          <legend>Seed pair</legend>
          ${n.map(r=>`<label class="seed"><input type="radio" name="seed" value="${r}" data-seed-btn="${r}"><span>Seed ${r}</span></label>`).join("")}
        </fieldset>
        <label class="compare">Compare with
          <select id="compare">
            <option value="0">No second pair</option>
            ${n.map(r=>`<option value="${r}">Seed pair ${r}</option>`).join("")}
          </select>
        </label>
        <div class="play">
          <button id="play" type="button" class="quiet">Step through seeds</button>
          <span id="playstate" class="muted">stopped</span>
        </div>
      </div>
      <figure class="chart">
        <figcaption>
          <h3 id="chart-h">Distance to the dataset action at 2,000 steps, seeds 1 to 5</h3>
          <p class="legend"><span class="legend-item"><span class="key key-fql" aria-hidden="true"></span>FQL (hollow)</span> <span class="legend-item"><span class="key key-rebrac" aria-hidden="true"></span>ReBRAC control (filled)</span> <span>Further right is further from the data.</span></p>
        </figcaption>
        <ol id="rail" class="rail-list" aria-labelledby="chart-h"></ol>
      </figure>
      <div id="evidence" class="evidence stack-grid" aria-live="polite"></div>
      <div class="export">
        <button id="export" type="button" class="primary">Export pair record</button>
        <p class="muted">A JSON file with the selected pairs, their saved-result paths, the data hash and claim ids C1, C2, C6, C12 and C13.</p>
      </div>
    </div>`;const o=c.querySelector("#rail"),h=c.querySelector("#evidence"),u=c.querySelector("#compare"),f=c.querySelector("#play"),L=c.querySelector("#playstate"),m=()=>{const r=e.rows.find(l=>l.seed===s),d=e.rows.find(l=>l.seed===a);o.innerHTML=j(e.rows,s),o.setAttribute("aria-label",e.rows.map(l=>`Seed ${l.seed}: FQL ${l.show.fql_mse}, ReBRAC ${l.show.rebrac_mse}`).join("; ")),h.innerHTML=$(r,e,"Selected")+(d?$(d,e,"Compared"):""),c.querySelectorAll("input[name=seed]").forEach(l=>{l.checked=Number(l.value)===s}),u.value=String(a),A(S,{seed:s,compare:a})};c.querySelectorAll("input[name=seed]").forEach(r=>r.addEventListener("change",()=>{s=Number(r.value),a===s&&(a=0),m()})),u.addEventListener("change",()=>{a=Number(u.value)===s?0:Number(u.value),m()});let g=!1;const y=new R(n.length,900,r=>{s=n[r],a===s&&(a=0),m()},r=>{g=r==="playing",L.textContent=r==="playing"?"playing":r==="paused"?"paused":"stopped",f.textContent=r==="playing"?"Pause":"Step through seeds"});f.addEventListener("click",()=>{if(g){y.pause();return}y.reset(),y.play()});const w=()=>{f.parentElement.hidden=v.matches};v.addEventListener("change",w),w(),c.querySelector("#export").addEventListener("click",()=>{const r=[s,...a?[a]:[]].map(d=>e.rows.find(l=>l.seed===d));N(`pair-record-seed-${r.map(d=>d.seed).join("-")}.json`,{setting:{task:"puzzle-3x3-play-singletask-task4-v0",steps:2e3},decision:e.decision,threshold:e.threshold,pairs:r.map(d=>({seed:d.seed,fql_mse:d.fql_mse,rebrac_mse:d.rebrac_mse,log_ratio:d.log_ratio,fql_distill_mse:d.fql_distill_mse,fql_result:d.fql_result,rebrac_result:d.rebrac_result}))},e,["C1","C2","C6","C12","C13"])}),m()}async function q(){p.hidden=!1,p.setAttribute("aria-busy","true"),p.textContent="Loading saved results",_.hidden=!0;try{const t=await C();if(!Array.isArray(t.rows))throw new Error("unexpected data shape");x(t),c.hidden=!1,c.setAttribute("data-ready",""),p.setAttribute("aria-busy","false"),p.textContent="Saved results loaded",p.hidden=!0}catch{p.setAttribute("aria-busy","false"),p.textContent="",_.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{q()});q();
