"""Envoie le contenu du jour au webhook n8n (variables d'environnement)."""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DONNEES = BASE / "sortie" / "content_du_jour.json"


def main() -> int:
    url = os.environ.get("N8N_WEBHOOK_URL")
    if not url:
        raise SystemExit("Définis N8N_WEBHOOK_URL (ex. http://localhost:5678/webhook/fuwi-nouveau)")
    if not DONNEES.exists():
        raise SystemExit("Lance d'abord : python scripts\\prepare_content.py")

    contenu = json.loads(DONNEES.read_text(encoding="utf-8"))
    charge = {
        "titre": "FU.WI BOOST",
        "version": os.environ.get("VERSION", "2.0"),
        "url": os.environ.get("URL_SITE", ""),
        **contenu,
    }
    requete = urllib.request.Request(
        url,
        data=json.dumps(charge, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(requete, timeout=20) as reponse:
        print(reponse.status, reponse.read().decode("utf-8", "replace"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
