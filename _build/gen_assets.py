#!/usr/bin/env python3
import os, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path("/workspace/softrank/peptides-bulk/retatrutidecostarica.com")
BDIR = BASE / "lyo-stability-planner"
DDIR = BASE / "coldbox-transit-log"
KITS = BASE / "browser-kits"
SHOTS = BASE / "screenshots"
KITS.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)

def load_font(size):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def load_reg(size):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_icon(path, bg, fg, glyph, size):
    img = Image.new("RGBA", (size, size), bg)
    d = ImageDraw.Draw(img)
    pad = max(2, size // 12)
    d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=max(4, size // 5), fill=bg, outline=fg, width=max(2, size // 24))
    f = load_font(max(8, int(size * 0.42)))
    bb = d.textbbox((0, 0), glyph, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((size - tw) / 2 - bb[0], (size - th) / 2 - bb[1]), glyph, fill=fg, font=f)
    img.save(path)

# 1. Firefox icons
for sz in (16, 48, 128):
    make_icon(BDIR / "firefox-ext/icons" / f"icon{sz}.png", "#0b1120", "#60a5fa", "LS", sz)

# 2. Edge icons + 300x300 logo
for sz in (16, 48, 128):
    make_icon(DDIR / "edge-ext/icons" / f"icon{sz}.png", "#0f172a", "#38bdf8", "CB", sz)
make_icon(KITS / "edge-logo-300x300.png", "#0f172a", "#38bdf8", "CB", 300)

# 3. Amazon Appstore icons (512x512 and 114x114)
make_icon(KITS / "amazon-icon-512x512.png", "#0b1120", "#60a5fa", "VS", 512)
make_icon(KITS / "amazon-icon-114x114.png", "#0b1120", "#60a5fa", "VS", 114)

# 4. Product Hunt / Peerlist / Indie Hackers logo (512x512)
make_icon(KITS / "aliquot-logo-512x512.png", "#0f172a", "#34d399", "AD", 512)

def make_promo(path, w, h, bg, accent, title, subtitle, cards):
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 10], fill=accent)
    ft = load_font(int(h * 0.065) if h >= 500 else int(h * 0.11))
    fs = load_reg(int(h * 0.032) if h >= 500 else int(h * 0.06))
    fk = load_reg(int(h * 0.025) if h >= 500 else int(h * 0.05))
    fv = load_font(int(h * 0.045) if h >= 500 else int(h * 0.08))
    mx = int(w * 0.06)
    my = int(h * 0.09)
    d.text((mx, my), title, fill="#f8fafc", font=ft)
    d.text((mx, my + int(h * 0.11)), subtitle, fill="#94a3b8", font=fs)
    if cards:
        cw = (w - mx * 2 - 20 * (len(cards) - 1)) // len(cards)
        cy = my + int(h * 0.24)
        ch = int(h * 0.48)
        for i, (k, v, note) in enumerate(cards):
            x0 = mx + i * (cw + 20)
            d.rounded_rectangle([x0, cy, x0 + cw, cy + ch], radius=16, fill="#131c31", outline="#24324f", width=2)
            d.text((x0 + 20, cy + 24), k, fill="#94a3b8", font=fk)
            d.text((x0 + 20, cy + int(ch * 0.30)), v, fill=accent, font=fv)
            d.text((x0 + 20, cy + int(ch * 0.65)), note, fill="#cbd5e1", font=fk)
    d.text((mx, h - int(h * 0.09)), "For laboratory research use only. Not medical advice. 100% offline.", fill="#64748b", font=fk)
    img.save(path)

# Edge tile 440x280 & screenshots 1280x800
make_promo(KITS / "edge-tile-440x280.png", 440, 280, "#0f172a", "#38bdf8",
           "Cold-Chain MKT Checker", "Offline 2-8 C excursion & Arrhenius MKT", [])
make_promo(SHOTS / "edge-screenshot-1-1280x800.png", 1280, 800, "#0f172a", "#38bdf8",
           "Cold-Chain Excursion & MKT Checker",
           "Audit 2-8 C laboratory transit logs and compute Arrhenius Mean Kinetic Temperature offline.",
           [("Shipment Status", "WARN", "1 reading > 8.0 C"),
            ("Arrhenius MKT", "5.74 C", "Within 2-8 C band"),
            ("Excursion Time", "30 min", "30 min interval")])
make_promo(SHOTS / "edge-screenshot-2-1280x800.png", 1280, 800, "#0f172a", "#22c55e",
           "Instant Offline Excursion Audit",
           "Zero permissions, zero network calls, instant PASS / WARN / QUARANTINE verdicts.",
           [("Nominal Pass", "PASS", "All readings 3.5-6.0 C"),
            ("Peak Threshold", "25.0 C", "Quarantine trigger"),
            ("Privacy", "100% Local", "No data collected")])

# Firefox AMO screenshots 1280x800
make_promo(SHOTS / "firefox-screenshot-1-1280x800.png", 1280, 800, "#0b1120", "#60a5fa",
           "Lab Vial Stability Planner",
           "Estimate lyophilized & reconstituted storage windows and freeze-thaw risk offline.",
           [("Stability Risk", "LOW", "1 freeze-thaw cycle"),
            ("Nominal Window", "28 days", "2-8 C refrigerated"),
            ("Remaining", "21 days", "7 days elapsed")])
make_promo(SHOTS / "firefox-screenshot-2-1280x800.png", 1280, 800, "#0b1120", "#60a5fa",
           "Lyophilized Archive vs Working Stock",
           "Compare -20 C archive, 2-8 C working stock, and ambient exposure at a glance.",
           [("Lyophilized -20 C", "730 days", "Desiccated storage"),
            ("Reconstituted 4 C", "28 days", "Protected from light"),
            ("Privacy", "Zero Data", "No permissions needed")])

# Amazon feature graphic 1024x500 & phone screenshots 1080x1920
make_promo(KITS / "amazon-feature-1024x500.png", 1024, 500, "#0b1120", "#60a5fa",
           "Vial Stability & Freezer Log",
           "Offline laboratory storage window, freeze-thaw counter & box-label planner.",
           [("Storage Tiers", "-20 C / 4 C", "Archive & working"),
            ("Cycle Guard", "<= 3 cycles", "Aliquot alerts"),
            ("Offline", "No Ads", "Research use only")])

for idx, (st, val, note) in enumerate([
    ("Reconstituted Stock — 2-8 C", "LOW RISK", "21 days remaining | 1 freeze-thaw cycle"),
    ("Lyophilized Archive — -20 C", "730 DAYS", "Desiccated freezer-box tracking"),
    ("Freeze-Thaw Guard", "SPLIT", "4+ cycles flagged HIGH risk automatically"),
], start=1):
    img = Image.new("RGB", (1080, 1920), "#0b1120")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1080, 16], fill="#60a5fa")
    d.text((70, 110), "Vial Stability & Freezer Log", fill="#f8fafc", font=load_font(56))
    d.text((70, 195), "Offline Laboratory Storage Planner", fill="#94a3b8", font=load_reg(34))
    d.rounded_rectangle([70, 320, 1010, 880], radius=28, fill="#131c31", outline="#24324f", width=3)
    d.text((120, 390), st, fill="#94a3b8", font=load_reg(36))
    d.text((120, 490), val, fill="#60a5fa", font=load_font(92))
    d.text((120, 650), note, fill="#e2e8f0", font=load_reg(34))
    d.rounded_rectangle([70, 940, 1010, 1380], radius=28, fill="#131c31", outline="#24324f", width=3)
    d.text((120, 1000), "Bench Checklist", fill="#f8fafc", font=load_font(40))
    d.text((120, 1085), "- Store lyophilized powder desiccated at -20 C", fill="#cbd5e1", font=load_reg(32))
    d.text((120, 1155), "- Keep reconstituted stock at 2-8 C away from light", fill="#cbd5e1", font=load_reg(32))
    d.text((120, 1225), "- Split into single-assay micro-aliquots", fill="#cbd5e1", font=load_reg(32))
    d.text((70, 1800), "For laboratory research use only. Not medical advice.", fill="#64748b", font=load_reg(28))
    img.save(SHOTS / f"amazon-phone-{idx}-1080x1920.png")

# Product Hunt / Peerlist / Indie Hackers screenshot 1280x800
make_promo(SHOTS / "aliquot-screenshot-1-1280x800.png", 1280, 800, "#0f172a", "#34d399",
           "aliquot-dilution-bench",
           "Laboratory stock concentration, working aliquot transfer & serial dilution CLI/SDK.",
           [("Stock Conc", "10.0 mg/mL", "20 mg in 2.0 mL"),
            ("Transfer / Diluent", "50 / 950 uL", "DF = 20x (500 ug/mL)"),
            ("Yield", "40 aliquots", "Node, Python & Go")])

# Pack Firefox & Edge zips using Python zipfile
def zip_dir(src_dir, out_zip):
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src_dir.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(src_dir).as_posix())

zip_dir(BDIR / "firefox-ext", KITS / "lyo-stability-planner-firefox.zip")
zip_dir(DDIR / "edge-ext", KITS / "coldbox-transit-log-edge.zip")
print("Assets and extension zips generated successfully.")
