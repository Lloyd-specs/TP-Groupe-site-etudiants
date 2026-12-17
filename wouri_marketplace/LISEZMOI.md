# Wouri Marketplace : le site de votre TP de groupe

Le groupe héberge lui-même le site, sur la machine d'un de ses membres ou sur une machine virtuelle.

## Installation
    pip install aiohttp pillow

La police DejaVu est utilisée pour les images si elle est installée (Linux : paquet fonts-dejavu).
Sans elle, le site fonctionne avec la police intégrée de Pillow.

## Code du groupe
Créez dans ce dossier un fichier groupe.env contenant le code communiqué par l'enseignant :

    WOURI_GROUPE=G03

Les annonces, les photos et les journaux dépendent de ce code. Sans fichier groupe.env,
le site démarre en mode entraînement (groupe G00).

## Lancement
    python serveur.py

Le site répond sur http://127.0.0.1:8000. Le premier affichage des images peut prendre quelques
secondes : elles sont produites à la demande.

## Espace partenaire
Identifiant : le code du groupe (par exemple G03). Mot de passe : vigie2026.

## Règles
- Ne modifiez pas le code du site.
- La Vigie ne doit ni importer ni lire les fichiers de ce dossier : elle collecte uniquement
  par HTTP ou par un navigateur piloté, comme sur un vrai site.
- Les requêtes de la Vigie portent le User-Agent VigieWouri/1.0 (+CODE_GROUPE; courriel).
- Le journal des accès est écrit dans journal/access.log.

Tout le contenu du site est fictif. Les personnes visibles sur certaines photos n'existent pas.
