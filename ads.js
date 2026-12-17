/* Google AdSense. Paste your publisher code (starts with ca-pub-) below.
   Each ad space shows only once it has an ad unit id (data-slot) from AdSense.
   Add ?adpreview=1 to any page address to see where the ad spaces are. */
(function(){
  var CLIENT = 'ca-pub-4337456219935119';
  var slots = document.querySelectorAll('.gad');
  if (/[?&]adpreview=1/.test(location.search)) {
    slots.forEach(function(s){ s.classList.add('show','pv'); s.innerHTML='<span>Ad space</span>'; });
    return;
  }
  if (!CLIENT) return;
  if (!document.querySelector('script[src*="adsbygoogle.js"]')) {
    var sc = document.createElement('script');
    sc.async = true; sc.crossOrigin = 'anonymous';
    sc.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + CLIENT;
    document.head.appendChild(sc);
  }
  slots.forEach(function(s){
    if (!s.dataset.slot) return;
    s.classList.add('show');
    var ins = document.createElement('ins');
    ins.className = 'adsbygoogle'; ins.style.display = 'block';
    ins.setAttribute('data-ad-client', CLIENT);
    ins.setAttribute('data-ad-slot', s.dataset.slot);
    ins.setAttribute('data-ad-format', 'auto');
    ins.setAttribute('data-full-width-responsive', 'true');
    s.appendChild(ins);
    (window.adsbygoogle = window.adsbygoogle || []).push({});
  });
})();
