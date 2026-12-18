
(function(){
  if (window.lucide) lucide.createIcons({attrs:{'stroke-width':1.5,'stroke-linecap':'square','stroke-linejoin':'miter'}});

  /* Mobile menu */
  var menuBtn=document.querySelector('.menu-btn'), mnav=document.getElementById('mobile-nav');
  function toggleMenu(open){
    if(!mnav||!menuBtn)return;
    var o=typeof open==='boolean'?open:!mnav.classList.contains('open');
    mnav.classList.toggle('open',o);
    menuBtn.setAttribute('aria-expanded',o?'true':'false');
    menuBtn.setAttribute('aria-label',o?'{{ c.menu_close }}':'{{ c.menu_open }}');
    document.body.style.overflow=o?'hidden':'';
  }
  if(menuBtn&&mnav){
    menuBtn.addEventListener('click',function(e){e.stopPropagation();toggleMenu();});
    mnav.addEventListener('click',function(e){if(e.target.closest('a'))toggleMenu(false);});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&mnav.classList.contains('open'))toggleMenu(false);});
    document.addEventListener('click',function(e){if(mnav.classList.contains('open')&&!mnav.contains(e.target)&&!menuBtn.contains(e.target))toggleMenu(false);});
  }

  /* Accordion — the line */
  var items=[].slice.call(document.querySelectorAll('.acc-item'));
  function openItem(el){items.forEach(function(i){var on=i===el;i.classList.toggle('open',on);i.setAttribute('aria-expanded',on)})}
  items.forEach(function(el){
    el.addEventListener('mouseenter',function(){if(matchMedia('(hover:hover) and (min-width:1081px)').matches)openItem(el)});
    el.addEventListener('click',function(){openItem(el)});
    el.addEventListener('focus',function(){openItem(el)});
  });



  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;

  if(!window.gsap||!window.ScrollTrigger||reduce)return;
  gsap.registerPlugin(ScrollTrigger);

  /* Hero entrance — one load animation */
  /* The card row scrolls sideways on phones: animate the cards, not the row, and drop the transform afterwards (iOS Safari leaves black patches otherwise) */
  gsap.from('.hero [data-hero]:not(.hc-grid)',{yPercent:30,opacity:0,duration:.9,ease:'power3.out',stagger:.08,delay:.1,clearProps:'transform,opacity'});
  gsap.from('.hc-grid .hc-tile',{y:24,opacity:0,duration:.8,ease:'power3.out',stagger:.06,delay:.35,clearProps:'transform,opacity'});

  /* Section reveals */
  gsap.utils.toArray('[data-reveal]').forEach(function(el){
    gsap.from(el,{y:24,opacity:0,duration:.8,ease:'power3.out',scrollTrigger:{trigger:el,start:'top 85%',once:true}});
  });


})();
