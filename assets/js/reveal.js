// Fade sections and cards in as they scroll into view.
(function () {
  var selector = '.home-section, .stat, .project-card, .writing-card, .tool-group, .blog-card, .value-card, .about-fact-chip, .about-section, .about-contact';
  var items = document.querySelectorAll(selector);
  if (!('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('in-view'); });
    return;
  }
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('in-view');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: '0px 0px -40px 0px' });
  items.forEach(function (el) {
    el.classList.add('reveal');
    observer.observe(el);
  });
})();
