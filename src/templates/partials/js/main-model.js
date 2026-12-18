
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

  /* Hero exit — image darkens as it leaves */

  /* Section reveals */
  gsap.utils.toArray('[data-reveal]').forEach(function(el){
    gsap.from(el,{y:24,opacity:0,duration:.8,ease:'power3.out',scrollTrigger:{trigger:el,start:'top 85%',once:true}});
  });



  /* Product page: callouts + pinned split */
  var callouts=[].slice.call(document.querySelectorAll('[data-callout]'));
  var steps=[].slice.call(document.querySelectorAll('[data-step]'));
  var zoom=document.querySelector('.drawing-zoom'), rail=document.getElementById('pin-rail'), railBtns=[];
  var wide=matchMedia('(min-width:861px)'), still=matchMedia('(prefers-reduced-motion: reduce)');
  function goTo(i){
    if(wide.matches){
      steps[i].scrollIntoView({behavior:still.matches?'auto':'smooth',block:'center'});
    } else {
      setStep(i);
    }
  }
  if(rail){steps.forEach(function(s,i){
    var li=document.createElement('li'), b=document.createElement('button');
    b.type='button'; b.innerHTML='<span>'+('0'+(i+1)).slice(-2)+'</span><b>'+s.querySelector('h3').textContent+'</b>';
    b.addEventListener('click',function(){goTo(i)}); li.appendChild(b); rail.appendChild(li); railBtns.push(b);

    // Add mobile bottom stepper navigation inside each step
    var nav=document.createElement('div');
    nav.className='step-nav-m';
    nav.innerHTML='<button type="button" class="s-prev" '+(i===0?'disabled':'')+' aria-label="{{ ml.step_prev_label }}">← {{ ml.step_prev }}</button>' +
      '<span>'+('0'+(i+1)).slice(-2)+' / '+('0'+steps.length).slice(-2)+'</span>' +
      '<button type="button" class="s-next" '+(i===steps.length-1?'disabled':'')+' aria-label="{{ ml.step_next_label }}">{{ ml.step_next }} →</button>';
    var pBtn=nav.querySelector('.s-prev'), nBtn=nav.querySelector('.s-next');
    if(pBtn) pBtn.addEventListener('click',function(){if(i>0)setStep(i-1)});
    if(nBtn) nBtn.addEventListener('click',function(){if(i<steps.length-1)setStep(i+1)});
    s.appendChild(nav);
  })}
  callouts.forEach(function(c,i){c.addEventListener('click',function(){goTo(i)})});
  function setStep(n){
    steps.forEach(function(s,i){s.classList.toggle('active',i===n)});
    callouts.forEach(function(c,i){c.classList.toggle('on',i===n);c.classList.toggle('dim',n<callouts.length&&i!==n)});
    railBtns.forEach(function(b,i){
      if(i===n){
        b.setAttribute('aria-current','step');
        if(!wide.matches&&b.scrollIntoView){b.scrollIntoView({behavior:'smooth',inline:'nearest',block:'nearest'})}
      }else{b.removeAttribute('aria-current')}
    });
    if(zoom){var c=callouts[n];
      if(c&&wide.matches&&!still.matches){zoom.style.transformOrigin=c.style.left+' '+c.style.top;zoom.style.transform='scale(1.18)'}
      else zoom.style.transform='';}
  }

  // Mobile swipe support
  var pRight=document.getElementById('pin-right');
  if(pRight){
    var touchStartX=0, touchStartY=0;
    pRight.addEventListener('touchstart',function(e){touchStartX=e.changedTouches[0].clientX;touchStartY=e.changedTouches[0].clientY},{passive:true});
    pRight.addEventListener('touchend',function(e){
      var dx=e.changedTouches[0].clientX-touchStartX, dy=e.changedTouches[0].clientY-touchStartY;
      if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)){
        var cur=steps.findIndex(function(s){return s.classList.contains('active')});
        if(cur<0)cur=0;
        if(dx<0&&cur<steps.length-1)setStep(cur+1);
        else if(dx>0&&cur>0)setStep(cur-1);
      }
    },{passive:true});
  }

  setStep(0);
  if(window.gsap&&window.ScrollTrigger&&!still.matches){
    var mm=gsap.matchMedia();
    mm.add('(min-width:861px)',function(){
      var left=document.getElementById('pin-left'), right=document.getElementById('pin-right');
      ScrollTrigger.create({trigger:right,start:'top '+(68+48)+'px',end:function(){return 'bottom '+(68+48+left.offsetHeight)+'px'},pin:left,pinSpacing:false});
      steps.forEach(function(s,i){ScrollTrigger.create({trigger:s,start:'top 55%',end:'bottom 55%',onToggle:function(self){if(self.isActive)setStep(i)}})});
      return function(){steps.forEach(function(s){s.classList.remove('active')});setStep(0)};
    });
    mm.add('(max-width:860px)',function(){
      var cur=steps.findIndex(function(s){return s.classList.contains('active')});
      setStep(cur>=0?cur:0);
    });
  }
})();
