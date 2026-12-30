# FENOURIA, publication automatique
Chaque jour vers 18 h (heure du Maroc), une tâche programmée du compte Claude lance ce programme sur GitHub : Claude choisit une idée, écrit, met en page, relit, puis la publication part sur @fenouria. Tout est en français et en arabe, sur les images comme dans la légende.

| Jour | Sujet |
|---|---|
| Lundi | Sites web |
| Mardi | Marketing et réseaux sociaux |
| Mercredi | L'IA au quotidien |
| Jeudi | Vidéo promo de son commerce |
| Vendredi | Marque, logo et design |
| Samedi | Actualité IA |
| Dimanche | Google, outils, photo ou FENOURIA, à tour de rôle |

Un jour carrousel, un jour reel : chaque sujet change de format d'une semaine à l'autre. Les pistes de chaque sujet se modifient dans `reglages.json`, partie `themes`.

## Au quotidien
- **Arrêter :** dans `reglages.json`, remplacer `"actif": true` par `"actif": false`. Remettre `true` pour reprendre.
- **Essayer sans publier :** onglet *Actions* → *Publication du jour* → *Run workflow* → mode `essai`. Le résultat est à télécharger en bas de la page.
- **Changer le programme :** `reglages.json`. L'heure se change dans la tâche programmée « Publication @fenouria » du compte Claude.
- **Corriger ce que Claude peut dire de l'agence :** `contenus/faits.md`.
- **Voir ce qui est parti :** `etat/journal.json`.

## Sécurités
- Les actualités viennent uniquement des blogs officiels listés dans `reglages.json` ; la source est citée.
- Les chiffres absents de l'article, les prix et les promesses sont refusés, puis un second passage de Claude relit tout.
- Claude ne dispose d'aucun outil : il écrit du texte, rien d'autre.
- Si Claude ne répond pas, un contenu de `contenus/reserve.json` part à la place. Si la réserve est épuisée, rien n'est publié.
- Une seule publication par jour, vérifiée dans le journal et sur Instagram. Le programme s'arrête si le jeton n'est pas celui de @fenouria.
- En cas de panne, GitHub envoie un e-mail au propriétaire du dépôt.

## Secrets (Settings → Secrets and variables → Actions)
- `IG_TOKEN` : jeton d'un utilisateur système du portefeuille business FENOURIA, sans expiration, autorisations `instagram_basic` et `instagram_content_publish`, limité au compte @fenouria.
- `CLAUDE_CODE_OAUTH_TOKEN` : obtenu avec la commande `claude setup-token`. À refaire quand il expire.

## Fichiers
`publier.py` programme du jour · `redaction.py` écriture et contrôles · `dessin.py` images et vidéo · `instagram.py` publication · `marque/` charte · `audio/` musiques · `tests/` contrôles automatiques.

Musiques composées à partir d'instruments du domaine public (VSCO 2 CE et Sonic Pi, CC0). Polices Schibsted Grotesk et Alexandria (OFL).

## Publier un reel fait à la main
Mettre `reel.mp4` et `couverture.jpg` sur la branche `manuel`, la légende dans `manuel/<nom>/legende.txt`, puis lancer « Publication manuelle ». Le mode `controler` ne publie rien.

## Publier une série de stories
Déposer les fichiers et `liste.json` sur la branche `stories`, puis lancer « Série de stories ».
