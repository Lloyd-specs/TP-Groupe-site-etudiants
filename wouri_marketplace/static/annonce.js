// Page d'une annonce : bandeau promotionnel, contrôle visuel et suite de la galerie.
(function () {
  const CLE = new TextEncoder().encode("wouri-2026");
  function lire(v) {
    const b = Uint8Array.from(atob(v), (c) => c.charCodeAt(0));
    return new TextDecoder().decode(b.map((x, i) => x ^ CLE[i % CLE.length]));
  }
  const bandeau = document.querySelector("canvas.bandeau");
  if (bandeau) {
    const [haut, bas] = lire(bandeau.dataset.v).split("|");
    const c = bandeau.getContext("2d");
    c.translate(10, 18); c.rotate(-0.05);
    c.fillStyle = "#FFCC00";
    c.beginPath(); c.roundRect(0, 0, 300, 90, 10); c.fill();
    c.save(); c.clip();
    c.strokeStyle = "#FFE46E"; c.lineWidth = 5;
    for (let k = -90; k < 300; k += 14) { c.beginPath(); c.moveTo(k, 90); c.lineTo(k + 90, 0); c.stroke(); }
    c.restore();
    c.fillStyle = "#1B2A4A";
    c.font = "bold 20px 'DejaVu Sans', Arial, sans-serif"; c.fillText(haut, 16, 28);
    c.font = "bold 32px 'DejaVu Sans', Arial, sans-serif"; c.fillText(bas, 16, 72);
  }
  const ctrl = document.querySelector("canvas.controle-visuel");
  if (ctrl) {
    const c = ctrl.getContext("2d");
    c.fillStyle = "#555"; c.font = "18px 'DejaVu Sans Mono', monospace";
    c.fillText(lire(ctrl.dataset.v), 4, 21);
  }
  const suite = document.querySelector(".galerie-suite");
  if (suite) {
    const obs = new IntersectionObserver(async (entrees) => {
      if (!entrees.some((e) => e.isIntersecting)) return;
      obs.disconnect();
      const r = await fetch(`/api/annonces/${suite.dataset.annonce}/photos`);
      const d = await r.json();
      suite.innerHTML = "";
      for (const p of d.photos) {
        const img = document.createElement("img");
        img.src = p.src; img.srcset = p.srcset; img.sizes = "300px"; img.alt = "Photo " + p.rang;
        suite.appendChild(img);
      }
    });
    obs.observe(suite);
  }
})();
