/* ---------- homepage slider for the multi-department stores ----------
   A second carousel with its own root, its own data file and its own ids, kept
   out of app.js so the main deals slider can never be taken down by it. */
(function(){
  var root = document.getElementById('big-stores');
  if(!root) return;
  var track = document.getElementById('bs-track');
  var dotsBox = document.getElementById('bs-dots');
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

  function paint(list){
    if(!list || !list.length){ root.hidden = true; return; }
    track.innerHTML = list.map(function(o, i){ return o.layout === 'product' ? productSlide(o, i) : (o.layout === 'photo' ? photoSlide(o, i) : bandSlide(o, i)); }).join('');
    if(window.__bindOneTap) window.__bindOneTap(track);
    root.hidden = false;
    initSlider();
  }

  if(window.fetch && window.Promise){
    fetch('/data/offers-big.json', {cache:'no-cache'})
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
