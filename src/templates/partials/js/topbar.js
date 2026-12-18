
(function(){
  var r=document.documentElement;
  function set(s){ r.classList.toggle('hdr-sc',s); }
  var sp=document.createElement('span');
  sp.setAttribute('aria-hidden','true');
  sp.style.cssText='position:absolute;top:24px;left:0;width:1px;height:1px;pointer-events:none';
  document.body.insertBefore(sp,document.body.firstChild);
  if('IntersectionObserver' in window){
    new IntersectionObserver(function(e){ set(!e[0].isIntersecting); }).observe(sp);
  } else {
    addEventListener('scroll',function(){ set(scrollY>24); },{passive:true});
  }
})();
