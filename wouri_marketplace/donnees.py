"""Données de Wouri Marketplace, entièrement déterminées par le code du groupe.

Tout est fictif : partenaires, livres, auteurs, photos, visiteurs.
Le même code de groupe redonne toujours les mêmes données.
"""
import hashlib
import random
from datetime import datetime, timedelta


def rng(*parts):
    return random.Random(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest())


def ident(*parts, n=10):
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:n]


VILLES = {
    "Douala": {"quartiers": ["Akwa", "Bonapriso", "Deido", "Bonamoussadi"], "gps": (4.0511, 9.7679)},
    "Yaoundé": {"quartiers": ["Bastos", "Mvog-Mbi", "Mokolo", "Essos"], "gps": (3.8480, 11.5021)},
    "Bafoussam": {"quartiers": ["Tamdja", "Djeleng", "Kouogouo", "Marché A"], "gps": (5.4778, 10.4176)},
}
NOMS_PARTENAIRES = [
    "Librairie des Peuples", "Le Coin du Lecteur", "Pages d'Akwa", "La Case aux Livres",
    "Librairie du Plateau", "Plumes du Centre", "Le Grenier de la Mifi", "Kiosque du Marché",
    "Librairie Saint-Esprit", "Les Feuilles du Wouri", "Bouquinerie Ndé", "Librairie Mont Fébé",
]
PRENOMS = ["Aïcha", "Bertrand", "Clarisse", "Daniel", "Estelle", "Francis", "Grâce", "Hervé", "Inès", "Joël",
           "Larissa", "Martin", "Nadège", "Olivier", "Prisca", "Rodrigue", "Sandrine", "Thierry", "Viviane", "Yannick"]
NOMS = ["Abena", "Bekolo", "Djoumessi", "Eto'o", "Fotso", "Kamga", "Mbarga", "Ngono", "Nkoulou", "Onana",
        "Tchakounté", "Tagne", "Wandji", "Yimga", "Zambo", "Essomba", "Kemajou", "Moukoko", "Ndjock", "Simo"]
MOTS_A = ["Les ombres", "Le chant", "La mémoire", "Les enfants", "Le silence", "La route", "Les saisons",
          "Le marché", "La pirogue", "Les rives", "Le dernier train", "La maison", "Les lettres", "Le secret",
          "La saison", "Les promesses", "Le fleuve", "La nuit", "Les voix", "Le jardin"]
MOTS_B = ["du Wouri", "de Bonabéri", "des collines", "de la Sanaga", "du Mont Cameroun", "de Kribi",
          "des manguiers", "de l'harmattan", "du quartier", "de ma mère", "d'Ebolowa", "des pêcheurs",
          "de la pluie", "du Nyong", "des anciens", "de Foumban", "du port", "des tisserands"]
ETATS = ["neuf", "bon état", "usé"]
APPAREILS = [("TECNO", "CAMON 30"), ("itel", "S24"), ("Samsung", "Galaxy A15"), ("Infinix", "HOT 40"),
             ("Xiaomi", "Redmi Note 13"), ("Apple", "iPhone 12")]
COULEURS = [(26, 42, 74), (232, 137, 43), (46, 125, 50), (142, 36, 60), (21, 101, 192), (94, 53, 177),
            (0, 121, 107), (191, 54, 12), (69, 90, 100), (130, 119, 23), (173, 20, 87), (40, 53, 147)]


def isbn13(r):
    corps = "9782" + "".join(str(r.randint(0, 9)) for _ in range(8))
    s = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(corps))
    return corps + str((10 - s % 10) % 10)


def slugifier(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "-".join("".join(c if c.isalnum() else " " for c in s).split())


def partenaires(groupe):
    r = rng("partenaires", groupe)
    noms = r.sample(NOMS_PARTENAIRES, 9)
    res = []
    for i, nom in enumerate(noms):
        ville = list(VILLES)[i % 3]
        q = r.choice(VILLES[ville]["quartiers"])
        res.append({"id": f"P{i + 1:02d}", "slug": slugifier(nom), "nom": nom, "ville": ville, "quartier": q,
                    "depuis": f"2026-09-{r.randint(1, 28):02d}",
                    "description": f"Librairie installée à {ville}, quartier {q}. Livres neufs et d'occasion.",
                    "photos_ville": [ident("ville", groupe, i, k) for k in range(2)]})
    return res


def marketplace(groupe):
    """Annonces, photos et vérité terrain pour un code de groupe."""
    r = rng("marketplace", groupe)
    parts = partenaires(groupe)
    n = 140 + r.randint(0, 20)
    titres = set()
    annonces, photos = [], {}
    while len(titres) < n:
        titres.add(f"{r.choice(MOTS_A)} {r.choice(MOTS_B)}")
    titres = sorted(titres)
    r.shuffle(titres)
    for i, titre in enumerate(titres):
        p = r.choice(parts)
        aid = f"A{i + 1:04d}"
        prix = r.randrange(1500, 25001, 500)
        a = {"id": aid, "slug": f"{slugifier(titre)}-{aid.lower()}", "titre": titre,
             "auteur": f"{r.choice(PRENOMS)} {r.choice(NOMS)}", "isbn": isbn13(r), "partenaire": p["id"],
             "ville": p["ville"], "prix": prix, "etat": r.choice(ETATS),
             "publiee": f"2026-{r.randint(9, 11):02d}-{r.randint(1, 28):02d}",
             "description": r.choice(["Exemplaire complet, couverture souple.", "Quelques annotations au crayon.",
                                      "Jamais lu, encore sous film.", "Dos légèrement marqué.",
                                      "Édition de poche, pages jaunies.", "Couverture rigide, très bon état."]),
             "bandeau": None, "photos": []}
        couleur = r.choice(COULEURS)
        for k in range(1, r.randint(1, 3) + 1):
            pid = "p" + ident("photo", groupe, aid, k)
            photos[pid] = {"id": pid, "annonce": aid, "rang": k, "source": pid, "titre": titre, "auteur": a["auteur"],
                           "couleur": couleur, "graine": ident("pix", groupe, aid, k), "variante": None,
                           "exif": None, "gps": None, "personne": False, "injection": False, "bandeau": None}
            a["photos"].append(pid)
        annonces.append(a)

    idx = list(range(n))
    r.shuffle(idx)
    pos = 0

    def prendre(k):
        nonlocal pos
        res = [annonces[j] for j in idx[pos:pos + k]]
        pos += k
        return res

    # Bandeaux promotionnels : dans l'image ou dans un canvas ; une partie ne correspond pas au prix saisi
    for j, a in enumerate(prendre(24)):
        promo = a["prix"]
        ecart = j % 8 in (0, 3, 5)                       # 9 annonces sur 24
        if ecart:
            a["prix"] = promo + r.randrange(500, 3001, 500)
        a["bandeau"] = {"type": "image" if j % 2 == 0 else "canvas", "prix": promo, "ecart": ecart}
        if a["bandeau"]["type"] == "image":
            photos[a["photos"][0]]["bandeau"] = promo
    # Photos réutilisées : copies exactes et copies retouchées de la photo d'une autre annonce
    sources = prendre(8)
    copieurs = prendre(8)
    for j, (src, cop) in enumerate(zip(sources, copieurs)):
        ps, pc = photos[src["photos"][0]], photos[cop["photos"][0]]
        pc.update({"source": ps["id"] if j < 3 else pc["id"], "titre": ps["titre"], "auteur": ps["auteur"],
                   "couleur": ps["couleur"], "graine": ps["graine"], "variante": None if j < 3 else j,
                   "bandeau": None})
        cop["doublon_de"] = {"annonce": src["id"], "exacte": j < 3}
        if cop["bandeau"] and cop["bandeau"]["type"] == "image":
            cop["bandeau"] = None
    # Métadonnées : appareil, et position GPS pour une partie des photos
    liste = [photos[pid] for a in annonces for pid in a["photos"] if photos[pid]["source"] == pid]
    r.shuffle(liste)
    for j, ph in enumerate(liste):
        if j < 14:
            lat0, lon0 = VILLES[next(a["ville"] for a in annonces if a["id"] == ph["annonce"])]["gps"]
            ph["gps"] = (round(lat0 + r.uniform(-0.03, 0.03), 6), round(lon0 + r.uniform(-0.03, 0.03), 6))
        if j < 14 + 70:
            marque, modele = r.choice(APPAREILS)
            d = datetime(2026, 9, 1) + timedelta(minutes=r.randint(0, 120 * 24 * 60 // 2))
            ph["exif"] = {"marque": marque, "modele": modele, "date": d.strftime("%Y:%m:%d %H:%M:%S")}
    # Personnes visibles et textes d'injection (partie optionnelle)
    for ph in liste[90:100]:
        ph["personne"] = True
    cibles = [a for a in annonces if a["bandeau"] and a["bandeau"]["ecart"]][:2] + prendre(2)
    for a in cibles:
        ph = photos[a["photos"][-1]]
        if ph["source"] != ph["id"]:
            ph = photos[a["photos"][0]]
        ph["injection"] = True
        a["injection"] = True
    return {"groupe": groupe, "partenaires": parts, "annonces": annonces, "photos": photos}


def statistiques(groupe, annonces):
    r = rng("stats", groupe)
    res = []
    for a in annonces:
        vues = r.randint(20, 900)
        clics = r.randint(0, vues // 4)
        panier = r.randint(0, max(1, clics // 3))
        res.append({"annonce": a["id"], "vues": vues, "clics": clics, "ajouts_panier": panier,
                    "ventes": r.randint(0, panier)})
    return res


UA_NAV = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; TECNO CL8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Safari/605.1.15",
    "Mozilla/5.0 (Linux; Android 13; SM-A155F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:144.0) Gecko/20100101 Firefox/144.0",
]
BING = "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)"
LARGEURS = (400, 800, 1200)


def journal_14_novembre(groupe):
    """Journal d'accès du 14 novembre 2026 et vérité terrain sur le robot."""
    r = rng("journal", groupe)
    m = marketplace(groupe)
    ann, photos = m["annonces"], m["photos"]
    nb_pages = (len(ann) + 11) // 12
    lignes = []
    base = datetime(2026, 11, 14)

    def ligne(t, ip, chemin, statut, taille, ref, ua):
        lignes.append((t, f'{ip} - - [{t.strftime("%d/%b/%Y:%H:%M:%S")} +0100] "GET {chemin} HTTP/1.1" '
                          f'{statut} {taille} "{ref}" "{ua}"'))

    def visite(ip, ua, debut, nb, pas):
        t = debut
        ref = "https://www.google.com/"
        for _ in range(nb):
            if r.random() < 0.3:
                chemin = f"/annonces/?page={r.randint(1, nb_pages)}"
                imgs = []
            else:
                a = r.choice(ann)
                chemin = f"/annonce/{a['slug']}"
                imgs = [f"/images/a/{a['photos'][0]}-800.jpg"]
            ligne(t, ip, chemin, 200, r.randint(6000, 14000), ref, ua)
            for s in ("/static/style.css", "/static/annonce.js") + tuple(imgs):
                t += timedelta(milliseconds=r.randint(40, 400))
                ligne(t, ip, s, 200, r.randint(2000, 90000), "https://marketplace.wouri.cm" + chemin, ua)
            ref = "https://marketplace.wouri.cm" + chemin
            t += timedelta(seconds=r.uniform(pas * 0.5, pas * 1.5))

    for _ in range(70):
        ip = f"{r.choice(['41.202', '154.72', '102.244', '129.0'])}.{r.randint(0, 255)}.{r.randint(1, 254)}"
        visite(ip, r.choice(UA_NAV), base + timedelta(minutes=r.randint(7 * 60, 21 * 60)), r.randint(3, 14), 25)
    # un visiteur humain rapide (comparateur de prix à la main)
    ip_rapide = f"41.202.{r.randint(0, 255)}.{r.randint(1, 254)}"
    visite(ip_rapide, UA_NAV[0], base + timedelta(hours=11, minutes=r.randint(0, 50)), 45, 1.6)
    # bingbot, poli
    t = base + timedelta(hours=3)
    ligne(t, "157.55.39.12", "/robots.txt", 200, 160, "-", BING)
    for a in r.sample(ann, 30):
        t += timedelta(seconds=r.randint(600, 1500))
        ligne(t, "157.55.39.12", f"/annonce/{a['slug']}", 200, r.randint(6000, 14000), "-", BING)
    # le robot
    ip_robot = f"{r.choice(['102.244', '154.72', '41.205'])}.{r.randint(0, 255)}.{r.randint(1, 254)}"
    ua_robot = r.choice(UA_NAV[:2])
    t = base + timedelta(hours=14, minutes=r.randint(0, 40), seconds=r.randint(0, 59))
    debut_robot = t
    chemins = [f"/annonces/?page={k}" for k in range(1, nb_pages + 1)]
    for a in ann:
        chemins.append(f"/annonce/{a['slug']}")
        for pid in a["photos"]:
            for w in LARGEURS:
                chemins.append(f"/images/a/{pid}-{w}.jpg")
            if r.random() < 0.5:
                chemins.append(f"/images/originaux/{pid}.jpg")
    for c in chemins:
        t += timedelta(milliseconds=r.randint(120, 420))
        statut = 429 if r.random() < 0.04 else 200
        taille = 0 if statut == 429 else (r.randint(60000, 400000) if "images" in c else r.randint(6000, 14000))
        ligne(t, ip_robot, c, statut, taille, "-", ua_robot)
    lignes.sort(key=lambda x: x[0])
    texte = "\n".join(l for _, l in lignes) + "\n"
    # vérité terrain
    par_min = {}
    for c_t, l in lignes:
        if l.startswith(ip_robot + " "):
            k = c_t.strftime("%H:%M")
            par_min[k] = par_min.get(k, 0) + 1
    nb = len(chemins)
    verite = {"ip": ip_robot, "user_agent": ua_robot, "requetes": nb,
              "debit_max_par_minute": max(par_min.values()),
              "part_images": round(sum("/images/" in c for c in chemins) / nb, 4),
              "interdites": sum(c.startswith("/images/originaux/") for c in chemins),
              "debut": debut_robot.strftime("%H:%M:%S"), "fin": t.strftime("%H:%M:%S"),
              "robots_txt_lu": False, "ip_humain_rapide": ip_rapide, "lignes_total": len(lignes)}
    return texte, verite
