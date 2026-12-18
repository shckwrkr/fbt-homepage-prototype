
(function(){
  var pv=document.querySelector('.pv'); if(!pv) return;
  var track=pv.querySelector('.pv-track'), prog=pv.querySelector('.pv-progress'),
      arrows=pv.querySelectorAll('.pv-arrow'), cards=[].slice.call(pv.querySelectorAll('.pv-card'));

  function step(){ var c=cards[0]; return c?c.getBoundingClientRect().width+16:300; }
  function sync(){
    var max=track.scrollWidth-track.clientWidth;
    var vis=Math.min(1,track.clientWidth/track.scrollWidth);
    var p=max>1?track.scrollLeft/max:0;
    prog.style.width=(vis*100)+'%';
    prog.style.left=(p*(100-vis*100))+'%';
    arrows[0].disabled=track.scrollLeft<4;
    arrows[1].disabled=track.scrollLeft>max-4;
  }
  track.addEventListener('scroll',sync,{passive:true});
  addEventListener('resize',sync); sync();
  arrows.forEach(function(b){ b.addEventListener('click',function(){
    track.scrollBy({left:+b.dataset.dir*step()*2,behavior:'smooth'});
  });});

  cards.forEach(function(card){
    var v=card.querySelector('video'), play=card.querySelector('.pv-play');
    function load(){ if(v.dataset.on) return; v.dataset.on='1';
      card.classList.add('loading');
      [].slice.call(v.querySelectorAll('source')).forEach(function(s){ if(s.dataset.src){ s.src=s.dataset.src; } });
      v.load();
      v.addEventListener('loadeddata',function(){ card.classList.remove('loading'); card.classList.add('ready'); },{once:true});
      v.addEventListener('error',function(){ card.classList.remove('loading'); },{once:true}); }
    play.addEventListener('click',function(){
      load();
      if(v.paused){ cards.forEach(function(o){ if(o!==card){ var ov=o.querySelector('video'); ov.pause(); o.classList.remove('playing'); } });
        v.play().then(function(){ card.classList.add('playing'); }).catch(function(){});
        play.setAttribute('aria-label','{{ c.video_pause }}');
      } else { v.pause(); card.classList.remove('playing'); play.setAttribute('aria-label','{{ c.video_play }}'); }
    });
  });
})();
