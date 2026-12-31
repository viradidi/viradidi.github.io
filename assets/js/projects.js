// Filter and search the project catalogue by discipline, technology, or text.
(function () {
  var cards = Array.prototype.slice.call(document.querySelectorAll('.project-card'));
  var search = document.getElementById('project-search');
  var count = document.getElementById('catalog-count');
  var empty = document.getElementById('no-results');
  var state = { cat: 'all', tech: 'all', text: '' };

  function apply() {
    var shown = 0;
    cards.forEach(function (card) {
      var cats = (card.getAttribute('data-cats') || '').split(' ');
      var techs = (card.getAttribute('data-tech') || '').split('|');
      var text = (card.getAttribute('data-search') || '').toLowerCase();
      var ok = (state.cat === 'all' || cats.indexOf(state.cat) !== -1) &&
               (state.tech === 'all' || techs.indexOf(state.tech) !== -1) &&
               (state.text === '' || text.indexOf(state.text) !== -1);
      card.hidden = !ok;
      if (ok) shown++;
    });
    if (count) count.textContent = 'Showing ' + shown + ' of ' + cards.length + ' projects';
    if (empty) empty.hidden = shown !== 0;
  }

  document.querySelectorAll('.filter-tag').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var group = btn.getAttribute('data-group');
      var value = btn.getAttribute('data-filter');
      document.querySelectorAll('.filter-tag[data-group="' + group + '"]').forEach(function (b) {
        b.classList.toggle('active', b === btn);
        b.setAttribute('aria-pressed', String(b === btn));
      });
      state[group === 'cat' ? 'cat' : 'tech'] = value;
      apply();
    });
  });

  if (search) {
    search.addEventListener('input', function () {
      state.text = search.value.trim().toLowerCase();
      apply();
    });
  }
  apply();
})();
