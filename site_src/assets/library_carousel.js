// This compact preview is deliberately separate from the complete, semantic directory below.
(() => {
  const carousel = document.querySelector(".library-carousel");
  const records = Array.from(document.querySelectorAll("#library-cards > article"));
  if (!carousel || records.length < 2) return;

  const scene = carousel.querySelector(".library-carousel__scene");
  const ring = carousel.querySelector(".library-carousel__ring");
  const openRecord = carousel.querySelector(".library-carousel__open");
  const status = carousel.querySelector("output");
  const faceCount = Math.min(3, records.length);
  const wrap = (index) => ((index % records.length) + records.length) % records.length;
  const faces = Array.from({ length: faceCount }, () => {
    const face = document.createElement("div");
    face.className = "library-carousel__face library-directory__card";
    for (const [tag, field] of [
      ["small", "index"],
      ["strong", "name"],
      ["span", "town"],
      ["span", "date"],
    ]) {
      const element = document.createElement(tag);
      element.className = `library-carousel__${field}`;
      face.append(element);
    }
    ring.append(face);
    return face;
  });

  let position = 0;
  let pointerStart;
  let suppressLinkClick = false;
  function fill(face, record, index, layer) {
    face.dataset.layer = layer;
    if (face.dataset.record === record.id) return;
    const name = record.querySelector("h2").textContent;
    face.dataset.record = record.id;
    face.toggleAttribute("data-long-title", name.length > 36);
    face.children[0].textContent = `Library card ${String(index + 1).padStart(2, "0")}`;
    face.children[1].textContent = name;
    face.children[2].textContent = record.querySelector(".library-directory__location").textContent;
    face.children[3].textContent = record.querySelector("time").textContent;
  }
  function render() {
    fill(faces[0], records[wrap(position)], wrap(position), "front");
    fill(faces[1], records[wrap(position + 1)], wrap(position + 1), "next");
    if (faces[2]) fill(faces[2], records[wrap(position + 2)], wrap(position + 2), "back");
    const record = records[wrap(position)];
    const name = record.querySelector("h2").textContent;
    openRecord.href = `#${record.id}`;
    openRecord.setAttribute("aria-label", `Open library record for ${name}`);
    status.textContent = `${wrap(position) + 1} / ${records.length}`;
    status.setAttribute("aria-label", `${name}, card ${wrap(position) + 1} of ${records.length}`);
  }
  const allowMotion = window.matchMedia("(prefers-reduced-motion: no-preference)");
  function move(step) {
    // Finish an interrupted turn at its selected record before starting the next.
    ring.querySelector("[data-turn-card]")?.remove();
    const from = faces[0];
    const movingCard = allowMotion.matches ? from.cloneNode(true) : null;
    position = wrap(position + step);
    render();
    if (!movingCard) return;

    // On Previous the returning card rises in front of the card we just left.
    if (step < 0) fill(movingCard, records[position], position, "front");
    movingCard.dataset.turnCard = step > 0 ? "fall" : "rise";
    ring.append(movingCard);
    const [turn] = movingCard.getAnimations();
    if (turn) {
      turn.finished.then(
        () => movingCard.remove(),
        () => movingCard.remove(),
      );
    } else {
      movingCard.remove();
    }
  }

  for (const button of carousel.querySelectorAll("button[data-step]")) {
    button.addEventListener("click", () => {
      move(Number(button.dataset.step));
    });
  }
  scene.addEventListener("pointerdown", (event) => {
    suppressLinkClick = false;
    if (!event.isPrimary || event.pointerType === "mouse") return;
    pointerStart = { id: event.pointerId, x: event.clientX, y: event.clientY };
  });
  scene.addEventListener("pointerup", (event) => {
    if (!pointerStart || pointerStart.id !== event.pointerId) return;
    const horizontal = event.clientX - pointerStart.x;
    const vertical = event.clientY - pointerStart.y;
    pointerStart = undefined;
    if (Math.abs(horizontal) < 40 || Math.abs(horizontal) <= Math.abs(vertical)) return;
    suppressLinkClick = true;
    move(horizontal < 0 ? 1 : -1);
  });
  scene.addEventListener("pointercancel", () => {
    pointerStart = undefined;
  });
  openRecord.addEventListener("click", (event) => {
    if (!suppressLinkClick) return;
    event.preventDefault();
    suppressLinkClick = false;
  });
  render();
  carousel.hidden = false;
})();
