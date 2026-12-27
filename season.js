/* ==========================================================================
   المواسم والمناسبات — season.js
   محرّك واحد بيقرأ data/occasions.json ويفعّل الموسم المفتوح في المفتاح "active".
   لو المفتاح null، أو المناسبة مش "live"/"ready"، أو النهاردة برّه نافذتها
   الزمنية (window) — مفيش أي حاجة بتترسم خالص، والموقع بيفضل زي ما هو.
   عربي/إنجليزي حسب lang الصفحة، والأرقام عربية على الصفحات العربية.
   ========================================================================== */
(function () {
  'use strict';
  var root = document.documentElement;
  var EN = (root.lang || 'ar').toLowerCase().indexOf('en') === 0;
  var DAY = 86400000;
  var AR_DIGITS = '٠١٢٣٤٥٦٧٨٩';
  function num(n) { return EN ? String(n) : String(n).replace(/[0-9]/g, function (c) { return AR_DIGITS[+c]; }); }
  function t(ar, en) { return EN ? en : ar; }
  function parseDay(s) { var p = String(s).split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function startOfToday() { var d = new Date(); return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  var MONTHS_AR = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];
  var MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  function dayMonth(d) {
    /* عربي: اليوم قبل الشهر («١ يناير»)، إنجليزي: الشهر قبل اليوم («1 January») */
    return EN ? MONTHS_EN[d.getMonth()] + ' ' + d.getDate()
              : num(d.getDate()) + ' ' + MONTHS_AR[d.getMonth()];
  }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  var SPARK = '<svg class="ss-spark" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 2.2l1.7 6.1 6.1 1.7-6.1 1.7L12 17.8l-1.7-6.1-6.1-1.7 6.1-1.7L12 2.2Z"/><path fill="currentColor" opacity=".65" d="M19.4 15.2l.8 2.6 2.6.8-2.6.8-.8 2.6-.8-2.6-2.6-.8 2.6-.8.8-2.6Z"/></svg>';
  var ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="M4 12h15M13 6l6 6-6 6"/></svg>';

  function pick(doc) {
    if (!doc || !doc.active) return null;
    var list = doc.occasions || [], occ = null, i;
    for (i = 0; i < list.length; i++) { if (list[i] && list[i].id === doc.active) { occ = list[i]; break; } }
    if (!occ) return null;
    if (occ.status !== 'live' && occ.status !== 'ready') return null;
    if (!occ.window || !occ.window.start || !occ.window.end) return null;
    var today = startOfToday(), from = parseDay(occ.window.start), to = parseDay(occ.window.end);
    if (today < from || today > to) return null;
    return occ;
  }

  function whenText(occ) {
    var today = startOfToday();
    var day = parseDay(occ.day);
    var end = parseDay(occ.window.end);
    var range = occ.day_range && occ.day_range.length === 2 ? (dayMonth(parseDay(occ.day_range[0])) + ' – ' + dayMonth(parseDay(occ.day_range[1]))) : dayMonth(day);
    var diff = Math.round((day - today) / DAY);
    var left;
    if (diff > 2) left = t('فاضل ' + num(diff) + ' أيام', num(diff) + ' days to go');
    else if (diff === 2) left = t('فاضل يومين', '2 days to go');
    else if (diff === 1) left = t('فاضل يوم واحد', 'One day to go');
    else if (diff === 0) left = t('النهاردة', 'Today');
    else if (today <= end) left = t('العرض مستمر', 'Offers still on');
    else left = '';
    return { date: range, left: left };
  }


  /* خلفية المناسبة: صورة واحدة لكل مقاس في <picture>، فصورة الموبايل مش بتتحمّل
     على الديسكتوب والعكس. الصورة ديكور بس (alt فاضي + aria-hidden) ومفيش جوّاها
     أي نص: السنة والكلام HTML فوقها. fetchpriority=high لأنها صورة البانر الأولى. */
  function buildBg(occ, host) {
    var bg = occ && occ.bg;
    if (!bg || !bg.desk) return false;
    if (host.querySelector('.sb-bg')) return true;   /* الهيرو الثابت فيه الصورة أصلاً */
    var wrap = el('div', 'sb-bg');
    wrap.setAttribute('aria-hidden', 'true');
    var pic = document.createElement('picture');
    if (bg.mob) {
      var src = document.createElement('source');
      src.setAttribute('media', '(max-width:720px)');
      src.setAttribute('srcset', bg.mob);
      if (bg.mw) { src.setAttribute('width', bg.mw); src.setAttribute('height', bg.mh || ''); }
      pic.appendChild(src);
    }
    var img = document.createElement('img');
    img.src = bg.desk;
    img.alt = '';
    img.setAttribute('decoding', 'async');
    img.setAttribute('fetchpriority', 'high');
    if (bg.dw) { img.setAttribute('width', bg.dw); img.setAttribute('height', bg.dh || ''); }
    pic.appendChild(img);
    wrap.appendChild(pic);
    host.insertBefore(wrap, host.firstChild);
    if (bg.pos) host.style.setProperty('--sb-pos', bg.pos);
    if (bg.pos_mob) host.style.setProperty('--sb-pos-mob', bg.pos_mob);
    host.classList.add('has-bg');
    return true;
  }

  /* الحركة: بالونات/كونفيتي/نجوم/فوانيس/هلال — CSS transforms/opacity بس.
     العناصر بتتبني هنا وتتشال من الصفحة بعد ٧ ثواني، فمفيش حركة بعدها. */
  var DECO_COLORS = ['#f0b23c', '#e8a33d', '#5b8ff9', '#e05a6a', '#4fc3a1', '#fbe7bd'];
  function buildDeco(occ, host, opts) {
    opts = opts || {};
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var types = (occ.deco && occ.deco.length) ? occ.deco : ['sparkles'];
    /* لما يكون في صورة خلفية، البالونات فوق المشهد بتبان زي بقع لون: التلج
       والكونفيتي والنجوم كفاية. البالونات بترجع تلقائيًا لأي مناسبة بدون صورة. */
    if (host.classList.contains('has-bg')) {
      types = types.filter(function (x) { return x !== 'balloons'; });
    }
    /* الوضع الخفيف لصفحة العروض: الصفحة فيها ١٩ كارت، فالديكور أقل */
    var counts = opts.light
      ? { snow: 12, balloons: 3, confetti: 6, sparkles: 3, lanterns: 2, crescent: 1 }
      : { snow: 26, balloons: 7, confetti: 12, sparkles: 6, lanterns: 4, crescent: 1 };
    /* على الموبايل نفس الحركة بس بعدد أقل: الشاشة أصغر والكلام بياخد مساحة */
    if (window.innerWidth <= 720) {
      counts = opts.light
        ? { snow: 9, balloons: 2, confetti: 4, sparkles: 2, lanterns: 1, crescent: 1 }
        : { snow: 16, balloons: 3, confetti: 6, sparkles: 4, lanterns: 2, crescent: 1 };
    }
    /* مسافة سقوط التلج = ارتفاع البانر نفسه، عشان تنزل لآخره على أي مقاس */
    var hostH = host.offsetHeight || 280;
    var wrap = el('div', 'sb-deco');
    wrap.setAttribute('aria-hidden', 'true');
    var seed = 20270101;
    function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
    types.forEach(function (type) {
      var n = counts[type] || 1, i;
      for (i = 0; i < n; i++) {
        /* اسم الكلاس مفرد: balloons→balloon، lanterns→lantern */
        var cls = type === 'balloons' ? 'balloon'
                : type === 'lanterns' ? 'lantern'
                : type === 'snow' ? 'flake' : type;
        var s = el('span', 'sb-' + cls);
        s.style.setProperty('--x', (3 + rnd() * 94).toFixed(2) + '%');
        s.style.setProperty('--y', (8 + rnd() * 70).toFixed(1) + '%');
        s.style.setProperty('--dur', (3.8 + rnd() * 2.2).toFixed(2) + 's');
        s.style.setProperty('--delay', (rnd() * 0.9).toFixed(2) + 's');
        s.style.setProperty('--drift', ((rnd() * 2 - 1) * 70).toFixed(0) + 'px');
        s.style.setProperty('--rise', (190 + rnd() * 90).toFixed(0) + 'px');
        s.style.setProperty('--sz', (1 + rnd() * 0.5).toFixed(2));
        s.style.setProperty('--col', DECO_COLORS[Math.floor(rnd() * DECO_COLORS.length)]);
        if (type === 'snow') {
          s.style.setProperty('--s', (2 + rnd() * 2.4).toFixed(1) + 'px');
          s.style.setProperty('--fall', (hostH + 60).toFixed(0) + 'px');
          s.style.setProperty('--drift', ((rnd() * 2 - 1) * 34).toFixed(0) + 'px');
        }
        wrap.appendChild(s);
      }
    });
    host.appendChild(wrap);
    setTimeout(function () {
      wrap.classList.add('is-out');
      setTimeout(function () { if (wrap.parentNode) wrap.parentNode.removeChild(wrap); }, 900);
    }, 7000);
  }

  function render(occ) {
    var theme = occ.theme || {};
    if (theme.bg) root.style.setProperty('--season-bg', theme.bg);
    if (theme.bg2) root.style.setProperty('--season-bg2', theme.bg2);
    if (theme.accent) root.style.setProperty('--season-accent', theme.accent);
    if (theme.accent_soft) root.style.setProperty('--season-accent-soft', theme.accent_soft);
    if (theme.ink) root.style.setProperty('--season-ink', theme.ink);
    root.classList.add('season-on');
    /* الموسم شغال: الهيدر بقى دهبي، فاللوجو الأبيض مش بيقرأ — بنبدّله بالنسخة
       الغامقة (نفس اللوجو، نفس المقاس). النسخة الإنجليزية على الصفحات الإنجليزية. */
    var lock = EN ? '/img/lockup-en-light.svg' : '/img/lockup-light.svg';
    [].forEach.call(document.querySelectorAll('img.brand-lockup'), function(img){
      if(img.getAttribute('src').indexOf('on-navy') > -1) img.setAttribute('src', lock);
    });
    root.classList.add('season-' + occ.id);

    var name = t(occ.name_ar, occ.name_en);
    var year = t(occ.year_ar, occ.year_en);
    var title = t(occ.copy && occ.copy.title_ar, occ.copy && occ.copy.title_en) || name;
    var sub = t(occ.copy && occ.copy.sub_ar, occ.copy && occ.copy.sub_en) || '';
    var cta = t(occ.copy && occ.copy.cta_ar, occ.copy && occ.copy.cta_en) || name;
    var href = t(occ.offers_ar, occ.offers_en) || '#';
    var when = whenText(occ);

    /* ١. الشريط الرفيع فوق الهيدر */
    var strip = el('div', 'season-strip');
    strip.setAttribute('role', 'region');
    strip.setAttribute('aria-label', name);
    var sIn = el('div', 'ss-in');
    sIn.appendChild(el('span', null, SPARK));
    sIn.appendChild(el('span', 'ss-txt', t('بمناسبة ', 'For ') + '<b>' + name + (year ? ' ' + year : '') + '</b>'));
    var sLink = el('a', 'ss-link', cta + ' ' + ARROW);
    sLink.href = href;
    sIn.appendChild(sLink);
    strip.appendChild(sIn);
    document.body.insertBefore(strip, document.body.firstChild);

    /* ٢. البانر فوق الهيرو (أو تحت الهيدر لو مفيش هيرو) */
    var banner = el('section', 'season-banner');
    banner.setAttribute('aria-label', title);
    var bIn = el('div', 'sb-in');
    var txt = el('div', 'sb-txt');
    txt.appendChild(el('p', 'sb-kicker', '<span class="sb-line"></span>' + (year ? name + ' · ' + year : name)));
    txt.appendChild(el('h2', null, title));
    if (sub) txt.appendChild(el('p', null, sub));
    var actions = el('div', 'sb-actions');
    var a = el('a', 'sb-cta', cta + ' ' + ARROW);
    a.href = href;
    actions.appendChild(a);
    var whenChip = el('span', 'sb-when', '<span class="dot"></span>' + when.date + (when.left ? ' · ' + when.left : ''));
    actions.appendChild(whenChip);
    txt.appendChild(actions);
    bIn.appendChild(txt);
    if (year) {
      var yr = el('div', 'sb-year');
      yr.setAttribute('aria-hidden', 'true');
      yr.innerHTML = year + '<span>' + t('مناسبة', 'occasion') + '</span>';
      bIn.appendChild(yr);
    }
    banner.appendChild(bIn);
    var hero = document.querySelector('.hero');
    var head = document.querySelector('.site-head');
    buildBg(occ, banner);
    buildDeco(occ, banner);
    if (hero && hero.parentNode) hero.parentNode.insertBefore(banner, hero);
    else if (head && head.parentNode) head.parentNode.insertBefore(banner, head.nextSibling);
    else document.body.insertBefore(banner, strip.nextSibling);
  }

  /* صفحة العروض الموسمية: هي نفسها الموسم، فمفيش بانر ولا شريط فوقها.
     بس لو الموسم خلص: شريط «انتهى الموسم» + إخفاء أي كود منتهي. */
  function seasonPage() {
    var hero = document.querySelector('.season-hero[data-occasion]');
    if (!hero) return false;
    var id = hero.getAttribute('data-occasion');
    fetch('/data/occasions.json', { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error('occasions'); return r.json(); })
      .then(function (doc) {
        var list = (doc && doc.occasions) || [], occ = null, i;
        for (i = 0; i < list.length; i++) { if (list[i].id === id) { occ = list[i]; break; } }
        if (!occ) return;
        var today = startOfToday(), shown = 0;
        /* نفس جو البانر على صفحة العروض، بس أخف — وبيتقفل مع نهاية الموسم */
        if (occ.window && today <= parseDay(occ.window.end)) {
          buildBg(occ, hero);
          buildDeco(occ, hero, { light: true });
        }
        var cards = document.querySelectorAll('.codes-grid .code-card');
        Array.prototype.forEach.call(cards, function (card) {
          var exp = card.getAttribute('data-expires');
          if (exp && parseDay(exp) < today) { card.parentNode.removeChild(card); return; }
          shown++;
        });
        var n = document.getElementById('codes-n');
        if (n) n.textContent = EN ? shown + (shown === 1 ? ' code' : ' codes') : num(shown) + ' كودًا';
        if (occ.window && today > parseDay(occ.window.end)) {
          root.classList.add('season-over');
          var bar = document.getElementById('season-over');
          if (bar) bar.hidden = false;
        }
      })
      .catch(function () {});
    return true;
  }
  if (seasonPage()) return;

  if (!window.fetch || !window.Promise) return;
  fetch('/data/occasions.json', { cache: 'no-cache' })
    .then(function (r) { if (!r.ok) throw new Error('occasions ' + r.status); return r.json(); })
    .then(function (doc) { var occ = pick(doc); if (occ) render(occ); })
    .catch(function () { /* لا موسم = لا أثر */ });
})();
