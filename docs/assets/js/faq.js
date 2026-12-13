(function () {
  'use strict';

  // Filters and jump links for the FAQ page (docs/faq.md, data in _data/faq.yml).
  //   - Area chips, the reader select and the search box combine with AND.
  //   - The "Jump to a question" index shows only questions that match.
  //   - #question-id in the URL opens that answer; ?area=pqc,formats preselects areas.

  var items    = Array.prototype.slice.call(document.querySelectorAll('.faq-item'));
  var groups   = Array.prototype.slice.call(document.querySelectorAll('.faq-group'));
  var idxGroups= Array.prototype.slice.call(document.querySelectorAll('.faq-index-group'));
  var chips    = Array.prototype.slice.call(document.querySelectorAll('.chip[data-facet="area"]'));
  var q        = document.getElementById('q');
  var reader   = document.getElementById('reader');
  var clearBtn = document.getElementById('clear');
  var toggle   = document.getElementById('toggle-all');
  var count    = document.getElementById('count');
  var empty    = document.getElementById('empty');

  var areas = [];
  var autoOpened = [];

  function matches(el) {
    if (areas.length && areas.indexOf(el.dataset.area) === -1) return false;
    var who = el.dataset.who;
    if (reader.value && who && who.split(' ').indexOf(reader.value) === -1) return false;
    var terms = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    for (var i = 0; i < terms.length; i++) {
      if (el.dataset.search.indexOf(terms[i]) === -1) return false;
    }
    return true;
  }

  function isFiltered() {
    return areas.length || reader.value || q.value.trim();
  }

  function render() {
    var visible = 0;
    var shown = {};
    items.forEach(function (el) {
      var on = matches(el);
      el.hidden = !on;
      if (on) { visible++; shown[el.id] = true; }
    });

    groups.forEach(function (g) {
      g.hidden = !g.querySelector('.faq-item:not([hidden])');
    });

    idxGroups.forEach(function (g) {
      var any = false;
      g.querySelectorAll('li[data-id]').forEach(function (li) {
        var on = !!shown[li.dataset.id];
        li.hidden = !on;
        if (on) any = true;
      });
      g.hidden = !any;
    });

    // With a search term and only a few hits, open them so the answer is in view.
    autoOpened.forEach(function (el) { el.open = false; });
    autoOpened = [];
    var term = q.value.trim();
    if (term.length >= 3 && visible > 0 && visible <= 3) {
      items.forEach(function (el) {
        if (!el.hidden && !el.open) { el.open = true; autoOpened.push(el); }
      });
    }

    count.textContent = isFiltered()
      ? visible + ' of ' + items.length + ' questions shown'
      : items.length + ' questions';
    empty.hidden = visible !== 0;
    clearBtn.hidden = !isFiltered();
    syncToggle();
  }

  function setArea(value, on) {
    var at = areas.indexOf(value);
    if (on && at === -1) areas.push(value);
    if (!on && at !== -1) areas.splice(at, 1);
    chips.forEach(function (c) {
      if (c.dataset.value === value) {
        c.classList.toggle('is-on', on);
        c.setAttribute('aria-pressed', on ? 'true' : 'false');
      }
    });
  }

  function clearAll() {
    areas.slice().forEach(function (a) { setArea(a, false); });
    q.value = '';
    reader.value = '';
  }

  function syncToggle() {
    var vis = items.filter(function (el) { return !el.hidden; });
    var allOpen = vis.length && vis.every(function (el) { return el.open; });
    toggle.textContent = allOpen ? 'Collapse all' : 'Expand all';
  }

  // Open the question named in the URL fragment, clearing filters if they hide it.
  function openFromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    var el = document.getElementById(id);
    if (!el || !el.classList.contains('faq-item')) return;
    if (el.hidden) { clearAll(); render(); }
    el.open = true;
    autoOpened = autoOpened.filter(function (x) { return x !== el; });
    el.scrollIntoView({ block: 'start' });
    el.classList.remove('is-target');
    void el.offsetWidth; // restart the highlight animation
    el.classList.add('is-target');
    syncToggle();
  }

  chips.forEach(function (chip) {
    chip.setAttribute('aria-pressed', 'false');
    chip.addEventListener('click', function () {
      setArea(chip.dataset.value, areas.indexOf(chip.dataset.value) === -1);
      render();
    });
  });

  clearBtn.addEventListener('click', function () { clearAll(); render(); q.focus(); });
  q.addEventListener('input', render);
  reader.addEventListener('change', render);

  toggle.addEventListener('click', function () {
    var vis = items.filter(function (el) { return !el.hidden; });
    var open = !vis.every(function (el) { return el.open; });
    vis.forEach(function (el) { el.open = open; });
    autoOpened = [];
    syncToggle();
  });

  items.forEach(function (el) {
    el.addEventListener('toggle', function () {
      autoOpened = autoOpened.filter(function (x) { return x !== el; });
      syncToggle();
    });
  });

  // Clicking the link of the question already in the URL fires no hashchange.
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (a && a.getAttribute('href') === location.hash) { e.preventDefault(); openFromHash(); }
  });
  window.addEventListener('hashchange', openFromHash);

  // "/" focuses the search box, as on many documentation sites.
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== q &&
        !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) {
      e.preventDefault();
      q.focus();
    }
  });

  var params = new URLSearchParams(location.search);
  (params.get('area') || '').split(',').forEach(function (a) {
    if (chips.some(function (c) { return c.dataset.value === a; })) setArea(a, true);
  });
  if (params.get('q')) q.value = params.get('q');

  render();
  openFromHash();
})();
