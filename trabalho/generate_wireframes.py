"""
Generate 3 wireframe/prototype images for the "Water Shake" Android app.
Run: python generate_wireframes.py
Requires: Pillow (pip install Pillow)
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

# --- Configuration ---
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
W, H = 720, 1480  # 2x resolution for quality (360x740 logical)

# Colors
WHITE = (255, 255, 255)
BG = (245, 245, 245)
CARD_BG = (255, 255, 255)
BLUE = (33, 150, 243)         # #2196F3
BLUE_LIGHT = (187, 222, 251)  # light blue
BLUE_DARK = (25, 118, 210)
GRAY_TEXT = (97, 97, 97)
GRAY_LIGHT = (224, 224, 224)
GRAY_MED = (158, 158, 158)
GRAY_DARK = (66, 66, 66)
DIM_OVERLAY = (0, 0, 0, 120)
BLACK = (0, 0, 0)
GREEN_ACCENT = (76, 175, 80)
NOTIF_BG = (30, 30, 30)
NOTIF_CARD = (50, 50, 50)
STATUS_BAR = (230, 230, 230)

# --- Font Loading ---
def load_fonts():
    font_paths = [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
    ]
    bold_paths = [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
    ]
    light_paths = [
        "C:/Windows/Fonts/segoeuil.ttf",
        "C:/Windows/Fonts/ariali.ttf",
        "C:/Windows/Fonts/calibril.ttf",
    ]

    regular = None
    bold = None
    light = None

    for p in font_paths:
        if os.path.exists(p):
            regular = p
            break
    for p in bold_paths:
        if os.path.exists(p):
            bold = p
            break
    for p in light_paths:
        if os.path.exists(p):
            light = p
            break

    if not regular:
        print("WARNING: No system font found, using default")

    def make(size, style="regular"):
        path = {"regular": regular, "bold": bold or regular, "light": light or regular}.get(style, regular)
        if path:
            return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    return make

make_font = load_fonts()

# --- Drawing Helpers ---
def rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    """Draw a rounded rectangle."""
    x0, y0, x1, y1 = xy
    r = radius
    # Use pieslice for corners + rectangles for fill
    if fill:
        draw.rectangle([x0 + r, y0, x1 - r, y1], fill=fill)
        draw.rectangle([x0, y0 + r, x1, y1 - r], fill=fill)
        draw.pieslice([x0, y0, x0 + 2*r, y0 + 2*r], 180, 270, fill=fill)
        draw.pieslice([x1 - 2*r, y0, x1, y0 + 2*r], 270, 360, fill=fill)
        draw.pieslice([x0, y1 - 2*r, x0 + 2*r, y1], 90, 180, fill=fill)
        draw.pieslice([x1 - 2*r, y1 - 2*r, x1, y1], 0, 90, fill=fill)
    if outline:
        draw.arc([x0, y0, x0 + 2*r, y0 + 2*r], 180, 270, fill=outline, width=width)
        draw.arc([x1 - 2*r, y0, x1, y0 + 2*r], 270, 360, fill=outline, width=width)
        draw.arc([x0, y1 - 2*r, x0 + 2*r, y1], 90, 180, fill=outline, width=width)
        draw.arc([x1 - 2*r, y1 - 2*r, x1, y1], 0, 90, fill=outline, width=width)
        draw.line([x0 + r, y0, x1 - r, y0], fill=outline, width=width)
        draw.line([x0 + r, y1, x1 - r, y1], fill=outline, width=width)
        draw.line([x0, y0 + r, x0, y1 - r], fill=outline, width=width)
        draw.line([x1, y0 + r, x1, y1 - r], fill=outline, width=width)

def draw_phone_frame(draw, w, h):
    """Draw phone outline border."""
    rounded_rect(draw, [8, 8, w-8, h-8], 40, outline=GRAY_MED, width=4)
    # Status bar area
    draw.rectangle([10, 10, w-10, 60], fill=STATUS_BAR)
    # Status bar elements
    f_small = make_font(22, "regular")
    draw.text((30, 18), "12:00", fill=GRAY_DARK, font=f_small)
    # Battery / wifi icons (simplified)
    draw.rectangle([w-100, 28, w-60, 44], outline=GRAY_DARK, width=2)
    draw.rectangle([w-98, 30, w-78, 42], fill=GREEN_ACCENT)
    draw.rectangle([w-58, 22, w-56, 28], fill=GRAY_DARK)  # antenna
    # Small circles for signal
    for i in range(3):
        cx = w - 150 + i * 14
        draw.ellipse([cx, 30, cx+10, 40], fill=GRAY_DARK)

def draw_water_drop(draw, cx, cy, size, color=BLUE):
    """Draw a simplified water drop icon."""
    s = size
    # Teardrop shape using polygon + ellipse
    points = [
        (cx, cy - s),           # top point
        (cx - s*0.6, cy + s*0.1),
        (cx - s*0.5, cy + s*0.5),
        (cx, cy + s*0.7),
        (cx + s*0.5, cy + s*0.5),
        (cx + s*0.6, cy + s*0.1),
    ]
    draw.polygon(points, fill=color)
    # Round bottom
    draw.ellipse([cx - s*0.55, cy - s*0.05, cx + s*0.55, cy + s*0.7], fill=color)

def center_text(draw, text, y, font, fill, width):
    """Draw centered text."""
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    x = (width - tw) // 2
    draw.text((x, y), text, fill=fill, font=font)

def text_width(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]

def text_height(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[3] - bbox[1]

# =====================================================
# IMAGE 1: Main Screen Wireframe
# =====================================================
def create_main_screen():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_phone_frame(draw, W, H)

    # Fonts
    f_title = make_font(52, "bold")
    f_subtitle = make_font(28, "regular")
    f_big = make_font(72, "bold")
    f_med = make_font(30, "regular")
    f_med_bold = make_font(30, "bold")
    f_small = make_font(24, "regular")
    f_card_title = make_font(28, "bold")
    f_value = make_font(44, "bold")
    f_label = make_font(22, "regular")
    f_toggle = make_font(26, "bold")
    f_percent = make_font(40, "bold")

    y = 80

    # --- Title Area ---
    # Water drop icon
    draw_water_drop(draw, W//2, y + 50, 35, BLUE)
    y += 100
    center_text(draw, "Water Shake", y, f_title, BLUE_DARK, W)
    y += 60
    center_text(draw, "Hidratacao inteligente", y, f_subtitle, GRAY_MED, W)
    y += 60

    # --- Circular Progress Indicator ---
    circle_cx, circle_cy = W // 2, y + 190
    circle_r = 160

    # Outer ring background
    draw.arc(
        [circle_cx - circle_r, circle_cy - circle_r, circle_cx + circle_r, circle_cy + circle_r],
        0, 360, fill=GRAY_LIGHT, width=18
    )
    # Progress arc (60% = 216 degrees, starting from top = -90)
    draw.arc(
        [circle_cx - circle_r, circle_cy - circle_r, circle_cx + circle_r, circle_cy + circle_r],
        -90, -90 + 216, fill=BLUE, width=18
    )

    # Inner circle fill
    inner_r = circle_r - 28
    draw.ellipse(
        [circle_cx - inner_r, circle_cy - inner_r, circle_cx + inner_r, circle_cy + inner_r],
        fill=WHITE
    )

    # Text inside circle
    center_text(draw, "1200ml", circle_cy - 45, f_big, BLUE_DARK, W)
    center_text(draw, "Meta: 2000ml", circle_cy + 35, f_small, GRAY_MED, W)
    center_text(draw, "60%", circle_cy + 70, f_percent, BLUE, W)

    y = circle_cy + circle_r + 40

    # --- Card: Modo de registro ---
    card_x0, card_x1 = 40, W - 40
    card_y0 = y
    card_h = 160
    rounded_rect(draw, [card_x0, card_y0, card_x1, card_y0 + card_h], 20, fill=CARD_BG, outline=GRAY_LIGHT, width=2)

    draw.text((card_x0 + 30, card_y0 + 20), "Modo de registro", fill=GRAY_DARK, font=f_card_title)

    # Toggle buttons: [Copo] [Garrafa]
    btn_y = card_y0 + 70
    btn_h = 60
    mid = W // 2

    # Copo button (selected - filled blue)
    rounded_rect(draw, [card_x0 + 30, btn_y, mid - 10, btn_y + btn_h], 14, fill=BLUE)
    t = "Copo"
    tw = text_width(draw, t, f_toggle)
    draw.text(((card_x0 + 30 + mid - 10) // 2 - tw // 2, btn_y + 14), t, fill=WHITE, font=f_toggle)

    # Garrafa button (unselected - outlined)
    rounded_rect(draw, [mid + 10, btn_y, card_x1 - 30, btn_y + btn_h], 14, fill=WHITE, outline=BLUE, width=3)
    t = "Garrafa"
    tw = text_width(draw, t, f_toggle)
    draw.text(((mid + 10 + card_x1 - 30) // 2 - tw // 2, btn_y + 14), t, fill=BLUE, font=f_toggle)

    y = card_y0 + card_h + 24

    # --- Two stat cards side by side ---
    stat_h = 120
    gap = 20
    stat_w = (card_x1 - card_x0 - gap) // 2

    # Left card: Copos: 6
    sx0 = card_x0
    rounded_rect(draw, [sx0, y, sx0 + stat_w, y + stat_h], 16, fill=CARD_BG, outline=GRAY_LIGHT, width=2)
    # Small water drop icon
    draw_water_drop(draw, sx0 + 40, y + 35, 14, BLUE)
    draw.text((sx0 + 60, y + 22), "Copos", fill=GRAY_MED, font=f_small)
    center_text_x = sx0 + stat_w // 2
    draw.text((center_text_x - 20, y + 58), "6", fill=BLUE_DARK, font=f_value)

    # Right card: Ultima: 14:30
    sx0r = card_x0 + stat_w + gap
    rounded_rect(draw, [sx0r, y, sx0r + stat_w, y + stat_h], 16, fill=CARD_BG, outline=GRAY_LIGHT, width=2)
    # Clock icon (simple circle)
    draw.ellipse([sx0r + 28, y + 24, sx0r + 52, y + 48], outline=BLUE, width=2)
    draw.line([sx0r + 40, y + 30, sx0r + 40, y + 38], fill=BLUE, width=2)
    draw.line([sx0r + 40, y + 38, sx0r + 48, y + 38], fill=BLUE, width=2)
    draw.text((sx0r + 60, y + 22), "Ultima", fill=GRAY_MED, font=f_small)
    draw.text((sx0r + stat_w // 2 - 50, y + 58), "14:30", fill=BLUE_DARK, font=f_value)

    y += stat_h + 24

    # --- Card: Modo continuo ---
    card_h2 = 110
    rounded_rect(draw, [card_x0, y, card_x1, y + card_h2], 20, fill=CARD_BG, outline=GRAY_LIGHT, width=2)

    draw.text((card_x0 + 30, y + 20), "Modo continuo", fill=GRAY_DARK, font=f_card_title)
    draw.text((card_x0 + 30, y + 58), "Detectar agitacao automaticamente", fill=GRAY_MED, font=f_small)

    # Toggle switch (ON state)
    sw_x = card_x1 - 100
    sw_y = y + 35
    sw_w, sw_h = 60, 32
    rounded_rect(draw, [sw_x, sw_y, sw_x + sw_w, sw_y + sw_h], 16, fill=BLUE)
    # Thumb
    draw.ellipse([sw_x + sw_w - 30, sw_y + 2, sw_x + sw_w - 2, sw_y + 30], fill=WHITE)

    y += card_h2 + 24

    # --- FAB Button (bottom right) ---
    fab_cx = W - 100
    fab_cy = H - 100
    fab_r = 48
    draw.ellipse([fab_cx - fab_r, fab_cy - fab_r, fab_cx + fab_r, fab_cy + fab_r], fill=BLUE)
    # Shadow effect
    draw.ellipse([fab_cx - fab_r + 4, fab_cy - fab_r + 4, fab_cx + fab_r + 4, fab_cy + fab_r + 4], fill=(0, 0, 0, 30))
    draw.ellipse([fab_cx - fab_r, fab_cy - fab_r, fab_cx + fab_r, fab_cy + fab_r], fill=BLUE)
    # Refresh icon (simplified circular arrows)
    draw.arc([fab_cx - 20, fab_cy - 20, fab_cx + 20, fab_cy + 20], -60, 180, fill=WHITE, width=4)
    draw.arc([fab_cx - 20, fab_cy - 20, fab_cx + 20, fab_cy + 20], 120, 360, fill=WHITE, width=4)
    # Arrow tips
    draw.polygon([(fab_cx + 16, fab_cy - 20), (fab_cx + 24, fab_cy - 8), (fab_cx + 8, fab_cy - 8)], fill=WHITE)
    draw.polygon([(fab_cx - 16, fab_cy + 20), (fab_cx - 24, fab_cy + 8), (fab_cx - 8, fab_cy + 8)], fill=WHITE)

    # --- Bottom navigation hint ---
    nav_y = H - 30
    draw.rectangle([W//2 - 60, nav_y - 6, W//2 + 60, nav_y], fill=GRAY_DARK)

    path = os.path.join(OUTPUT_DIR, "wireframe_tela_principal.png")
    img.save(path, "PNG", quality=95)
    print(f"Saved: {path}")

# =====================================================
# IMAGE 2: Notification Wireframe
# =====================================================
def create_notification():
    nw, nh = 720, 400  # 2x of 360x200
    img = Image.new("RGB", (nw, nh), NOTIF_BG)
    draw = ImageDraw.Draw(img)

    # Phone frame
    rounded_rect(draw, [4, 4, nw-4, nh-4], 24, outline=GRAY_MED, width=3)

    # Fonts
    f_time = make_font(24, "regular")
    f_notif_title = make_font(26, "bold")
    f_notif_body = make_font(22, "regular")
    f_notif_action = make_font(24, "bold")
    f_app = make_font(20, "regular")

    # Status bar
    draw.rectangle([6, 6, nw-6, 56], fill=(20, 20, 20))
    draw.text((24, 16), "12:00", fill=(200, 200, 200), font=f_time)
    # Battery
    draw.rectangle([nw-90, 22, nw-55, 38], outline=(180, 180, 180), width=2)
    draw.rectangle([nw-88, 24, nw-70, 36], fill=GREEN_ACCENT)

    y = 70

    # --- Notification 1: Shake detected ---
    notif_x0, notif_x1 = 24, nw - 24
    notif_h = 140
    rounded_rect(draw, [notif_x0, y, notif_x1, y + notif_h], 16, fill=NOTIF_CARD)

    # App icon placeholder (small blue circle with drop)
    icon_r = 16
    draw.ellipse([notif_x0 + 20, y + 16, notif_x0 + 20 + icon_r*2, y + 16 + icon_r*2], fill=BLUE)
    draw_water_drop(draw, notif_x0 + 20 + icon_r, y + 16 + icon_r, 8, WHITE)

    draw.text((notif_x0 + 60, y + 16), "Water Shake", fill=WHITE, font=f_notif_title)
    draw.text((notif_x1 - 100, y + 20), "agora", fill=GRAY_MED, font=f_app)

    draw.text((notif_x0 + 60, y + 52), "Agitacao detectada!", fill=(220, 220, 220), font=f_notif_body)
    draw.text((notif_x0 + 60, y + 80), "Deseja registrar +200ml?", fill=(180, 180, 180), font=f_notif_body)

    # Action button
    btn_y = y + notif_h - 4
    rounded_rect(draw, [notif_x0, btn_y, notif_x0 + 240, btn_y + 44], 12, fill=(40, 70, 120))
    draw.text((notif_x0 + 24, btn_y + 8), "Sim, +200ml!", fill=BLUE_LIGHT, font=f_notif_action)

    y += notif_h + 54

    # --- Notification 2: Persistent monitoring ---
    notif_h2 = 90
    rounded_rect(draw, [notif_x0, y, notif_x1, y + notif_h2], 16, fill=NOTIF_CARD)

    # Icon
    draw.ellipse([notif_x0 + 20, y + 16, notif_x0 + 20 + icon_r*2, y + 16 + icon_r*2], fill=BLUE)
    draw_water_drop(draw, notif_x0 + 20 + icon_r, y + 16 + icon_r, 8, WHITE)

    draw.text((notif_x0 + 60, y + 14), "Water Shake", fill=WHITE, font=f_notif_title)
    draw.text((notif_x1 - 120, y + 18), "em curso", fill=GRAY_MED, font=f_app)

    draw.text((notif_x0 + 60, y + 50), "Monitorando... 1200/2000ml (60%)", fill=(180, 180, 180), font=f_notif_body)

    # Small progress bar
    bar_y = y + notif_h2 - 8
    draw.rectangle([notif_x0, bar_y, notif_x1, bar_y + 4], fill=(60, 60, 60))
    bar_fill_w = int((notif_x1 - notif_x0) * 0.6)
    draw.rectangle([notif_x0, bar_y, notif_x0 + bar_fill_w, bar_y + 4], fill=BLUE)

    path = os.path.join(OUTPUT_DIR, "wireframe_notificacao.png")
    img.save(path, "PNG", quality=95)
    print(f"Saved: {path}")

# =====================================================
# IMAGE 3: Dialog Wireframe
# =====================================================
def create_dialog():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # First, draw a simplified version of the main screen (will be dimmed)
    draw_phone_frame(draw, W, H)

    f_title = make_font(52, "bold")
    f_subtitle = make_font(28, "regular")
    f_big = make_font(72, "bold")
    f_small = make_font(24, "regular")
    f_percent = make_font(40, "bold")
    f_card_title = make_font(28, "bold")

    # Simplified main screen content
    draw_water_drop(draw, W//2, 130, 35, BLUE)
    center_text(draw, "Water Shake", 180, f_title, BLUE_DARK, W)
    center_text(draw, "Hidratacao inteligente", 240, f_subtitle, GRAY_MED, W)

    # Simplified circle
    circle_cx, circle_cy = W // 2, 490
    circle_r = 160
    draw.arc(
        [circle_cx - circle_r, circle_cy - circle_r, circle_cx + circle_r, circle_cy + circle_r],
        0, 360, fill=GRAY_LIGHT, width=18
    )
    draw.arc(
        [circle_cx - circle_r, circle_cy - circle_r, circle_cx + circle_r, circle_cy + circle_r],
        -90, -90 + 216, fill=BLUE, width=18
    )
    inner_r = circle_r - 28
    draw.ellipse(
        [circle_cx - inner_r, circle_cy - inner_r, circle_cx + inner_r, circle_cy + inner_r],
        fill=WHITE
    )
    center_text(draw, "1200ml", circle_cy - 45, f_big, BLUE_DARK, W)
    center_text(draw, "Meta: 2000ml", circle_cy + 35, f_small, GRAY_MED, W)
    center_text(draw, "60%", circle_cy + 70, f_percent, BLUE, W)

    # Cards below (simplified)
    card_x0, card_x1 = 40, W - 40
    cy = 700
    rounded_rect(draw, [card_x0, cy, card_x1, cy + 120], 20, fill=CARD_BG, outline=GRAY_LIGHT, width=2)
    draw.text((card_x0 + 30, cy + 20), "Modo de registro", fill=GRAY_DARK, font=f_card_title)

    # --- Apply dim overlay ---
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.rectangle([0, 0, W, H], fill=(0, 0, 0, 130))
    img = img.convert("RGBA")
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    # --- Dialog Box ---
    f_dialog_title = make_font(36, "bold")
    f_dialog_label = make_font(26, "regular")
    f_dialog_input = make_font(34, "regular")
    f_dialog_btn = make_font(28, "bold")

    dlg_w = 560
    dlg_h = 340
    dlg_x0 = (W - dlg_w) // 2
    dlg_y0 = (H - dlg_h) // 2 - 40
    dlg_x1 = dlg_x0 + dlg_w
    dlg_y1 = dlg_y0 + dlg_h

    # Dialog shadow
    shadow_off = 8
    rounded_rect(draw, [dlg_x0 + shadow_off, dlg_y0 + shadow_off, dlg_x1 + shadow_off, dlg_y1 + shadow_off], 24, fill=(0, 0, 0, 80))

    # Dialog background
    rounded_rect(draw, [dlg_x0, dlg_y0, dlg_x1, dlg_y1], 24, fill=WHITE)

    # Title
    draw.text((dlg_x0 + 36, dlg_y0 + 30), "Definir Meta Diaria", fill=GRAY_DARK, font=f_dialog_title)

    # Divider
    draw.line([dlg_x0 + 20, dlg_y0 + 85, dlg_x1 - 20, dlg_y0 + 85], fill=GRAY_LIGHT, width=2)

    # Label
    draw.text((dlg_x0 + 36, dlg_y0 + 100), "Meta em ml:", fill=GRAY_MED, font=f_dialog_label)

    # Input field
    inp_y = dlg_y0 + 140
    rounded_rect(draw, [dlg_x0 + 36, inp_y, dlg_x1 - 36, inp_y + 60], 12, fill=BG, outline=BLUE, width=3)
    draw.text((dlg_x0 + 56, inp_y + 10), "2000", fill=GRAY_DARK, font=f_dialog_input)
    # Cursor line
    cursor_x = dlg_x0 + 56 + text_width(draw, "2000", f_dialog_input) + 4
    draw.line([cursor_x, inp_y + 10, cursor_x, inp_y + 48], fill=BLUE, width=2)

    # "ml" suffix
    draw.text((dlg_x1 - 80, inp_y + 14), "ml", fill=GRAY_MED, font=f_dialog_label)

    # Buttons
    btn_y = dlg_y1 - 70

    # Cancelar button
    cancel_text = "Cancelar"
    ct_w = text_width(draw, cancel_text, f_dialog_btn)
    cancel_x = dlg_x0 + dlg_w // 2 - ct_w - 50
    draw.text((cancel_x, btn_y), cancel_text, fill=GRAY_MED, font=f_dialog_btn)

    # Salvar button
    save_text = "Salvar"
    sv_w = text_width(draw, save_text, f_dialog_btn)
    save_x = dlg_x0 + dlg_w // 2 + 50
    rounded_rect(draw, [save_x - 16, btn_y - 10, save_x + sv_w + 16, btn_y + 38], 12, fill=BLUE)
    draw.text((save_x, btn_y), save_text, fill=WHITE, font=f_dialog_btn)

    # Convert back to RGB for saving
    img = img.convert("RGB")

    path = os.path.join(OUTPUT_DIR, "wireframe_dialog_meta.png")
    img.save(path, "PNG", quality=95)
    print(f"Saved: {path}")


# =====================================================
# Main
# =====================================================
if __name__ == "__main__":
    print(f"Output directory: {OUTPUT_DIR}")
    print("Generating wireframes...")
    create_main_screen()
    create_notification()
    create_dialog()
    print("Done! All 3 wireframes generated.")
