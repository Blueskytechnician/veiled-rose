(function () {
  var url = 'https://blueskytechnician.github.io/veiled-rose/';
  var status = document.getElementById('share-status');
  function say(msg) { if (status) status.textContent = msg; }
  function copyLink() {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () { say('Link copied — send it to friends and family.'); }, function () { say('Copy this link: ' + url); });
    } else { say('Copy this link: ' + url); }
  }
  var shareBtn = document.getElementById('share-native');
  if (shareBtn) shareBtn.addEventListener('click', function () {
    if (navigator.share) {
      navigator.share({ title: 'Gill & Thorn', text: 'Visit Gill & Thorn — handcrafted crochet gifts:', url: url }).catch(function () {});
    } else { copyLink(); }
  });
  var copyBtn = document.getElementById('share-copy');
  if (copyBtn) copyBtn.addEventListener('click', copyLink);
})();
