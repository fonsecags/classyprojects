/* Classy Projects assistant, PREVIEW build.
   Scripted answers, no backend. Swap the script tag for the deployed assistant.js
   (see /assistant) when the service is live. */
(function () {
  "use strict";
  var MAIL = "hello@classyprojects.com";

  var css = `
  .cpa-btn{position:fixed;right:1.1rem;bottom:1.1rem;z-index:2147483000;display:inline-flex;align-items:center;gap:.5rem;
    font-family:var(--display);font-size:.87rem;font-weight:600;padding:.7rem 1.05rem;cursor:pointer;
    background:var(--cobalt);color:#fff;border:1px solid var(--cobalt);box-shadow:0 10px 28px rgba(0,0,0,.24)}
  .cpa-btn:hover{filter:brightness(1.08)}
  .cpa-panel{position:fixed;right:1.1rem;bottom:1.1rem;z-index:2147483001;width:min(392px,calc(100vw - 2.2rem));
    max-height:min(640px,calc(100vh - 2.2rem));display:none;flex-direction:column;background:var(--panel);color:var(--fg);
    border:1px solid var(--line);box-shadow:0 26px 64px rgba(0,0,0,.3);font-family:var(--prose)}
  .cpa-panel.cpa-on{display:flex}
  .cpa-head{padding:.85rem 1rem;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:flex-start;gap:1rem}
  .cpa-head b{font-family:var(--display);font-size:.92rem;font-weight:700;display:block}
  .cpa-head em{font-style:italic;font-size:.8rem;color:var(--dim);display:block;margin-top:.2rem;line-height:1.45}
  .cpa-x{background:none;border:0;color:var(--dim);font-size:1.2rem;line-height:1;cursor:pointer;padding:.1rem .2rem}
  .cpa-x:hover{color:var(--fg)}
  .cpa-log{flex:1;overflow-y:auto;padding:1rem;display:flex;flex-direction:column;gap:.7rem;min-height:190px}
  .cpa-m{font-size:.93rem;line-height:1.62;padding:.65rem .8rem;border:1px solid var(--line);white-space:pre-wrap;overflow-wrap:anywhere}
  .cpa-a{background:var(--sheet);color:var(--muted)}
  .cpa-u{background:transparent;border-color:var(--cobalt);color:var(--fg);align-self:flex-end;max-width:88%}
  .cpa-chips{display:flex;flex-wrap:wrap;gap:.35rem}
  .cpa-chip{font-family:var(--display);font-size:.83rem;font-weight:600;color:var(--muted);background:transparent;
    border:1px solid var(--line);padding:.35rem .6rem;cursor:pointer}
  .cpa-chip:hover{color:var(--fg);border-color:var(--fg)}
  .cpa-foot{border-top:1px solid var(--line);padding:.8rem 1rem;display:flex;flex-direction:column;gap:.6rem}
  .cpa-foot textarea{width:100%;min-height:60px;max-height:150px;resize:vertical;background:var(--sheet);border:1px solid var(--line);
    color:var(--fg);font-family:var(--prose);font-size:.92rem;padding:.55rem .65rem;line-height:1.5}
  .cpa-foot textarea:focus{outline:none;border-color:var(--cobalt)}
  .cpa-row{display:flex;justify-content:space-between;align-items:center;gap:.8rem}
  .cpa-row small{font-style:italic;font-size:.78rem;color:var(--dim)}
  .cpa-send{font-family:var(--display);font-size:.86rem;font-weight:600;padding:.5rem .9rem;cursor:pointer;
    background:var(--fg);color:var(--sheet);border:1px solid var(--fg)}
  .cpa-send[disabled]{opacity:.4;cursor:not-allowed}
  .cpa-dots span{display:inline-block;width:5px;height:5px;background:var(--dim);margin-right:3px;animation:cpaB 1.1s infinite}
  .cpa-dots span:nth-child(2){animation-delay:.15s}.cpa-dots span:nth-child(3){animation-delay:.3s}
  @keyframes cpaB{0%,60%,100%{opacity:.25}30%{opacity:1}}
  @media (prefers-reduced-motion:reduce){.cpa-dots span{animation:none;opacity:.6}}
  `;
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  var A = {
    hello:
      "Hello. I am the Classy Projects assistant. Fair warning: this is a preview, so my answers " +
      "are written in advance rather than generated. The real thing goes live shortly. " +
      "In the meantime I can still point you to the right place.",
    ads:
      "That sounds like our advertising practice. Two thirds of the accounts we take over are not " +
      "losing money on the adverts themselves, they are losing it on the product data and the tracking " +
      "underneath. So we look at the foundations before we touch a budget.\n\n" +
      "The advertising page has the full detail, including how we handle Merchant Center, feeds and measurement.",
    ai:
      "That points at our AI practice. We start with the process rather than the model: which twenty hours " +
      "a month are going on work a machine does better, and who inside your company will own it once we leave.\n\n" +
      "We will also tell you which parts we would not automate yet, which is usually the more useful half of the answer.",
    software:
      "That is our software practice. Websites, shops, internal tools and the integrations between systems " +
      "you already pay for. You own the code from the first commit, and we build on technology your own team " +
      "can hire for rather than something only we can maintain.",
    growth:
      "That sounds like growth rather than marketing. Often the constraint is pricing, and pricing is almost " +
      "never where people look first. A five percent price rise costs nothing to implement and lands immediately, " +
      "where a five percent conversion gain takes a quarter of work.",
    price:
      "There is no rate card, and I am not going to invent one. Cost depends entirely on scope. What I can tell " +
      "you is the shape: a single project is fixed scope and fixed price over four to twelve weeks, a programme runs " +
      "six months or more, and advisory is rolling monthly.\n\n" +
      "Send a brief and you get a written view with a rough cost back within one working day.",
    human:
      "I am software, and in this preview I am not even a language model, just written answers matched to what " +
      "you typed. For anything real you want a person here.",
    fit:
      "Honestly, the quickest way to find out is to ask. If it is not something we would be good at, you will be " +
      "told that rather than sold something.",
    fallback:
      "I do not have a written answer for that one, which is the honest limit of a preview. A person here will though."
  };

  var RULES = [
    [/\b(who|are you|human|person|real|bot|ai|robot)\b/i, "human"],
    [/\b(price|pricing|cost|budget|how much|fee|rate|quote)\b/i, "price"],
    [/\b(ad|ads|advert|google|meta|facebook|ppc|paid|seo|search|shopping|feed|merchant|traffic|spend|roas|cpa)\b/i, "ads"],
    [/\b(ai|automat|agent|llm|chatbot|machine learning|gpt|claude)\b/i, "ai"],
    [/\b(website|web site|app|software|build|develop|integrat|system|api|ecommerce|shop|platform|code)\b/i, "software"],
    [/\b(growth|plateau|margin|partner|market|sales|pipeline|revenue|scale)\b/i, "growth"],
    [/\b(fit|right for|suitable|work with|help us|can you)\b/i, "fit"]
  ];
  function reply(text) {
    for (var i = 0; i < RULES.length; i++) if (RULES[i][0].test(text)) return A[RULES[i][1]];
    return A.fallback;
  }

  var wrap = document.createElement("div");
  wrap.innerHTML =
    '<button class="cpa-btn" type="button" aria-haspopup="dialog">Ask our assistant</button>' +
    '<div class="cpa-panel" role="dialog" aria-label="Classy Projects assistant preview">' +
      '<div class="cpa-head"><span><b>Classy Projects assistant</b>' +
      '<em>Preview. Answers are written in advance, not generated. Not a person.</em></span>' +
      '<button class="cpa-x" type="button" aria-label="Close">&times;</button></div>' +
      '<div class="cpa-log"></div>' +
      '<div class="cpa-foot"><textarea rows="2" placeholder="Our ad spend went up and sales did not."></textarea>' +
      '<div class="cpa-row"><small>Nothing is sent until you email.</small>' +
      '<button class="cpa-send" type="button">Send</button></div></div>' +
    '</div>';
  document.body.appendChild(wrap);

  var btn = wrap.querySelector(".cpa-btn"), panel = wrap.querySelector(".cpa-panel");
  var log = wrap.querySelector(".cpa-log"), ta = wrap.querySelector("textarea");
  var send = wrap.querySelector(".cpa-send"), xx = wrap.querySelector(".cpa-x");
  var said = [], busy = false;

  function bubble(role, text) {
    var d = document.createElement("div");
    d.className = "cpa-m " + (role === "user" ? "cpa-u" : "cpa-a");
    d.textContent = text; log.appendChild(d); log.scrollTop = log.scrollHeight; return d;
  }
  function chips(items) {
    var box = document.createElement("div"); box.className = "cpa-chips";
    items.forEach(function (t) {
      var b = document.createElement("button");
      b.className = "cpa-chip"; b.type = "button"; b.textContent = t;
      b.addEventListener("click", function () { box.remove(); ask(t); });
      box.appendChild(b);
    });
    log.appendChild(box); log.scrollTop = log.scrollHeight;
  }
  function handoff() {
    var box = document.createElement("div"); box.className = "cpa-chips";
    var a = document.createElement("a");
    a.className = "cpa-chip"; a.href = "mailto:" + MAIL + "?subject=" +
      encodeURIComponent("Enquiry via classyprojects.com") + "&body=" +
      encodeURIComponent(said.join("\n\n"));
    a.textContent = "Send this to the team";
    box.appendChild(a); log.appendChild(box); log.scrollTop = log.scrollHeight;
  }

  bubble("assistant", A.hello);
  chips(["Our ad spend stopped working", "We do too much by hand", "We need a new website", "We have plateaued"]);

  function ask(text) {
    if (busy) return;
    busy = true; send.disabled = true;
    said.push(text);
    bubble("user", text);
    var t = bubble("assistant", "");
    t.innerHTML = '<span class="cpa-dots"><span></span><span></span><span></span></span>';
    setTimeout(function () {
      t.textContent = reply(text);
      handoff();
      busy = false; send.disabled = false; ta.focus();
    }, 550);
  }

  send.addEventListener("click", function () {
    var v = ta.value.trim(); if (!v) { ta.focus(); return; }
    ta.value = ""; ask(v);
  });
  ta.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); send.click(); }
  });
  btn.addEventListener("click", function () { panel.classList.add("cpa-on"); btn.style.display = "none"; setTimeout(function(){ta.focus();},50); });
  xx.addEventListener("click", function () { panel.classList.remove("cpa-on"); btn.style.display = ""; btn.focus(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && panel.classList.contains("cpa-on")) xx.click(); });
})();
