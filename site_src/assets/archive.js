document.querySelectorAll(".show-archive").forEach((archive) => {
  const body = archive.tBodies[0];
  const status = archive.closest("[data-show-table]")?.querySelector("[data-sort-status]");
  const collator = new Intl.Collator(undefined, { numeric: true, sensitivity: "base" });
  let direction = -1;
  let activeColumn = 0;

  function value(row, column) {
    const cell = row.cells[column];
    return cell.dataset.sortValue ?? cell.textContent.trim();
  }

  function compare(left, right, column, numeric) {
    const leftValue = value(left, column);
    const rightValue = value(right, column);
    if (!leftValue && !rightValue) return 0;
    if (!leftValue) return 1;
    if (!rightValue) return -1;
    const difference = numeric
      ? Number(leftValue) - Number(rightValue)
      : collator.compare(leftValue, rightValue);
    return direction * difference;
  }

  function move(row) {
    if (Object.hasOwn(Element.prototype, "moveBefore")) body.moveBefore(row, null);
    else body.append(row);
  }

  archive.querySelectorAll("th[data-sort]").forEach((header, column) => {
    const button = document.createElement("button");
    const numeric = header.dataset.sort === "members" || header.dataset.sort === "track";
    button.type = "button";
    button.textContent = header.textContent;
    header.replaceChildren(button);
    button.addEventListener("click", () => {
      direction = activeColumn === column ? -direction : 1;
      activeColumn = column;
      const rows = [...body.rows].sort((left, right) => compare(left, right, column, numeric));
      rows.forEach(move);
      archive
        .querySelectorAll("th[aria-sort]")
        .forEach((header) => header.removeAttribute("aria-sort"));
      header.setAttribute("aria-sort", direction === 1 ? "ascending" : "descending");
      if (status) {
        status.textContent = `Sorted by ${button.textContent}, ${direction === 1 ? "ascending" : "descending"}, ${rows.length} shows`;
      }
    });
  });
});
