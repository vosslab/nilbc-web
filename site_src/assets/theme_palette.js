const paletteForm = document.querySelector('[data-md-component="palette"]');
const paletteButton = document.querySelector(".site-palette-toggle");

if (paletteForm && paletteButton instanceof HTMLButtonElement) {
  const systemDark = matchMedia("(prefers-color-scheme: dark)");

  paletteButton.addEventListener("click", () => {
    const switchToDark = document.body.dataset.mdColorScheme !== "slate";
    // Select Material's system-following palette when the requested scheme matches the device.
    const media =
      switchToDark === systemDark.matches
        ? "(prefers-color-scheme)"
        : `(prefers-color-scheme: ${switchToDark ? "dark" : "light"})`;
    const choice = paletteForm.querySelector(`[data-md-color-media="${media}"]`);
    if (choice instanceof HTMLInputElement) choice.click();
  });

  paletteButton.hidden = false;
}
