const drawerToggle = document.querySelector("#__drawer");
const drawerLabel = document.querySelector('.md-header__button[for="__drawer"]');
const sidebar = document.querySelector(".md-sidebar--primary");

if (drawerToggle && drawerLabel && sidebar) {
  const compactNavigation = matchMedia("(width < 76.25em)");
  const outside = document.querySelectorAll(
    ".md-header, .audience-nav, .md-content, .md-sidebar--secondary, .md-footer, .md-top, [data-md-component=skip]",
  );
  for (const item of sidebar.querySelectorAll(".md-nav__item--nested")) {
    const toggle = item.querySelector(":scope > .md-nav__toggle[id^='__nav_']");
    if (!toggle) continue;

    const nav = item.querySelector(":scope > .md-nav");
    const label = item.querySelector(":scope > .md-nav__link label, :scope > label.md-nav__link");
    const title = nav?.querySelector(":scope > label.md-nav__title");
    if (!label || !title) continue;

    const sectionName = title.textContent.trim();
    const forward = addButton(label, "site-nav-section", () => toggle.click());
    nav.id = `site-nav-${toggle.id}`;
    nav.removeAttribute("aria-labelledby");
    nav.removeAttribute("aria-expanded");
    nav.setAttribute("aria-label", sectionName);
    forward.setAttribute("aria-label", `${sectionName} pages`);
    forward.setAttribute("aria-controls", nav.id);
    const syncGroup = () => forward.setAttribute("aria-expanded", String(toggle.checked));
    toggle.addEventListener("change", syncGroup);
    syncGroup();
    label.remove();
  }
  for (const link of sidebar.querySelectorAll("a.md-nav__link--active")) {
    link.setAttribute("aria-current", "page");
  }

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
