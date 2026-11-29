document.addEventListener("DOMContentLoaded", () => {
  const hamburger = document.getElementById("hamburger");
  const navMenu = document.getElementById("nav-menu");
  if (hamburger && navMenu) {
    hamburger.addEventListener("click", () => {
      navMenu.classList.toggle("active");
      const icon = hamburger.querySelector("i");
      const open = navMenu.classList.contains("active");
      icon.classList.toggle("fa-bars", !open);
      icon.classList.toggle("fa-xmark", open);
    });
  }

  const widget = document.getElementById("chatWidget");
  const widgetIcon = document.getElementById("widgetIcon");
  if (widget && widgetIcon) {
    const updateIcon = () => {
      const up = window.scrollY > 300;
      widgetIcon.className = `fa-solid fa-arrow-${up ? "up" : "down"}`;
      widget.title = up ? "Scroll to top" : "Scroll to bottom";
    };
    window.addEventListener("scroll", updateIcon, { passive: true });
    widget.addEventListener("click", () => {
      window.scrollTo({
        top: window.scrollY > 300 ? 0 : document.documentElement.scrollHeight,
        behavior: "smooth",
      });
    });
  }

  if (document.body.dataset.authenticated === "true") {
    fetch("/api/notifications/")
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (!data || data.unread_count === 0) return;
        showLikePopup(data);
      })
      .catch(() => {});
  }
});

function showLikePopup(data) {
  const pop = document.createElement("div");
  pop.className = "like-popup";
  pop.innerHTML = `
    <div class="like-popup-head">
      <strong>💖 ${data.unread_count} new like${data.unread_count > 1 ? "s" : ""}!</strong>
      <button class="like-popup-close" aria-label="Close">×</button>
    </div>
    <ul>
      ${data.items
        .slice(0, 5)
        .map(
          (i) =>
            `<li><strong>${escapeHtml(i.from)}</strong> liked your profile · ${escapeHtml(i.city)}</li>`
        )
        .join("")}
    </ul>
    <a href="/notifications/" class="like-popup-cta">See all</a>
  `;
  document.body.appendChild(pop);
  const close = () => pop.remove();
  pop.querySelector(".like-popup-close").addEventListener("click", close);
  setTimeout(close, 12000);
  fetch("/api/notifications/read/", {
    method: "POST",
    headers: { "X-CSRFToken": getCookie("csrftoken") },
  });
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
  );
}

function getCookie(name) {
  const m = document.cookie.match("(^|;)\\s*" + name + "\\s*=\\s*([^;]+)");
  return m ? m.pop() : "";
}