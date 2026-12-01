// Mobile nav toggle + footer year. That's it.
(function(){
  var t=document.querySelector('.nav-toggle'),n=document.getElementById('main-nav');
  if(t&&n){t.addEventListener('click',function(){var o=n.classList.toggle('open');t.setAttribute('aria-expanded',o?'true':'false');});}
  var y=document.getElementById('year'); if(y){y.textContent=new Date().getFullYear();}
})();
