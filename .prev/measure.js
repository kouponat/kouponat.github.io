window.addEventListener('load', function(){
  var out = [];
  document.querySelectorAll('.logo-plate img').forEach(function(img){
    var r = img.getBoundingClientRect(), p = img.parentElement.getBoundingClientRect();
    var cs = getComputedStyle(img);
    out.push([img.getAttribute('src').split('/').pop(), Math.round(r.width)+'x'+Math.round(r.height),
      'plate '+Math.round(p.width)+'x'+Math.round(p.height),
      'fit='+cs.objectFit, 'w='+cs.width, 'h='+cs.height].join(' | '));
  });
  document.title = 'MEASURE::' + out.join(' ;; ');
});
