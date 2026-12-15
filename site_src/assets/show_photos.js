// Rotate whole gallery figures once; leave the reviewed lead and image sizing unchanged.
for (const gallery of document.querySelectorAll(".show-photo-grid")) {
  const photos = [...gallery.querySelectorAll(":scope > figure.show-photo")];
  if (photos.length < 2) continue;

  const start = Math.floor(Math.random() * photos.length);
  gallery.append(...photos.slice(start), ...photos.slice(0, start));
}

const viewer = document.querySelector("dialog[data-show-photo-viewer]");

if (typeof viewer?.showModal === "function") {
  const stage = viewer.querySelector("[data-photo-viewer-stage]");
  const position = viewer.querySelector("[data-photo-viewer-position]");
  const caption = viewer.querySelector("[data-photo-viewer-caption]");
  const download = viewer.querySelector("[data-photo-viewer-download]");
  const previous = viewer.querySelector("[data-photo-viewer-previous]");
  const next = viewer.querySelector("[data-photo-viewer-next]");
  const photos = [
    ...document.querySelectorAll(
      "main .show-record .show-photo:not(.show-photo--flyer, .show-photo--venue) > a[href]:not(.show-video) > img",
    ),
  ].flatMap((image) => {
    const link = image.parentElement;
    if (!(image instanceof HTMLImageElement) || !(link instanceof HTMLAnchorElement)) return [];

    const url = new URL(link.href, location.href);
    return url.origin === location.origin ? [{ link, image, url }] : [];
  });

  if (
    stage &&
    position &&
    caption &&
    download instanceof HTMLAnchorElement &&
    previous instanceof HTMLButtonElement &&
    next instanceof HTMLButtonElement &&
    photos.length
  ) {
    let index = 0;
    const image = document.createElement("img");
    image.className = "show-photo-viewer__image";
    download.download = "";
    previous.disabled = photos.length < 2;
    next.disabled = photos.length < 2;

    const render = () => {
      const photo = photos[index];
      const captionText =
        photo.link.closest("figure")?.querySelector("figcaption")?.textContent?.trim() ?? "";
      image.alt = photo.image.alt;
      image.src = photo.url.href;
      if (!image.isConnected) stage.append(image);
      position.textContent = `${index + 1} of ${photos.length}`;
      caption.textContent = captionText;
      caption.hidden = !captionText;
      download.href = photo.url.href;
    };

    const move = (amount) => {
      index = (index + amount + photos.length) % photos.length;
      render();
    };

    previous.addEventListener("click", () => move(-1));
    next.addEventListener("click", () => move(1));
    viewer.addEventListener("keydown", (event) => {
      if (photos.length < 2 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey)
        return;
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        event.preventDefault();
        move(event.key === "ArrowRight" ? 1 : -1);
      }
    });

    for (const [photoIndex, photo] of photos.entries()) {
      photo.link.setAttribute("aria-haspopup", "dialog");
      photo.link.addEventListener("click", (event) => {
        if (
          event.defaultPrevented ||
          event.button !== 0 ||
          event.metaKey ||
          event.ctrlKey ||
          event.shiftKey ||
          event.altKey
        ) {
          return;
        }
        event.preventDefault();
        index = photoIndex;
        render();
        photo.link.focus({ preventScroll: true });
        viewer.showModal();
      });
    }
  }
}
