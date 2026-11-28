const drawerToggle = document.querySelector("#__drawer");
const drawerLabel = document.querySelector('.md-header__button[for="__drawer"]');
const sidebar = document.querySelector(".md-sidebar--primary");

if (drawerToggle && drawerLabel && sidebar) {
  const compactNavigation = matchMedia("(width < 76.25em)");
  const outside = document.querySelectorAll(
    ".md-header, .audience-nav, .md-content, .md-sidebar--secondary, .md-footer, [data-md-component=skip]",
  );
  const rootTitle = sidebar.querySelector(".md-nav--primary > .md-nav__title");
  const items = [...sidebar.querySelectorAll(".md-nav--primary > .md-nav__list > li")];
  const groups = items.flatMap((item) => {
    const toggle = item.querySelector(":scope > .md-nav__toggle[id^='__nav_']");
    if (!toggle) return [];

    const nav = item.querySelector(":scope > .md-nav");
    const label = item.querySelector(":scope > label.md-nav__link");
    const backLabel = nav.querySelector(":scope > label.md-nav__title");
    const forward = addButton(label, "site-nav-section", () => toggle.click());
    const back = addButton(backLabel, "site-nav-section", () => toggle.click());
    nav.id = `site-nav-${toggle.id}`;
    nav.removeAttribute("aria-expanded");
    forward.setAttribute("aria-controls", nav.id);
    back.setAttribute("aria-label", `${backLabel.textContent.trim()}, back to main navigation`);
    toggle.addEventListener("change", () => {
      syncGroups();
      if (compactNavigation.matches) {
        (toggle.checked ? back : forward).focus({ preventScroll: true });
      }
    });
    return [{ item, toggle, forward }];
  });

  function addButton(label, className, onClick) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `${label.className} ${className}`;
    button.append(...[...label.childNodes].map((node) => node.cloneNode(true)));
    button.addEventListener("click", onClick);
    label.before(button);
    return button;
  }

  const trigger = addButton(drawerLabel, "site-drawer-trigger", () => drawerToggle.click());
  trigger.setAttribute("aria-label", "Open navigation");
  trigger.setAttribute("aria-haspopup", "dialog");
  sidebar.id = "site-navigation";
  trigger.setAttribute("aria-controls", sidebar.id);
  drawerLabel.remove();

  const close = document.createElement("button");
  close.type = "button";
  close.className = "site-drawer-close";
  close.setAttribute("aria-label", "Close navigation");
  close.textContent = "\u00d7";
  close.addEventListener("click", () => drawerToggle.click());
  sidebar.prepend(close);

  function syncGroups() {
    const active = compactNavigation.matches ? groups.find((group) => group.toggle.checked) : null;
    rootTitle.inert = Boolean(active);
    for (const item of items) item.inert = Boolean(active && item !== active.item);
    for (const group of groups) {
      group.forward.inert = active === group;
      group.forward.setAttribute("aria-expanded", String(group.toggle.checked));
    }
  }

  function syncDrawer() {
    const wasOpen = trigger.getAttribute("aria-expanded") === "true";
    const open = compactNavigation.matches && drawerToggle.checked;
    trigger.setAttribute("aria-expanded", String(open));
    sidebar.inert = compactNavigation.matches && !open;
    for (const element of outside) element.inert = open;
    if (open) {
      sidebar.setAttribute("role", "dialog");
      sidebar.setAttribute("aria-label", "Site navigation");
      sidebar.setAttribute("aria-modal", "true");
      if (!wasOpen) close.focus({ preventScroll: true });
    } else {
      sidebar.removeAttribute("role");
      sidebar.removeAttribute("aria-label");
      sidebar.removeAttribute("aria-modal");
      if (wasOpen && compactNavigation.matches) trigger.focus({ preventScroll: true });
    }
    syncGroups();
  }

  sidebar.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && compactNavigation.matches && drawerToggle.checked) {
      event.preventDefault();
      drawerToggle.click();
    }
  });
  drawerToggle.addEventListener("change", syncDrawer);
  compactNavigation.addEventListener("change", () => {
    if (!compactNavigation.matches && drawerToggle.checked) drawerToggle.click();
    syncDrawer();
  });
  syncDrawer();
}
