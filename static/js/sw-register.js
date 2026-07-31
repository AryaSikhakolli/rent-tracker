/* ═══════════════════════════════════════════════════════
   sw-register.js  —  Service worker + PWA install
═══════════════════════════════════════════════════════ */

let deferredPrompt = null;

// Register Service Worker
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker
      .register("/service-worker.js", { scope: "/" })
      .then(reg => console.log("SW registered:", reg.scope))
      .catch(err => console.error("SW error:", err));
  });
}

// Capture install prompt
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  deferredPrompt = e;
  const banner = document.getElementById("install-banner");
  if (banner) banner.classList.add("show");
});

// Install button
document.addEventListener("DOMContentLoaded", () => {
  const installBtn = document.getElementById("install-btn");
  if (installBtn) {
    installBtn.addEventListener("click", async () => {
      const banner = document.getElementById("install-banner");
      if (banner) banner.classList.remove("show");
      if (deferredPrompt) {
        deferredPrompt.prompt();
        const { outcome } = await deferredPrompt.userChoice;
        console.log("Install outcome:", outcome);
        deferredPrompt = null;
      }
    });
  }

  const dismissBtn = document.getElementById("install-dismiss");
  if (dismissBtn) {
    dismissBtn.addEventListener("click", () => {
      const banner = document.getElementById("install-banner");
      if (banner) banner.classList.remove("show");
    });
  }
});

// App installed
window.addEventListener("appinstalled", () => {
  console.log("PWA installed");
  deferredPrompt = null;
});
