// Rotate whole gallery figures once; leave the reviewed lead and image sizing unchanged.
for (const gallery of document.querySelectorAll(".show-photo-grid")) {
  const photos = [...gallery.querySelectorAll(":scope > figure.show-photo")];
  if (photos.length < 2) continue;

  const start = Math.floor(Math.random() * photos.length);
  gallery.append(...photos.slice(start), ...photos.slice(0, start));
}
