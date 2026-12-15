// Dragging drives the same radio buttons and checkboxes as keyboard play.
const table = document.querySelector(".brick-table");
const tabletop = table.querySelector(".tabletop");
const turns = Array.from(table.querySelectorAll(".brick-turn"), (element) => ({
  element,
  place: element.querySelector(":scope > .placement input"),
  positions: Array.from(element.querySelectorAll(":scope > .aim input")),
  brick: element.querySelector(":scope > .landing .brick"),
}));
const moves = [];
let cancelDrag;
const moveControls = {
  element: table.querySelector(".brick-move"),
  source: table.querySelector("[data-move-brick]"),
  destination: table.querySelector("[data-move-position]"),
  button: table.querySelector("[data-move-brick-button]"),
  status: table.querySelector("[data-move-status]"),
};

table.classList.add("can-drag");
table.querySelector(".drag-hint").hidden = false;

function setPositions(positions) {
  positions.forEach((position, index) => {
    turns[index].positions[position].checked = true;
  });
}

function placedPositions() {
  return turns
    .filter(({ place }) => place.checked)
    .map(({ positions }) => positions.findIndex((position) => position.checked));
}

function syncMoveControls() {
  const positions = placedPositions();
  const placedCount = positions.length;
  moveControls.element.hidden = placedCount === 0;
  for (const option of moveControls.source.options) {
    const sourceIndex = Number(option.value) - 1;
    option.disabled = sourceIndex >= placedCount;
    if (!option.disabled) {
      option.textContent = `Brick ${option.value} (currently at position ${positions[sourceIndex] + 1})`;
    }
  }
  if (Number(moveControls.source.value) > placedCount) {
    moveControls.source.value = String(placedCount);
  }
}

function moveStackedBrick(sourceIndex, position) {
  const previous = placedPositions();
  const previousPosition = previous[sourceIndex];
  const updated = previous.filter((_, index) => index !== sourceIndex);
  updated.push(position);
  if (updated.every((value, index) => value === previous[index])) return false;
  moves.push(previous);
  setPositions(updated);
  syncMoveControls();
  moveControls.status.textContent = `Moved the selected brick from position ${previousPosition + 1} to position ${position + 1}.`;
  return true;
}

moveControls.button.addEventListener("click", () => {
  moveStackedBrick(
    Number(moveControls.source.value) - 1,
    Number(moveControls.destination.value) - 1,
  );
});

table.addEventListener("click", (event) => {
  if (!event.target.matches(".placement input")) return;
  cancelDrag?.();
  const previous = moves.at(-1);
  if (previous && event.target === turns[previous.length - 1].place && !event.target.checked) {
    // Cancel the native uncheck so Undo restores a move without returning a brick to the pile.
    event.preventDefault();
    setPositions(moves.pop());
    syncMoveControls();
    moveControls.status.textContent = "Restored the previous brick positions.";
  }
});

table.addEventListener("reset", () => {
  cancelDrag?.();
  moves.length = 0;
  queueMicrotask(() => {
    syncMoveControls();
    moveControls.status.textContent = "";
  });
});

table.addEventListener("pointerdown", (start) => {
  if (cancelDrag || !start.isPrimary || start.button !== 0) return;
  const picked = start.target.closest(".landing .brick");
  if (!picked && !start.target.closest(".pile")) return;

  const placedCount = turns.filter(({ place }) => place.checked).length;
  const sourceIndex = picked ? turns.findIndex(({ brick }) => brick === picked) : -1;
  const source = turns[sourceIndex];
  const destination = turns[source ? placedCount - 1 : placedCount];
  if (!destination) return;

  const brick = picked ?? destination.brick;
  const bounds = brick.getBoundingClientRect();
  const stud = bounds.width / 4;
  const center = 2.3 * stud; // Include the projected right face in the visual center.
  const grabX = picked ? start.clientX - bounds.left : center;
  const grabY = picked ? start.clientY - bounds.top : 1.5 * stud;
  const held = brick.cloneNode(true);
  held.classList.add("held");
  held.style.fontSize = getComputedStyle(brick).fontSize;

  function move(event) {
    if (event.pointerId !== start.pointerId) return;
    const { clientX: x, clientY: y } = event;
    if (!held.isConnected) {
      if (Math.hypot(x - start.clientX, y - start.clientY) < 4) return;
      table.append(held);
      source?.element.setAttribute("data-lifted", "");
    }
    held.style.transform = `translate(${x - grabX}px, ${y - grabY}px)`;
  }

  function cleanup() {
    held.remove();
    source?.element.removeAttribute("data-lifted");
    table.removeEventListener("pointermove", move);
    table.removeEventListener("pointerup", finish);
    table.removeEventListener("lostpointercapture", finish);
    if (table.hasPointerCapture(start.pointerId)) {
      table.releasePointerCapture(start.pointerId);
    }
    cancelDrag = undefined;
  }

  function finish(event) {
    if (event.pointerId !== start.pointerId) return;
    const { clientX: x, clientY: y } = event;
    const { left, right, top, bottom, width } = tabletop.getBoundingClientRect();
    if (
      event.type !== "pointerup" ||
      !held.isConnected ||
      x < left ||
      x > right ||
      y < top ||
      y > bottom
    ) {
      cleanup();
      return;
    }

    const offset = Math.round((x - grabX + center - left - width / 2) / stud);
    const middle = (destination.positions.length - 1) / 2;
    const slot = Math.max(0, Math.min(destination.positions.length - 1, middle + offset));
    move(event);
    const from = held.getBoundingClientRect();
    cleanup();

    if (source) {
      // Let the remaining bricks settle in their existing order, then land the moved brick.
      moveStackedBrick(sourceIndex, slot);
    } else {
      destination.positions[slot].checked = true;
      destination.place.click();
    }

    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      // Placing a tall brick can expand the play area.
      const to = destination.brick.getBoundingClientRect();
      destination.brick.animate(
        [{ transform: `translate(${from.x - to.x}px, ${from.y - to.y}px)` }, { transform: "none" }],
        { duration: 150, easing: "ease-in" },
      );
    }
  }

  cancelDrag = cleanup;
  table.setPointerCapture(start.pointerId);
  table.addEventListener("pointermove", move);
  table.addEventListener("pointerup", finish);
  table.addEventListener("lostpointercapture", finish);
});

table.addEventListener("change", syncMoveControls);
syncMoveControls();
