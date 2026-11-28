# Pack d’automatisation FU.WI BOOST — 100 % gratuit

Ce dossier contient un workflow complet : **pensée du jour → visuel IA → voix française → Reel vertical → publication programmée → annonce automatique des Release GitHub**.

## Contenu du pack

| Fichier | Rôle |
|---|---|
| `scripts/prepare_content.py` | Choit une pensée + un défi adapté à l’humeur dans `mindboost/content.json`, écrit `sortie/content_du_jour.json` et `sortie/legende.txt`. |
| `scripts/generate_reel.py` | Crée l’image 1080×1920, la voix off (edge-tts) et le MP4 avec FFmpeg. |
| `scripts/notifier.py` | Envoie le contenu au webhook n8n. |
| `n8n-workflow.json` | Workflow n8n importable : réception → légende → notification Telegram → publication → réponse. |
| `templates/fuwi-release-announce.yml` | À copier dans `.github/workflows/` du dépôt GitHub : annonce automatique à chaque Release. (Le ZIP contient déjà la version au bon emplacement.) |
| `requirements.txt` | Dépendances Python gratuites. |

## 1. Installer une fois

```powershell
winget install Python.Python.3.12
python -m pip install -r workflow-automatisation\requirements.txt
```

`imageio-ffmpeg` fournit FFmpeg automatiquement : **aucune installation système de FFmpeg n’est nécessaire**.
Vérification : `python --version`.

> Laisse ce dossier **à côté de `mindboost/`** : les scripts lisent `mindboost/content.json`.

## 2. Choisir le contenu du jour

```powershell
cd workflow-automatisation
python scripts\prepare_content.py --humeur doux
```

Humeurs acceptées : `doux`, `neutre`, `moyen`, `bien`, `top` (sans option : choix automatique du jour).
Sorties : `sortie/content_du_jour.json` + `sortie/legende.txt` (texte prêt à coller).

## 3. Créer le Reel

```powershell
python scripts\generate_reel.py --humeur doux
```

Sorties dans `sortie/reels/` :
- `fuwi-reel-AAAA-MM-JJ.png` — visuel vertical (image de fond, prête pour les réseaux) ;
- `fuwi-reel-AAAA-MM-JJ.mp3` — voix off française ;
- `fuwi-reel-AAAA-MM-JJ.mp4` — Reel 1080×1920, 12 à 22 s, prêt à publier.

Options utiles : `--seconds 15`, `--voix fr-FR-HenriNeural`, `--music C:\chemin\musique.mp3`, `--no-voice`.

La voix off `edge-tts` demande Internet (service Microsoft gratuit). Si elle échoue, le PNG est quand même créé et la vidéo mute ; relance plus tard. Le PNG et le MP3 restent toujours disponibles.

## 4. Programmer la publication

**Option A — n8n (gratuit, auto-hébergé)**

```powershell
docker run -it --rm --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n n8nio/n8n
```

Ouvre `http://localhost:5678`, puis **Import from file** → `n8n-workflow.json`.
Configure les variables d’environnement de n8n avant de l’activer :

- `TELEGRAM_TOKEN` et `TELEGRAM_CHAT_ID` : notification « Reel prêt » (gratuit avec un bot Telegram) ;
- `PUBLISH_WEBHOOK_URL` : webhook de ton outil de publication (Buffer, Postiz, Make…) ;
- `N8N_WEBHOOK_URL` : URL affichée par le nœud **Webhook FU.WI** (pour l’étape 5).

Si tu n’as pas de bot Telegram, supprime le nœud « Notifier Telegram ».

**Option B — Buffer / Canva (sans serveur)**

Programme manuellement : `sortie/legende.txt` + le MP4. Plan gratuit Buffer ≈ 3 comptes / 10 posts.

⚠️ La publication automatique d’un **Reel Instagram** est souvent limitée sur les offres gratuites (notification plutôt que dépôt réel). Garde une validation manuelle pour Instagram si nécessaire.

## 5. Annoncer automatiquement chaque Release GitHub

1. Copie `templates/fuwi-release-announce.yml` dans `.github/workflows/` **à la racine du dépôt qui contient `mindboost/`**.
2. Dans le dépôt : **Settings → Secrets and variables → Actions → New repository secret** :
   - nom `N8N_WEBHOOK_URL`, valeur = URL du webhook n8n.
3. Crée une Release `v2.1` : le workflow lit la pensée du jour, envoie tout à n8n, qui prépare la légende et la publie.

## 6. Déclencher depuis ton PC

```powershell
$env:N8N_WEBHOOK_URL = "http://localhost:5678/webhook/fuwi-nouveau"
python scripts\notifier.py
```

## Notes gratuité

- Python, FFmpeg (via `imageio-ffmpeg`), Pillow, edge-tts, n8n auto-hébergé, GitHub Actions (dépôt public), Telegram Bot, Cloudflare Pages : **gratuits**.
- Les crédits IA des services tiers (Ideogram, Pika, Kling…) sont **quotidiens et changeants** : à vérifier sur place.
- Ici, l’image est générée **localement avec Pillow** : aucun crédit IA consommé et aucun envoi de tes textes sur Internet.
- Ta promesse « aucun traceur » reste intacte : ce workflow ne lit aucune donnée personnelle de l’app.
