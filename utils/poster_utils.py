from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

# Chemin de sortie
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "affiche_poster_indisponible.png"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# Format poster cinéma
WIDTH, HEIGHT = 300, 450


from PIL import Image, ImageDraw
from pathlib import Path

# =========================
# CONFIG
# =========================

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "affiche_poster_indisponible.png"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT = 300, 450

# =========================
# COULEURS PAR GENRE
# =========================

GENRE_THEMES = {
    "default": ((60, 45, 30), (255, 220, 120)),   # chaud lumineux
    "comedy": ((45, 35, 30), (220, 190, 140)),  # brun cinéma
    "action": ((35, 40, 55), (255, 180, 60)),    # bleu sombre + orange
    "drama": ((30, 30, 30), (200, 200, 200)),    # noir/gris
    "documentary": ((20, 10, 10), (200, 60, 60)),   # rouge sombre
    "romance": ((70, 30, 45), (255, 160, 190)),  # bordeaux doux + rose vintage
}

# =========================
# CHOIX DU STYLE
# =========================

genre = "default"  # tu peux changer ici ou automatiser plus tard

bg_color, frame_color = GENRE_THEMES.get(genre, GENRE_THEMES["default"])

# =========================
# IMAGE DE BASE
# =========================

img = Image.new("RGB", (WIDTH, HEIGHT), bg_color)
draw = ImageDraw.Draw(img)

# =========================
# 🎞️ BORDURE "FILM REEL"
# =========================

border = 18

# cadre principal
draw.rectangle(
    [border, border, WIDTH - border, HEIGHT - border],
    outline=frame_color,
    width=3
)

# perforations pellicule (gauche + droite)
hole_radius = 5
hole_spacing = 22

for y in range(30, HEIGHT - 30, hole_spacing):
    # gauche
    draw.ellipse(
        [5, y, 5 + hole_radius*2, y + hole_radius*2],
        fill=(10, 10, 10)
    )

    # droite
    draw.ellipse(
        [WIDTH - 5 - hole_radius*2, y, WIDTH - 5, y + hole_radius*2],
        fill=(10, 10, 10)
    )

# =========================
# 📌 TEXTE CENTRÉ
# =========================

title = "CINEVINTAGE"
subtitle = "AFFICHE INDISPONIBLE"

def center_text(draw, text, y, color):
    text_bbox = draw.textbbox((0, 0), text)
    text_width = text_bbox[2] - text_bbox[0]

    x = (WIDTH - text_width) // 2
    draw.text((x, y), text, fill=color)

# position verticale
center_y = HEIGHT // 2

center_text(draw, title, center_y - 20, frame_color)
center_text(draw, subtitle, center_y + 20, (200, 170, 130))

# =========================
# 💾 SAUVEGARDE
# =========================

img.save(OUTPUT_PATH, optimize=True, quality=80)

print(f"✔ Placeholder CineVintage généré : {OUTPUT_PATH}")
