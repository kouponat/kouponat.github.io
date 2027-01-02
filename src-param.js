/* ?src=yt / ?src=tt: يبدّل aff_sub=site-<slug> في لينكات الصفحة لـ yt-<slug> / tt-<slug>.
   أي مصدر تاني أو مفيش src: اللينكات تفضل site-<slug> زي ما هي. */
(function () {
  var src = new URLSearchParams(location.search).get('src');
  if (src !== 'yt' && src !== 'tt') return;
  var from = 'aff_sub=site-';
  var to = 'aff_sub=' + src + '-';
  var attrs = ['href', 'data-open', 'data-href'];
  var els = document.querySelectorAll('a[href*="aff_sub=site-"], [data-open*="aff_sub=site-"], [data-href*="aff_sub=site-"]');
  Array.prototype.forEach.call(els, function (el) {
    attrs.forEach(function (attr) {
      var v = el.getAttribute(attr);
      if (v && v.indexOf(from) !== -1) el.setAttribute(attr, v.split(from).join(to));
    });
  });
})();
