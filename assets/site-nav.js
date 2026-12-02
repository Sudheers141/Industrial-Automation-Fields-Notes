const articleMenu = document.querySelector(".article-menu");
const articlesToggle = articleMenu.querySelector("summary");
const canHover = window.matchMedia("(hover: hover) and (pointer: fine)");
let hoverTimer;

articleMenu.addEventListener("pointerenter", (event) => {
  if (!canHover.matches || event.pointerType !== "mouse") return;
  window.clearTimeout(hoverTimer);
  articleMenu.open = true;
});

articleMenu.addEventListener("pointerleave", (event) => {
  if (!canHover.matches || event.pointerType !== "mouse") return;
  hoverTimer = window.setTimeout(() => {
    if (!articleMenu.contains(document.activeElement)) articleMenu.open = false;
  }, 160);
});

articleMenu.addEventListener("focusout", (event) => {
  if (!articleMenu.contains(event.relatedTarget) && !articleMenu.matches(":hover")) {
    articleMenu.open = false;
  }
});

articleMenu.addEventListener("keydown", (event) => {
  if (event.key !== "Escape" || !articleMenu.open) return;
  event.preventDefault();
  articleMenu.open = false;
  articlesToggle.focus();
});

document.addEventListener("pointerdown", (event) => {
  if (!articleMenu.contains(event.target)) articleMenu.open = false;
});
