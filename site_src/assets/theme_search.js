const searchTrigger = document.querySelector('.md-header__button[for="__search"]');
const searchToggle = document.querySelector("#__search");
const searchInput = document.querySelector('[data-md-component="search-query"]');
const search = document.querySelector('[data-md-component="search"]');

if (searchTrigger && searchToggle && searchInput && search) {
  const compactSearch = matchMedia("(width < 60em)");
  const results = search.querySelector(".md-search__output");
  const button = document.createElement("button");
  search.id = "site-search";
  button.type = "button";
  button.className = `${searchTrigger.className} site-search-trigger`;
  button.setAttribute("aria-label", "Open site search");
  button.setAttribute("aria-haspopup", "dialog");
  button.setAttribute("aria-controls", search.id);
  button.append(...searchTrigger.childNodes);
  searchTrigger.replaceWith(button);

  function syncSearch() {
    button.setAttribute("aria-expanded", String(searchToggle.checked));
    searchInput.tabIndex = compactSearch.matches ? -1 : 0;
    results.inert = !searchToggle.checked;
  }

  let searchOpener;
  button.addEventListener("click", () => {
    searchOpener = button;
    searchToggle.click();
    if (searchToggle.checked) searchInput.focus();
  });
  searchInput.addEventListener("focus", (event) => {
    if (!compactSearch.matches) return;
    const previous = event.relatedTarget;
    if (!searchOpener && previous instanceof HTMLElement && !search.contains(previous)) {
      searchOpener = previous;
    }
    if (!searchToggle.checked) searchToggle.click();
  });
  searchToggle.addEventListener("change", () => {
    syncSearch();
    if (!searchToggle.checked && searchOpener) {
      const opener = searchOpener;
      searchOpener = null;
      opener.focus({ preventScroll: true });
    }
  });
  compactSearch.addEventListener("change", syncSearch);
  syncSearch();
}
