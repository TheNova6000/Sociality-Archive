// Dark or light. The choice is saved in this browser; until someone chooses, the system setting decides.
export const currentTheme = () => document.documentElement.dataset.theme || "light";

export function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem("theme", theme); } catch { /* private mode: just don't remember */ }
}
