(() => {
  "use strict";

  const tooltipItem = "[data-show-tooltip]";
  document.addEventListener(
    "pointerenter",
    (event) => {
      if (event.target instanceof Element && event.target.matches(tooltipItem)) {
        event.target.removeAttribute("data-tooltip-dismissed");
      }
    },
    true,
  );
  document.addEventListener("focusin", (event) => {
    if (event.target instanceof Element) {
      event.target.closest(tooltipItem)?.removeAttribute("data-tooltip-dismissed");
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    for (const item of document.querySelectorAll(`${tooltipItem}:is(:hover, :focus-within)`)) {
      item.setAttribute("data-tooltip-dismissed", "");
    }
  });
})();
