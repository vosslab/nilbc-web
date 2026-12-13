const turntable = document.querySelector(".matchstick-turntable");
if (turntable) {
  const image = turntable.querySelector("img");
  const button = turntable.querySelector("button");
  const portrait = image.src;
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  let rotating = false;

  function setRotation(enabled) {
    rotating = enabled;
    image.src = rotating ? image.dataset.turntable : portrait;
    button.textContent = rotating ? "Stop rotation" : "Rotate Matchstick";
  }

  setRotation(false);
  button.hidden = false;
  button.addEventListener("click", () => setRotation(!rotating));
  motion.addEventListener("change", () => {
    if (motion.matches) setRotation(false);
  });
}
