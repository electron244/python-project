/*
 * Taskly — Minimal client-side JavaScript
 * Handles flash auto-dismiss and delete confirmation.
 */

// Auto-dismiss flash messages after 3.5 seconds
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".flash-message").forEach((msg) => {
        setTimeout(() => {
            msg.style.transition = "opacity 0.3s ease";
            msg.style.opacity = "0";
            setTimeout(() => msg.remove(), 300);
        }, 3500);
    });
});

// Two-click delete: first click shows "Sure?", second click deletes
function confirmDelete(el) {
    if (el.dataset.confirming === "true") return true;

    el.dataset.confirming = "true";
    el.innerHTML = '<span style="font-size:0.68rem;font-weight:600;">Sure?</span>';
    el.style.color = "var(--red)";
    el.style.width = "auto";
    el.style.padding = "0 6px";

    setTimeout(() => {
        el.dataset.confirming = "false";
        el.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none"
             stroke="currentColor" stroke-width="2">
            <path d="M3 6h18M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2m3 0v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6h14z"/>
            <line x1="10" y1="11" x2="10" y2="17"/>
            <line x1="14" y1="11" x2="14" y2="17"/>
        </svg>`;
        el.style.color = "";
        el.style.width = "";
        el.style.padding = "";
    }, 2500);

    return false;
}