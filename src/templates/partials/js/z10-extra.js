
(function(){
  var lb=document.getElementById('lb'), img=document.getElementById('lb-img'), cap=document.getElementById('lb-cap');
  var items=[].slice.call(document.querySelectorAll('.mod-ph')), cur=0;
  function show(i){cur=(i+items.length)%items.length;var b=items[cur],t=b.querySelector('img');img.src=t.src;img.alt=t.alt;img.width=t.width;img.height=t.height;cap.textContent=t.alt}
  items.forEach(function(b,i){b.addEventListener('click',function(){show(i);lb.showModal()})});
  document.getElementById('lb-prev').addEventListener('click',function(){show(cur-1)});
  document.getElementById('lb-next').addEventListener('click',function(){show(cur+1)});
  lb.addEventListener('keydown',function(e){if(e.key==='ArrowLeft')show(cur-1);if(e.key==='ArrowRight')show(cur+1)});
  // light dismiss fallback where closedby="any" is not supported
  if(!('closedBy' in HTMLDialogElement.prototype))lb.addEventListener('click',function(e){if(e.target===lb)lb.close()});
})();
