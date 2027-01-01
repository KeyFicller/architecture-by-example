// Embedded at build time so each page also works on its own under file://.
const translate = (() => {
  const messages = /*TRANSLATIONS*/ {};
  const key = 'architecture-by-example.locale';
  const supported = ['en', ...Object.keys(messages)];
  const picker = document.querySelector('#locale');
  const query = new URLSearchParams(location.search);
  function match(tag) {
    if (!tag) return;
    return supported.find(id => id === tag) ||
      supported.find(id => id.split('-')[0] === tag.split('-')[0].toLowerCase());
  }
  let saved;
  try { saved = localStorage.getItem(key); } catch {}
  let locale = match(query.get('lang')) || match(saved) || match(navigator.language) || 'en';
  function translate(english, ...values) {
    const text = messages[locale]?.[english] ?? english;
    return text.replace(/\{(\d+)\}/g, (_, i) => values[i]);
  }

  // Capture English once, before any translation. Mark only static, trusted
  // markup here. The diagram renders its changing values via translate().
  const items = Array.from(document.querySelectorAll('[data-i18n]'), element => {
    const attrs = element.dataset.i18n;
    const fields = attrs ? attrs.split(' ') : ['innerHTML'];
    return fields.map(field => {
      const source = field === 'innerHTML' ? element.innerHTML : element.getAttribute(field);
      return () => {
        if (field === 'innerHTML') element.innerHTML = translate(source);
        else element.setAttribute(field, translate(source));
      };
    });
  }).flat();
  function update() {
    document.documentElement.lang = locale;
    picker.setAttribute('aria-label', translate('Reading language'));
    for (const button of picker.children) {
      button.setAttribute('aria-pressed', String(button.lang === locale));
    }
    items.forEach(apply => apply());
    // Local files can have separate storage. Pass the language across chapters.
    for (const link of document.querySelectorAll('a.brand, a.chapter, footer a[href*="index.html"], #references a[href^="../"]')) {
      const path = link.getAttribute('href').split(/[?#]/)[0];
      const url = new URL(link.href);
      url.searchParams.set('lang', locale);
      link.setAttribute('href', path + url.search + url.hash);
    }
  }
  picker.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button || button.lang === locale) return;
    const anchor = Array.from(document.querySelectorAll('main > section')).reverse()
      .find(section => section.getBoundingClientRect().top <= 110);
    const before = anchor?.getBoundingClientRect().top;
    locale = button.lang;
    try { localStorage.setItem(key, locale); } catch {}
    // Some browsers disallow replacing a local file's query string.
    const url = new URL(location.href);
    url.searchParams.set('lang', locale);
    try { history.replaceState(history.state, '', url); } catch {}
    update();
    document.dispatchEvent(new Event('localechange'));
    if (anchor) window.scrollBy(0, anchor.getBoundingClientRect().top - before);
  });
  update();
  return translate;
})();
