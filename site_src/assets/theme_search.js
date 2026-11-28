const searchTrigger = document.querySelector('.md-header__button[for="__search"]');
const searchToggle = document.querySelector("#__search");
const searchInput = document.querySelector('[data-md-component="search-query"]');

if (searchTrigger && searchToggle && searchInput) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = `${searchTrigger.className} site-search-trigger`;
  button.setAttribute("aria-label", "Open site search");
  button.setAttribute("aria-haspopup", "dialog");
  button.append(...searchTrigger.childNodes);
  searchTrigger.replaceWith(button);

  let openedFromButton = false;
  button.addEventListener("click", () => {
    openedFromButton = !searchToggle.checked;
    searchToggle.click();
    if (searchToggle.checked) searchInput.focus();
  });
  searchToggle.addEventListener("change", () => {
    if (!searchToggle.checked && openedFromButton) {
      openedFromButton = false;
      button.focus();
    }
  });
}
