/* UI language: Arabic is the default; /en/ pages set lang="en". Declared once,
   outside the blocks below, because more than one block needs it. */
var IS_EN = (document.documentElement.lang || 'ar').toLowerCase().indexOf('en') === 0;
/* Arabic-Indic digits for the Arabic pages, Latin digits for the English ones.
   Declared at the top level because several blocks below use them. */
var AR_DIGITS = '٠١٢٣٤٥٦٧٨٩';
function arNum(n){ return String(n).replace(/[0-9]/g, function(c){ return AR_DIGITS[+c]; }); }
function T(ar, en){ return IS_EN ? en : ar; }
function num(n){ return IS_EN ? String(n) : arNum(n); }
(function(){
  var d=document;
  d.documentElement.classList.add('js');

  /* UI language: Arabic is the default; /en/ pages set lang="en" */
  function T(ar, en){ return IS_EN ? en : ar; }
  function num(n){ return IS_EN ? String(n) : arNum(n); }

  /* reveal on scroll */
  var els=d.querySelectorAll('.reveal');
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){
      es.forEach(function(en){ if(en.isIntersecting){ en.target.classList.add('in'); io.unobserve(en.target); } });
    },{rootMargin:'0px 0px -8% 0px',threshold:.08});
    els.forEach(function(el){ io.observe(el); });
  } else { els.forEach(function(el){ el.classList.add('in'); }); }
  /* failsafe: never leave content hidden if the observer stays quiet */
  setTimeout(function(){ els.forEach(function(el){ el.classList.add('in'); }); }, 1200);

  /* header condense on scroll */
  var head=d.querySelector('.site-head'), ticking=false;
  function onScroll(){
    if(ticking) return; ticking=true;
    requestAnimationFrame(function(){
      if(head) head.classList.toggle('scrolled', window.scrollY>12);
      ticking=false;
    });
  }
  window.addEventListener('scroll', onScroll, {passive:true}); onScroll();

  /* toast */
  var toast=d.getElementById('toast'), tmr;
  function say(msg){
    if(!toast) return;
    toast.textContent=msg; toast.classList.add('show');
    clearTimeout(tmr); tmr=setTimeout(function(){ toast.classList.remove('show'); },2600);
  }

  /* manual copy fallback */
  var modal=d.getElementById('modal'), minput=d.getElementById('modal-code');
  function manual(code){
    if(!modal||!minput){ say(T('انسخ الكود: ','Copy the code: ')+code); return; }
    minput.value=code; modal.classList.add('open');
    setTimeout(function(){ minput.focus(); minput.select(); },30);
  }
  if(modal){
    modal.addEventListener('click',function(e){ if(e.target===modal) modal.classList.remove('open'); });
    d.addEventListener('keydown',function(e){ if(e.key==='Escape') modal.classList.remove('open'); });
  }

  function copy(code){
    if(navigator.clipboard && navigator.clipboard.writeText){
      return navigator.clipboard.writeText(code).then(function(){ return true; },function(){ return legacy(code); });
    }
    return Promise.resolve(legacy(code));
  }
  function legacy(code){
    var t=d.createElement('textarea');
    t.value=code; t.setAttribute('readonly',''); t.style.position='fixed'; t.style.top='-1000px';
    d.body.appendChild(t); t.select();
    var ok=false;
    try{ ok=d.execCommand('copy'); }catch(e){ ok=false; }
    d.body.removeChild(t);
    return ok;
  }

  /* one tap on a code: copy it, say so on the button itself, and open the store
     on our own tracking link. A store with no tracking link copies only and
     opens nothing (main, 2026-12-23 00:56). The tab is opened inside the click
     itself so the browser does not treat it as a popup and block it. */
  function bindOneTap(scope){
    (scope||d).querySelectorAll('[data-onetap]').forEach(function(btn){
      var label = btn.querySelector('.ds-copy-t') || btn;
      var resting = label.innerHTML;
      var t = null;
      btn.addEventListener('click', function(){
        var code = btn.getAttribute('data-code') || '';
        var url = btn.getAttribute('data-open') || '';
        if(url){ try{ window.open(url, '_blank', 'noopener'); }catch(e){} }
        copy(code).then(function(ok){
          btn.classList.add('is-copied');
          label.textContent = ok ? T('اتنسخ ✓','Copied ✓') : T('انسخه من فوق','Copy it above');
          clearTimeout(t);
          t = setTimeout(function(){ btn.classList.remove('is-copied'); label.innerHTML = resting; }, 1800);
          if(!ok) manual(code);
        });
      });
    });
  }
  bindOneTap(d);
  window.__bindOneTap = bindOneTap;

  /* coupon buttons: copy + open store */
  d.querySelectorAll('[data-coupon]').forEach(function(btn){
    btn.addEventListener('click',function(){
      var code=btn.getAttribute('data-code')||'';
      var url=btn.getAttribute('data-open')||'';
      var name=btn.getAttribute('data-name')||T('المتجر','the store');
      /* a coupon button with no code is a plain "go to the store" button: open the
         store and stop. Never say a code was copied, never open the empty code
         modal (that empty box is what broke /temu on 2026-12-27). */
      if(!code){ if(url){ try{ window.open(url,'_blank','noopener'); }catch(e){} } return; }
      var win=null;
      if(url){ try{ win=window.open(url,'_blank','noopener'); }catch(e){ win=null; } }
      copy(code).then(function(ok){
        if(ok){
          say(url ? T('تم نسخ الكود '+code+' ✓ وفتحنا '+name+' في تاب جديد','Code '+code+' copied and '+name+' opened in a new tab') : T('تم نسخ الكود '+code+' ✓','Code '+code+' copied'));
          morph(btn);
        } else {
          say(T('الكود جاهز تحت، انسخه يدوي','The code is ready below, copy it manually'));
          manual(code);
        }
        if(url && !win){ /* popup blocked: show link */ }
      });
    });
  });

  /* start the rail at its first card in RTL */
  var railEl=d.getElementById('rail');
  if(railEl){ railEl.scrollLeft=0; }

  /* copy feedback on the button itself */
  function morph(btn){
    var l1=btn.querySelector('.bc-1'), l2=btn.querySelector('.bc-2');
    if(!l1) return;
    var a=l1.textContent, b=l2?l2.textContent:'';
    btn.classList.add('copied'); l1.textContent=T('تم النسخ ✓','Copied ✓');
    if(l2) l2.textContent=T('الصق الكود في صفحة الدفع','Paste the code at checkout');
    setTimeout(function(){ btn.classList.remove('copied'); l1.textContent=a; if(l2) l2.textContent=b; }, 2200);
  }

  /* carousel arrows */
  var rail=d.getElementById('rail');
  d.querySelectorAll('[data-rail]').forEach(function(b){
    b.addEventListener('click',function(){
      if(!rail) return;
      var dir=b.getAttribute('data-rail')==='next'?-1:1; /* RTL: next = leftwards */
      var step=Math.min(rail.clientWidth*.8,340);
      rail.scrollBy({left:dir*step,behavior:'smooth'});
    });
  });

  /* sticky cta on store pages */
  var sc=d.getElementById('sticky');
  var hero=d.querySelector('.phero');
  if(sc&&hero&&'IntersectionObserver' in window){
    var io2=new IntersectionObserver(function(es){
      es.forEach(function(en){ sc.classList.toggle('show', !en.isIntersecting); });
    },{threshold:0});
    io2.observe(hero);
  }
  var scb=d.getElementById('sticky-btn');
  if(scb){
    scb.addEventListener('click',function(){
      var code=scb.getAttribute('data-code')||'';
      var url=scb.getAttribute('data-open')||'';
      var name=scb.getAttribute('data-name')||T('المتجر','the store');
      if(url){ try{ window.open(url,'_blank','noopener'); }catch(e){} }
      copy(code).then(function(ok){
        if(ok){ say(url?T('تم نسخ الكود '+code+' ✓ وفتحنا '+name,'Code '+code+' copied and '+name+' opened'):T('تم نسخ الكود '+code+' ✓','Code '+code+' copied')); }
        else { say(T('الكود جاهز، انسخه يدوي','The code is ready, copy it manually')); manual(code); }
      });
    });
  }

  /* lite youtube embed: iframe is only created on click */
  d.querySelectorAll('.lite-video').forEach(function(f){
    var b=f.querySelector('.lv-btn'); if(!b) return;
    b.addEventListener('click',function(){
      var id=f.getAttribute('data-vid')||''; if(!id) return;
      var ifr=d.createElement('iframe');
      ifr.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0&modestbranding=1&playsinline=1&hl='+(IS_EN?'en':'ar');
      ifr.title=f.getAttribute('data-title')||T('فيديو','Video');
      ifr.setAttribute('allow','accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share');
      ifr.setAttribute('allowfullscreen','');
      ifr.setAttribute('referrerpolicy','strict-origin-when-cross-origin');
      var fr=f.querySelector('.lv-frame');
      fr.innerHTML=''; fr.appendChild(ifr);
      f.classList.add('playing');
    },{once:true});
  });

  function arNum(n){ return String(n).replace(/[0-9]/g,function(c){return '٠١٢٣٤٥٦٧٨٩'[+c];}); }

  /* the year in the H1 and title is written at build time; refresh it if the calendar moved on */
  /* from December on the offer year is the coming one: people read these pages
     while shopping for next year, so the label follows the calendar. */
  var _now = new Date();
  var offerYear = _now.getMonth() >= 11 ? _now.getFullYear() + 1 : _now.getFullYear();
  d.querySelectorAll('[data-year]').forEach(function(el){
    var y = num(String(offerYear));
    if(el.textContent.trim() !== y) el.textContent = y;
  });

  /* days left on the offer (dates come from the store's own terms) */
  var dl=d.querySelectorAll('.days-left');
  dl.forEach(function(el){
    var end=el.getAttribute('data-end'); if(!end) return;
    var endDate=new Date(end+'T00:00:00');
    if(isNaN(endDate.getTime())) return;
    var now=new Date(); var today=new Date(now.getFullYear(),now.getMonth(),now.getDate());
    var days=Math.round((endDate-today)/86400000);
    var txt=el.querySelector('.dl-txt'); if(!txt) return;
    var endTxt = end.split('-').reverse().join('-');
    el.setAttribute('title', T('العرض ساري لين '+arNum(endTxt), 'Offer valid until '+endTxt));
    var dTxt = num(days);
    if(days>1){ txt.textContent = T('باقي '+dTxt+' يوم', dTxt+' days left'); }
    else if(days===2){ txt.textContent = T('باقي يومين','2 days left'); }
    else if(days===1){ txt.textContent = T('باقي يوم','1 day left'); }
    else if(days===0){ txt.textContent = T('آخر يوم','Last day'); }
    else { txt.textContent = T('انتهى العرض','Offer ended'); el.classList.add('is-past'); }
  });

  /* reading-progress bar removed: at the top of the page it left a gold sliver
     over the navbar, which reads as a broken element. */
  var tick=false;
  function drawBar(){
    var h=d.documentElement;
    var max=h.scrollHeight-h.clientHeight;
    var p=max>0?Math.min(1,Math.max(0,h.scrollTop/max)):0;
    if(btnTop) btnTop.classList.toggle('show', h.scrollTop>560);
    tick=false;
  }
  window.addEventListener('scroll',function(){ if(!tick){ tick=true; requestAnimationFrame(drawBar); } },{passive:true});
  window.addEventListener('resize',drawBar,{passive:true});

  /* back to top */
  var btnTop=d.createElement('button'); btnTop.type='button'; btnTop.className='to-top'; btnTop.setAttribute('aria-label',T('ارجع لأول الصفحة','Back to top'));
  btnTop.innerHTML='&#8593;';
  btnTop.addEventListener('click',function(){
    try{ window.scrollTo({top:0,behavior:'smooth'}); }catch(e){ window.scrollTo(0,0); }
  });
  d.body.appendChild(btnTop);
  drawBar();

  /* modal input: select on focus/click (was an inline onclick, blocked by CSP) */
  var mc=d.getElementById('modal-code');
  if(mc){ mc.addEventListener('click',function(){ mc.select(); }); mc.addEventListener('focus',function(){ mc.select(); }); }

  /* youtube thumbnail fallback (was an inline onerror, blocked by CSP) */
  d.querySelectorAll('img[data-fallback]').forEach(function(im){
    im.addEventListener('error',function(){ var f=im.getAttribute('data-fallback'); if(f && im.src!==f){ im.src=f; } },{once:true});
  });

  /* keep the rail aligned to its first card */
  if(railEl){
    var snapStart=function(){ try{ railEl.scrollTo({left:0,behavior:'auto'}); }catch(e){ railEl.scrollLeft=0; } };
    snapStart(); window.addEventListener('load',snapStart); window.addEventListener('resize',snapStart,{passive:true});
  }


  /* the store row drifts on its own: one touch pauses it so the row can be scrolled by hand */
  var railMarq=d.getElementById('rail');
  if(railMarq){
    var marqT=null;
    railMarq.addEventListener('touchstart',function(){ railMarq.classList.add('is-paused'); if(marqT){clearTimeout(marqT);marqT=null;} },{passive:true});
    railMarq.addEventListener('touchend',function(){ if(marqT){clearTimeout(marqT);} marqT=setTimeout(function(){ railMarq.classList.remove('is-paused'); },3000); },{passive:true});
    railMarq.addEventListener('focusin',function(){ railMarq.classList.add('is-paused'); });
    railMarq.addEventListener('focusout',function(){ railMarq.classList.remove('is-paused'); });
  }


  /* the category bar drifts too: one touch pauses it so a pill can be tapped */
  var catBar=d.querySelector('.cat-bar');
  if(catBar){
    var catT=null;
    catBar.addEventListener('touchstart',function(){ catBar.classList.add('is-paused'); if(catT){clearTimeout(catT);catT=null;} },{passive:true});
    catBar.addEventListener('touchend',function(){ if(catT){clearTimeout(catT);} catT=setTimeout(function(){ catBar.classList.remove('is-paused'); },3000); },{passive:true});
    catBar.addEventListener('focusin',function(){ catBar.classList.add('is-paused'); });
    catBar.addEventListener('focusout',function(){ catBar.classList.remove('is-paused'); });
  }

  /* "last updated" badge: show the page's real publish date instead of a hardcoded one */
  d.querySelectorAll('[data-lastmod]').forEach(function(el){
    var t = Date.parse(d.lastModified);
    if(!isNaN(t)){
      var dt = new Date(t);
      /* التاريخ بيتكتب بالكلمات مش ISO: «١ يناير ٢٠٢٧» مش «٢٠٢٧-٠١-٠١» */
      var MA=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
      var ME=['January','February','March','April','May','June','July','August','September','October','November','December'];
      var arPage = (d.documentElement.getAttribute('lang')||'ar').indexOf('ar')===0;
      el.textContent = arPage ? (num(dt.getDate())+' '+MA[dt.getMonth()]+' '+num(dt.getFullYear()))
                              : (dt.getDate()+' '+ME[dt.getMonth()]+' '+dt.getFullYear());
      el.setAttribute('title',T('تاريخ آخر نشر للصفحة','Page last published'));
    }
  });


  /* v7.0: store search, code modal, verified line */
  var searchInput = d.getElementById('store-search');
  var emptyMsg = d.getElementById('ss-empty');
  var railBox = d.querySelector('.rail');
  function norm(t){
    return (t||'').toLowerCase()
      .replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627')
      .replace(/\u0649/g,'\u064a')
      .replace(/\u0629/g,'\u0647')
      .replace(/\u0624/g,'\u0648')
      .replace(/\u0626/g,'\u064a')
      .replace(/[\u064B-\u0652\u0640]/g,'')
      .replace(/\s+/g,' ').trim();
  }
  var storeCards = [].slice.call(d.querySelectorAll('.rail-card'));
  if(searchInput && storeCards.length){
    var applySearch = function(){
      var q = norm(searchInput.value);
      var shown = 0;
      storeCards.forEach(function(c){
        var b = c.querySelector('.show-code');
        var hay = norm(c.textContent) + ' ' + norm(b ? b.getAttribute('data-code') : '');
        var ok = !q || hay.indexOf(q) > -1;
        c.hidden = !ok;
        if(ok) shown++;
      });
      d.querySelectorAll('#store-index li').forEach(function(li){
        li.hidden = !(!q || norm(li.textContent).indexOf(q) > -1);
      });
      if(emptyMsg) emptyMsg.hidden = !(q && shown === 0);
      if(railBox){ railBox.classList.toggle('is-paused', !!q); railBox.classList.toggle('is-filtered', !!q); }
    };
    searchInput.addEventListener('input', applySearch);
    searchInput.addEventListener('search', applySearch);
    applySearch();
  }

  var cm = d.getElementById('codemodal');
  if(cm){
    var cmName = d.getElementById('cm-name'), cmCode = d.getElementById('cm-code'),
        cmLogo = d.getElementById('cm-logo'), cmBtn = d.getElementById('cm-btn'),
        cmOpen = '';
    function closeCm(){ cm.hidden = true; d.body.style.overflow = ''; }
    d.querySelectorAll('.show-code').forEach(function(b){
      /* the one-tap cards copy and open on their own handler below; they never
         open this modal */
      if(b.hasAttribute('data-onetap')) return;
      b.addEventListener('click', function(e){
        e.preventDefault(); e.stopPropagation();
        cmName.textContent = b.getAttribute('data-name') || '';
        cmCode.textContent = b.getAttribute('data-code') || '';
        var lg = b.getAttribute('data-logo') || '';
        if(lg){ cmLogo.src = lg; cmLogo.alt = T('شعار ','Logo ') + cmName.textContent; cmLogo.hidden = false; }
        else { cmLogo.hidden = true; }
        cmOpen = b.getAttribute('data-open') || '';
        cmBtn.textContent = T('انسخ الكود وتسوّق','Copy the code and shop');
        cmBtn.classList.remove('is-copied');
        cm.hidden = false;
        setTimeout(function(){ cmBtn.focus(); }, 40);
      });
    });
    if(cmBtn){
      cmBtn.addEventListener('click', function(){
        var code = cmCode.textContent || '';
        if(cmOpen){ try{ window.open(cmOpen, '_blank', 'noopener'); }catch(e){} }
        var settled = false;
        function finish(ok){
          if(settled) return; settled = true;
          clearTimeout(guard);
          if(ok){ cmBtn.textContent = T('تم النسخ ✓','Copied ✓'); cmBtn.classList.add('is-copied'); return; }
          cmBtn.textContent = T('الكود جاهز — انسخه يدوي','Code ready - copy it manually');
          try{
            var r = d.createRange(); r.selectNodeContents(cmCode);
            var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
          }catch(e){}
        }
        var guard = setTimeout(function(){ finish(false); }, 1500);
        copy(code).then(finish);
      });
    }
    cm.addEventListener('click', function(e){ if(e.target === cm) closeCm(); });
    var cmx = cm.querySelector('.cm-x');
    if(cmx) cmx.addEventListener('click', closeCm);
    d.addEventListener('keydown', function(e){ if(e.key === 'Escape' && !cm.hidden) closeCm(); });
  }

})();

/* ---------- homepage deals slider (v3) ---------- */
(function(){
  var root = document.getElementById('top-deals');
  if(!root) return;
  var track = document.getElementById('ds-track');
  var dotsBox = document.getElementById('ds-dots');
  if(!track || !dotsBox) return;

  var AR = '٠١٢٣٤٥٦٧٨٩';
  function esc(s){ return String(s==null?'':s).replace(/[&<>"']/g, function(c){
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }

  function lf(o, base){ return IS_EN ? (o[base+'_en'] || o[base] || o[base+'_ar'] || '') : (o[base+'_ar'] || o[base] || o[base+'_en'] || ''); }

  function moreLinks(o){
    var links = IS_EN ? (o.links_en || o.links || []) : (o.links || []);
    return links.map(function(l){
      var ext = /^https?:/i.test(l.href) && l.href.indexOf('kouponat.pages.dev') === -1;
      return '<a class="ds-more" href="' + esc(l.href) + '"' +
        (ext ? ' target="_blank" rel="sponsored noopener"' : '') + '>' + esc(l.text) + '</a>';
    }).join('');
  }

  /* the band slide: the flat art already in /img plus the white card */
  function bandSlide(o, i){
    return '<article class="ds-slide ds-life2 ' + esc(o.cls||'') + '" data-i="' + i + '" aria-roledescription="slide" aria-label="' + esc(o.name_ar) + '" data-store="' + esc(o.id) + '">' +
      '<div class="ds-bg2"></div><div class="ds-scrim2"></div>' +
      '<span class="ds-logo"><img src="' + esc(o.logo) + '" alt="" width="200" height="96" loading="' + (i < 4 ? 'eager' : 'lazy') + '" decoding="async"></span>' +
      '<div class="ds-card">' +
        '<p class="ds-big"' + (IS_EN?'':' dir="rtl"') + '>' + esc(lf(o,'pct')) + '<span class="cap">' + esc(lf(o,'cap')) + '</span></p>' +
        '<p class="ds-name">' + esc(lf(o,"name")) + ' · ' + esc(o.name_en) + '</p>' +
        '<p class="ds-disc">' + esc(lf(o,'disc')) + '</p>' +
        '<p class="ds-note">' + esc(lf(o,'note')) + '</p>' +
        '<div class="ds-code"><span class="ds-code-val" data-code-val>' + esc(o.code) + '</span>' +
        '<button class="ds-copy" type="button" data-onetap data-code="' + esc(o.code) + '" data-open="' + esc(o.open||'') + '" data-name="' + esc(lf(o,"name")) + '"><span class="ds-copy-t">' + T('انسخ الكود <span class="nw">واذهب إلى المتجر</span>','Copy the code <span class="nw">and go to the store</span>') + '</span></button></div>' +
        moreLinks(o) +
      '</div></article>';
  }

  /* the photo slide: the merchant's own photo fills the slide, the store name in
     Arabic and English, the offer and the code sit straight on top of it */
  function photoSlide(o, i){
    return '<article class="ds-slide ds-life3" data-i="' + i + '" aria-roledescription="slide" aria-label="' + esc(o.name_ar) + '" data-store="' + esc(o.id) + '">' +
      '<div class="ds-photo"></div><div class="ds-shade"></div>' +
      '<div class="ds-copy3">' +
        (o.logo ? '<img class="ds-logo3" src="' + esc(o.logo) + '" alt="' + esc(o.name_en) + '" width="248" height="153" loading="lazy" decoding="async">' : '') +
        (o.greet_ar || o.greet_en ? '<p class="ds-greet">' + esc(lf(o,'greet')) + '</p>' : '') +
        '<div class="ds-names"><span class="ds-ar">' + esc(o.name_ar) + '</span><span class="ds-en" dir="ltr">' + esc(o.name_en) + '</span></div>' +
        '<p class="ds-offer3">' + (IS_EN
          ? '<b>' + esc(lf(o,'pct')) + '</b> ' + esc(lf(o,'cap')) + ' ' + esc(lf(o,'disc'))
          : esc(lf(o,'cap')) + ' <b>' + esc(lf(o,'pct')) + '</b> ' + esc(lf(o,'disc'))) + '</p>' +
        '<div class="ds-row3"><span class="ds-val3">' + esc(o.code) + '</span>' +
        '<button class="ds-buy3" type="button" data-onetap data-code="' + esc(o.code) + '" data-open="' + esc(o.open||'') + '" data-name="' + esc(lf(o,"name")) + '">' + T('انسخ الكود واشتري','Copy the code and buy') + '</button></div>' +
        '<p class="ds-meta3">' + esc(lf(o,'note')) + '</p>' +
      '</div></article>';
  }

  /* the product slide: the merchant's own product photo, cut out of its white
     studio background, standing on a blurred blow-up of that same photo. No
     card, no panel, no solid colour. Name in Arabic and English, the code, and
     no price anywhere. */
  function productSlide(o, i){
    return '<article class="ds-slide ds-life4" data-i="' + i + '" aria-roledescription="slide" aria-label="' + esc(o.name_ar) + '" data-store="' + esc(o.id) + '">' +
      '<div class="ds-pveil"></div>' +
      '<div class="ds-pwrap"><img class="ds-prod" src="' + esc(o.img_cut) + '" alt="' + esc(lf(o,'name')) + '" width="880" height="676" loading="' + (i < 2 ? 'eager' : 'lazy') + '" decoding="async"></div>' +
      '<div class="ds-pcopy">' +
        '<div class="ds-pnames">' + (IS_EN
          ? '<span class="ds-pen" dir="ltr">' + esc(o.name_en) + '</span>'
          : '<span class="ds-par">' + esc(o.name_ar) + '</span><span class="ds-pen" dir="ltr">' + esc(o.name_en) + '</span>') + '</div>' +
        '<p class="ds-poffer">' + (IS_EN
          ? '<b>' + esc(lf(o,'pct')) + '</b> ' + esc(lf(o,'cap')) + ' ' + esc(lf(o,'disc'))
          : esc(lf(o,'cap')) + ' <b>' + esc(lf(o,'pct')) + '</b> ' + esc(lf(o,'disc'))) + '</p>' +
        '<div class="ds-prow"><span class="ds-pval">' + esc(o.code) + '</span>' +
        '<button class="ds-pbuy" type="button" data-onetap data-code="' + esc(o.code) + '" data-open="' + esc(o.open||'') + '" data-name="' + esc(lf(o,"name")) + '">' + T('انسخ الكود واشتري','Copy the code and buy') + '</button></div>' +
        '<p class="ds-pnote">' + esc(lf(o,'note')) + '</p>' +
      '</div></article>';
  }

  /* the link slide: a store whose page carries no code at all, only a
     commission link. Same photo band and the same copy column as the photo
     slide; where a code would sit there is one button that opens the store's
     own link in a new tab. Nothing is copied, and the slide never says there
     is a code. */
  function linkSlide(o, i){
    return '<article class="ds-slide ds-life3 ds-link" data-i="' + i + '" aria-roledescription="slide" aria-label="' + esc(o.name_ar) + '" data-store="' + esc(o.id) + '">' +
      '<div class="ds-photo"></div><div class="ds-shade"></div>' +
      '<div class="ds-copy3">' +
        (o.logo ? '<img class="ds-logo3" src="' + esc(o.logo) + '" alt="' + esc(o.name_en) + '" width="248" height="153" loading="lazy" decoding="async">' : '') +
        '<div class="ds-names"><span class="ds-ar">' + esc(o.name_ar) + '</span><span class="ds-en" dir="ltr">' + esc(o.name_en) + '</span></div>' +
        '<p class="ds-offer3"><b>' + esc(lf(o,'head')) + '</b> ' + esc(lf(o,'disc')) + '</p>' +
        '<div class="ds-row3"><a class="ds-buy3" href="' + esc(o.open||'') + '" target="_blank" rel="sponsored noopener">' + esc(lf(o,'cta')) + '</a></div>' +
        '<p class="ds-meta3">' + esc(lf(o,'note')) + '</p>' +
      '</div></article>';
  }

  function paint(list){
    if(!list || !list.length){ root.hidden = true; return; }
    track.innerHTML = list.map(function(o, i){ return o.layout === 'link' ? linkSlide(o, i) : (o.layout === 'product' ? productSlide(o, i) : (o.layout === 'photo' ? photoSlide(o, i) : bandSlide(o, i))); }).join('');
    if(window.__bindOneTap) window.__bindOneTap(track);
    root.hidden = false;
    initSlider();
  }

  if(window.fetch && window.Promise){
    fetch(root.getAttribute('data-src') || '/data/offers.json', {cache:'no-cache'})
      .then(function(r){ if(!r.ok) throw new Error('offers ' + r.status); return r.json(); })
      .then(function(doc){ paint((doc && doc.offers) || []); })
      .catch(function(){ root.hidden = true; });
  } else { root.hidden = true; }

  function initSlider(){

  var slides = Array.prototype.slice.call(track.children);
  var prev = root.querySelector('.ds-prev');
  var next = root.querySelector('.ds-next');
  var i = 0, timer = null, paused = false;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* the strip runs right-to-left on the Arabic pages and left-to-right on the
     English ones, so the distance the track travels has an opposite sign on each:
     with a flat +100% the English pages slid the strip the wrong way and showed
     an empty band from the second slide on */
  var rtl = (getComputedStyle(document.documentElement).direction || 'rtl') === 'rtl';
  /* one card per step, measured in pixels: a desktop shows three cards at once,
     so a step of 100% of the track would jump a whole group and skip two */
  function gapPx(){ var g = parseFloat(getComputedStyle(track).columnGap); return isNaN(g) ? 0 : g; }
  function cardPx(){ return slides[0] ? slides[0].getBoundingClientRect().width + gapPx() : 0; }
  function perView(){ var w = cardPx(); var vw = track.getBoundingClientRect().width || 1;
    var n = Math.round(vw / w); return Math.max(1, Math.min(slides.length, n || 1)); }
  function maxIndex(){ return Math.max(0, slides.length - perView()); }
  function shiftPx(n){ return (rtl ? n : -n) * cardPx(); }

  slides.forEach(function(_, n){
    var b = document.createElement('button');
    b.type = 'button'; b.setAttribute('role','tab');
    b.setAttribute('aria-label',T('العرض ','Slide ') + (n+1));
    b.addEventListener('click', function(){ go(n * perView()); restart(); });
    dotsBox.appendChild(b);
  });
  var dots = Array.prototype.slice.call(dotsBox.children);

  function go(n){
    var per = perView(), max = maxIndex();
    if(n < 0) i = max; else if(n > max) i = max; else i = n;
    track.style.transform = 'translateX(' + shiftPx(i) + 'px)';
    /* the last group starts at max, which is not a multiple of per, so the page a
       position belongs to is the last group whose start is at or before it */
    var pages = Math.ceil(slides.length / per), page = 0;
    for(var k = 0; k < pages; k++){ if(Math.min(k * per, max) <= i) page = k; }
    dots.forEach(function(d, k){
      d.setAttribute('aria-selected', k === page ? 'true' : 'false');
      d.style.display = (k < pages) ? '' : 'none';
    });
    slides.forEach(function(s, k){ s.setAttribute('aria-hidden', (k >= i && k < i + per) ? 'false' : 'true'); });
  }
  function start(){ if(reduce || timer) return; timer = setInterval(function(){ if(!paused){ var max = maxIndex(); go(i >= max ? 0 : i + perView()); } }, 5000); }
  function stop(){ if(timer){ clearInterval(timer); timer = null; } }
  function restart(){ stop(); start(); }

  if(prev) prev.addEventListener('click', function(){ go(i-perView()); restart(); });
  if(next) next.addEventListener('click', function(){ var max = maxIndex(); go(i >= max ? 0 : i + perView()); restart(); });
  /* hover only exists on a mouse: on a phone the browser fires mouseenter after a
     tap and never fires mouseleave, which left the autoplay paused for good */
  if(window.matchMedia('(hover:hover) and (pointer:fine)').matches){
    root.addEventListener('mouseenter', function(){ paused = true; });
    root.addEventListener('mouseleave', function(){ paused = false; });
  }
  root.addEventListener('focusin', function(){ paused = true; });
  root.addEventListener('focusout', function(){ paused = false; });
  document.addEventListener('visibilitychange', function(){ paused = document.hidden; });

  var sx = 0, dx = 0, dragging = false;
  root.addEventListener('pointerdown', function(e){
    if(e.target.closest('.ds-copy')) return;
    dragging = true; sx = e.clientX; dx = 0; paused = true;
  });
  window.addEventListener('pointermove', function(e){
    if(!dragging) return;
    dx = e.clientX - sx;
    /* the first slide cannot be pulled right and the last cannot be pulled left:
       past the ends the drag only gives way a little, so the strip behind the track
       is never exposed as a blank band (main, 2026-12-23 00:29) */
    var overStart = rtl ? dx < 0 : dx > 0;
    var overEnd = rtl ? dx > 0 : dx < 0;
    if((i === 0 && overStart) || (i >= maxIndex() && overEnd)) dx = dx * 0.3;
    track.style.transition = 'none';
    track.style.transform = 'translateX(calc(' + shiftPx(i) + 'px + ' + dx + 'px))';
  });
  function endDrag(commit){
    if(!dragging) return;
    dragging = false; paused = false;
    track.style.transition = '';
    if(commit && Math.abs(dx) > 60) go(dx < 0 ? i + 1 : i - 1); else go(i);
    dx = 0;
  }
  window.addEventListener('resize', function(){ go(i); });
  window.addEventListener('pointerup', function(){ endDrag(true); });
  /* a touch that turns into a page scroll is cancelled by the browser instead of
     getting a pointerup. Without this the track stayed half-dragged (a blank band
     with no photo and no card) and paused stayed true, so the slider never moved
     again — the bug the user hit on his phone, 2026-12-23 00:29 */
  window.addEventListener('pointercancel', function(){ endDrag(false); });
  window.addEventListener('blur', function(){ endDrag(false); });

  /* the copy itself is handled by the one-tap handler in the block above; here we
     only make sure a tap on the button stops the autoplay from moving the slide */
  root.querySelectorAll('[data-onetap]').forEach(function(btn){
    btn.addEventListener('click', function(){ restart(); });
  });

  go(0); start();
  }
})();

/* keep the published-code counter honest: it is derived from the cards, never typed by hand */
(function(){
  var n = document.querySelector('.codes-n');
  var grid = document.querySelector('.codes-grid');
  if(!n || !grid) return;
  var count = grid.querySelectorAll('.code-card:not(.link-card)').length;
  var ar = String(count).replace(/[0-9]/g, function(d){ return '٠١٢٣٤٥٦٧٨٩'[d]; });
  if(count) n.textContent = IS_EN ? (count + (count===1?' code':' codes')) : (ar + ' كودًا');
})();

/* same rule for the store index: the count comes from the list, not from a typed number */
(function(){
  var n = document.getElementById('stores-n');
  var list = document.getElementById('store-index');
  if(!n || !list) return;
  var count = list.querySelectorAll('li').length;
  if(!count) return;
  n.textContent = IS_EN ? String(count) : String(count).replace(/[0-9]/g, function(d){ return '٠١٢٣٤٥٦٧٨٩'[d]; });
})();

/* slider bands are gated behind .bgs-ready so they do not compete with the code
   cards for bandwidth; the timeout keeps the second slide from ever appearing
   without its photo when load is slow */
(function(){
  function ready(){ document.documentElement.classList.add('bgs-ready'); }
  window.addEventListener('load', ready, {once:true});
  setTimeout(ready, 2500);
})();

(function(){
  var bar=document.getElementById('country-filter');
  if(!bar) return;
  var note=document.getElementById('cf-note');
  var cards=[].slice.call(document.querySelectorAll('.st-card[data-c]'));
  var details=document.querySelector('details.all-stores');
  function apply(c){
    var shown=0;
    cards.forEach(function(el){
      var ok = (c==='all') || (el.getAttribute('data-c')||'').split(' ').indexOf(c)>-1;
      var li=el.closest('li')||el;
      li.hidden = !ok;
      if(ok) shown++;
    });
    [].forEach.call(bar.querySelectorAll('.cf-btn'),function(b){
      var on=b.getAttribute('data-c')===c;
      b.classList.toggle('is-on',on);
      b.setAttribute('aria-pressed',on?'true':'false');
    });
    if(note){
      if(c==='all'){note.hidden=true;note.textContent='';}
      else{note.hidden=false;note.textContent=shown+' متجر';}
    }
    if(c!=='all' && details) details.open=true;
  }
  bar.addEventListener('click',function(e){
    var b=e.target.closest('.cf-btn'); if(!b) return;
    if(b.tagName==='A' && b.getAttribute('href')) return; /* links navigate to the country page */
    apply(b.getAttribute('data-c'));
  });
})();

/* codes grid: reveal on scroll. No library: one IntersectionObserver, and if the
   browser lacks it the cards simply stay visible (the class is never added). */
(function(){
  var grid=document.querySelector('.codes-grid'); if(!grid) return;
  var cards=grid.querySelectorAll('.code-card'); if(!cards.length) return;
  if(!('IntersectionObserver' in window)) return;
  if(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var root=document.documentElement;
  root.classList.add('codes-anim');
  /* failsafe: the cards are visible by default in the CSS; the class above only
     turns on the fade. If the observer stays quiet on a slow phone, drop the
     class so nothing is left invisible. */
  setTimeout(function(){ root.classList.remove('codes-anim'); }, 1800);
  var io=new IntersectionObserver(function(entries){
    entries.forEach(function(e){
      if(e.isIntersecting){ e.target.classList.add('is-in'); io.unobserve(e.target); }
    });
  },{rootMargin:'0px 0px -8% 0px',threshold:0.12});
  for(var i=0;i<cards.length;i++) io.observe(cards[i]);
})();

/* expiry countdown: one small function, no library, nothing computed on the
   server. Reads the date the page already shows and adds "2 days left" when
   the end is close. Without JS the page keeps its plain expiry line. */
(function(){
  var nodes=document.querySelectorAll('[data-expires]'); if(!nodes.length) return;
  var ar=/^ar/i.test(document.documentElement.lang||'');
  var one=86400000;
  var today=new Date(); today.setHours(0,0,0,0);
  for(var i=0;i<nodes.length;i++){
    var iso=nodes[i].getAttribute('data-expires');
    var end=new Date(iso+'T00:00:00');
    if(isNaN(end.getTime())) continue;
    var days=Math.round((end-today)/one);
    if(days<0){
      /* code expired: stop promising it. Disable the copy button and say so. */
      var box=nodes[i].closest('.coupon')||nodes[i].parentNode;
      var btn=box.querySelector('.btn-coupon');
      if(btn){btn.disabled=true;btn.setAttribute('aria-disabled','true');}
      var warn=document.createElement('div');
      warn.className='alert-code';
      warn.innerHTML = ar
        ? '<b>العرض انتهى</b> — الكود كان لحد '+nodes[i].getAttribute('data-expires')+'. متشتريش على أساسه دلوقتي.'
        : '<b>This offer has ended</b> — the code ran to '+nodes[i].getAttribute('data-expires')+'. Do not buy on the basis of it.';
      box.insertBefore(warn, box.firstChild);
      continue;
    }
    if(days>14) continue;
    var dn = String(days).replace(/[0-9]/g, function(d){return '٠١٢٣٤٥٦٧٨٩'[d];});
    var label = ar
      ? (days===0?'باقي اليوم':'باقي '+dn+' يوم')
      : (days===0?'ends today':(days===1?'1 day left':days+' days left'));
    var span=document.createElement('span');
    span.className='cd-left';
    span.textContent=' · '+label;
    nodes[i].appendChild(span);
  }
})();
/* contact page: show what the visitor is reporting, from the link they came on */
(function(){
  var box=document.getElementById('report-prefill'); if(!box) return;
  var q=new URLSearchParams(location.search);
  var store=q.get('store'), code=q.get('code');
  if(!store&&!code) return;
  var ar=/^ar/i.test(document.documentElement.lang||'');
  box.hidden=false;
  box.textContent = ar
    ? ('أنت تبلغ عن: '+(store||'')+(code?' — الكود '+code:'')+'. اكتب ده في رسالتك.')
    : ('You are reporting: '+(store||'')+(code?' — code '+code:'')+'. Put that in your message.');
})();

/* ---- بحث فوري (٢٨ ديسمبر ٢٠٢٦ · محدَّث ٢٩ ديسمبر ٢٠٢٦: لوحة تحت المربع، كيبورد،
   «متجر مشابه»، وإزالة تكرار نفس المتجر) ---- */
(function(){
  var SEARCH_PAGE = IS_EN ? '/en/search.html' : '/search.html';
  function norm(s){
    return (s||'').toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g,'')
      .replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627')
      .replace(/\u0629/g,'\u0647')
      .replace(/\u0649/g,'\u064A')
      .replace(/\s+/g,' ').trim();
  }
  /* مسافة حرفين أو أقل = «متجر مشابه» (مش نفس الاسم) */
  function near(a,b){
    a=norm(a); b=norm(b);
    if(!a||!b) return false;
    if(a===b) return false;
    if(Math.abs(a.length-b.length)>2) return false;
    var prev=[],i,j,tmp;
    for(j=0;j<=b.length;j++) prev[j]=j;
    for(i=1;i<=a.length;i++){
      var cur=[i];
      for(j=1;j<=b.length;j++){
        tmp=Math.min(prev[j]+1,cur[j-1]+1,prev[j-1]+(a[i-1]===b[j-1]?0:1));
        cur[j]=tmp;
      }
      prev=cur;
    }
    return prev[b.length]<=2;
  }
  function sameScript(a,b){
    var ar=/[\u0600-\u06FF]/;
    return ar.test(a||'')===ar.test(b||'');
  }
  var _data=null,_loading=false;
  function loadData(cb){
    if(_data){cb(_data);return;}
    if(_loading){setTimeout(function(){loadData(cb);},60);return;}
    _loading=true;
    fetch('/data/search.json',{credentials:'omit'}).then(function(r){return r.json();})
      .then(function(j){_data=j;_loading=false;cb(j);})
      .catch(function(){_loading=false;});
  }
  /* نتيجة واحدة لكل متجر: ندمج الصفحات اللي بنفس الاسم (نون / نون السعودية) */
  function dedupe(list){
    var seen={},out=[];
    for(var i=0;i<list.length;i++){
      var s=list[i], k=norm(s.n)+'|'+norm(s.en);
      if(seen[k]===undefined){
        seen[k]=out.length;
        out.push({n:s.n,en:s.en,u:s.u,c:(s.c||[]).slice(),d:s.d,cat:s.cat,cnt:s.cnt||0,l:s.l});
      }else{
        var t=out[seen[k]];
        if((s.cnt||0)>(t.cnt||0)){t.u=s.u;t.cnt=s.cnt;t.d=s.d;if(s.l)t.l=s.l;}
        (s.c||[]).forEach(function(c){ if(t.c.indexOf(c)<0) t.c.push(c); });
        if(!t.d&&s.d) t.d=s.d;
      }
    }
    return out;
  }
  function match(list,q){
    var nq=norm(q), hits=[];
    if(!nq) return hits;
    for(var i=0;i<list.length;i++){
      var s=list[i];
      var name=norm(s.n)+' '+norm(s.en);
      var hay=name+' '+norm(s.u)+' '+(s.c||[]).join(' ').toLowerCase();
      if(hay.indexOf(nq)>-1){ hits.push({s:s,similar:false}); continue; }
      if(name.indexOf(nq)>-1){ hits.push({s:s,similar:false}); continue; }
      /* ٢٩ ديسمبر ٢٠٢٦ — المسافة النصية بين عربي وإنجليزي بتطلع قريبة بالغلط
         (نو ↔ lg = مسافة ٢)، فالمقارنة التقريبية بين نفس الحروف بس */
      if(nq.length>=2 && sameScript(nq,s.n) && near(nq,s.n)) hits.push({s:s,similar:true});
      else if(nq.length>=2 && sameScript(nq,s.en) && near(nq,s.en)) hits.push({s:s,similar:true});
    }
    return hits;
  }
  function row(item,idx){
    var s=item.s;
    var a=document.createElement('a');
    a.className='hs-r'; a.href=s.u; a.id='hs-opt-'+idx;
    a.setAttribute('role','option');
    if(s.l){var im=document.createElement('img');im.className='hs-logo';im.src=s.l;im.alt='';im.loading='lazy';a.appendChild(im);}
    var t=document.createElement('div'); t.className='hs-t';
    var b=document.createElement('b'); b.textContent = IS_EN ? (s.en||s.n) : s.n;
    if(item.similar){
      var tag=document.createElement('i'); tag.className='hs-sim';
      tag.textContent=T(' متجر مشابه',' similar store');
      b.appendChild(tag);
    }
    t.appendChild(b);
    var meta=[];
    if(s.cnt) meta.push(num(s.cnt)+T(' كود',' codes'));
    if(s.d) meta.push(s.d);
    var sp=document.createElement('span'); sp.textContent=meta.join(' · '); t.appendChild(sp);
    a.appendChild(t); return a;
  }
  var inp=document.getElementById('hs-in'), box=document.getElementById('hs-res');
  if(inp&&box){
    var loaded=false, active=-1, opts=[];
    inp.setAttribute('role','combobox');
    inp.setAttribute('aria-autocomplete','list');
    inp.setAttribute('aria-controls','hs-res');
    inp.setAttribute('aria-expanded','false');
    box.setAttribute('role','listbox');
    function close(){box.hidden=true;box.textContent='';opts=[];active=-1;inp.setAttribute('aria-expanded','false');inp.removeAttribute('aria-activedescendant');}
    function setActive(n){
      if(!opts.length) return;
      if(active>=0&&opts[active]) opts[active].classList.remove('is-active');
      active=(n+opts.length)%opts.length;
      var el=opts[active]; el.classList.add('is-active');
      inp.setAttribute('aria-activedescendant',el.id);
      if(el.scrollIntoView) el.scrollIntoView({block:'nearest'});
    }
    inp.addEventListener('focus',function(){ if(!loaded){loaded=true;loadData(function(){});} });
    inp.addEventListener('input',function(){
      var q=inp.value;
      if(norm(q).length<2){close();return;}
      loadData(function(list){
        var hits=match(dedupe(list),q);
        box.textContent=''; opts=[]; active=-1;
        if(!hits.length){
          var e=document.createElement('div'); e.className='hs-empty';
          e.textContent=T('مفيش متجر بالاسم ده — جرّب اسم تاني','No store by that name. Try another one.');
          box.appendChild(e);
          var d=document.createElement('a'); d.className='hs-all'; d.href=IS_EN?'/en/articles':'/articles';
          d.textContent=T('دليل المتاجر والمقالات ←','The stores and articles guide →'); box.appendChild(d);
        }else{
          hits.slice(0,6).forEach(function(item){
            var el=row(item,opts.length); opts.push(el); box.appendChild(el);
          });
          var all=document.createElement('a'); all.className='hs-all';
          all.href=SEARCH_PAGE+'?q='+encodeURIComponent(q);
          all.textContent=T('كل النتائج ←','All results →');
          box.appendChild(all);
        }
        box.hidden=false;
        inp.setAttribute('aria-expanded','true');
      });
    });
    inp.addEventListener('keydown',function(ev){
      if(ev.key==='ArrowDown'){ if(!box.hidden&&opts.length){ev.preventDefault();setActive(active+1);} return; }
      if(ev.key==='ArrowUp'){ if(!box.hidden&&opts.length){ev.preventDefault();setActive(active-1);} return; }
      if(ev.key==='Enter'){
        if(!box.hidden&&active>=0&&opts[active]){ev.preventDefault();location.href=opts[active].href;return;}
        if(inp.value.trim()){location.href=SEARCH_PAGE+'?q='+encodeURIComponent(inp.value.trim());}
        return;
      }
      if(ev.key==='Escape'){close();inp.blur();}
    });
    document.addEventListener('click',function(ev){
      if(!box.hidden && !box.contains(ev.target) && ev.target!==inp){close();}
    });
  }
  var host=document.getElementById('sr-list');
  if(host){
    var q=new URLSearchParams(location.search).get('q')||'';
    var qEl=document.getElementById('sr-q'); if(qEl) qEl.textContent=q;
    if(q.trim()){
      loadData(function(list){
        var hits=match(dedupe(list),q);
        host.textContent='';
        if(!hits.length){
          var e=document.createElement('p'); e.className='hs-empty';
          e.textContent=T('مفيش متجر بالاسم ده — جرّب اسم تاني','No store by that name. Try another one.');
          host.appendChild(e); return;
        }
        hits.forEach(function(item,idx){host.appendChild(row(item,idx));});
      });
    }
  }
})();

/* ---- عدّاد النسخ (٢٩ ديسمبر ٢٠٢٦): لو الـWorker مش متنشر، COUNTER_URL فاضي
   والسطر ما يظهرش خالص — ممنوع رقم تقديري. ---- */
var COUNTER_URL = '';
(function(){
  if(!COUNTER_URL) return;
  var slugEl=document.querySelector('[data-store]');
  var slug=slugEl?(slugEl.getAttribute('data-store')||''):'';
  if(!slug) return;
  var btns=[].slice.call(document.querySelectorAll('[data-coupon][data-code]'));
  if(!btns.length) return;
  var keys=btns.map(function(b){return slug+':'+String(b.getAttribute('data-code')).toLowerCase();});
  function ago(ts){
    var m=Math.round((Date.now()-ts)/60000);
    if(m<1) return T('دلوقتي','just now');
    if(m<60) return T('قبل '+m+' دقيقة',m+' min ago');
    var h=Math.round(m/60); if(h<24) return T('قبل '+h+' ساعة',h+' h ago');
    var d=Math.round(h/24); return T('قبل '+d+' يوم',d+' d ago');
  }
  function show(map){
    btns.forEach(function(b,i){
      var d=map[keys[i]];
      if(!d||!d.n) return;
      var host=b.closest('.coupon')||b.parentNode;
      if(!host) return;
      if(host.querySelector('.copy-count')) return;
      var p=document.createElement('p'); p.className='copy-count';
      p.textContent=T('نُسخ من الموقع '+num(d.n)+' مرة · آخر نسخ '+ago(d.last),
                      'Copied from this site '+num(d.n)+' times · last copy '+ago(d.last));
      host.appendChild(p);
    });
  }
  fetch(COUNTER_URL+'/counts?keys='+encodeURIComponent(keys.join(',')),{credentials:'omit'})
    .then(function(r){return r.json();}).then(show).catch(function(){});
  btns.forEach(function(b,i){
    b.addEventListener('click',function(){
      try{fetch(COUNTER_URL+'/hit?k='+encodeURIComponent(keys[i]),{credentials:'omit'});}catch(e){}
    });
  });
})();

/* Newsletter band — MailerLite (own form, JSONP submit; CSP-safe, no inline script) */
(function(){
  if(window.__mlBand) return; window.__mlBand=1;
  var EN=(document.documentElement.lang||'ar').toLowerCase().indexOf('en')===0;
  var FID=EN?'208200618974643532':'208200390415484372';
  var EP='https://assets.mailerlite.com/jsonp/2892932/forms/'+FID+'/subscribe';
  var T=EN?{
    h:'New offers and codes',
    p:'Nothing else: one email when a tested code or offer lands. Unsubscribe any time.',
    ph:'Your email', b:'Subscribe', ok:'Done!',
    okp:'Your first offer is on its way to your inbox. Nothing else, and you can unsubscribe any time.',
    bad:'That email doesn\u2019t look right. Check it and try again.',
    cap:'Tick \u201cI\u2019m not a robot\u201d first.',
    err:'Could not sign you up right now. Try again in a moment.'
  }:{
    h:'\u0639\u0631\u0648\u0636 \u0648\u0623\u0643\u0648\u0627\u062f \u062c\u062f\u064a\u062f\u0629',
    p:'\u0645\u0634 \u0623\u0643\u062a\u0631: \u0643\u0648\u062f \u0623\u0648 \u0639\u0631\u0636 \u0645\u062a\u062d\u0642\u0642 \u064a\u0648\u0635\u0644\u0643 \u0623\u0648\u0644 \u0645\u0627 \u064a\u0646\u0632\u0644\u060c \u0648\u062a\u0642\u062f\u0631 \u062a\u0644\u063a\u064a \u0641\u064a \u0623\u064a \u0648\u0642\u062a.',
    ph:'\u0628\u0631\u064a\u062f\u0643 \u0627\u0644\u0625\u0644\u0643\u062a\u0631\u0648\u0646\u064a', b:'\u0627\u0634\u062a\u0631\u0643', ok:'\u062a\u0645!',
    okp:'\u0627\u0628\u0639\u062a\u0644\u0646\u0627 \u062a\u0623\u0643\u064a\u062f \u0639\u0644\u0649 \u0628\u0631\u064a\u062f\u0643 \u0648\u0647\u0646\u0628\u0639\u062a\u0644\u0643 \u0643\u0644 \u0643\u0648\u062f \u062c\u062f\u064a\u062f',
    bad:'\u0627\u0644\u0625\u064a\u0645\u064a\u0644 \u0645\u0634 \u0645\u0638\u0628\u0648\u0637. \u0631\u0627\u062c\u0639\u0647 \u0648\u062c\u0631\u0628 \u062a\u0627\u0646\u064a.',
    cap:'\u0639\u0644\u0651\u0645 \u0639\u0644\u0649 \u00ab\u0623\u0646\u0627 \u0645\u0634 \u0631\u0648\u0628\u0648\u062a\u00bb \u0627\u0644\u0623\u0648\u0644.',
    err:'\u0645\u0634 \u0639\u0627\u0631\u0641\u064a\u0646 \u0646\u0633\u062c\u0644\u0643 \u062f\u0644\u0648\u0642\u062a\u064a. \u062c\u0631\u0628 \u062a\u0627\u0646\u064a \u0628\u0639\u062f \u0634\u0648\u064a\u0629.'
  };
  function build(){
    if(document.getElementById('ml-band')) return;
    var sec=document.createElement('section'); sec.className='ml-band'; sec.id='ml-band';
    var wrap=document.createElement('div'); wrap.className='wrap';
    var card=document.createElement('div'); card.className='ml-card';
    var h=document.createElement('h2'); h.textContent=T.h;
    var p=document.createElement('p'); p.className='ml-p'; p.textContent=T.p;
    var form=document.createElement('form'); form.setAttribute('novalidate','novalidate');
    var row=document.createElement('div'); row.className='ml-row';
    var inp=document.createElement('input'); inp.type='email'; inp.name='email'; inp.placeholder=T.ph; inp.autocomplete='email'; inp.setAttribute('aria-label',T.ph);
    var hp=document.createElement('input'); hp.type='text'; hp.className='ml-hp'; hp.tabIndex=-1; hp.autocomplete='off'; hp.setAttribute('aria-hidden','true');
    var btn=document.createElement('button'); btn.type='submit'; btn.textContent=T.b;
    var msg=document.createElement('p'); msg.className='ml-msg'; msg.setAttribute('role','status');
    row.appendChild(inp); row.appendChild(btn);
    form.appendChild(row); form.appendChild(hp); form.appendChild(msg);
    card.appendChild(h); card.appendChild(p); card.appendChild(form);
    wrap.appendChild(card); sec.appendChild(wrap);
    var hero=document.querySelector('section.hero')||document.querySelector('.phero-home');
    var foot=document.querySelector('footer.site-foot')||document.querySelector('footer');
    if(hero&&hero.parentNode){hero.parentNode.insertBefore(sec,hero.nextSibling);}
    else if(foot&&foot.parentNode){foot.parentNode.insertBefore(sec,foot);}
    else{document.body.appendChild(sec);}
    /* ٣١ ديسمبر ٢٠٢٦ — مفيش reCAPTCHA: الودجت كان بيتقص تحت الـCSP ومش بنتحقق من التوكن عندنا.
       الحماية: honeypot مخفي + فحص وقت (أقل من ٣ ثواني = بوت) + تهدئة من نفس المتصفح.
       فلترة السبام على السيرفر مسؤولية MailerLite. */
    var shownAt=Date.now();
    var RL_KEY='kouponat_nl_last', RL_MIN=60000; /* إرسال واحد كل دقيقة من نفس المتصفح */
    form.addEventListener('submit',function(e){
      e.preventDefault();
      if(hp.value) return;                       /* honeypot: البوتات بتملاه */
      if(Date.now()-shownAt < 3000) return;      /* أسرع من ٣ ثواني = بوت */
      try{
        var last=parseInt(localStorage.getItem(RL_KEY)||'0',10);
        if(last && Date.now()-last < RL_MIN){ msg.className='ml-msg err'; msg.textContent=T.err; return; }
      }catch(x){}
      var v=(inp.value||'').replace(/\s+/g,'');
      if(!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v)){msg.className='ml-msg err'; msg.textContent=T.bad; inp.focus(); return;}
      btn.disabled=true; msg.className='ml-msg'; msg.textContent='';
      var done=false;
      var to=setTimeout(function(){ if(!done){done=true; btn.disabled=false; msg.className='ml-msg err'; msg.textContent=T.err;} },20000);
      try{ localStorage.setItem(RL_KEY,String(Date.now())); }catch(x){}
      var url=EP+'?fields[email]='+encodeURIComponent(v)+'&ml-submit=1';
      fetch(url,{credentials:'omit',mode:'cors'})
        .then(function(r){return r.json();})
        .then(function(res){
          if(done) return; done=true; clearTimeout(to); btn.disabled=false;
          if(res&&res.success){ form.reset(); msg.className='ml-msg ok'; msg.innerHTML='<strong>'+T.ok+'</strong> '+T.okp; }
          else { msg.className='ml-msg err'; msg.textContent=T.err; }
        })
        .catch(function(){ if(done) return; done=true; clearTimeout(to); btn.disabled=false; msg.className='ml-msg err'; msg.textContent=T.err; });
    });
  }
  if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',build);}else{build();}
})();

/* store films hosted on our own server: the overlay play button must actually play */
(function(){
  function show(w,v){ if(w) w.classList.add('playing'); if(!v.hasAttribute('controls')) v.setAttribute('controls',''); }
  function hide(w){ if(w) w.classList.remove('playing'); }
  document.addEventListener('click',function(e){
    var b=e.target.closest?e.target.closest('.vplay'):null;
    if(b){
      e.preventDefault();
      var w=b.closest('.vwrap'); var v=w&&w.querySelector('video');
      var yt=w&&w.getAttribute('data-yt');
      if(!v && yt){                       // فيلم على يوتيوب: الـiframe بيتحمّل بس عند الضغط
        if(w.querySelector('iframe')) return;
        var f=document.createElement('iframe');
        f.src='https://www.youtube-nocookie.com/embed/'+yt+'?autoplay=1&rel=0';
        f.title=w.getAttribute('data-yt-title')||'فيديو المتجر';
        f.setAttribute('allow','accelerometer; autoplay; encrypted-media; picture-in-picture');
        f.setAttribute('allowfullscreen','');
        f.setAttribute('loading','lazy');
        f.className='vframe';
        w.appendChild(f); w.classList.add('playing');
        return;
      }
      if(!v) return;
      if(v.paused){ show(w,v); var p=v.play(); if(p&&p.catch) p.catch(function(){ hide(w); }); }
      else { v.pause(); hide(w); }
      return;
    }
    var t=e.target.closest?e.target.closest('.vwrap video'):null;
    if(t && t.paused){ show(t.closest('.vwrap'),t); var q=t.play(); if(q&&q.catch) q.catch(function(){}); }
  });
  ['pause','ended'].forEach(function(ev){
    document.addEventListener(ev,function(e){
      var v=e.target;
      if(v && v.tagName==='VIDEO') hide(v.closest('.vwrap'));
    },true);
  });
})();

/* سلايدر الرئيسية (٢ يناير ٢٠٢٧) */
(function(){
  var root=document.getElementById('heroSlider'); if(!root) return;
  var track=root.querySelector('.hs-track'), slides=root.querySelectorAll('.hs-slide');
  var dots=root.querySelector('.hs-dots'), i=0, n=slides.length, timer=null;
  function go(k){ i=(k+n)%n; track.style.transform='translateX('+(-i*100)+'%)';
    dots.querySelectorAll('.hs-dot').forEach(function(d,idx){ d.setAttribute('aria-selected', idx===i?'true':'false'); }); }
  for(var s=0;s<n;s++){ var b=document.createElement('button'); b.type='button'; b.className='hs-dot';
    b.setAttribute('aria-selected', s===0?'true':'false'); b.setAttribute('aria-label','سلايد '+(s+1));
    (function(k){ b.addEventListener('click',function(){ go(k); restart(); }); })(s); dots.appendChild(b); }
  function next(){ go(i+1); } function prev(){ go(i-1); }
  root.querySelector('.hs-next').addEventListener('click',function(){ next(); restart(); });
  root.querySelector('.hs-prev').addEventListener('click',function(){ prev(); restart(); });
  function restart(){ if(timer) clearInterval(timer); timer=setInterval(next, 7000); }
  restart();
  root.addEventListener('mouseenter',function(){ if(timer) clearInterval(timer); });
  root.addEventListener('mouseleave', restart);
  var t=document.createElement('div'); t.className='hs-toast'; t.setAttribute('role','status'); document.body.appendChild(t);
  function toast(msg){ t.textContent=msg; t.classList.add('on'); setTimeout(function(){ t.classList.remove('on'); },2000); }
  root.querySelectorAll('.hs-badge[data-code]').forEach(function(a){
    a.addEventListener('click',function(ev){
      var code=a.getAttribute('data-code');
      if(navigator.clipboard&&navigator.clipboard.writeText){
        navigator.clipboard.writeText(code).then(function(){ toast('تم نسخ الكود: '+code); })
        .catch(function(){ toast('اضغط مطوّل على الكود وانسخه'); });
      } else { toast('اضغط مطوّل على الكود وانسخه'); }
    });
    a.addEventListener('keydown',function(ev){ if(ev.key===' '){ ev.preventDefault(); a.click(); } });
  });
})();
