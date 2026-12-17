// Tableau de bord de l'espace partenaire : les statistiques arrivent par l'API interne.
(async function () {
  const r = await fetch("/espace/api/statistiques", { headers: { "X-Requested-With": "fetch" } });
  const d = await r.json();
  const lignes = d.annonces.map((a) =>
    `<tr><td>${a.annonce}</td><td>${a.vues}</td><td>${a.clics}</td><td>${a.ajouts_panier}</td><td>${a.ventes}</td></tr>`);
  document.getElementById("tableau").innerHTML =
    `<p>Mis à jour le ${d.genere_le}</p><table class="stats"><tr><th>Annonce</th><th>Vues</th><th>Clics</th>` +
    `<th>Paniers</th><th>Ventes</th></tr>${lignes.join("")}</table>`;
})();
