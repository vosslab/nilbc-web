// The archive supplies the records. Seven reusable faces keep adjacent cards in view
// even as the number of libraries grows.
(() => {
  const carousel = document.querySelector(".library-carousel");
  const records = Array.from(document.querySelectorAll("#library-cards > article"));
  if (!carousel || records.length < 2) return;

  const ring = carousel.querySelector(".library-carousel__ring");
  const openRecord = carousel.querySelector(".library-carousel__open");
  const status = carousel.querySelector("output");
  const slotCount = Math.min(7, records.length);
  const angle = 360 / slotCount;
  const wrap = (index, length) => ((index % length) + length) % length;
  const faces = Array.from({ length: slotCount }, (_, index) => {
    const face = document.createElement("div");
    face.className = "library-carousel__face library-directory__card";
    face.style.setProperty("--angle", `${index * angle}deg`);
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
  function render() {
    ring.style.setProperty("--turn", `${-position * angle}deg`);
    for (let slot = 0; slot < slotCount; slot++) {
      const offset = slot - Math.floor(slotCount / 2);
      const index = wrap(position + offset, records.length);
      const record = records[index];
      const face = faces[wrap(position + offset, slotCount)];
      const name = record.querySelector("h2").textContent;
      if (face.dataset.record !== record.id) {
        face.dataset.record = record.id;
        face.children[0].textContent = `Library card ${String(index + 1).padStart(2, "0")}`;
        face.children[1].textContent = name;
        face.children[2].textContent = record.querySelector(
          ".library-directory__location",
        ).textContent;
        face.children[3].textContent = record.querySelector("time").textContent;
      }
      if (offset === 0) {
        openRecord.href = `#${record.id}`;
        openRecord.setAttribute("aria-label", `Open library record for ${name}`);
        status.textContent = `${index + 1} / ${records.length}`;
        status.setAttribute("aria-label", `${name}, card ${index + 1} of ${records.length}`);
      }
    }
  }

  for (const button of carousel.querySelectorAll("button[data-step]")) {
    button.addEventListener("click", () => {
      position += Number(button.dataset.step);
      render();
    });
  }
  render();
  carousel.hidden = false;
})();
