/* github.io serves the same repo but the CSP blocks assets from pages.dev, so the
   old host renders unstyled. Send it to the real domain, same path, and let the
   canonical do the rest. On pages.dev this does nothing. */
(function () {
  if (!/(^|\.)github\.io$/.test(location.hostname)) return;
  location.replace('https://kouponat.pages.dev' + location.pathname + location.search + location.hash);
})();
