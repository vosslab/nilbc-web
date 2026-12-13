const mascot = document.querySelector("[data-matchstick-motion]");
if (mascot) {
  const image = mascot.querySelector("img");
  const button = mascot.querySelector("button");
  const portrait = image.src;
  const playLabel = button.textContent;
  const motion = matchMedia("(prefers-reduced-motion: no-preference)");
  let playing = false;

  function setPlaying(enabled) {
    playing = enabled;
    image.src = playing ? image.dataset.animation : portrait;
    button.textContent = playing ? button.dataset.stopLabel : playLabel;
  }

  setPlaying(motion.matches && mascot.hasAttribute("data-autoplay"));
  button.hidden = false;
  button.addEventListener("click", () => setPlaying(!playing));
  motion.addEventListener("change", () => {
    if (!motion.matches) setPlaying(false);
  });
}
