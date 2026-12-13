"""Render CourtGate demo scenes (1080x1920) for ffmpeg assembly."""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BG = (10, 12, 24)
FG = (240, 244, 255)
MUT = (150, 160, 190)
ACC = (57, 201, 177)
WARN = (255, 176, 66)
RED = (255, 99, 99)
CARD = (20, 25, 45)

B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(p, s):
    return ImageFont.truetype(p, s)


def base():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i in range(H):
        t = i / H
        d.line([(0, i), (W, i)], fill=(int(10 + 14 * t), int(12 + 10 * t), int(24 + 30 * t)))
    return img, d


def center(d, y, text, f, fill=FG, spacing=14):
    for line in text.split("\n"):
        w = d.textlength(line, font=f)
        d.text(((W - w) / 2, y), line, font=f, fill=fill)
        y += f.size + spacing
    return y


def wrap_center(d, y, text, f, fill=FG, width=26, spacing=16):
    for para in text.split("\n"):
        for line in textwrap.wrap(para, width=width):
            y = center(d, y, line, f, fill, spacing)
    return y


def logos(img, d, y=150):
    """Three logos: Internet Court + GenLayer favicons, Certisyn wordmark."""
    try:
        ic = Image.open("assets/internetcourt.org.ico").convert("RGBA")
        ic.thumbnail((110, 110))
        img.paste(ic, (120, y), ic)
    except Exception:
        pass
    try:
        gl = Image.open("assets/genlayer.com.ico").convert("RGBA").resize((96, 96), Image.NEAREST)
        img.paste(gl, (470, y + 6), gl)
    except Exception:
        pass
    d.text((120, y + 125), "Internet\nCourt", font=font(B, 34), fill=FG)
    d.text((440, y + 125), "GenLayer", font=font(B, 34), fill=FG)
    # Certisyn: shield-ish mark + wordmark (no favicon published)
    d.rounded_rectangle([790, y, 900, y + 110], 24, outline=ACC, width=6)
    d.text((818, y + 22), "C", font=font(B, 64), fill=ACC)
    d.text((770, y + 125), "Certisyn", font=font(B, 34), fill=FG)
    d.text((330, y + 30), "×", font=font(B, 56), fill=MUT)
    d.text((650, y + 30), "×", font=font(B, 56), fill=MUT)
    return y + 260


def card(d, y, h, outline=(45, 55, 90)):
    d.rounded_rectangle([70, y, W - 70, y + h], 28, fill=CARD, outline=outline, width=3)
    return y


def mono_lines(d, x, y, lines, size=33, lh=52):
    for text, color in lines:
        d.text((x, y), text, font=font(M, size), fill=color)
        y += lh
    return y


scenes = []

# 1 title
img, d = base(); y = logos(img, d, 170)
y = center(d, y + 90, "CourtGate", font(B, 128))
y = center(d, y + 10, "Verify before you pay.", font(B, 58), ACC)
y = wrap_center(d, y + 70, "Agent escrow gated by independent verification, adjudicated by a validator jury.", font(R, 42), MUT, 30)
center(d, 1620, "Mission 101 · Partner Demo Lab", font(R, 36), MUT)
scenes.append(img)

# 2 problem
img, d = base(); y = logos(img, d, 120)
y = wrap_center(d, y + 60, "Agents can pay each other.", font(B, 66), FG, 24)
y = wrap_center(d, y + 30, "Can they check the claim the deal stands on?", font(B, 66), WARN, 24)
card(d, y + 70, 330)
mono_lines(d, 120, y + 115, [
    ('reliance: "the orbital node was', FG),
    ('  in the orbit its telemetry', FG),
    ('  claims during the paid pass"', FG),
    ("escrow:   0.1 GEN locked", ACC),
], 36, 58)
center(d, 1640, "No verification = no payment.", font(B, 44), FG)
scenes.append(img)

# 3 partner call
img, d = base()
y = center(d, 140, "1 · Partner call: Certisyn", font(B, 58), ACC)
y = center(d, y + 6, "public API · no key · no account", font(R, 38), MUT)
card(d, y + 60, 760)
mono_lines(d, 115, y + 105, [
    ("$ curl certisyn.com/api/v1/", FG),
    ("    verification/capability", FG),
    ("", FG),
    ('"domains": 4,', ACC),
    ('"declared_registers": 29', ACC),
    ("orbital   established", FG),
    ("kinetic   established", FG),
    ("media     established", FG),
    ("", FG),
    ("$ registry/search?q=Acme", FG),
    ('verdict: "pass"', ACC),
], 37, 60)
wrap_center(d, y + 900, "Coverage is declared. That is not verification yet.", font(B, 46), WARN, 28)
scenes.append(img)

# 4 contract gate
img, d = base()
y = center(d, 140, "2 · Validators fetch it too", font(B, 58), ACC)
y = center(d, y + 6, "inside GenLayer consensus", font(R, 38), MUT)
card(d, y + 60, 700)
mono_lines(d, 115, y + 105, [
    ("create_deal(seller, service,", FG),
    ("  reliance, \"orbital\", \"\")", FG),
    ("  value: 0.1 GEN  → FUNDED", ACC),
    ("", FG),
    ("verify_gate(\"cg-1\")", FG),
    ("  validators fetch Certisyn", MUT),
    ("  capability + scorecard", MUT),
    ("  agree on outcome label", MUT),
], 37, 60)
wrap_center(d, y + 840, "ADMIT activates. Anything else blocks.", font(B, 48), FG, 28)
center(d, 1660, "contract 0xAcD2…7650 · Studionet", font(M, 34), MUT)
scenes.append(img)

# 5 verdict
img, d = base()
y = center(d, 150, "3 · The gate decides", font(B, 58), ACC)
card(d, y + 70, 300, outline=WARN)
center(d, y + 130, "UNDETERMINED", font(B, 84), WARN)
center(d, y + 240, "GATE_BLOCKED → REFUNDED", font(B, 46), FG)
y2 = wrap_center(d, y + 460, '"No determination code was supplied, so no completed verification covering the orbital node claim is available."', font(R, 42), FG, 30)
card(d, y2 + 50, 260)
mono_lines(d, 120, y2 + 90, [
    ("could_not_determine:", WARN),
    ("missing determination code;", FG),
    ("no completed verification", FG),
], 36, 56)
center(d, 1660, "UNDETERMINED is never upgraded.", font(B, 44), ACC)
scenes.append(img)

# 6 second deal + dispute path
img, d = base()
y = center(d, 150, "Outside coverage? Same answer.", font(B, 56), ACC)
card(d, y + 70, 420)
mono_lines(d, 115, y + 115, [
    ('reliance: "seller code is', FG),
    ('  bug-free, safe to delegate"', FG),
    ('domain: "code_quality"', WARN),
    ("→ not declared, no code", MUT),
    ("→ UNDETERMINED, refunded", RED),
], 37, 60)
y2 = wrap_center(d, y + 580, "Gate passes? Delivery disputes go to the Internet Court jury, which splits the escrow on evidence.", font(R, 44), FG, 28)
center(d, 1660, "Verify first. Adjudicate if contested.", font(B, 42), ACC)
scenes.append(img)

# 7 closing
img, d = base(); y = logos(img, d, 220)
y = center(d, y + 80, "CourtGate", font(B, 110))
y = wrap_center(d, y + 40, "Real partner API. Real consensus. Money only moves on verified claims.", font(R, 46), MUT, 28)
card(d, y + 70, 300)
mono_lines(d, 120, y + 115, [
    ("github.com/RezaHdyt/", FG),
    ("  genlayer-court-gate", ACC),
    ("Studionet 0xAcD2…7650", MUT),
], 38, 62)
center(d, 1640, "Internet Court × Certisyn × GenLayer", font(B, 38), FG)
scenes.append(img)

for i, s in enumerate(scenes, 1):
    s.save(f"video/scene{i}.png")
print("scenes", len(scenes))
