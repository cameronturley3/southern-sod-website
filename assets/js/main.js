// Mobile nav toggle, services submenu on touch screens, footer year.
(function(){
  var t=document.querySelector('.nav-toggle'),n=document.getElementById('main-nav');
  if(t&&n){t.addEventListener('click',function(){var o=n.classList.toggle('open');t.setAttribute('aria-expanded',o?'true':'false');});}
  var coarse=window.matchMedia('(hover: none)').matches;
  function triggerOf(li){return li.querySelector(':scope > a, :scope > button');}
  document.querySelectorAll('.has-sub').forEach(function(li){
    var a=triggerOf(li);
    if(!a) return;
    function setOpen(open){a.setAttribute('aria-expanded',open?'true':'false');}
    li.addEventListener('mouseenter',function(){setOpen(true);});
    li.addEventListener('mouseleave',function(){if(!li.classList.contains('open')) setOpen(false);});
    li.addEventListener('focusin',function(){setOpen(true);});
    li.addEventListener('focusout',function(){if(!li.classList.contains('open')) setOpen(false);});
    a.addEventListener('click',function(ev){
      if(a.tagName==='BUTTON'){
        ev.preventDefault();
        var open=!li.classList.contains('open');
        li.classList.toggle('open', open);
        setOpen(open);
        return;
      }
      if(window.matchMedia('(max-width: 860px)').matches || !coarse) return;
      if(!li.classList.contains('open')){ev.preventDefault();li.classList.add('open');setOpen(true);}
    });
  });
  document.addEventListener('click',function(ev){
    document.querySelectorAll('.has-sub.open').forEach(function(li){
      if(li.contains(ev.target)) return;
      li.classList.remove('open');
      var a=triggerOf(li);
      if(a) a.setAttribute('aria-expanded','false');
    });
  });
  document.addEventListener('keydown',function(ev){
    if(ev.key!=='Escape') return;
    document.querySelectorAll('.has-sub.open').forEach(function(li){
      li.classList.remove('open');
      var a=triggerOf(li);
      if(a){a.setAttribute('aria-expanded','false');a.focus();}
    });
  });
  var y=document.getElementById('year'); if(y){y.textContent=new Date().getFullYear();}
})();

// Native scrolling provides touch swipes and a usable no-JavaScript fallback.
(function(){
  document.querySelectorAll('.process-slider').forEach(function(slider){
    var track=slider.querySelector('.process-track');
    var slides=Array.from(track.children);
    var buttons=Array.from(slider.querySelectorAll('[data-step]'));
    var prev=slider.querySelector('.process-prev'),next=slider.querySelector('.process-next');
    var status=slider.querySelector('.process-status'),current=0,frame=0;
    slider.querySelector('.process-nav').hidden=false;
    slider.querySelector('.process-controls').hidden=false;
    function update(){
      current=Math.max(0,Math.min(slides.length-1,Math.round(track.scrollLeft/track.clientWidth)));
      buttons.forEach(function(button,i){button.setAttribute('aria-current',String(i===current));});
      prev.disabled=current===0;next.disabled=current===slides.length-1;
      status.textContent='Step '+(current+1)+' of '+slides.length+' — '+slides[current].querySelector('h3').textContent;
    }
    function go(index){
      index=Math.max(0,Math.min(slides.length-1,index));
      track.scrollTo({left:index*track.clientWidth,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
    }
    buttons.forEach(function(button,i){button.addEventListener('click',function(){go(i);});});
    prev.addEventListener('click',function(){go(current-1);});
    next.addEventListener('click',function(){go(current+1);});
    track.addEventListener('keydown',function(event){
      var target={ArrowLeft:current-1,ArrowRight:current+1,Home:0,End:slides.length-1}[event.key];
      if(target!==undefined){event.preventDefault();go(target);}
    });
    track.addEventListener('scroll',function(){cancelAnimationFrame(frame);frame=requestAnimationFrame(update);},{passive:true});
    new ResizeObserver(function(){track.scrollTo({left:current*track.clientWidth,behavior:'instant'});update();}).observe(track);
    update();
  });
})();
