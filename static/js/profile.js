document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".like-btn").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const liked = btn.classList.contains("liked");
      const url = liked ? btn.dataset.unlikeUrl : btn.dataset.url;
      const icon = btn.querySelector("i");
      btn.disabled = true;
      try {
        const res = await fetch(url, {
          method: "POST",
          headers: { "X-CSRFToken": getCookie("csrftoken") },
        });
        if (!res.ok) throw new Error("Request failed");
        const data = await res.json();
        btn.classList.toggle("liked", !liked);
        icon.classList.toggle("fa-solid", !liked);
        icon.classList.toggle("fa-regular", liked);

        if (data.matched && data.match_id && !liked) {
          if (confirm("It's a match! Open chat now?")) {
            window.location.href = `/chat/${data.match_id}/`;
            return;
          }
        }
      } catch {
        alert("Could not update like. Try again.");
      } finally {
        btn.disabled = false;
      }
    });
  });

  const lightbox = document.getElementById("lightbox");
  const lightboxImg = document.getElementById("lightbox-img");
  const lightboxName = document.getElementById("lightbox-name");
  const closeBtn = lightbox?.querySelector(".lightbox-close");

  function open(src, name) {
    lightboxImg.src = src;
    lightboxName.textContent = name || "";
    lightbox.classList.add("open");
    lightbox.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
  }
  function close() {
    lightbox.classList.remove("open");
    lightbox.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
  }

  document.querySelectorAll(".person-card img").forEach((img) => {
    img.addEventListener("click", (e) => {
      e.stopPropagation();
      const name = img.closest(".person-card")?.querySelector("h4")?.textContent || "";
      open(img.src, name);
    });
  });
  closeBtn?.addEventListener("click", close);
  lightbox?.addEventListener("click", (e) => e.target === lightbox && close());
  document.addEventListener("keydown", (e) => e.key === "Escape" && close());
});

function getCookie(name) {
  const m = document.cookie.match("(^|;)\\s*" + name + "\\s*=\\s*([^;]+)");
  return m ? m.pop() : "";
}