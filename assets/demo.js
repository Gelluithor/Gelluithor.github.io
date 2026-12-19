// Demo videos: play while visible, unless the visitor prefers less motion. The controls always allow pausing.
(function () {
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      var v = e.target;
      if (e.isIntersecting) {
        if (!v.dataset.stopped) v.play().catch(function () {});
      } else if (!v.paused) { v.dataset.auto = '1'; v.pause(); }
    });
  }, { threshold: 0.25 });
  document.querySelectorAll('.monitor video').forEach(function (v) {
    v.addEventListener('pause', function () {
      if (v.dataset.auto) delete v.dataset.auto; else v.dataset.stopped = '1';
    });
    v.addEventListener('play', function () { delete v.dataset.stopped; });
    io.observe(v);
  });
})();
