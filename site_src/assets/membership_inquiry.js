(() => {
  const form = document.querySelector(".membership-inquiry");
  if (!form) return;

  const status = form.querySelector(".membership-inquiry__status");
  const copyButton = form.querySelector("[data-copy-inquiry]");
  const draft = form.querySelector("[data-inquiry-draft]");
  const draftField = draft.querySelector("textarea");

  function buildMessage() {
    const lines = ["Membership inquiry", ""];
    for (const [label, value] of new FormData(form)) {
      if (typeof value === "string") lines.push(`${label}: ${value}`);
    }
    return lines.join("\r\n");
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const email = `${form.action}&body=${encodeURIComponent(buildMessage())}`;
    status.textContent = "Opening your email app with your inquiry.";
    window.location.href = email;
  });

  form.addEventListener("input", () => {
    draft.hidden = true;
    status.textContent = "";
  });

  async function copyMessage() {
    if (!form.reportValidity()) return;
    const message = buildMessage();
    try {
      await navigator.clipboard.writeText(message);
      draft.hidden = true;
      status.textContent = "Message copied. Paste it into your email.";
    } catch {
      draftField.value = message;
      draft.hidden = false;
      status.textContent = "Copy your draft from the Email message field below.";
      draftField.focus();
      draftField.select();
    }
  }

  copyButton.addEventListener("click", () => void copyMessage());
  copyButton.hidden = false;
})();
