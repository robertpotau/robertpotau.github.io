// © 2026 Robert Potau Nuñez. Tots els drets reservats / All rights reserved. Vegeu LICENSE.
// Constant única de la versió del joc (regles: claude-projects/GAMES-TEMPLATE/DRETS-I-VERSIONS.md, apartat B).
window.JOC = { nom: "Llibre de lectura", versio: "1.15.1", data: "2026-12-15", text: "v1.15.1 — 2026-12-15" };
document.addEventListener("DOMContentLoaded", () => document.querySelectorAll("[data-versio]").forEach((e) => { e.textContent = window.JOC.text; }));
