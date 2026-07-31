function showAuthError(el, message) {
  el.textContent = message;
  el.classList.add("visible");
}

function hideAuthError(el) {
  el.classList.remove("visible");
}

// ── Login form ──────────────────────────────────────────────────
const loginForm = document.getElementById("login-form");
if (loginForm) {
  const errorBox = document.getElementById("login-error");
  const submitBtn = document.getElementById("login-submit");

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideAuthError(errorBox);
    submitBtn.disabled = true;
    submitBtn.textContent = "Signing in...";

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
      const res = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "same-origin",
        body: JSON.stringify({ email, password })
      });
      const data = await res.json();

      if (!res.ok) {
        showAuthError(errorBox, data.error || "Login failed");
        submitBtn.disabled = false;
        submitBtn.textContent = "Sign In";
        return;
      }

      window.location.href = "/";
    } catch (err) {
      showAuthError(errorBox, "Something went wrong. Please try again.");
      submitBtn.disabled = false;
      submitBtn.textContent = "Sign In";
    }
  });
}

// ── Signup form ─────────────────────────────────────────────────
const signupForm = document.getElementById("signup-form");
if (signupForm) {
  const errorBox = document.getElementById("signup-error");
  const submitBtn = document.getElementById("signup-submit");

  signupForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideAuthError(errorBox);
    submitBtn.disabled = true;
    submitBtn.textContent = "Creating account...";

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
      const res = await fetch("/api/auth/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "same-origin",
        body: JSON.stringify({ name, email, password })
      });
      const data = await res.json();

      if (!res.ok) {
        showAuthError(errorBox, data.error || "Sign up failed");
        submitBtn.disabled = false;
        submitBtn.textContent = "Create Account";
        return;
      }

      window.location.href = "/";
    } catch (err) {
      showAuthError(errorBox, "Something went wrong. Please try again.");
      submitBtn.disabled = false;
      submitBtn.textContent = "Create Account";
    }
  });
}

// ── Logout helper (used on the main app page) ──────────────────
async function logoutUser() {
  try {
    await fetch("/api/auth/logout", { method: "POST", credentials: "same-origin" });
  } finally {
    window.location.href = "/login";
  }
}
window.logoutUser = logoutUser;
