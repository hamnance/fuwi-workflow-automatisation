"""Choisit la pensée et le défi du jour depuis mindboost/content.json.

Sorties :
  sortie/content_du_jour.json  (données structurées)
  sortie/legende.txt           (texte prêt à publier)
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]          # workflow-automatisation/
RACINE = Path(__file__).resolve().parents[2]        # Projet par défaut/
CONTENU = RACINE / "mindboost" / "content.json"
SORTIE = BASE / "sortie"

DEFAUT_MOTIVATIONS = [
    {"t": "Garde le courage près de toi quand le doute arrive.", "a": "Ham Nance KAVUD", "g": "Force"},
    {"t": "Avance doucement : chaque pas compte.", "a": "FU.WI BOOST", "g": "Action"},
]
DEFAUT_DEFIS = [
    {"t": "Pose ta main sur ton cœur et respire trois fois.", "l": "doux", "g": "Douceur"},
    {"t": "Écris trois gratitudes dans ton carnet pendant deux minutes.", "l": "normal", "g": "Joie"},
]

NIVEAUX = {
    "doux": ("doux",),
    "neutre": ("normal",),
    "moyen": ("doux", "normal"),
    "bien": ("actif",),
    "top": ("actif",),
}


def _charger() -> dict:
    if CONTENU.exists():
        return json.loads(CONTENU.read_text(encoding="utf-8"))
    print("AVERTISSEMENT : mindboost/content.json introuvable, utilisation d'un jeu réduit.")
    return {"motivations": DEFAUT_MOTIVATIONS, "challenges": DEFAUT_DEFIS}


def _choisir(elements: list, jour: int, niveaux: tuple | None = None) -> dict:
    candidats = [e for e in elements if e.get("l") in niveaux] if niveaux else elements
    if not candidats:
        candidats = elements
    return candidats[jour % len(candidats)]


def preparer(humeur: str | None = None, quand: date | None = None) -> dict:
    """Prépare le contenu du jour et écrit les fichiers de sortie."""
    donnees = _charger()
    jour = quand or date.today()
    graine = (jour - date(2024, 1, 1)).days
    niveaux = NIVEAUX.get((humeur or "").lower())

    motivation = _choisir(donnees["motivations"], graine)
    defi = _choisir(donnees["challenges"], graine + 7, niveaux)

    objet = {
        "date": jour.isoformat(),
        "humeur": humeur or "auto",
        "citation": motivation.get("t", ""),
        "auteur": motivation.get("a", "FU.WI BOOST"),
        "theme": motivation.get("g", ""),
        "defi": defi.get("t", ""),
        "niveau": defi.get("l", ""),
        "defi_theme": defi.get("g", ""),
    }

    SORTIE.mkdir(parents=True, exist_ok=True)
    (SORTIE / "content_du_jour.json").write_text(
        json.dumps(objet, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    legende = (
        "✦ " + objet["citation"] + "\n"
        "— " + objet["auteur"] + "\n\n"
        "🌱 Défi du jour (" + objet["niveau"] + ") : " + objet["defi"] + "\n\n"
        "📲 FU.WI BOOST — 6453 pensées, 4000 défis, gratuit et hors ligne.\n"
        "Petite boîte, grande victoire. 💜\n\n"
        "#FullWinner #FuWiBoost #Motivation #DefiDuJour #PenseeDuJour"
    )
    (SORTIE / "legende.txt").write_text(legende, encoding="utf-8")

    print("Pensée :", objet["citation"])
    print("Défi   :", objet["defi"], "(" + objet["niveau"] + ")")
    print("Fichiers :", SORTIE / "content_du_jour.json", "|", SORTIE / "legende.txt")
    return objet


def main() -> int:
    parser = argparse.ArgumentParser(description="Prépare la pensée et le défi du jour.")
    parser.add_argument("--humeur", choices=sorted(NIVEAUX), help="Adapte le niveau du défi")
    parser.add_argument("--date", help="Date ISO AAAA-MM-JJ (tests)")
    args = parser.parse_args()
    quand = date.fromisoformat(args.date) if args.date else None
    preparer(args.humeur, quand)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
