(function () {
  var VISIBLE = {
    'medi-payment-reminder': 'web-app',
    'ssems': 'platform',
    'visitsafe': 'platform',
    'actionverse': 'booking',
    'portfolio-v1': 'portfolio'
  };
  var FILTER = { 'All': 'all', 'Web app': 'web-app', 'Platform': 'platform', 'Booking': 'booking', 'Portfolio': 'portfolio' };

  function tidy() {
    document.querySelectorAll('.fc-item span, .fc-item p').forEach(function (el) {
      if (el.children.length === 0 && el.textContent.trim() === '[Real result – only if measured]') {
        el.textContent = '[Full case study available]';
      }
    });
    document.querySelectorAll('.fc-item[data-slug^="more-"]').forEach(function (el) {
      el.style.setProperty('display', 'none', 'important');
    });
    document.querySelectorAll('.soon-veil, .soon-center').forEach(function (el) {
      el.style.setProperty('display', 'none', 'important');
    });
    var section = document.querySelector('section[aria-label="Filter projects"]');
    if (!section) return;
    section.querySelectorAll('button').forEach(function (b) {
      if (b.textContent.trim() === 'Concept') b.style.setProperty('display', 'none', 'important');
    });
    var count = section.querySelector('p[aria-live]');
    if (!count) return;
    var active = section.querySelector('button[aria-pressed="true"]');
    var key = active ? FILTER[active.textContent.trim()] : 'all';
    if (!key) key = 'all';
    var n = 0;
    Object.keys(VISIBLE).forEach(function (slug) {
      if (key === 'all' || VISIBLE[slug] === key) n++;
    });
    var label = n + (n === 1 ? ' project' : ' projects');
    if (count.textContent !== label) count.textContent = label;
  }

  var scheduled = false;
  function schedule() {
    if (scheduled) return;
    scheduled = true;
    setTimeout(function () { scheduled = false; tidy(); }, 30);
  }

  function start() {
    tidy();
    var section = document.querySelector('section[aria-label="Filter projects"]');
    if (section) {
      new MutationObserver(schedule).observe(section, {
        childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['hidden', 'aria-pressed']
      });
    }
    document.addEventListener('click', schedule, true);
  }

  // Wait until React hydration has finished before changing DOM text.
  function boot() { setTimeout(start, 700); }
  if (document.readyState === 'complete') boot();
  else window.addEventListener('load', boot);
})();
