import{H as y,aE as B,d as I,o as g,a as L,f,P as W,w as z,C as G,m as V,G as Y,n as k,Q as D,c as R,M as X,g as J,j as Z,k as S,N as ee}from"./index-CM33kEuP.js";import{t as E}from"./Link.vue_vue_type_script_setup_true_lang-CWv770VB.js";const te="ddd, MMM D, YYYY h:mm A";function ne(t,e=te){return t?B(t).format(e):""}function oe(t){return t?B(t).fromNow():""}function De(t){return(new DOMParser().parseFromString(t,"text/html").body.textContent??"").trim()}function Oe(t="",e=40){return t.length<=e?{text:t}:{text:t.slice(0,e)+"…",title:t}}const O=t=>t.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");function He(t,e){const n=[...new Set(e.filter(Boolean))].sort((r,i)=>i.length-r.length);if(!n.length)return[{text:t,bold:!1}];const o=new RegExp(`(${n.map(O).join("|")})`,"g"),s=new Set(n);return t.split(o).filter(r=>r!=="").map(r=>({text:r,bold:s.has(r)}))}function re(t,e){const n=[];let o="^";for(const i of t.split(/(\{\d+\})/)){const a=/^\{(\d+)\}$/.exec(i);a?(n.push(Number(a[1])),o+="([\\s\\S]+?)"):o+=O(i)}o+="$";const s=new RegExp(o).exec(e);if(!s)return null;const r={};return n.forEach((i,a)=>r[i]=s[a+1]),r}function Pe(t,e){const n=e==="Assigned"?[["{0} self assigned this task: {1}",null],["{0} assigned {1}: {2}",1]]:[["{0} removed their assignment.",null],["Assignment of {0} removed by {1}",0]];for(const[o,s]of n){const r=re(o,t);if(r)return s===null?null:r[s]??null}return null}const se=new Set(["color","background","background-color","border-color"]);function ie(t){if(!t)return t;const e=document.createElement("div");return e.innerHTML=t,e.querySelectorAll("[style]").forEach(n=>{const o=(n.getAttribute("style")||"").split(";").map(s=>s.trim()).filter(s=>s&&!se.has(s.split(":")[0].trim().toLowerCase())).join("; ");o?n.setAttribute("style",o):n.removeAttribute("style")}),e.querySelectorAll("[bgcolor]").forEach(n=>n.removeAttribute("bgcolor")),e.querySelectorAll("font[color]").forEach(n=>n.removeAttribute("color")),e.innerHTML}let x=null;function le(){if(!x){const t=()=>document.documentElement.getAttribute("data-theme")||"light";x=y(t()),new MutationObserver(()=>{x.value=t()}).observe(document.documentElement,{attributes:!0,attributeFilter:["data-theme"]})}return x}function Qe(t,e=[]){if(Array.isArray(t))return t.filter(Boolean).filter(r=>!e.includes(r));const n=[];let o="",s=!1;for(const r of t)r==='"'?(s=!s,o+=r):r===","&&!s?(n.push(o.trim()),o=""):o+=r;return o&&n.push(o.trim()),n.filter(Boolean).filter(r=>!e.includes(r))}const ae=18;function ce(t){const{scrollTop:e,clientHeight:n,scrollHeight:o}=t;return`${e+n<o-1?ae:0}px`}const Fe=I({inheritAttrs:!1,__name:"TimeAgo",props:{timestamp:{}},setup(t){return(e,n)=>(g(),L(f(W),{text:f(ne)(t.timestamp)},{default:z(()=>[G("span",V({class:"whitespace-nowrap leading-6 text-ink-gray-5"},e.$attrs),Y(f(oe)(t.timestamp)),17)]),_:1},8,["text"]))}}),ue="1000px 0px",fe=200,b=new Set;let _=!1;function de(t){const e=y(typeof IntersectionObserver>"u");let n=null,o=null;const s=()=>{n?.disconnect(),n=null,o&&b.delete(o),o=null};return k(t,r=>{if(s(),!r||e.value)return;const i=H(r),u={el:r,root:i,mount:()=>{e.value=!0,s()}};o=u;const d=w=>{w.at(-1)?.isIntersecting?me(u):b.delete(u)};n=new IntersectionObserver(d,{root:i,rootMargin:ue}),n.observe(r)},{immediate:!0,flush:"post"}),D(s),e}function H(t){for(let e=t.parentElement;e&&e!==document.body;e=e.parentElement){const{overflowY:n}=getComputedStyle(e);if(n==="auto"||n==="scroll"||n==="overlay")return e}return null}function me(t){b.add(t),_||P()}function P(){_=!0;const t=()=>{_=!1,pe()?.mount(),b.size&&P()};typeof requestIdleCallback=="function"?requestIdleCallback(t,{timeout:fe}):setTimeout(t)}function pe(){let t=null,e=1/0;for(const n of b){const o=he(n);o<e&&([t,e]=[n,o])}return t}function he({el:t,root:e}){const n=t.getBoundingClientRect(),o=e?.getBoundingClientRect()??{top:0,bottom:window.innerHeight};return Math.max(0,o.top-n.bottom,n.top-o.bottom)}const q=new WeakMap;function ge(t,e){const n=t.contentDocument;if(!n?.head)return;const{css:o,unreadable:s}=ye(),r=n.head.firstChild,i=n.createElement("style");i.textContent=o,e&&i.addEventListener("load",e),n.head.insertBefore(i,r);for(const a of s){const u=a.cloneNode(!0);e&&u.addEventListener("load",e),n.head.insertBefore(u,r)}}function ye(){let t="",e="";const n=[];for(const o of document.styleSheets){if(o.disabled)continue;const s=be(o);s?(t+=s.imports.join(""),e+=s.css):o.ownerNode instanceof HTMLLinkElement&&n.push(o.ownerNode)}return{css:t+e,unreadable:n}}function be(t){const e=F(t);if(!e)return null;const n=q.get(t);if(n?.count===e.length)return n;const o=[],s=t.media.mediaText,r=C(e,t.href||document.baseURI,o,s),i={count:e.length,css:Q(s,r),imports:o};return q.set(t,i),i}function C(t,e,n=[],o=""){let s="";for(const r of t)if(r instanceof CSSStyleRule)we(r.selectorText)&&(s+=r.cssText);else if(r instanceof CSSFontFaceRule)s+=xe(r.cssText,e);else if(typeof CSSPropertyRule<"u"&&r instanceof CSSPropertyRule)s+=r.cssText;else if(r instanceof CSSMediaRule||r instanceof CSSSupportsRule){const i=C(r.cssRules,e,n,o),a=r instanceof CSSMediaRule?"@media":"@supports";i&&(s+=`${a} ${r.conditionText}{${i}}`)}else if(r instanceof CSSImportRule){const i=r.styleSheet&&F(r.styleSheet),a=r.styleSheet?.href||e,u=Se(o,r.media.mediaText);i?s+=Q(r.media.mediaText,C(i,a,n,u)):n.push(ve(r,e,u))}else if(typeof CSSLayerBlockRule<"u"&&r instanceof CSSLayerBlockRule){const i=C(r.cssRules,e,n,o);i&&(s+=`@layer ${r.name}{${i}}`)}return s}function we(t){if(/\.prose-f(?![\w-])|\.email-content/.test(t))return!0;const e=t.replace(/:not\((?:[^()]|\([^()]*\))*\)/g,"");return!/[.#]/.test(e)&&!/\[data-(?!theme)/.test(e)}function ve(t,e,n){const o=t.layerName==null?"":` layer${t.layerName?`(${t.layerName})`:""}`,s=t.supportsText?` supports(${t.supportsText})`:"";return`@import url("${new URL(t.href,e).href}")${o}${s}${n?` ${n}`:""};`}function Se(t,e){if(!t||t==="all")return e;if(!e||e==="all")return t;const o=t.split(",").flatMap(s=>e.split(",").map(r=>[s.trim(),r.trim()])).map(([s,r])=>Ee(s,r)).filter(Boolean);return o.length?o.join(", "):"not all"}function Ee(t,e){const[n,...o]=N(t),[s,...r]=N(e);return n&&s&&n!==s&&n!=="all"&&s!=="all"?null:[n&&n!=="all"?n:s,...o,...r].filter(Boolean).join(" and ")}function N(t){const e=t.split(/\s+and\s+/i);return e[0].startsWith("(")?["",...e]:e}function Q(t,e){return t&&e?`@media ${t}{${e}}`:e}function xe(t,e){return t.replace(/url\((["']?)([^"')]+)\1\)/g,(n,o,s)=>{try{return`url("${new URL(s,e).href}")`}catch{return n}})}function F(t){try{return t.cssRules}catch{return null}}const h="replied-content",Ce=[{selector:"div.gmail_quote",holds:"element"},{selector:"div#appendonsend",holds:"marker"},{selector:"p.reply-to-content",holds:"marker"},{selector:"div.yahoo_quoted",holds:"element"}];function ke(t){const e=new DOMParser().parseFromString(t,"text/html");Re(e),e.querySelectorAll(`.${h}`).forEach(s=>s.classList.remove(h));const n=_e(e);let o=!1;return n&&e.querySelectorAll(n.selector).forEach(s=>{s.closest(`.${h}`)||Te(e,s,n)&&(o=!0)}),{html:e.body.innerHTML,hasQuote:o}}function Re(t){t.querySelectorAll("script").forEach(e=>e.remove()),t.querySelectorAll("*").forEach(e=>{for(const n of[...e.attributes])n.name.toLowerCase().startsWith("on")&&e.removeAttribute(n.name)})}function _e(t){let e;for(const n of Ce){const o=t.querySelector(n.selector);o&&(!e||o.compareDocumentPosition(e.el)&Node.DOCUMENT_POSITION_FOLLOWING)&&(e={kind:n,el:o})}return e?.kind}function Te(t,e,n){const o=e.parentElement;if(!o)return!1;const s=t.createElement("div");if(s.classList.add(h),n.holds==="element"){const a=e.previousElementSibling;return a?.tagName==="BR"&&a.remove(),o.replaceChild(s,e),s.append(e),!0}const r=Array.from(o.children),i=r.slice(r.indexOf(e)+1);return i.length===0?!1:(s.append(...i),o.replaceChild(s,e),!0)}const T=new WeakMap;let A=null;function Ae(t){typeof ResizeObserver>"u"||(k(t,(e,n)=>{n&&M().unobserve(n),e&&(T.set(e,e.offsetHeight),M().observe(e))},{immediate:!0,flush:"post"}),D(()=>t.value&&A?.unobserve(t.value)))}function M(){return A??=new ResizeObserver(t=>{for(const{target:e}of t){const n=e.offsetHeight,o=n-(T.get(e)??n);T.set(e,n),o&&$e(e,o)}}),A}function $e(t,e){const n=H(t);!n||getComputedStyle(n).flexDirection!=="column-reverse"||Math.abs(n.scrollTop)<1||t.getBoundingClientRect().bottom<=n.getBoundingClientRect().top||(n.scrollTop-=e)}const qe=["srcdoc"],Ne={key:1,class:"h-10","aria-hidden":"true"},Me=500,Be=I({__name:"EmailContent",props:{content:{}},setup(t){const e=t,n=y(null),o=y(null),s=de(o);Ae(o);const r=le(),i=r.value,a=S(()=>r.value==="dark"?"dark":"light"),u=S(()=>ke(ie(e.content))),d=y(!1),w=S(()=>d.value?"shown":"hidden"),K=S(()=>`
  <!DOCTYPE html>
  <html data-theme="${i}">
  <head>
    <meta http-equiv="Content-Security-Policy" content="script-src 'none'; object-src 'none';" />
    <base target="_blank" />
    <style>
      /* color-scheme paints the default canvas and text, so the very first frame is
         already the right theme instead of the browser's white until the host CSS lands */
      :root {
        color-scheme: light;
        --bg-surface-gray-3: #ededed;
        --bg-surface-gray-4: #e2e2e2;
      }
      [data-theme='dark'] {
        color-scheme: dark;
        --bg-surface-gray-3: #343434;
        --bg-surface-gray-4: #424242;
      }
      /* the card behind is bg-surface-base; showing it through beats repainting it here */
      html,
      body {
        background: transparent;
      }
      /* the quote stays out until the ⋯ under the email shows it */
      html:not([data-quote="shown"]) .${h} {
        display: none;
      }
      /* stands in for the blank line Gmail puts above its quote, dropped while it was hidden */
      .${h} {
        margin-top: 1em;
      }
      body {
        margin: 0;
      }
      .email-content {
        /* normalize with the 14px comment body; iframe otherwise falls back to browser defaults */
        font-family: "Inter Variable", InterVar, ui-sans-serif, system-ui, -apple-system,
          "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        font-size: 14px;
        line-height: 1.6;
        word-break: break-word;
        /* flow-root contains child margins; padding-top adds breathing room that scrolls away */
        display: flow-root;
        padding-top: 12px;
      }
      /* drop leading/trailing margins so the body sits flush to the padding */
      .email-content > :first-child {
        margin-top: 0;
      }
      .email-content > :last-child {
        margin-bottom: 0;
      }

      .email-content :is(:where(img):not(:where([class~='not-prose'], [class~='not-prose'] *))) {
        border-width: 0;
      }
      .email-content :where(img):not(:where([class~='not-prose'], [class~='not-prose'] *)) {
        margin: 0;
      }
      .email-content :where(blockquote p:first-of-type):not(:where([class~='not-prose'], [class~='not-prose'] *))::before {
        content: none;
      }
      .email-content :where(blockquote p:last-of-type):not(:where([class~='not-prose'], [class~='not-prose'] *))::after {
        content: none;
      }
    </style>
  </head>
  <body>
    <div class="email-content prose-f">${u.value.html}</div>
  </body>
  </html>
  `);function $(){const l=n.value,c=l?.contentDocument?.documentElement;l&&c&&l.style.setProperty("--fade",ce(c))}function v(){const l=n.value,c=l?.contentDocument?.documentElement;!l||!c||(l.style.height=`${c.offsetHeight+1}px`,$())}function U(){d.value=!d.value;const l=n.value?.contentDocument;l?.documentElement.setAttribute("data-quote",w.value),v(),d.value&&j(l)}function j(l){const c=l?.querySelector(`.${h}`),p=l?.defaultView;if(!c||!p)return;const m=c.getBoundingClientRect().top;m<p.innerHeight||p.scrollBy({top:m-24,behavior:"smooth"})}return k(n,l=>{l&&(l.onload=()=>{const c=l.contentWindow?.document.querySelector(".email-content");if(!c)return;const p=c.closest("html");p&&(p.setAttribute("data-theme",r.value),p.setAttribute("data-quote",w.value),l.contentWindow?.addEventListener("scroll",$,{passive:!0}),ge(l,v),v(),l.contentDocument?.fonts?.ready.then(v),l.contentDocument?.addEventListener("pointerdown",()=>{document.dispatchEvent(new PointerEvent("pointerdown",{bubbles:!0}))}),l.contentDocument?.addEventListener("keydown",m=>{document.dispatchEvent(new KeyboardEvent("keydown",{key:m.key,code:m.code,ctrlKey:m.ctrlKey,metaKey:m.metaKey,shiftKey:m.shiftKey,altKey:m.altKey,bubbles:!0}))}))})}),k(r,l=>{const c=n.value?.contentDocument?.documentElement;c&&c.setAttribute("data-theme",l)}),(l,c)=>(g(),R("div",{ref_key:"rootRef",ref:o,class:"w-full"},[f(s)?(g(),R("iframe",{key:0,ref_key:"iframeRef",ref:n,srcdoc:K.value,title:"Email content",sandbox:"allow-same-origin allow-popups allow-popups-to-escape-sandbox",referrerpolicy:"no-referrer",class:"prose-f email-fade block h-10 w-full",style:X({maxHeight:`${Me}px`,colorScheme:a.value})},null,12,qe)):(g(),R("div",Ne)),f(s)&&u.value.hasQuote?(g(),L(f(J),{key:2,class:"mt-2",variant:"ghost",icon:"lucide-ellipsis",label:d.value?f(E)("Hide quoted text"):f(E)("Show quoted text"),tooltip:d.value?f(E)("Hide quoted text"):f(E)("Show quoted text"),"aria-expanded":d.value,"data-email-quote-toggle":"",onClick:U},null,8,["label","tooltip","aria-expanded"])):Z("",!0)],512))}}),Ke=ee(Be,[["__scopeId","data-v-f756db46"]]);export{Ke as E,Fe as _,He as a,De as b,Pe as g,Qe as s,Oe as t};
