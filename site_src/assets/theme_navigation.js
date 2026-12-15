const drawerToggle = document.querySelector("#__drawer");
const drawerLabel = document.querySelector(".site-drawer-fallback-trigger");
const sidebar = document.querySelector(".md-sidebar--primary");

if (drawerToggle && drawerLabel && sidebar) {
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

  const drawer = document.createElement("dialog");
  drawer.id = "site-navigation";
  drawer.className = "site-navigation";
  drawer.setAttribute("aria-label", "Site navigation");
  drawer.setAttribute("closedby", "any");
  sidebar.before(drawer);
  drawer.append(sidebar);
  sidebar.querySelector(".site-drawer-fallback-close")?.remove();

  const trigger = addButton(drawerLabel, "site-drawer-trigger", () => drawer.showModal());
  trigger.setAttribute("aria-label", "Open navigation");
  trigger.setAttribute("aria-haspopup", "dialog");
  trigger.setAttribute("aria-controls", drawer.id);
  trigger.setAttribute("aria-expanded", "false");
  trigger.addEventListener("click", () => trigger.setAttribute("aria-expanded", "true"));
  drawerLabel.remove();

  const close = document.createElement("button");
  close.type = "button";
  close.className = "site-drawer-close";
  close.setAttribute("aria-label", "Close navigation");
  close.setAttribute("autofocus", "");
  close.textContent = "\u00d7";
  close.addEventListener("click", () => drawer.close());
  sidebar.prepend(close);

  if (!("closedBy" in HTMLDialogElement.prototype)) {
    const isOutsideDrawer = (event) => {
      const bounds = drawer.getBoundingClientRect();
      return (
        event.clientX < bounds.left ||
        event.clientX > bounds.right ||
        event.clientY < bounds.top ||
        event.clientY > bounds.bottom
      );
    };
    let pressedOutside = false;
    drawer.addEventListener("pointerdown", (event) => {
      pressedOutside = isOutsideDrawer(event);
    });
    drawer.addEventListener("pointerup", (event) => {
      if (pressedOutside && isOutsideDrawer(event)) drawer.close();
      pressedOutside = false;
    });
  }
  drawer.addEventListener("close", () => {
    trigger.setAttribute("aria-expanded", "false");
    trigger.focus({ preventScroll: true });
  });
}
