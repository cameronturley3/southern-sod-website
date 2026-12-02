// Mobile nav toggle, services submenu on touch screens, footer year.
(function(){
  var t=document.querySelector('.nav-toggle'),n=document.getElementById('main-nav');
  if(t&&n){t.addEventListener('click',function(){var o=n.classList.toggle('open');t.setAttribute('aria-expanded',o?'true':'false');});}
  var coarse=window.matchMedia('(hover: none)').matches;
  document.querySelectorAll('.has-sub').forEach(function(li){
    var a=li.querySelector(':scope > a');
    if(!a) return;
    function setOpen(open){a.setAttribute('aria-expanded',open?'true':'false');}
    li.addEventListener('mouseenter',function(){setOpen(true);});
    li.addEventListener('mouseleave',function(){if(!li.classList.contains('open')) setOpen(false);});
    li.addEventListener('focusin',function(){setOpen(true);});
    li.addEventListener('focusout',function(){if(!li.classList.contains('open')) setOpen(false);});
    a.addEventListener('click',function(ev){
      if(window.matchMedia('(max-width: 860px)').matches || !coarse) return;
      if(!li.classList.contains('open')){ev.preventDefault();li.classList.add('open');setOpen(true);}
    });
  });
  document.addEventListener('click',function(ev){
    document.querySelectorAll('.has-sub.open').forEach(function(li){
      if(li.contains(ev.target)) return;
      li.classList.remove('open');
      var a=li.querySelector(':scope > a');
      if(a) a.setAttribute('aria-expanded','false');
    });
  });
  document.addEventListener('keydown',function(ev){
    if(ev.key!=='Escape') return;
    document.querySelectorAll('.has-sub.open').forEach(function(li){
      li.classList.remove('open');
      var a=li.querySelector(':scope > a');
      if(a){a.setAttribute('aria-expanded','false');a.focus();}
    });
  });
  var y=document.getElementById('year'); if(y){y.textContent=new Date().getFullYear();}
})();
