(() => {
  "use strict";

  const items = document.querySelectorAll(".show-sequence__item");
  for (const item of items) {
    const reset = () => item.removeAttribute("data-tooltip-dismissed");
    item.addEventListener("pointerenter", reset);
    item.addEventListener("focusin", reset);
  }

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    for (const item of items) {
      if (item.matches(":hover, :focus-within")) {
        item.setAttribute("data-tooltip-dismissed", "");
      }
    }
  });
})();
