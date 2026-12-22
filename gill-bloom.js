(function () {
var s = document.querySelector('.gill-rose');
if (!s) return;
var buttons = s.querySelectorAll('[data-bloom-trigger]');
var status = s.querySelector('.gill-rose-status');
var reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
var busy = false;
function setState(v) {
s.setAttribute('data-bloom-state', v);
buttons.forEach(function (b) { b.setAttribute('aria-pressed', v === 'full' ? 'true' : 'false'); });
if (status) status.textContent = v === 'full' ? 'Gill-Rose \u2014 Full Developed Stage. Click either image to replay the blooming animation.' : 'Gill-Rose \u2014 Young Stage. Click either image to watch it bloom.';
}
function bloom() {
if (busy) return;
if (reduced.matches) { setState('full'); return; }
busy = true;
s.classList.remove('is-blooming');
void s.offsetWidth;
s.classList.add('is-blooming');
if (status) status.textContent = 'Gill-Rose is blooming from young stage to full developed stage.';
window.setTimeout(function () { s.classList.remove('is-blooming'); setState('full'); busy = false; }, 4000);
}
function trigger() {
if (busy) return;
if (s.getAttribute('data-bloom-state') === 'full') {
setState('young');
if (reduced.matches) { window.setTimeout(function () { setState('full'); }, 50); return; }
window.setTimeout(bloom, 650);
} else { bloom(); }
}
buttons.forEach(function (b) { b.addEventListener('click', trigger); });
setState('young');
})();
