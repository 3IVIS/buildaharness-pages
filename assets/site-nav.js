(function(){
  function setup(toggleId,navId){
    var toggle=document.getElementById(toggleId);
    var nav=document.getElementById(navId);
    if(!toggle||!nav)return;
    function close(){nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');}
    toggle.addEventListener('click',function(e){
      e.stopPropagation();
      var open=nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded',open?'true':'false');
    });
    nav.addEventListener('click',function(e){
      if(e.target.tagName==='A')close();
    });
    document.addEventListener('click',function(e){
      if(!nav.contains(e.target)&&!toggle.contains(e.target))close();
    });
    document.addEventListener('keydown',function(e){
      if(e.key==='Escape')close();
    });
  }
  setup('fullNavToggle','fullNavMenu');
})();

// A copy button on every code card.
(function(){
  if(!navigator.clipboard) return;
  document.querySelectorAll('.code-card').forEach(function(card){
    var bar=card.querySelector('.code-bar'), pre=card.querySelector('pre');
    if(!bar||!pre||bar.querySelector('button')) return;
    var b=document.createElement('button');
    b.type='button'; b.textContent='Copy';
    b.style.cssText='float:right;font:inherit;background:none;border:1px solid currentColor;border-radius:4px;color:inherit;cursor:pointer;padding:0 8px;';
    b.addEventListener('click',function(){
      navigator.clipboard.writeText(pre.textContent).then(function(){
        b.textContent='Copied';
        setTimeout(function(){ b.textContent='Copy'; },1600);
      }).catch(function(){});
    });
    bar.appendChild(b);
  });
})();
