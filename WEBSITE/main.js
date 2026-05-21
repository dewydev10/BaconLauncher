/**
 * 3D panel — egér / érintés alapú forgatás + finom lebegés
 */
(function () {
  const scene = document.getElementById("scene");
  const panel = document.getElementById("panel3d");
  if (!scene || !panel) return;

  let rotX = 8;
  let rotY = -12;
  let targetX = rotX;
  let targetY = rotY;
  let dragging = false;
  let lastX = 0;
  let lastY = 0;
  const maxTilt = 22;

  function applyTransform() {
    const floatY = Math.sin(Date.now() / 1200) * 4;
    panel.style.transform = `
      rotateX(${rotX}deg)
      rotateY(${rotY}deg)
      translateY(${floatY}px)
      scale(1.02)
    `;
  }

  function lerp() {
    rotX += (targetX - rotX) * 0.12;
    rotY += (targetY - rotY) * 0.12;
    applyTransform();
    requestAnimationFrame(lerp);
  }
  lerp();

  function pointerTilt(clientX, clientY) {
    const rect = scene.getBoundingClientRect();
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    const dx = (clientX - cx) / (rect.width / 2);
    const dy = (clientY - cy) / (rect.height / 2);
    targetY = -12 + dx * maxTilt;
    targetX = 8 - dy * maxTilt * 0.7;
  }

  scene.addEventListener("mousemove", (e) => {
    if (dragging) return;
    pointerTilt(e.clientX, e.clientY);
  });

  scene.addEventListener("mouseleave", () => {
    if (!dragging) {
      targetX = 8;
      targetY = -12;
    }
  });

  panel.addEventListener("mousedown", (e) => {
    dragging = true;
    lastX = e.clientX;
    lastY = e.clientY;
    panel.style.cursor = "grabbing";
  });

  window.addEventListener("mousemove", (e) => {
    if (!dragging) return;
    const dx = e.clientX - lastX;
    const dy = e.clientY - lastY;
    lastX = e.clientX;
    lastY = e.clientY;
    targetY += dx * 0.35;
    targetX -= dy * 0.35;
    targetY = Math.max(-maxTilt * 2, Math.min(maxTilt * 2, targetY));
    targetX = Math.max(-maxTilt * 1.5, Math.min(maxTilt * 1.5, targetX));
  });

  window.addEventListener("mouseup", () => {
    dragging = false;
    panel.style.cursor = "grab";
  });

  panel.style.cursor = "grab";

  /* Touch */
  scene.addEventListener(
    "touchmove",
    (e) => {
      if (e.touches.length) {
        e.preventDefault();
        pointerTilt(e.touches[0].clientX, e.touches[0].clientY);
      }
    },
    { passive: false }
  );

  /* Scroll parallax a panel szekción */
  const panelSection = document.getElementById("panel");
  if (panelSection) {
    window.addEventListener(
      "scroll",
      () => {
        const rect = panelSection.getBoundingClientRect();
        const vh = window.innerHeight;
        if (rect.top < vh && rect.bottom > 0) {
          const p = 1 - Math.abs(rect.top + rect.height / 2 - vh / 2) / vh;
          scene.style.transform = `translateY(${p * -12}px)`;
        }
      },
      { passive: true }
    );
  }

  /* Nav scroll spy — aktív link */
  document.querySelectorAll('.nav-links a[href^="#"]').forEach((link) => {
    link.addEventListener("click", (e) => {
      const id = link.getAttribute("href");
      if (id && id.length > 1) {
        e.preventDefault();
        document.querySelector(id)?.scrollIntoView({ behavior: "smooth" });
      }
    });
  });
})();
