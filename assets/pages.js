(function(){
'use strict';

/* ---------- 1 · mobilus meniu ---------- */
var btn = document.getElementById('navmenu');
var panel = document.getElementById('navpanel');
var nav = document.getElementById('nav');

if (btn && panel && nav){
  var open = false;
  function setMenu(state){
    open = state;
    panel.hidden = !state;
    btn.setAttribute('aria-expanded', state ? 'true' : 'false');
    nav.classList.toggle('menu-open', state);
  }
  btn.addEventListener('click', function(){ setMenu(!open); });
  panel.addEventListener('click', function(e){
    if (e.target.closest('a')) setMenu(false);
  });
  document.addEventListener('keydown', function(e){
    if (e.key === 'Escape' && open){ setMenu(false); btn.focus(); }
  });
  addEventListener('resize', function(){
    if (open && innerWidth > 640) setMenu(false);
  }, { passive: true });
}

/* ---------- 2 · technikų indeksas: eilutė keičia nuotrauką ---------- */
var tix = document.getElementById('tix');
var plate = document.getElementById('tixplate');

if (tix && plate && matchMedia('(min-width:1024px) and (hover:hover) and (pointer:fine)').matches){
  var imgs = plate.querySelectorAll('.tix-img');
  var first = imgs.length ? imgs[0].getAttribute('data-slug') : null;
  function show(slug){
    for (var i = 0; i < imgs.length; i++){
      imgs[i].classList.toggle('on', imgs[i].getAttribute('data-slug') === slug);
    }
  }
  var links = tix.querySelectorAll('a[data-slug]');
  for (var i = 0; i < links.length; i++){
    (function(a){
      var slug = a.getAttribute('data-slug');
      a.addEventListener('pointerenter', function(){ show(slug); });
      a.addEventListener('focus', function(){ show(slug); });
    })(links[i]);
  }
  tix.addEventListener('pointerleave', function(){ if (first) show(first); });
}

})();
