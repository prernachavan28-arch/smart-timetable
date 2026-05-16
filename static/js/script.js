// Auto-hide flash messages after 4 seconds.
setTimeout(() => {
    document.querySelectorAll(".flash").forEach((flash) => {
        flash.style.transition = "opacity 0.4s ease, transform 0.4s ease";
        flash.style.opacity = "0";
        flash.style.transform = "translateY(-4px)";
    });
}, 4000);

// Theme toggle with localStorage persistence.
(() => {
    const toggle = document.getElementById("theme-toggle");
    if (!toggle) return;

    const prefersDark =
        window.matchMedia &&
        window.matchMedia("(prefers-color-scheme: dark)").matches;

    const applyTheme = (isDark) => {
        document.body.classList.toggle("theme-dark", isDark);
        toggle.textContent = isDark ? "Light mode" : "Dark mode";
        toggle.setAttribute(
            "aria-label",
            isDark ? "Switch to light mode" : "Switch to dark mode"
        );
    };

    const saved = localStorage.getItem("theme");
    if (saved === "dark") applyTheme(true);
    else if (saved === "light") applyTheme(false);
    else applyTheme(prefersDark);

    toggle.addEventListener("click", () => {
        const isDark = !document.body.classList.contains("theme-dark");
        localStorage.setItem("theme", isDark ? "dark" : "light");
        applyTheme(isDark);
    });
})();
