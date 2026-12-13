(() => {
  const form = document.querySelector(".membership-inquiry");
  if (!form) return;

  const status = form.querySelector(".membership-inquiry__status");
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const lines = ["Membership inquiry", ""];
    for (const [label, value] of new FormData(form)) {
      if (typeof value === "string") lines.push(`${label}: ${value}`);
    }
    const email = `${form.action}&body=${encodeURIComponent(lines.join("\r\n"))}`;
    status.textContent = "Opening your email app with your inquiry.";
    window.location.href = email;
  });
})();
