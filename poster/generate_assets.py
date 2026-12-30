"""Generate publication-grade 300 DPI visual assets for the SAR-VISION A1 poster prototype."""

from __future__ import annotations

import io
import math
import zipfile
from pathlib import Path
from typing import Tuple

import pymupdf
import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import qrcode
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image, ImageDraw, ImageFilter

NAVY = "#162A4C"
NAVY_LIGHT = "#243F6E"
ORANGE = "#D95D24"
ORANGE_SOFT = "#FDE8DC"
SLATE_BAR = "#94A3B8"
SLATE_TEXT = "#1E293B"
MUTED_GRAY = "#64748B"
GRID_GRAY = "#E2E8F0"
ICE_TINT = "#F4F7FA"
WHITE = "#FFFFFF"
TEAL = "#0F766E"
CRIMSON = "#B91C1C"
AMBER_BG = "#FEF3C7"
AMBER_BORDER = "#D97706"
AMBER_TEXT = "#92400E"

POSTER_DIR = Path(__file__).resolve().parent
ASSETS_DIR = POSTER_DIR / "assets"
MATERIAL_DIR = Path(r"C:\Users\barri\OneDrive\Desktop\UNI\TFG\MATERIAL")

ICON_SIZE = 512
SUPERSAMPLE = 4


def hex_to_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    """Convert a hex color string to an RGBA tuple."""
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def make_clean_white_or_transparent_bg(img: Image.Image) -> Image.Image:
    """Ensure logo has clean transparent or white background without dark matte edges."""
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.uint8)
    # Trim pure-white outer padding safely with a small margin
    rgb_mean = arr[:, :, :3].mean(axis=2)
    alpha = arr[:, :, 3]
    content_mask = (alpha > 20) & (rgb_mean < 245)
    if content_mask.any():
        ys, xs = np.where(content_mask)
        pad = max(6, int(min(arr.shape[:2]) * 0.04))
        y0 = max(0, ys.min() - pad)
        y1 = min(arr.shape[0], ys.max() + pad + 1)
        x0 = max(0, xs.min() - pad)
        x1 = min(arr.shape[1], xs.max() + pad + 1)
        arr = arr[y0:y1, x0:x1]
    return Image.fromarray(arr, mode="RGBA")


def build_cccu_logo_placeholder(out_path: Path) -> None:
    """Create a crisp vector-style placeholder badge for Canterbury Christ Church University."""
    w, h = 1500, 460
    fig, ax = plt.subplots(figsize=(w / 300, h / 300), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 30.6)
    ax.axis("off")

    # Left heraldic crest shield
    shield_bg = FancyBboxPatch(
        (2.0, 4.3), 18.0, 22.0,
        boxstyle="round,pad=0.3,rounding_size=2.2",
        facecolor=NAVY, edgecolor="none",
    )
    ax.add_patch(shield_bg)
    # Diagonal ribbon accent inside shield
    ax.plot([4.5, 17.5], [8.5, 22.0], color=ORANGE, linewidth=3.4, solid_capstyle="round")
    ax.plot([4.5, 17.5], [22.0, 8.5], color="#F4F7FA", linewidth=1.8, alpha=0.55, solid_capstyle="round")
    ax.text(
        11.0, 15.3, "CCCU",
        ha="center", va="center", color=WHITE,
        fontsize=11.5, fontweight="bold", fontfamily="DejaVu Sans",
    )

    # Wordmark
    ax.text(
        24.2, 20.1, "Canterbury",
        ha="left", va="center", color=NAVY,
        fontsize=17.5, fontweight="bold", fontfamily="DejaVu Serif",
    )
    ax.text(
        24.2, 12.6, "Christ Church",
        ha="left", va="center", color=NAVY,
        fontsize=17.5, fontweight="bold", fontfamily="DejaVu Serif",
    )
    ax.text(
        24.2, 6.2, "University  ·  School of Engineering & Computing",
        ha="left", va="center", color=MUTED_GRAY,
        fontsize=7.2, fontweight="medium", fontfamily="DejaVu Sans",
    )

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(out_path, dpi=300, facecolor=WHITE)
    plt.close(fig)


def extract_cccu_logo(out_path: Path, preferred_source: Path | None = None) -> str:
    """Attempt read-only extraction of an official CCCU logo from university materials."""
    handbook_docx = MATERIAL_DIR / "Final_Dissertation_Module_Handbook_2025-26.pdf.docx"
    if handbook_docx.exists():
        try:
            with zipfile.ZipFile(handbook_docx) as archive:
                raw = archive.read("word/media/image1.png")
            logo = Image.open(io.BytesIO(raw)).convert("RGBA")
            cleaned = make_clean_white_or_transparent_bg(logo)
            # Clean 2x anti-aliased upscale for crisp A1 PDF export (native source is 715x266 RGBA)
            upscaled = cleaned.resize(
                (cleaned.width * 2, cleaned.height * 2),
                Image.Resampling.LANCZOS,
            )
            upscaled.save(out_path, format="PNG", dpi=(300, 300))
            return (
                f"extracted official CCCU logo from {handbook_docx.name} "
                f"(native {cleaned.width}x{cleaned.height} RGBA, exported 2x Lanczos {upscaled.width}x{upscaled.height})"
            )
        except Exception:
            pass

    if preferred_source is not None and preferred_source.exists():
        try:
            if preferred_source.suffix.lower() == ".pdf":
                doc = pymupdf.open(preferred_source)
                best_img = None
                best_area = 0
                for page in doc:
                    for info in page.get_images(full=True):
                        base = doc.extract_image(info[0])
                        w, h = base["width"], base["height"]
                        ratio = w / max(h, 1)
                        if w >= 250 and 1.2 <= ratio <= 5.5 and w * h > best_area:
                            best_area = w * h
                            best_img = Image.open(io.BytesIO(base["image"]))
                if best_img is not None:
                    cleaned = make_clean_white_or_transparent_bg(best_img)
                    cleaned.save(out_path, format="PNG", dpi=(300, 300))
                    return f"extracted from {preferred_source.name}"
        except Exception:
            pass

    build_cccu_logo_placeholder(out_path)
    return "placeholder"


def generate_fig1_benchmark(out_path: Path) -> None:
    """Generate grouped bar chart comparing Full-Frame, SAHI, and SAR-VISION (illustrative)."""
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.unicode_minus"] = False

    # Dimensioned ~1:1 for A1 column width (~25.1 x 10.9 cm = 9.90 x 4.30 in)
    fig, ax = plt.subplots(figsize=(9.90, 4.30), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)

    metrics = ["Precision", "Recall", "F1-Score", "mAP@50"]
    full_frame = [71, 52, 60, 54]
    sahi_only = [68, 81, 74, 78]
    sar_vision = [76, 80, 78, 80]

    x = np.arange(len(metrics))
    width = 0.258
    gap = 0.014

    bars_ff = ax.bar(
        x - (width + gap), full_frame, width,
        color=SLATE_BAR, edgecolor="none", zorder=3,
        label="YOLOv11 Full-Frame",
    )
    bars_sahi = ax.bar(
        x, sahi_only, width,
        color=NAVY, edgecolor="none", zorder=3,
        label="YOLOv11 + SAHI",
    )
    bars_sar = ax.bar(
        x + (width + gap), sar_vision, width,
        color=ORANGE, edgecolor="none", zorder=3,
        label="SAR-VISION (SAHI + HSV/Lab)",
    )

    for bars, txt_color in [
        (bars_ff, SLATE_TEXT),
        (bars_sahi, NAVY),
        (bars_sar, ORANGE),
    ]:
        for bar in bars:
            val = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 1.8,
                f"{int(val)}%",
                ha="center", va="bottom",
                fontsize=16.5, fontweight="bold",
                color=txt_color,
            )

    # Highlight Recall gain cleanly above the 80% SAR-VISION bar
    ax.annotate(
        "+28 pp Recall",
        xy=(1 + (width + gap), 91.5),
        xytext=(1 + 0.04, 105.0),
        ha="center", va="center",
        fontsize=13.5, fontweight="bold", color=TEAL,
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#E6F4F1", edgecolor=TEAL, linewidth=1.5),
        arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.9, connectionstyle="arc3,rad=-0.10"),
        zorder=5,
    )

    ax.set_ylabel("Score (%)", fontsize=19.0, fontweight="bold", color=NAVY, labelpad=8)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=19.0, fontweight="bold", color=SLATE_TEXT)
    ax.set_ylim(0, 114)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.tick_params(axis="y", labelsize=16.0, colors=MUTED_GRAY, length=0)
    ax.tick_params(axis="x", length=0, pad=10)

    ax.yaxis.grid(True, linestyle="-", linewidth=1.0, color=GRID_GRAY, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.spines["bottom"].set_linewidth(1.6)

    # Amber prototype disclaimer pill above legend
    fig.text(
        0.52, 0.942,
        "PROTOTYPE DATA: TO BE REPLACED WITH HERIDAL BENCHMARK",
        ha="center", va="center",
        fontsize=12.5, fontweight="bold", color=AMBER_TEXT,
        bbox=dict(
            boxstyle="round,pad=0.34",
            facecolor=AMBER_BG, edgecolor=AMBER_BORDER, linewidth=1.4,
        ),
    )

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.48, 1.155),
        ncol=3,
        frameon=False,
        fontsize=14.0,
        handlelength=1.2,
        handletextpad=0.40,
        columnspacing=1.05,
    )

    fig.subplots_adjust(left=0.095, right=0.985, top=0.77, bottom=0.135)
    fig.savefig(out_path, dpi=300, facecolor=WHITE)
    plt.close(fig)


def _fbm_noise(h: int, w: int, rng: np.random.Generator, octaves: int = 5) -> np.ndarray:
    """Generate smooth multi-octave procedural terrain noise without external noise libraries."""
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    total_amp = 0.0
    for oc in range(octaves):
        scale = 2 ** (octaves - oc)
        gh = max(2, h // scale + 2)
        gw = max(2, w // scale + 2)
        coarse = rng.random((gh, gw), dtype=np.float32)
        pil_layer = Image.fromarray((coarse * 255).astype(np.uint8), mode="L")
        smooth = np.array(pil_layer.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0
        acc += amp * smooth
        total_amp += amp
        amp *= 0.52
    return (acc / total_amp)


def _synthesize_alpine_scene(h: int = 640, w: int = 960) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
    """Synthesize a realistic overhead alpine terrain image with a tiny simulated orange hiker."""
    rng = np.random.default_rng(42)
    hx, hy = 585, 290

    elev = _fbm_noise(h, w, rng, octaves=6)
    detail = _fbm_noise(h, w, rng, octaves=4)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ridge = 0.35 * np.sin((xx * 0.0055 + yy * 0.0040) * math.pi)
    gully = -0.22 * np.exp(-((yy - (0.52 * xx + 70)) ** 2) / (2 * 90 ** 2))
    height = elev + 0.25 * ridge + gully + 0.14 * (detail - 0.5)

    # Hillshade illumination from NW
    dy, dx = np.gradient(height * 160.0)
    slope = np.pi / 2.0 - np.arctan(np.sqrt(dx * dx + dy * dy) * 0.18)
    aspect = np.arctan2(-dx, dy)
    az = np.radians(315)
    alt = np.radians(48)
    shade = (
        np.sin(alt) * np.sin(slope)
        + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    )
    shade = np.clip(0.68 + 0.42 * shade, 0.42, 1.18)

    rock_col = np.array([138, 134, 126], dtype=np.float32)
    dark_rock = np.array([86, 88, 92], dtype=np.float32)
    moss_col = np.array([104, 114, 82], dtype=np.float32)
    dry_grass = np.array([148, 140, 102], dtype=np.float32)

    t_rock = np.clip((height - 0.35) / 0.65, 0.0, 1.0)[..., None]
    t_moss = np.clip((0.55 - height) / 0.45, 0.0, 1.0)[..., None]
    img = rock_col * t_rock + dry_grass * (1.0 - t_rock)
    img = img * (1.0 - 0.55 * t_moss) + moss_col * (0.55 * t_moss)

    crag = np.clip((detail - 0.62) / 0.28, 0.0, 1.0)[..., None]
    img = img * (1.0 - 0.45 * crag) + dark_rock * (0.45 * crag)

    # Winding dirt hiking trail near the clearing
    trail_center = 0.55 * h + 52 * np.sin(xx / 160.0) - 20 * np.cos(xx / 84.0)
    trail_dist = np.abs(yy - trail_center)
    trail_mask = np.clip(1.0 - trail_dist / 12.5, 0.0, 1.0)[..., None]
    trail_col = np.array([186, 174, 152], dtype=np.float32)
    img = img * (1.0 - 0.68 * trail_mask) + trail_col * (0.68 * trail_mask)

    contour_mask = (np.abs(np.sin(height * 26.0)) < 0.08).astype(np.float32)[..., None]
    img = img * (1.0 - 0.08 * contour_mask)

    img *= shade[..., None]
    img += rng.normal(0.0, 4.2, size=img.shape).astype(np.float32)
    img = np.clip(img, 0, 255).astype(np.uint8)

    base = Image.fromarray(img, mode="RGB").convert("RGBA")
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Boulders with tiny SE shadows
    for _ in range(95):
        bx = int(rng.integers(15, w - 15))
        by = int(rng.integers(15, h - 15))
        if abs(bx - hx) < 44 and abs(by - hy) < 44:
            continue
        br = int(rng.integers(4, 12))
        draw.ellipse((bx - br + 3, by - br + 4, bx + br + 4, by + br + 5), fill=(25, 28, 30, 85))
        tone = int(rng.integers(105, 162))
        draw.ellipse((bx - br, by - br, bx + br, by + br), fill=(tone + 3, tone, tone - 6, 235))
        draw.ellipse((bx - br * 0.65, by - br * 0.65, bx + br * 0.25, by + br * 0.15),
                     fill=(min(230, tone + 28), min(225, tone + 24), min(215, tone + 16), 190))

    # Pine tree clusters (keep trail and hiker clearing open)
    tree_positions = []
    for _ in range(110):
        tx = int(rng.integers(12, w - 12))
        ty = int(rng.integers(12, h - 12))
        tc_y = 0.55 * h + 52 * math.sin(tx / 160.0) - 20 * math.cos(tx / 84.0)
        if abs(ty - tc_y) < 32:
            continue
        if math.hypot(tx - hx, ty - hy) < 62:
            continue
        if rng.random() < 0.35 and ty < h * 0.42 and tx < w * 0.45:
            continue
        tree_positions.append((tx, ty, int(rng.integers(17, 32))))

    for tx, ty, tr in tree_positions:
        draw.ellipse((tx - tr + 8, ty - tr + 10, tx + tr + 10, ty + tr + 12), fill=(18, 25, 20, 105))
        g_shift = int(rng.integers(-10, 12))
        pts = []
        spikes = int(rng.integers(9, 13))
        for k in range(spikes * 2):
            ang = k * math.pi / spikes
            rad = tr * (rng.uniform(0.84, 1.08) if k % 2 == 0 else rng.uniform(0.62, 0.78))
            pts.append((tx + rad * math.cos(ang), ty + rad * math.sin(ang)))
        draw.polygon(pts, fill=(36 + g_shift // 2, 62 + g_shift, 42 + g_shift // 3, 250))
        r2 = tr * 0.62
        pts2 = [(tx - tr * 0.12 + r2 * math.cos(k * math.pi / 7),
                 ty - tr * 0.12 + r2 * math.sin(k * math.pi / 7)) for k in range(14)]
        draw.polygon(pts2, fill=(52 + g_shift // 2, 86 + g_shift, 52 + g_shift // 3, 235))
        draw.ellipse((tx - tr * 0.30, ty - tr * 0.30, tx + tr * 0.05, ty + tr * 0.05),
                     fill=(76, 114, 68, 195))

    # Tiny simulated hiker (~22 px silhouette)
    draw.ellipse((hx - 6, hy - 3, hx + 16, hy + 13), fill=(20, 22, 24, 125))
    draw.rectangle((hx - 5, hy + 5, hx - 1, hy + 11), fill=(32, 36, 44, 255))
    draw.rectangle((hx + 1, hy + 5, hx + 5, hy + 11), fill=(32, 36, 44, 255))
    draw.rounded_rectangle((hx - 9, hy - 6, hx + 9, hy + 7), radius=4, fill=(232, 92, 30, 255))
    draw.rounded_rectangle((hx - 8, hy - 5, hx + 3, hy + 1), radius=2, fill=(248, 126, 62, 255))
    draw.rounded_rectangle((hx - 5, hy - 2, hx + 5, hy + 6), radius=2, fill=(28, 36, 52, 255))
    draw.ellipse((hx - 4, hy - 10, hx + 4, hy - 2), fill=(224, 188, 160, 255))
    draw.pieslice((hx - 4, hy - 10, hx + 4, hy - 2), start=180, end=360, fill=(30, 42, 64, 255))

    composed = Image.alpha_composite(base, overlay).convert("RGB")
    bbox = (hx - 13, hy - 14, hx + 13, hy + 14)
    return np.array(composed), bbox


def generate_fig2_sahi_comparison(out_path: Path) -> None:
    """Generate side-by-side schematic comparison: Full-Frame Downsample vs SAHI Tiled Slicing."""
    plt.rcParams["font.family"] = "DejaVu Sans"

    scene_hr, (x0, y0, x1, y1) = _synthesize_alpine_scene(h=640, w=960)
    h, w, _ = scene_hr.shape
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2

    # Simulate destructive 6.25x full-frame downsampling (4000x3000 -> 640x640 equivalent)
    pil_hr = Image.fromarray(scene_hr)
    degraded = (
        pil_hr.resize((154, 102), Image.Resampling.BILINEAR)
        .resize((w, h), Image.Resampling.BILINEAR)
        .filter(ImageFilter.GaussianBlur(radius=1.25))
    )
    scene_lr = np.array(degraded)

    # Dimensioned ~1:1 for A1 column width (~25.1 x 10.37 cm = 9.90 x 4.09 in, aspect 2.42:1)
    fig = plt.figure(figsize=(9.90, 4.09), dpi=300)
    fig.patch.set_facecolor(WHITE)

    ax_l = fig.add_axes([0.008, 0.125, 0.476, 0.770])
    ax_r = fig.add_axes([0.516, 0.125, 0.476, 0.770])

    # LEFT PANEL: Full-frame downsampled
    ax_l.imshow(scene_lr)
    ax_l.set_xticks([])
    ax_l.set_yticks([])
    for sp in ax_l.spines.values():
        sp.set_edgecolor("#CBD5E1")
        sp.set_linewidth(1.6)
    ax_l.set_title("Full-Frame 640×640 Downsample", fontsize=16.0, fontweight="bold",
                   color=SLATE_TEXT, pad=8)

    ax_l.text(
        0.035, 0.06,
        "×  MISSED (0 detections)",
        transform=ax_l.transAxes,
        ha="left", va="bottom",
        fontsize=13.5, fontweight="bold", color=WHITE,
        bbox=dict(boxstyle="round,pad=0.38", facecolor=CRIMSON, edgecolor=WHITE, linewidth=1.3),
    )

    ax_l.text(
        0.965, 0.94,
        "Signal degraded (~22 px → <4 px)",
        transform=ax_l.transAxes,
        ha="right", va="top",
        fontsize=10.8, fontweight="bold", color=WHITE,
        bbox=dict(boxstyle="round,pad=0.30", facecolor=(0.09, 0.16, 0.30, 0.80), edgecolor="none"),
    )

    # RIGHT PANEL: SAHI Tiled Slicing
    ax_r.imshow(scene_hr)
    ax_r.set_xticks([])
    ax_r.set_yticks([])
    for sp in ax_r.spines.values():
        sp.set_edgecolor(NAVY)
        sp.set_linewidth(1.9)
    ax_r.set_title("SAHI 640×640 Tiled Slicing", fontsize=16.0, fontweight="bold",
                   color=NAVY, pad=8)

    for tx in (320, 640):
        ax_r.axvline(tx, color=WHITE, linestyle="--", linewidth=1.25, alpha=0.82, zorder=3)
    for ty in (213, 427):
        ax_r.axhline(ty, color=WHITE, linestyle="--", linewidth=1.25, alpha=0.82, zorder=3)

    active_tile = Rectangle((295, 170), 415, 290, facecolor="none",
                            edgecolor="#FDE8DC", linewidth=2.0, linestyle="-", alpha=0.95, zorder=4)
    ax_r.add_patch(active_tile)

    det_box = Rectangle((x0 - 3, y0 - 3), (x1 - x0) + 6, (y1 - y0) + 6,
                        facecolor="none", edgecolor=ORANGE, linewidth=2.8, zorder=6)
    ax_r.add_patch(det_box)
    ax_r.text(
        x1 + 12, cy,
        "Person 0.87",
        ha="left", va="center",
        fontsize=11.5, fontweight="bold", color=WHITE,
        bbox=dict(boxstyle="square,pad=0.22", facecolor=ORANGE, edgecolor="none"),
        zorder=7,
    )

    # 4x pixel-sharp zoom inset loupe in bottom-left
    crop_half = 32
    crop = scene_hr[
        max(0, cy - crop_half):min(h, cy + crop_half),
        max(0, cx - crop_half):min(w, cx + crop_half),
    ]
    ax_ins = ax_r.inset_axes([0.03, 0.055, 0.29, 0.435])
    ax_ins.imshow(crop, interpolation="nearest")
    ix0 = x0 - (cx - crop_half)
    iy0 = y0 - (cy - crop_half)
    ax_ins.add_patch(Rectangle((ix0, iy0), x1 - x0, y1 - y0,
                               facecolor="none", edgecolor=ORANGE, linewidth=2.5))
    ax_ins.set_xticks([])
    ax_ins.set_yticks([])
    for sp in ax_ins.spines.values():
        sp.set_edgecolor(ORANGE)
        sp.set_linewidth(2.9)

    ax_ins.text(
        0.5, 1.05, "4× Zoom (≈22 px)",
        transform=ax_ins.transAxes, ha="center", va="bottom",
        fontsize=10.5, fontweight="bold", color=WHITE,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=NAVY, edgecolor="none"),
    )

    inset_tr = (0.03 + 0.29, 0.055 + 0.435)
    inset_br = (0.03 + 0.29, 0.055)
    ax_r.annotate(
        "", xy=(x0 - 3, y0 + 2), xytext=(inset_tr[0] * w, (1 - inset_tr[1]) * h),
        arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1.8, ls="-"),
        zorder=5,
    )
    ax_r.annotate(
        "", xy=(x0 - 3, y1 + 3), xytext=(inset_br[0] * w, (1 - inset_br[1]) * h),
        arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1.8, ls="-"),
        zorder=5,
    )

    ax_r.text(
        0.965, 0.94,
        "20% overlap tiles · Native res",
        transform=ax_r.transAxes,
        ha="right", va="top",
        fontsize=10.8, fontweight="bold", color=WHITE,
        bbox=dict(boxstyle="round,pad=0.30", facecolor=(0.06, 0.46, 0.43, 0.90), edgecolor="none"),
    )

    fig.text(0.50, 0.51, "›", ha="center", va="center",
             fontsize=30, fontweight="bold", color=ORANGE)

    fig.text(
        0.50, 0.052,
        "SCHEMATIC MOCKUP: REAL HERIDAL CROP PENDING",
        ha="center", va="center",
        fontsize=12.0, fontweight="bold", color=AMBER_TEXT,
        bbox=dict(boxstyle="round,pad=0.32", facecolor=AMBER_BG, edgecolor=AMBER_BORDER, linewidth=1.3),
    )

    fig.savefig(out_path, dpi=300, facecolor=WHITE)
    plt.close(fig)


def generate_qr_github(out_path: Path) -> None:
    """Generate crisp module-aligned QR code pointing to the SAR-VISION GitHub repo."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=36,
        border=2,
    )
    qr.add_data("https://github.com/santiagocsdev/sar-vision")
    qr.make(fit=True)
    img = qr.make_image(fill_color=NAVY, back_color=WHITE).convert("RGB")
    img.save(out_path, format="PNG", dpi=(300, 300))


def _new_canvas() -> Tuple[Image.Image, ImageDraw.ImageDraw, int]:
    """Create a supersampled transparent RGBA canvas for crisp geometric icons."""
    s = ICON_SIZE * SUPERSAMPLE
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img), s


def _finalize_icon(img: Image.Image, out_path: Path) -> None:
    """Downsample supersampled icon to 512x512 RGBA PNG."""
    out = img.resize((ICON_SIZE, ICON_SIZE), Image.Resampling.LANCZOS)
    out.save(out_path, format="PNG", dpi=(300, 300))


def generate_icon_split(out_path: Path) -> None:
    """Step 1 icon: clean dataset split grid (Train / Val / Test)."""
    img, d, s = _new_canvas()
    navy = hex_to_rgba(NAVY)
    orange = hex_to_rgba(ORANGE)
    teal = hex_to_rgba(TEAL)
    ice = hex_to_rgba("#DBEAFE")

    # Rounded outer plate
    d.rounded_rectangle((140, 140, s - 140, s - 140), radius=150,
                        fill=hex_to_rgba(ICE_TINT), outline=navy, width=64)
    # Large Train block (left)
    d.rounded_rectangle((330, 340, 1080, 1710), radius=90, fill=navy)
    # Val block (top-right)
    d.rounded_rectangle((1170, 340, 1720, 990), radius=90, fill=teal)
    # Test block (bottom-right)
    d.rounded_rectangle((1170, 1080, 1720, 1710), radius=90, fill=orange)
    # Crisp white inner grid dots/lines for visual structure
    for yy in (650, 1020, 1390):
        d.line((470, yy, 940, yy), fill=ice, width=52)
    # Small check mark inside Test block
    d.line((1315, 1395, 1420, 1500), fill=hex_to_rgba(WHITE), width=64, joint="curve")
    d.line((1420, 1500, 1585, 1295), fill=hex_to_rgba(WHITE), width=64, joint="curve")

    _finalize_icon(img, out_path)


def generate_icon_sahi(out_path: Path) -> None:
    """Step 2 icon: overlapping tiles with active detection bbox and magnifier."""
    img, d, s = _new_canvas()
    navy = hex_to_rgba(NAVY)
    orange = hex_to_rgba(ORANGE)
    teal = hex_to_rgba(TEAL)

    # Background overlapping tiles
    d.rounded_rectangle((220, 220, 1140, 1140), radius=95,
                        fill=hex_to_rgba(ICE_TINT), outline=navy, width=68)
    d.rounded_rectangle((740, 220, 1660, 1140), radius=95,
                        fill=hex_to_rgba("#E2E8F0", 200), outline=navy, width=54)
    d.rounded_rectangle((220, 740, 1140, 1660), radius=95,
                        fill=hex_to_rgba("#E2E8F0", 200), outline=navy, width=54)

    # Highlighted foreground overlapping tile (orange outline)
    d.rounded_rectangle((680, 680, 1580, 1580), radius=100,
                        fill=hex_to_rgba(ORANGE_SOFT), outline=orange, width=78)

    # Small person dot/silhouette inside active tile
    cx, cy = 1130, 1080
    d.ellipse((cx - 88, cy - 88, cx + 88, cy + 88), fill=orange)
    d.rounded_rectangle((cx - 125, cy + 110, cx + 125, cy + 285), radius=60, fill=orange)

    # Magnifying lens rim overlapping corner + handle
    d.ellipse((1250, 1250, 1800, 1800), fill=hex_to_rgba(WHITE), outline=teal, width=82)
    d.line((1725, 1725, 1910, 1910), fill=teal, width=104)
    d.ellipse((1858, 1858, 1962, 1962), fill=teal)

    _finalize_icon(img, out_path)


def generate_icon_color(out_path: Path) -> None:
    """Step 3 icon: chromatic HSV/Lab wheel ring with clean slider bars."""
    img, d, s = _new_canvas()
    navy = hex_to_rgba(NAVY)
    orange = hex_to_rgba(ORANGE)
    teal = hex_to_rgba(TEAL)

    # Segmented color arc wheel (upper half)
    bbox = (330, 210, 1718, 1598)
    segments = [
        (190, 250, hex_to_rgba(ORANGE)),
        (250, 300, hex_to_rgba("#EAB308")),
        (300, 355, hex_to_rgba(TEAL)),
    ]
    for a0, a1, col in segments:
        d.arc(bbox, start=a0, end=a1, fill=col, width=190)

    # Clean center dot
    d.ellipse((884, 764, 1164, 1044), fill=navy)
    d.ellipse((948, 828, 1100, 980), fill=hex_to_rgba(ORANGE))

    # Three crisp HSV/Lab sliders below
    sliders = [
        (1240, 0.72, orange),
        (1490, 0.38, teal),
        (1740, 0.60, navy),
    ]
    for yy, frac, thumb_col in sliders:
        x0, x1 = 310, 1738
        d.rounded_rectangle((x0, yy - 38, x1, yy + 38), radius=38, fill=hex_to_rgba("#CBD5E1"))
        tx = int(x0 + frac * (x1 - x0))
        d.rounded_rectangle((x0, yy - 38, tx, yy + 38), radius=38, fill=thumb_col)
        d.ellipse((tx - 82, yy - 82, tx + 82, yy + 82), fill=hex_to_rgba(WHITE),
                  outline=thumb_col, width=54)

    _finalize_icon(img, out_path)


def generate_icon_map(out_path: Path) -> None:
    """Step 4 icon: offline folded map with GPS pin and local signal badge."""
    img, d, s = _new_canvas()
    navy = hex_to_rgba(NAVY)
    orange = hex_to_rgba(ORANGE)
    teal = hex_to_rgba(TEAL)

    # Folded 3-panel map base
    p1 = [(200, 820), (740, 650), (740, 1740), (200, 1890)]
    p2 = [(740, 650), (1300, 820), (1300, 1890), (740, 1740)]
    p3 = [(1300, 820), (1848, 650), (1848, 1740), (1300, 1890)]
    d.polygon(p1, fill=hex_to_rgba(ICE_TINT), outline=navy, width=58)
    d.polygon(p2, fill=hex_to_rgba("#E2E8F0"), outline=navy, width=58)
    d.polygon(p3, fill=hex_to_rgba(ICE_TINT), outline=navy, width=58)

    # Teal GPX route line across panels
    d.line((360, 1540, 640, 1280, 1020, 1430, 1540, 1180), fill=teal, width=62, joint="curve")
    d.ellipse((300, 1480, 420, 1600), fill=teal)

    # Large orange location pin hovering over map
    px, py = 1024, 610
    pr = 330
    d.polygon([(px - 245, py + 150), (px + 245, py + 150), (px, py + 620)], fill=orange)
    d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=orange)
    d.ellipse((px - 140, py - 140, px + 140, py + 140), fill=hex_to_rgba(WHITE))

    # Offline green/teal status chip in top-right corner
    d.rounded_rectangle((1440, 200, 1880, 560), radius=90, fill=navy)
    d.rounded_rectangle((1540, 290, 1780, 470), radius=35, fill=teal)

    _finalize_icon(img, out_path)


def generate_icon_kpi_pixels(out_path: Path) -> None:
    """KPI takeaway icon: preserved tiny target pixels inside crisp grid."""
    img, d, s = _new_canvas()
    navy = hex_to_rgba(NAVY)
    orange = hex_to_rgba(ORANGE)

    step = 340
    start = 344
    for r in range(4):
        for c in range(4):
            x0 = start + c * step
            y0 = start + r * step
            is_target = (r in (1, 2) and c in (1, 2))
            fill = orange if is_target else hex_to_rgba("#E2E8F0")
            d.rounded_rectangle((x0, y0, x0 + 275, y0 + 275), radius=52, fill=fill)

    # Corner viewfinder brackets in navy
    bw = 78
    L = 330
    m = 160
    # Top-left
    d.line((m, m + L, m, m, m + L, m), fill=navy, width=bw, joint="curve")
    # Top-right
    d.line((s - m - L, m, s - m, m, s - m, m + L), fill=navy, width=bw, joint="curve")
    # Bottom-left
    d.line((m, s - m - L, m, s - m, m + L, s - m), fill=navy, width=bw, joint="curve")
    # Bottom-right
    d.line((s - m - L, s - m, s - m, s - m, s - m, s - m - L), fill=navy, width=bw, joint="curve")

    _finalize_icon(img, out_path)


def generate_icon_kpi_recall(out_path: Path) -> None:
    """KPI takeaway icon: rising recall bars + upward target arrow."""
    img, d, s = _new_canvas()
    navy = hex_to_rgba(NAVY)
    orange = hex_to_rgba(ORANGE)
    teal = hex_to_rgba(TEAL)

    # Three crisp rising bars
    d.rounded_rectangle((280, 1260, 620, 1790), radius=70, fill=hex_to_rgba(SLATE_BAR))
    d.rounded_rectangle((790, 930, 1130, 1790), radius=70, fill=navy)
    d.rounded_rectangle((1300, 490, 1640, 1790), radius=70, fill=orange)

    # Clean upward diagonal trend arrow in teal
    d.line((320, 1020, 960, 640, 1620, 290), fill=teal, width=82, joint="curve")
    d.polygon([(1420, 220), (1790, 210), (1640, 540)], fill=teal)

    # Baseline rule
    d.rounded_rectangle((200, 1770, 1848, 1850), radius=40, fill=navy)

    _finalize_icon(img, out_path)


def generate_icon_kpi_offline(out_path: Path) -> None:
    """KPI takeaway icon: ground laptop running offline (zero-cloud check badge)."""
    img, d, s = _new_canvas()
    navy = hex_to_rgba(NAVY)
    teal = hex_to_rgba(TEAL)
    orange = hex_to_rgba(ORANGE)
    white = hex_to_rgba(WHITE)

    # Laptop screen frame (shifted slightly down to leave clean gap below cloud badge)
    d.rounded_rectangle((280, 700, 1768, 1600), radius=100,
                        fill=hex_to_rgba(ICE_TINT), outline=navy, width=82)
    # Laptop base
    d.rounded_rectangle((140, 1610, 1908, 1775), radius=78, fill=navy)

    # Inside screen: shield/check indicating self-contained offline ops
    d.ellipse((749, 875, 1299, 1425), fill=teal)
    d.line((895, 1155, 995, 1260, 1160, 1050), fill=white, width=78, joint="curve")

    # Clean two-tone slashed cloud icon floating above top-right (zero internal seams)
    ox, oy = 1480, 150
    stroke = 46
    outer_shapes = [
        (ox - 120, oy + 125, ox + 170, oy + 415),
        (ox + 20, oy + 35, ox + 340, oy + 355),
        (ox + 190, oy + 135, ox + 460, oy + 405),
    ]
    for b in outer_shapes:
        d.ellipse(b, fill=orange)
    d.rectangle((ox + 25, oy + 260, ox + 325, oy + 415), fill=orange)
    # Punch crisp inner white silhouette
    for b in outer_shapes:
        d.ellipse((b[0] + stroke, b[1] + stroke, b[2] - stroke, b[3] - stroke), fill=white)
    d.rectangle((ox + 25, oy + 260, ox + 325, oy + 415 - stroke), fill=white)

    # Diagonal slash with subtle white gap halo
    d.line((ox - 125, oy + 455, ox + 445, oy + 25), fill=white, width=108)
    d.line((ox - 115, oy + 448, ox + 435, oy + 32), fill=orange, width=60)

    _finalize_icon(img, out_path)


def main() -> None:
    """Build all poster assets into poster/assets/."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # Update preferred_source below once material probe identifies highest-res CCCU logo
    preferred_logo_pdf = MATERIAL_DIR / r"GUIAS_Y_DIAPOSITIVAS\U10838-IS40_Module_Thesis_Rubric_1_.pdf"
    logo_status = extract_cccu_logo(ASSETS_DIR / "cccu_logo.png", preferred_source=preferred_logo_pdf)

    generate_fig1_benchmark(ASSETS_DIR / "fig1_benchmark_mock.png")
    generate_fig2_sahi_comparison(ASSETS_DIR / "fig2_sahi_comparison_mock.png")
    generate_qr_github(ASSETS_DIR / "qr_github.png")

    generate_icon_split(ASSETS_DIR / "icon_split.png")
    generate_icon_sahi(ASSETS_DIR / "icon_sahi.png")
    generate_icon_color(ASSETS_DIR / "icon_color.png")
    generate_icon_map(ASSETS_DIR / "icon_map.png")
    generate_icon_kpi_pixels(ASSETS_DIR / "icon_kpi_pixels.png")
    generate_icon_kpi_recall(ASSETS_DIR / "icon_kpi_recall.png")
    generate_icon_kpi_offline(ASSETS_DIR / "icon_kpi_offline.png")

    print(f"Logo status: {logo_status}")
    for p in sorted(ASSETS_DIR.glob("*.png")):
        with Image.open(p) as im:
            print(f"{p.name}: {im.size[0]}x{im.size[1]} mode={im.mode} dpi={im.info.get('dpi')}")


if __name__ == "__main__":
    main()
