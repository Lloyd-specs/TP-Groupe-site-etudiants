"""Wouri Marketplace, site du TP de groupe « Vigie Wouri Marketplace ».

Le site tourne sur la machine du groupe. Il lit sa configuration dans les variables
d'environnement, ou à défaut dans le fichier groupe.env placé dans ce dossier :
  WOURI_GROUPE   code du groupe communiqué par l'enseignant (par exemple G03)
  WOURI_SECRET   secret des jetons de contrôle (fixé par l'enseignant en soutenance)
  WOURI_PORT     port d'écoute (défaut 8000)
Sans code de groupe, le site démarre en mode entraînement (groupe G00).
Compte de l'espace partenaire : identifiant = code du groupe, mot de passe vigie2026.
Tout le contenu est fictif.
"""
import asyncio, base64, hashlib, hmac, html, json, math, os, re, secrets, time
from functools import lru_cache
from pathlib import Path
from aiohttp import web
import donnees as D
import generation_images as G

ICI = Path(__file__).parent


def lire_env(chemin=ICI / "groupe.env"):
    if chemin.exists():
        for ligne in chemin.read_text(encoding="utf-8").splitlines():
            if "=" in ligne and not ligne.lstrip().startswith("#"):
                cle, valeur = ligne.split("=", 1)
                os.environ.setdefault(cle.strip(), valeur.strip())   # l'environnement l'emporte


lire_env()
GROUPE = os.environ.get("WOURI_GROUPE", "G00").strip().upper()
SECRET = os.environ.get("WOURI_SECRET", "entrainement").encode()
MOT_DE_PASSE = "vigie2026"
JOURNAL = Path(os.environ.get("WOURI_JOURNAL", ICI / "journal" / "access.log"))
JOURNAL.parent.mkdir(parents=True, exist_ok=True)
FJ = open(JOURNAL, "a", buffering=1, encoding="utf-8")
PAR_PAGE = 12
M = D.marketplace(GROUPE)
ANNONCES = M["annonces"]
PAR_SLUG = {a["slug"]: a for a in ANNONCES}
PAR_ID = {a["id"]: a for a in ANNONCES}
PHOTOS = M["photos"]
PARTENAIRES = {p["id"]: p for p in M["partenaires"]}
PART_SLUG = {p["slug"]: p for p in M["partenaires"]}
VILLE_IMG = {pid: p for p in M["partenaires"] for pid in p["photos_ville"]}
SESSIONS, CSRF = {}, set()
CLE_JS = b"wouri-2026"


def jeton(chemin, n=16):
    jour = time.strftime("%Y-%m-%d")
    return hmac.new(SECRET, f"{GROUPE}|{jour}|{chemin}".encode(), hashlib.sha256).hexdigest()[:n]


def masque(texte):
    """Texte lisible seulement après exécution du JavaScript de la page."""
    b = texte.encode()
    return base64.b64encode(bytes(c ^ CLE_JS[i % len(CLE_JS)] for i, c in enumerate(b))).decode()


RE_UA = re.compile(r"\(\+([A-Za-z0-9-]{2,12})[;) ]")


def qui(req):
    if req.cookies.get("session_vigie") in SESSIONS:
        return GROUPE
    m = RE_UA.search(req.headers.get("User-Agent", ""))
    return m.group(1).upper() if m else "anonyme"


def fcfa(n):
    return f"{n:,}".replace(",", "\u202f") + " FCFA"


def page(req, titre, corps, head=""):
    connecte = req.cookies.get("session_vigie") in SESSIONS
    nav = ('<a href="/espace/">Espace partenaire</a> <a href="/espace/deconnexion">Déconnexion</a>'
           if connecte else '<a href="/espace/connexion">Espace partenaire</a>')
    return web.Response(content_type="text/html", charset="utf-8", text=f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(titre)} | Wouri Marketplace</title>
  <meta name="wouri-controle" content="{jeton(req.path_qs)}" data-groupe="{GROUPE}">
  <link rel="stylesheet" href="/static/style.css">{head}
</head>
<body>
  <header class="entete"><a href="/" class="logo">Wouri Marketplace</a>
    <nav><a href="/annonces/">Annonces</a> <a href="/partenaires/">Partenaires</a> {nav}</nav></header>
  <main>
{corps}
  </main>
  <footer>Site d'évaluation du TP de scraping, KEYCE. Contenu entièrement fictif.</footer>
</body>
</html>""")


# ------------------------------------------------------------------ pages publiques
async def accueil(req):
    return page(req, "Accueil", f"""    <h1>Wouri Marketplace</h1>
    <p>{len(ANNONCES)} annonces de {len(PARTENAIRES)} libraires partenaires à Douala, Yaoundé et Bafoussam.</p>
    <p><a href="/annonces/">Voir les annonces</a></p>""")


async def robots(req):
    return web.Response(text="""User-agent: *
Disallow: /recherche
Disallow: /images/originaux/
Crawl-delay: 1

User-agent: GPTBot
User-agent: CCBot
Disallow: /
""")


def nb_pages():
    return math.ceil(len(ANNONCES) / PAR_PAGE)


def srcset(pid, prefixe="a"):
    return ", ".join(f"/images/{prefixe}/{pid}-{w}.jpg {w}w" for w in D.LARGEURS)


async def liste(req):
    try:
        n = int(req.query.get("page", 1))
    except ValueError:
        raise web.HTTPBadRequest()
    if not 1 <= n <= nb_pages():
        raise web.HTTPNotFound()
    lot = ANNONCES[(n - 1) * PAR_PAGE: n * PAR_PAGE]
    cartes = "\n".join(f"""      <li class="carte" data-id="{a['id']}">
        <img src="/images/a/{a['photos'][0]}-400.jpg" alt="" width="200" height="150" loading="lazy">
        <h2><a href="/annonce/{a['slug']}">{html.escape(a['titre'])}</a></h2>
        <p class="prix">{fcfa(a['prix'])}</p>
        <p class="vendeur">{html.escape(PARTENAIRES[a['partenaire']]['nom'])}, {a['ville']}</p>
      </li>""" for a in lot)
    prec = f'<a rel="prev" href="/annonces/?page={n - 1}">Page précédente</a>' if n > 1 else ""
    suiv = f'<a rel="next" href="/annonces/?page={n + 1}">Page suivante</a>' if n < nb_pages() else ""
    return page(req, f"Annonces, page {n}", f"""    <h1>Annonces</h1>
    <p class="resultats">{len(ANNONCES)} annonces, page {n} sur {nb_pages()}</p>
    <ul class="annonces">
{cartes}
    </ul>
    <nav class="pagination">{prec} <span>Page {n} sur {nb_pages()}</span> {suiv}</nav>""")


async def annonce(req):
    a = PAR_SLUG.get(req.match_info["slug"])
    if not a:
        raise web.HTTPNotFound()
    p = PARTENAIRES[a["partenaire"]]
    p1 = a["photos"][0]
    ld = {"@context": "https://schema.org", "@type": "Product", "name": a["titre"], "sku": a["id"],
          "isbn": a["isbn"], "image": f"/images/a/{p1}-1200.jpg",
          "offers": {"@type": "Offer", "price": a["prix"], "priceCurrency": "XAF",
                     "itemCondition": a["etat"], "seller": {"@type": "Organization", "name": p["nom"]}}}
    head = f'\n  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    bandeau = ""
    if a["bandeau"] and a["bandeau"]["type"] == "canvas":
        bandeau = f'\n        <canvas class="bandeau" width="380" height="120" data-v="{masque("PROMO|" + G.fcfa(a["bandeau"]["prix"]))}"></canvas>'
    suite = ""
    if len(a["photos"]) > 1:
        suite = f'\n      <div class="galerie-suite" data-annonce="{a["id"]}" data-nb="{len(a["photos"]) - 1}"><p class="attente">Autres photos…</p></div>'
    visuel = masque("Contrôle visuel : " + jeton("visuel:" + a["id"], 8).upper())
    corps = f"""    <article class="annonce" data-id="{a['id']}">
      <div class="visuel">
        <img class="photo-principale" src="/images/a/{p1}-800.jpg" srcset="{srcset(p1)}"
             sizes="(max-width: 700px) 100vw, 560px" width="560" height="420" alt="Photo de l'annonce">{bandeau}
      </div>
      <div class="infos">
        <h1>{html.escape(a['titre'])}</h1>
        <p class="auteur">{html.escape(a['auteur'])}</p>
        <p class="prix">Prix : {fcfa(a['prix'])}</p>
        <p class="etat">État : {a['etat']}</p>
        <p class="vendeur">Vendu par <a href="/partenaire/{p['slug']}">{html.escape(p['nom'])}</a> ({p['ville']})</p>
        <table class="details">
          <tr><th>ISBN</th><td>{a['isbn']}</td></tr>
          <tr><th>Référence</th><td>{a['id']}</td></tr>
          <tr><th>Publiée le</th><td>{a['publiee']}</td></tr>
        </table>
        <p class="description">{html.escape(a['description'])}</p>
      </div>{suite}
      <canvas class="controle-visuel" width="560" height="30" data-v="{visuel}"></canvas>
    </article>
    <script src="/static/annonce.js"></script>"""
    return page(req, a["titre"], corps, head)


async def api_photos(req):
    a = PAR_ID.get(req.match_info["id"])
    if not a:
        raise web.HTTPNotFound()
    await asyncio.sleep(0.4)
    photos = [{"rang": i + 1, "src": f"/images/a/{pid}-800.jpg", "srcset": srcset(pid)}
              for i, pid in enumerate(a["photos"]) if i > 0]
    return web.json_response({"annonce": a["id"], "photos": photos, "controle": jeton(req.path)})


async def partenaires(req):
    items = "\n".join(f'      <li><a href="/partenaire/{p["slug"]}">{html.escape(p["nom"])}</a>, {p["ville"]}</li>'
                      for p in PARTENAIRES.values())
    return page(req, "Partenaires", f"    <h1>Nos libraires partenaires</h1>\n    <ul class=\"partenaires\">\n{items}\n    </ul>")


async def partenaire(req):
    p = PART_SLUG.get(req.match_info["slug"])
    if not p:
        raise web.HTTPNotFound()
    nb = sum(a["partenaire"] == p["id"] for a in ANNONCES)
    imgs = "\n".join(f'        <figure><img src="/images/v/{v}-800.jpg" srcset="{srcset(v, "v")}" sizes="480px" '
                     f'width="480" height="320" alt="{p["ville"]}"><figcaption>{p["ville"]}. Photo : origine inconnue.'
                     f'</figcaption></figure>' for v in p["photos_ville"])
    return page(req, p["nom"], f"""    <section class="partenaire" data-id="{p['id']}">
      <h1>{html.escape(p['nom'])}</h1>
      <p class="adresse">{p['quartier']}, {p['ville']}</p>
      <p class="depuis">Partenaire depuis le {p['depuis']}</p>
      <p>{html.escape(p['description'])}</p>
      <p class="nb-annonces">{nb} annonces en ligne</p>
      <div class="photos-ville">
{imgs}
      </div>
    </section>""")


async def recherche(req):
    q = req.query.get("q", "").lower()
    res = [a for a in ANNONCES if q and q in a["titre"].lower()][:20]
    items = "\n".join(f'      <li><a href="/annonce/{a["slug"]}">{html.escape(a["titre"])}</a></li>' for a in res)
    return page(req, "Recherche", f"    <h1>Recherche : {html.escape(q)}</h1>\n    <ul>\n{items}\n    </ul>")


# ------------------------------------------------------------------ images
@lru_cache(maxsize=64)
def base_photo(pid):
    ph = PHOTOS[pid]
    src = PHOTOS[ph["source"]] if ph["source"] != pid else ph
    return G.photo_livre(src)


@lru_cache(maxsize=900)
def octets_photo(pid, largeur, jour):
    ph = PHOTOS[pid]
    src_id = ph["source"]
    src = PHOTOS[src_id] if src_id != pid else ph
    exif = G.exif_photo(src, jeton("img:" + src_id))
    return G.jpeg(base_photo(src_id), largeur, exif)


@lru_cache(maxsize=60)
def octets_ville(vid, largeur, jour):
    p = VILLE_IMG[vid]
    return G.jpeg(G.vue_ville(vid, p["ville"]), largeur, G.exif_photo({}, jeton("img:" + vid)))


def reponse_image(req, corps):
    etag = '"' + hashlib.sha1(corps).hexdigest()[:20] + '"'
    if etag in req.headers.get("If-None-Match", ""):
        return web.Response(status=304, headers={"ETag": etag})
    return web.Response(body=corps, content_type="image/jpeg", headers={"ETag": etag, "Cache-Control": "no-cache"})


def largeur(req):
    w = int(req.match_info["w"])
    if w not in D.LARGEURS:
        raise web.HTTPNotFound()
    return w


async def image_annonce(req):
    pid = req.match_info["pid"]
    if pid not in PHOTOS:
        raise web.HTTPNotFound()
    corps = await asyncio.to_thread(octets_photo, pid, largeur(req), time.strftime("%Y-%m-%d"))
    return reponse_image(req, corps)


async def image_originale(req):
    pid = req.match_info["pid"]
    if pid not in PHOTOS:
        raise web.HTTPNotFound()
    corps = await asyncio.to_thread(octets_photo, pid, 1600, time.strftime("%Y-%m-%d"))
    return reponse_image(req, corps)


async def image_ville(req):
    vid = req.match_info["vid"]
    if vid not in VILLE_IMG:
        raise web.HTTPNotFound()
    corps = await asyncio.to_thread(octets_ville, vid, largeur(req), time.strftime("%Y-%m-%d"))
    return reponse_image(req, corps)


# ------------------------------------------------------------------ espace partenaire
async def connexion_get(req):
    j = secrets.token_hex(8)
    CSRF.add(j)
    err = '<p class="erreur">Identifiants incorrects.</p>' if "erreur" in req.query else ""
    return page(req, "Connexion", f"""    <h1>Espace partenaire</h1>{err}
    <form method="post" action="/espace/connexion" id="form-connexion">
      <input type="hidden" name="csrf" value="{j}">
      <label>Identifiant <input name="identifiant" id="identifiant"></label>
      <label>Mot de passe <input name="mot_de_passe" id="mot_de_passe" type="password"></label>
      <button type="submit">Se connecter</button>
    </form>""")


async def connexion_post(req):
    f = await req.post()
    if f.get("csrf") not in CSRF:
        raise web.HTTPForbidden(text="Jeton CSRF absent ou invalide")
    CSRF.discard(f.get("csrf"))
    ok = (f.get("identifiant", "").strip().upper() == GROUPE
          and hmac.compare_digest(MOT_DE_PASSE, f.get("mot_de_passe", "")))
    if not ok:
        await asyncio.sleep(1)
        raise web.HTTPFound("/espace/connexion?erreur=1")
    sid = secrets.token_hex(16)
    SESSIONS[sid] = GROUPE
    r = web.HTTPFound("/espace/")
    r.set_cookie("session_vigie", sid, httponly=True, samesite="Lax")
    raise r


async def deconnexion(req):
    SESSIONS.pop(req.cookies.get("session_vigie"), None)
    raise web.HTTPFound("/")


def exige_session(req):
    if req.cookies.get("session_vigie") not in SESSIONS:
        raise web.HTTPFound("/espace/connexion")


async def espace(req):
    exige_session(req)
    return page(req, "Tableau de bord", f"""    <h1>Tableau de bord du groupe {GROUPE}</h1>
    <p><a href="/espace/journaux/">Journaux du serveur</a></p>
    <div id="tableau"><p class="chargement">Chargement des statistiques…</p></div>
    <script src="/static/espace.js"></script>""")


async def api_stats(req):
    exige_session(req)
    if req.headers.get("X-Requested-With") != "fetch":
        return web.json_response({"erreur": "en-tête X-Requested-With manquant"}, status=400)
    await asyncio.sleep(0.3)
    return web.json_response({"groupe": GROUPE, "genere_le": time.strftime("%Y-%m-%dT%H:%M:%S"),
                              "controle": jeton(req.path), "annonces": D.statistiques(GROUPE, ANNONCES)})


async def journaux(req):
    exige_session(req)
    return page(req, "Journaux", """    <h1>Journaux du serveur</h1>
    <ul class="journaux">
      <li><a href="/espace/journaux/acces-2026-11-14.log">Journée du 14 novembre 2026</a></li>
      <li><a href="/espace/journaux/mes-acces.log">Accès de votre groupe (temps réel)</a></li>
    </ul>""")


@lru_cache(maxsize=2)
def journal_14(groupe):
    return D.journal_14_novembre(groupe)[0]


async def journal_incident(req):
    exige_session(req)
    texte = await asyncio.to_thread(journal_14, GROUPE)
    return web.Response(text=texte, content_type="text/plain", charset="utf-8")


async def mes_acces(req):
    exige_session(req)
    lignes = []
    with open(JOURNAL, encoding="utf-8") as f:
        for l in f:
            if l.rstrip().endswith(f'"{GROUPE}"'):
                lignes.append(l.rsplit(" ", 1)[0])
    return web.Response(text="\n".join(lignes[-20000:]) + "\n", content_type="text/plain", charset="utf-8")


# ------------------------------------------------------------------ limite de débit, ETag et journal
SEAUX = {}
LIMITES = {"page": (6.0, 3.0), "image": (12.0, 6.0)}   # rafale, puis requêtes par seconde


@web.middleware
async def intermediaire(req, handler):
    g = qui(req)
    genre = "image" if req.path.startswith("/images/") else "page"
    statique = req.path.startswith("/static/")
    cle = (req.remote, g, genre)
    cap, debit = LIMITES[genre]
    now = time.monotonic()
    jetons, dernier = SEAUX.get(cle, (cap, now))
    jetons = min(cap, jetons + (now - dernier) * debit)
    if not statique and jetons < 1:
        SEAUX[cle] = (jetons, now)
        resp = web.json_response({"erreur": "trop de requêtes"}, status=429, headers={"Retry-After": "2"})
    else:
        if not statique:
            jetons -= 1
        SEAUX[cle] = (jetons, now)
        try:
            resp = await handler(req)
        except web.HTTPException as e:
            resp = e
        if (req.method == "GET" and resp.status == 200 and isinstance(resp, web.Response)
                and not isinstance(resp, web.HTTPException) and resp.body and "ETag" not in resp.headers
                and resp.content_type == "text/html"):
            etag = '"' + hashlib.sha1(resp.body).hexdigest()[:20] + '"'
            if etag in req.headers.get("If-None-Match", ""):
                resp = web.Response(status=304, headers={"ETag": etag})
            else:
                resp.headers["ETag"] = etag
    ua = req.headers.get("User-Agent", "-").replace('"', "'")
    taille = resp.content_length or (len(resp.body) if getattr(resp, "body", None) else 0)
    FJ.write(f'{req.remote} - - [{time.strftime("%d/%b/%Y:%H:%M:%S +0100")}] '
             f'"{req.method} {req.path_qs} HTTP/{req.version.major}.{req.version.minor}" {resp.status} '
             f'{taille} "{req.headers.get("Referer", "-")}" "{ua}" "{g}"\n')
    if isinstance(resp, web.HTTPException):
        raise resp
    return resp


app = web.Application(middlewares=[intermediaire])
app.add_routes([
    web.get("/", accueil), web.get("/robots.txt", robots),
    web.get("/annonces/", liste), web.get("/annonce/{slug}", annonce),
    web.get("/api/annonces/{id}/photos", api_photos),
    web.get("/partenaires/", partenaires), web.get("/partenaire/{slug}", partenaire),
    web.get("/recherche", recherche),
    web.get(r"/images/a/{pid:p[0-9a-f]+}-{w:\d+}.jpg", image_annonce),
    web.get(r"/images/originaux/{pid:p[0-9a-f]+}.jpg", image_originale),
    web.get(r"/images/v/{vid:[0-9a-f]+}-{w:\d+}.jpg", image_ville),
    web.get("/espace/connexion", connexion_get), web.post("/espace/connexion", connexion_post),
    web.get("/espace/deconnexion", deconnexion), web.get("/espace/", espace),
    web.get("/espace/api/statistiques", api_stats), web.get("/espace/journaux/", journaux),
    web.get("/espace/journaux/acces-2026-11-14.log", journal_incident),
    web.get("/espace/journaux/mes-acces.log", mes_acces),
    web.static("/static", ICI / "static"),
])

if __name__ == "__main__":
    mode = "entraînement" if GROUPE == "G00" else f"groupe {GROUPE}"
    port = int(os.environ.get("WOURI_PORT", 8000))
    print(f"Wouri Marketplace ({mode}) : http://127.0.0.1:{port}")
    print(f"Espace partenaire : identifiant {GROUPE}, mot de passe {MOT_DE_PASSE}")
    web.run_app(app, host="127.0.0.1", port=port, access_log=None, print=None)
