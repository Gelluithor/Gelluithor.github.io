// Copy buttons: copy the command block without its "$ " prompts; select the text when the clipboard is refused.
document.querySelectorAll('[data-copy]').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var pre = document.getElementById(btn.dataset.copy);
    var text = Array.from(pre.childNodes).filter(function (n) {
      return !(n.nodeType === 1 && n.classList.contains('p'));
    }).map(function (n) { return n.textContent; }).join('');
    var done = function () { btn.textContent = 'Copied'; setTimeout(function () { btn.textContent = 'Copy'; }, 1600); };
    var select = function () {
      var r = document.createRange(); r.selectNodeContents(pre);
      var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
      btn.textContent = 'Selected';
    };
    try { navigator.clipboard.writeText(text).then(done, select); } catch (e) { select(); }
  });
});
