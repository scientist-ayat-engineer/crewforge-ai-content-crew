// Mobile menu toggle for the landing page.
const burger = document.getElementById("burger");
const menu = document.getElementById("menu");
burger?.addEventListener("click", () => {
  const open = menu.classList.toggle("open");
  burger.setAttribute("aria-expanded", String(open));
});
menu?.addEventListener("click", (e) => {
  if (e.target.tagName === "A") menu.classList.remove("open");
});
