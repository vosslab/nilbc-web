const libraryMap = document.querySelector(".library-map");
const libraryTooltip = libraryMap?.querySelector(".library-map__tooltip");

if (libraryTooltip) {
  const edgeGap = 8;
  let activeMarker = null;
  let dismissTimer;

  function dismissTooltip() {
    clearTimeout(dismissTimer);
    libraryTooltip.hidden = true;
    activeMarker = null;
  }

  function placeTooltip() {
    if (!activeMarker) return;
    const dot = activeMarker.querySelector(".library-map__marker-pin").getBoundingClientRect();
    const { clientWidth, clientHeight } = document.documentElement;
    if (dot.bottom < 0 || dot.top > clientHeight) {
      dismissTooltip();
      return;
    }
    const width = libraryTooltip.offsetWidth;
    const height = libraryTooltip.offsetHeight;
    const center = (dot.left + dot.right) / 2;
    const left = Math.max(edgeGap, Math.min(center - width / 2, clientWidth - width - edgeGap));
    const above = dot.top - height - edgeGap >= edgeGap;
    const top = above
      ? dot.top - height - edgeGap
      : Math.min(dot.bottom + edgeGap, clientHeight - height - edgeGap);
    libraryTooltip.style.left = `${left}px`;
    libraryTooltip.style.top = `${top}px`;
    libraryTooltip.style.setProperty("--map-tooltip-pointer", `${center - left}px`);
    libraryTooltip.dataset.side = above ? "above" : "below";
  }

  function showTooltip(marker) {
    clearTimeout(dismissTimer);
    activeMarker = marker;
    libraryTooltip.textContent = marker.getAttribute("aria-label");
    libraryTooltip.hidden = false;
    placeTooltip();
  }

  function scheduleDismiss(marker) {
    if (!marker || marker !== activeMarker) return;
    clearTimeout(dismissTimer);
    dismissTimer = setTimeout(() => {
      if (!marker.matches(":hover, :focus-visible") && !libraryTooltip.matches(":hover")) {
        dismissTooltip();
      }
    }, 150);
  }

  for (const marker of libraryMap.querySelectorAll(".library-map__marker")) {
    // The SVG title supplies a native hover hint when scripting is unavailable.
    marker.querySelector("title")?.remove();
    marker.addEventListener("pointerenter", (event) => {
      if (event.pointerType !== "touch") showTooltip(marker);
    });
    marker.addEventListener("pointerleave", () => scheduleDismiss(marker));
    marker.addEventListener("focus", () => {
      if (marker.matches(":focus-visible")) showTooltip(marker);
    });
    marker.addEventListener("blur", () => scheduleDismiss(marker));
  }

  libraryTooltip.addEventListener("pointerenter", () => clearTimeout(dismissTimer));
  libraryTooltip.addEventListener("pointerleave", () => scheduleDismiss(activeMarker));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && activeMarker) dismissTooltip();
  });
  window.addEventListener("resize", placeTooltip);
  window.addEventListener("scroll", placeTooltip, { passive: true });
}
