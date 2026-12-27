// MistakeMap intentionally uses minimal vanilla JavaScript.
document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector(".submission-form");
  if (!form) return;

  form.addEventListener("submit", () => {
    const button = form.querySelector('button[type="submit"]');
    if (button) {
      button.disabled = true;
      button.textContent = "Sharing…";
    }
  });
});
