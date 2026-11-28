for (const link of document.querySelectorAll("a.show-video")) {
  const url = new URL(link.href);
  const videoId = url.origin === "https://www.youtube.com" ? url.searchParams.get("v") : null;
  if (!videoId || !/^[\w-]{11}$/.test(videoId)) continue;

  const button = document.createElement("button");
  button.type = "button";
  button.className = link.className;
  button.setAttribute("aria-label", link.textContent.trim());
  button.append(...link.childNodes);
  button.addEventListener(
    "click",
    () => {
      const player = document.createElement("iframe");
      player.className = "show-video-player";
      player.title = `YouTube video: ${button.textContent.trim()}`;
      player.src = `https://www.youtube-nocookie.com/embed/${videoId}?autoplay=1`;
      player.allow = "autoplay; encrypted-media; picture-in-picture";
      player.allowFullscreen = true;
      player.referrerPolicy = "strict-origin-when-cross-origin";
      button.replaceWith(player);
      player.focus();
    },
    { once: true },
  );
  link.replaceWith(button);
}
