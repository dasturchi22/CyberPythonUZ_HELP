from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import os
from datetime import datetime


def _find_font(candidates):
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


def _load_font(size, bold=False):
    if bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf",
            "C:\\Windows\\Fonts\\arialbd.ttf",
            "C:\\Windows\\Fonts\\seguisb.ttf",
            "arialbd.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
            "C:\\Windows\\Fonts\\segoeui.ttf",
            "arial.ttf",
        ]

    font_path = _find_font(candidates)
    if font_path:
        try:
            return ImageFont.truetype(font_path, size)
        except Exception:
            pass

    return ImageFont.load_default()


def _text_bbox(draw, text, font):
    try:
        return draw.textbbox((0, 0), text, font=font)
    except Exception:
        try:
            w, h = draw.textsize(text, font=font)
            return (0, 0, w, h)
        except Exception:
            return (0, 0, 0, 0)


def _text_size(draw, text, font):
    box = _text_bbox(draw, text, font)
    return box[2] - box[0], box[3] - box[1]


def _fit_font(draw, text, base_size, max_width, bold=True, min_size=16):
    size = base_size
    while size >= min_size:
        font = _load_font(size, bold=bold)
        w, _ = _text_size(draw, text, font)
        if w <= max_width:
            return font
        size -= 2
    return _load_font(min_size, bold=bold)


def _circle_avatar(avatar_path, size):
    if not avatar_path or not os.path.exists(avatar_path):
        return None

    try:
        ava = Image.open(avatar_path).convert("RGBA")
        ava = ImageOps.fit(ava, (size, size), centering=(0.5, 0.5))

        mask = Image.new("L", (size, size), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.ellipse((0, 0, size - 1, size - 1), fill=255)

        ava.putalpha(mask)
        return ava
    except Exception:
        return None


def _draw_label_value(draw, x, y, label, value, label_font, value_font, label_color, value_color, gap=14):
    label_w, label_h = _text_size(draw, label, label_font)
    draw.text((x, y), label, fill=label_color, font=label_font)
    draw.text((x + label_w + gap, y), value, fill=value_color, font=value_font)
    return y + max(label_h, _text_size(draw, value, value_font)[1])


def generate_cyber_card(name, user_id, username, stats, avatar_path=None):
    width, height = 1280, 720
    img = Image.new("RGBA", (width, height), color="#07111f")

    # Background glow
    bg_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    bg_draw = ImageDraw.Draw(bg_layer)
    for i in range(0, height, 24):
        alpha = max(0, 16 - i // 50)
        bg_draw.rectangle([0, i, width, i + 24], fill=(0, 229, 255, alpha))
    bg_layer = bg_layer.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img, bg_layer)

    draw = ImageDraw.Draw(img)

    # Fonts
    f_title = _load_font(66, bold=True)
    f_big = _load_font(46, bold=True)
    f_med = _load_font(34, bold=True)
    f_small = _load_font(28, bold=True)
    f_footer = _load_font(40, bold=True)
    f_footer2 = _load_font(26, bold=False)

    # Panel
    panel_w, panel_h = 1120, 420
    panel_x = (width - panel_w) // 2
    panel_y = (height - panel_h) // 2

    # Glow
    glow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow_layer)
    glow_draw.rounded_rectangle(
        [panel_x, panel_y, panel_x + panel_w, panel_y + panel_h],
        radius=30,
        outline=(0, 229, 255, 255),
        width=12,
    )

    ava_size = 220
    ava_x = panel_x + 60
    ava_y = panel_y + (panel_h - ava_size) // 2

    glow_draw.ellipse(
        [ava_x - 12, ava_y - 12, ava_x + ava_size + 12, ava_y + ava_size + 12],
        outline=(0, 229, 255, 255),
        width=10,
    )
    glow_draw.ellipse(
        [ava_x - 25, ava_y - 25, ava_x + ava_size + 25, ava_y + ava_size + 25],
        outline=(0, 255, 102, 255),
        width=10,
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(15))
    img = Image.alpha_composite(img, glow_layer)

    # Glass panel
    panel_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    panel_draw = ImageDraw.Draw(panel_layer)
    panel_draw.rounded_rectangle(
        [panel_x, panel_y, panel_x + panel_w, panel_y + panel_h],
        radius=30,
        fill=(255, 255, 255, 15),
        outline=(0, 229, 255, 255),
        width=3,
    )
    img = Image.alpha_composite(img, panel_layer)
    draw = ImageDraw.Draw(img)

    # Avatar rings
    draw.ellipse([ava_x - 12, ava_y - 12, ava_x + ava_size + 12, ava_y + ava_size + 12], outline="#00e5ff", width=4)
    draw.ellipse([ava_x - 25, ava_y - 25, ava_x + ava_size + 25, ava_y + ava_size + 25], outline="#00ff66", width=2)

    # Avatar
    ava = _circle_avatar(avatar_path, ava_size)
    if ava is not None:
        img.paste(ava, (ava_x, ava_y), ava)
    else:
        draw.ellipse([ava_x, ava_y, ava_x + ava_size, ava_y + ava_size], fill="#111c2e")
        placeholder_font = _load_font(62, bold=True)
        ph = "?"
        pw, phh = _text_size(draw, ph, placeholder_font)
        draw.text(
            (ava_x + (ava_size - pw) // 2, ava_y + (ava_size - phh) // 2 - 5),
            ph,
            fill="#00e5ff",
            font=placeholder_font,
        )

    # Text area
    text_x = ava_x + ava_size + 60
    text_y = panel_y + 36

    uname = f"@{username}" if username else "Mavjud emas"
    sana = datetime.now().strftime("%d.%m.%Y")
    vaqt = datetime.now().strftime("%H:%M")
    group_count = stats.get("group_count", 0)

    # Dynamic fitting
    name_text = f"NAME: {name}"
    nick_text = f"USERNAME: {uname}"
    id_text = f"ID: {user_id}"

    name_font = _fit_font(draw, name_text, 46, 560, bold=True, min_size=24)
    nick_font = _fit_font(draw, nick_text, 46, 560, bold=True, min_size=24)
    id_font = _fit_font(draw, id_text, 46, 560, bold=True, min_size=24)

    # Main lines
    line1_h = max(_text_size(draw, name_text, name_font)[1], 42)
    line2_h = max(_text_size(draw, nick_text, nick_font)[1], 42)
    line3_h = max(_text_size(draw, id_text, id_font)[1], 42)

    y1 = text_y
    y2 = y1 + line1_h + 16
    y3 = y2 + line2_h + 16

    draw.text((text_x, y1), name_text, fill="#ffffff", font=name_font)
    draw.text((text_x, y2), nick_text, fill="#00e5ff", font=nick_font)
    draw.text((text_x, y3), id_text, fill="#ffffff", font=id_font)

    # Divider
    divider_y = y3 + line3_h + 16
    draw.line([(text_x, divider_y), (text_x + 650, divider_y)], fill="#00ff66", width=3)

    # Bottom block — no overlap
    bottom_y = divider_y + 22

    left_label_font = f_small
    left_value_font = f_small
    right_label_font = f_small
    right_value_font = f_small

    # First row
    row1_label = "GROUPS:"
    row1_value = str(group_count)
    row1_right_label = "STATUS:"
    row1_right_value = "SYSTEM VERIFIED"

    # Fit right value if needed
    right_value_font = _fit_font(draw, row1_right_value, 28, 320, bold=True, min_size=20)

    left1_x = text_x
    right1_x = text_x + 340

    draw.text((left1_x, bottom_y), row1_label, fill="#00ff66", font=left_label_font)
    draw.text((left1_x + _text_size(draw, row1_label, left_label_font)[0] + 14, bottom_y), row1_value, fill="#00ff66", font=left_value_font)

    draw.text((right1_x, bottom_y), row1_right_label, fill="#ffcc00", font=right_label_font)
    draw.text((right1_x + _text_size(draw, row1_right_label, right_label_font)[0] + 14, bottom_y), row1_right_value, fill="#ffcc00", font=right_value_font)

    # Second row — separated and right-aligned date/time
    row2_y = bottom_y + 48

    rank_text = "RANK: KODER (LVL 1)"
    rank_font = _fit_font(draw, rank_text, 30, 500, bold=True, min_size=22)
    draw.text((text_x, row2_y), rank_text, fill="#00e5ff", font=rank_font)

    date_text = sana
    time_text = vaqt
    date_font = _load_font(28, bold=True)
    time_font = _load_font(28, bold=True)

    date_w, _ = _text_size(draw, date_text, date_font)
    time_w, _ = _text_size(draw, time_text, time_font)

    right_edge = text_x + 650
    gap = 28

    draw.text((right_edge - date_w - time_w - gap, row2_y), date_text, fill="#a0aec0", font=date_font)
    draw.text((right_edge - time_w, row2_y), time_text, fill="#a0aec0", font=time_font)

    # Title
    title_text = "XUSH KELIBSIZ!"
    title_font = _fit_font(draw, title_text, 66, 900, bold=True, min_size=42)
    title_w, title_h = _text_size(draw, title_text, title_font)
    draw.text(((width - title_w) // 2, panel_y - 92), title_text, fill="#ffffff", font=title_font)

    # Footer
    foot_main_text = "CyberPythonUZ Help Guruhi"
    foot_main_font = _fit_font(draw, foot_main_text, 42, 900, bold=True, min_size=24)
    foot_w, _ = _text_size(draw, foot_main_text, foot_main_font)
    draw.text(((width - foot_w) // 2, panel_y + panel_h + 34), foot_main_text, fill="#00e5ff", font=foot_main_font)

    foot_sub_text = "Bilim • Xavfsizlik • Hamkorlik"
    foot_sub_font = _fit_font(draw, foot_sub_text, 26, 900, bold=False, min_size=18)
    foot_sub_w, _ = _text_size(draw, foot_sub_text, foot_sub_font)
    draw.text(((width - foot_sub_w) // 2, panel_y + panel_h + 88), foot_sub_text, fill="#a0aec0", font=foot_sub_font)

    output = f"welcome_{user_id}.png"
    img.save(output, "PNG")
    return output
