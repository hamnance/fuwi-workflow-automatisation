"""Crée un Reel FU.WI BOOST : visuel 1080x1920 + voix française + MP4.

Tout est local et gratuit : Pillow pour l'image, edge-tts pour la voix, FFmpeg pour la vidéo.
"""

from __future__ import annotations

import argparse
import asyncio
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

DOSSIER_SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(DOSSIER_SCRIPTS))
from prepare_content import preparer  # noqa: E402

BASE = DOSSIER_SCRIPTS.parent
REELS = BASE / "sortie" / "reels"
LARGEUR, HAUTEUR = 1080, 1920


def police(taille: int, gras: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    noms = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if gras
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    noms += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if gras
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for nom in noms:
        if Path(nom).exists():
            return ImageFont.truetype(nom, taille)
    return ImageFont.load_default(taille)


def couper_lignes(texte: str, font, largeur: int, draw: ImageDraw.ImageDraw) -> list[str]:
    lignes: list[str] = []
    courante = ""
    for mot in texte.split():
        essai = (courante + " " + mot).strip()
        if draw.textbbox((0, 0), essai, font=font)[2] <= largeur:
            courante = essai
        else:
            if courante:
                lignes.append(courante)
            courante = mot
    if courante:
        lignes.append(courante)
    return lignes


def creer_image(contenu: dict, destination: Path) -> Path:
    degrade = Image.linear_gradient("L").resize((LARGEUR, HAUTEUR))
    image = ImageOps.colorize(degrade, black=(16, 7, 42), white=(82, 28, 145)).convert("RGBA")

    halo = Image.new("RGBA", (LARGEUR, HAUTEUR), (0, 0, 0, 0))
    h = ImageDraw.Draw(halo)
    h.ellipse((-250, 120, 800, 1150), fill=(138, 74, 230, 55))
    h.ellipse((520, 700, 1450, 1750), fill=(80, 30, 170, 60))
    halo = halo.filter(ImageFilter.GaussianBlur(150))
    image = Image.alpha_composite(image, halo)

    overlay = Image.new("RGBA", (LARGEUR, HAUTEUR), (0, 0, 0, 0))
    o = ImageDraw.Draw(overlay)
    o.rounded_rectangle((60, 1370, LARGEUR - 60, 1755), radius=46, fill=(255, 255, 255, 40))
    o.rounded_rectangle((60, 1370, LARGEUR - 60, 1755), radius=46, outline=(220, 190, 255, 90), width=3)
    image = Image.alpha_composite(image, overlay)

    draw = ImageDraw.Draw(image)
    f_brand = police(84, True)
    f_sous = police(36, False)
    f_citation = police(64, True)
    f_auteur = police(44, False)
    f_label = police(38, True)
    f_defi = police(46, False)
    f_pied = police(28, False)

    def centre(texte: str, y: int, font, couleur) -> None:
        x = (LARGEUR - draw.textbbox((0, 0), texte, font=font)[2]) / 2
        draw.text((x, y), texte, font=font, fill=couleur)

    centre("FU.WI BOOST", 130, f_brand, (255, 255, 255))
    centre("✦ FULL WINNER ✦", 245, f_sous, (214, 181, 255))
    draw.line((180, 330, LARGEUR - 180, 330), fill=(190, 150, 255, 160), width=4)

    lignes = couper_lignes(contenu["citation"], f_citation, LARGEUR - 170, draw)[:10]
    y = 430
    for ligne in lignes:
        centre(ligne, y, f_citation, (255, 255, 255))
        y += 94

    y += 30
    centre("— " + contenu["auteur"], y, f_auteur, (226, 205, 255))

    centre("DÉFI DU JOUR · " + contenu["niveau"].upper(), 1415, f_label, (232, 205, 255))
    y = 1490
    for ligne in couper_lignes(contenu["defi"], f_defi, LARGEUR - 180, draw)[:4]:
        centre(ligne, y, f_defi, (255, 255, 255))
        y += 60

    centre("6453 pensées · 4000 défis · hors ligne · gratuit", 1820, f_pied, (205, 180, 240))

    destination.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(destination, quality=95)
    return destination


async def _voix(texte: str, destination: Path, voix: str) -> None:
    import edge_tts

    paroles = edge_tts.Communicate(texte, voix)
    await paroles.save(str(destination))


def trouver_ffmpeg() -> str | None:
    """FFmpeg système, ou binaire fourni par imageio-ffmpeg (gratuit, sans installation)."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Génère un Reel FU.WI BOOST.")
    parser.add_argument("--humeur", choices=["doux", "neutre", "moyen", "bien", "top"])
    parser.add_argument("--seconds", type=int, default=0, help="Durée (12-22 par défaut)")
    parser.add_argument("--voix", default="fr-FR-DeniseNeural")
    parser.add_argument("--music", help="Fichier audio de fond (MP3/WAV)")
    parser.add_argument("--no-voice", action="store_true")
    args = parser.parse_args()

    contenu = preparer(args.humeur)
    stem = "fuwi-reel-" + contenu["date"]
    png = creer_image(contenu, REELS / (stem + ".png"))
    print("Image :", png)

    audio = None
    if not args.no_voice:
        audio = REELS / (stem + ".mp3")
        try:
            asyncio.run(_voix(
                contenu["citation"] + ". " + contenu["auteur"] + ". Défi du jour : " + contenu["defi"] + ".",
                audio, args.voix,
            ))
            print("Voix  :", audio)
        except Exception as exc:  # réseau indisponible ou edge-tts absent
            print("Voix non générée :", exc)
            audio = None

    if args.music and Path(args.music).exists():
        audio = Path(args.music)
    elif args.music:
        print("Musique introuvable :", args.music)

    ffmpeg = trouver_ffmpeg()
    if not ffmpeg:
        print("FFmpeg manquant -> MP4 non créé. Installe : python -m pip install -r requirements.txt")
        return 0

    duree = args.seconds or min(22, max(12, 6 + len(contenu["citation"].split()) // 2))
    cmd = [ffmpeg, "-y", "-loop", "1", "-framerate", "30", "-i", str(png)]
    if audio and audio.exists():
        cmd += ["-stream_loop", "-1", "-i", str(audio)]

    cmd += [
        "-filter_complex",
        "[0:v]zoompan=z='min(zoom+0.0004,1.08)':d=1:s=1080x1920:fps=30,format=yuv420p[v]",
        "-map", "[v]",
    ]
    if audio and audio.exists():
        cmd += ["-map", "1:a", "-c:a", "aac", "-b:a", "128k"]
    cmd += [
        "-t", str(duree), "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    ]
    if audio and audio.exists():
        cmd.append("-shortest")

    mp4 = REELS / (stem + ".mp4")
    cmd.append(str(mp4))
    subprocess.run(cmd, check=True)
    print("Reel  :", mp4)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
