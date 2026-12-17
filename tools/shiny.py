"""주인 수상·이력의 훈장 배지, 연도 명패, 대회 명판(움직이는 SVG).

시계 문자판과 훈장에 쓰는 기요셰 칠보를 본떴다. 금속에 물결치는 방사형 홈을 새기고 그 위에 투명한 칠보를
얹은 바탕, 얇고 명암이 강한 금속 테, 보석색 하나와 금속색 하나만 쓴다. 수상은 금, 이력은 백금이다.
달콩이는 achievements.py의 그림에서 배경과 흰 틀을 뺀 것이다. 바탕에 비친 빛만 천천히 움직인다.
움직임 줄이기를 켠 사람에게는 멈춘 그림으로 보인다.

사용: python3 -I tools/shiny.py [글꼴 파일]   (기본: ~/Library/Fonts/Pretendard-Bold.otf, macOS 필요)
"""
import base64
import io
import math
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import achievements as A  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "assets" / "achievements"
# 칠보: (그늘, 본색, 빛 받은 색)
COLORS = {
    "2026": ("#2b0318", "#8e1148", "#f0659b"),
    "2025": ("#030d2e", "#123c94", "#5fa0f5"),
    "2024-2026": ("#150530", "#4d2196", "#a97bf0"),
    "2001": ("#2a0306", "#93101d", "#f2655f"),
    "1999": ("#01201a", "#07614a", "#45c79b"),
    "etc": ("#2a1202", "#8a4a08", "#eda544"),
}
GOLD = [(0, "#2a1503"), (.18, "#6b3f0c"), (.36, "#b9812c"), (.52, "#e3b65c"), (.64, "#fff4cf"), (.70, "#fffdf3"), (.76, "#f0cd80"), (.88, "#b98532"), (1, "#f7dfa0")]
PLATINUM = [(0, "#15181e"), (.18, "#4a515d"), (.36, "#8e98a7"), (.52, "#c6ced9"), (.64, "#ffffff"), (.70, "#ffffff"), (.76, "#d5dce5"), (.88, "#8d97a6"), (1, "#e9eef4")]
# 배지 이름, 해, 명패 글자, 금속, 오른쪽 아래 딱지
BADGES = [
    ("breaststroke", "2025", "2025년", GOLD, ""),
    ("doljanchi", "etc", "기타", GOLD, "xN"),
    ("swim", "2026", "2026년", PLATINUM, ""),
    ("triathlon", "2025", "2025년", PLATINUM, ""),
    ("uaena", "2024-2026", "2024~2026년", PLATINUM, "x3"),
    ("taekwondo", "2001", "2001년", PLATINUM, ""),
    ("lions", "1999", "1999년", PLATINUM, ""),
]
# 대회가 있는 것만: 명판에 새길 이름
EVENTS = {
    "breaststroke": "제5회 동작구연맹회장배",
    "swim": "제9회 안양시철인3종협회장배",
    "triathlon": "고령군수배 대가야 전국대회",
}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def ramp(t, stops):
    xs, cs = [s[0] for s in stops], np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(np.clip(t, 0, 1), xs, cs[:, i]) for i in range(3)], -1)


def metal(nx, ny, stops, gloss=0.0):
    return ramp(0.46 - 0.40 * ny - 0.24 * nx + gloss, stops)


def glass(v, colors):
    return ramp(v, [(0, colors[0]), (.45, colors[1]), (1, colors[2])])


def over(base, color, a):
    a = np.clip(a, 0, 1)[..., None]
    return base * (1 - a) + color * a


def uri(rgb_, alpha, size):
    im = Image.fromarray((np.dstack([np.clip(rgb_, 0, 1), np.clip(alpha, 0, 1)]) * 255).round().astype(np.uint8), "RGBA")
    buf = io.BytesIO()
    im.resize(size, Image.LANCZOS).save(buf, "WEBP", quality=93, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def blur(a, px):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(px)), float) / 255


def bowtie(th, at, sharp):
    """홈을 새긴 금속에 생기는 나비넥타이 모양 빛."""
    return np.exp(sharp * (np.cos(2 * (th - at)) - 1))


# ---------------------------------------------------------------- 연도 명패 (높이 26)

def plate(text, colors, stops, fontfile, h, fs, z, pad):
    font = ImageFont.truetype(str(fontfile), round(fs * z))
    w = math.ceil(font.getlength(text) / z + pad * 2)
    R = h / 2 - 1
    yy, xx = (np.mgrid[0:h * z, 0:w * z] + 0.5) / z
    x, y = xx - w / 2, yy - h / 2
    qx = np.maximum(np.abs(x) - (w / 2 - 1 - R), 0) * np.sign(x)
    d = np.hypot(qx, y)
    dn = np.maximum(d, 1e-6)
    aa = lambda v: np.clip(0.5 - v * z, 0, 1)
    img = rgb(stops[0][1]) * np.ones((h * z, w * z, 3))
    q = (d - R + 1.1) / 0.9
    img = over(img, metal(qx / dn * q, y / dn * q, stops, 0.16 * np.cos((x / w + 0.18) * 2 * math.pi)), aa(np.abs(d - R + 1.1) - 0.9))
    groove = 0.5 + 0.5 * np.cos(2 * math.pi * (x / 2.6 + 0.35 * np.sin(y / 2.4)))
    v = 0.20 + 0.40 * np.exp(-((x + w * 0.16) / (w * 0.26)) ** 2) + 0.10 * groove * (0.4 + np.exp(-((x + w * 0.16) / (w * 0.3)) ** 2))
    img = over(img, glass(v - 0.20 * np.clip((d - R + 5) / 3, 0, 1), colors), aa(d - R + 2.1))
    glyph = Image.new("L", (w * z, h * z))
    ImageDraw.Draw(glyph).text((w * z / 2, h * z / 2), text, font=font, fill=255, anchor="mm")
    m = np.asarray(glyph, float) / 255
    img = over(img, rgb(colors[0]) * 0.6, np.roll(m, round(0.6 * z), axis=0) * 0.95)
    face = ramp(0.62 - 0.018 * (y + 1) * 13.6 / fs, [(0, stops[3][1]), (.52, stops[6][1]), (.62, stops[5][1]), (1, stops[5][1])])
    img = over(img, face, m)
    return img, aa(d - R), w


# ---------------------------------------------------------------- 훈장 배지 (한 변 176)

V, Z = 176, 6
R_EDGE, R_FIELD = 85.0, 73.5
# 예전 단색 배경에 맞춰 그린 조각. 칠보 바탕에서는 얼룩으로 보여 뺀다
BACKDROP = {
    "breaststroke": r'<[^>]*#2fb3a6[^>]*/>',
    "doljanchi": r'<rect [^>]*fill="#ffe7a3"[^>]*/>',
    "taekwondo": r'<circle [^>]*fill="#ff(?:6b6b|8a8a)"/>',
}


def dalkong(name, n):
    """배경과 흰 틀을 뺀 달콩이 그림."""
    keep = A.frame, A.rays
    A.frame = lambda uid, bg, art, over="": (f'<defs><clipPath id="c-{uid}"><circle cx="64" cy="64" r="{A.R_IN}"/></clipPath></defs>'
                                             f'<g clip-path="url(#c-{uid})">{art}</g>')
    A.rays = lambda *a, **k: ""
    try:
        svg = {b[0]: b[2] for b in A.BADGES}[name]()
        if name in BACKDROP:
            svg, hits = re.subn(BACKDROP[name], "", svg)
            assert hits, f"{name}: 뺄 배경 조각을 찾지 못했다"
    finally:
        A.frame, A.rays = keep
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "a.png"
        A.rasterize(name, svg, f, 768)
        size = round(A.SIZE * R_FIELD / A.R_IN * Z)
        art = Image.open(f).resize((size, size), Image.LANCZOS)
    canvas = Image.new("RGBA", (n, n))
    canvas.paste(art, ((n - size) // 2, (n - size) // 2))
    return np.asarray(canvas, float) / 255


def medal(name, colors, stops, tag, fontfile):
    n = V * Z
    yy, xx = (np.mgrid[0:n, 0:n] + 0.5) / Z - V / 2
    r, th = np.hypot(xx, yy), np.arctan2(yy, xx)
    c, s = xx / np.maximum(r, 1e-6), yy / np.maximum(r, 1e-6)
    aa = lambda d: np.clip(0.5 - d * Z, 0, 1)
    img = rgb(stops[0][1]) * np.ones((n, n, 3))
    # 기요셰: 물결치는 방사형 홈. 가운데로 갈수록 홈을 눕혀 뭉개지지 않게 한다
    wave = th * 36 + 1.15 * np.sin(r / 4.6)
    groove, fade = np.cos(wave), np.clip((r - 14) / 30, 0, 1)
    light = 0.85 * bowtie(th, math.radians(-118), 3.2) + 0.30 * bowtie(th, math.radians(-28), 5)
    v = 0.17 + 0.44 * light + groove * fade * (0.05 + 0.15 * light)
    v = v * (1 - 0.55 * np.clip((r - R_FIELD + 13) / 13, 0, 1) ** 2)
    img = over(img, glass(v, colors), aa(r - R_FIELD))
    # 테: 넓은 광택 면 하나와 가는 안쪽 줄 하나
    gloss = 0.30 * (bowtie(th, math.radians(-125), 6) - 0.5 * bowtie(th, math.radians(-35), 3))
    def ring(img, rc, hw, g):
        q = (r - rc) / hw
        return over(img, metal(c * q * 0.8, s * q * 0.8, stops, g * gloss), aa(np.abs(r - rc) - hw))
    img = over(img, glass(0.10 + 0.22 * light, colors), aa(np.abs(r - 77.0) - 2.6))
    img = ring(img, 81.9, 2.6, 1)
    img = ring(img, R_FIELD + 0.2, 0.95, 0.6)
    base = uri(img, aa(r - R_EDGE), (V * 2, V * 2))
    # 달콩이: 바탕에 그림자를 드리워 떠 보이게 한다
    art = dalkong(name, n)
    k = art[..., 3] * aa(r - R_FIELD + 1.0)
    shade = np.roll(blur(k, 3.2 * Z), round(3.0 * Z), axis=0) * aa(r - R_FIELD + 1.0) * 0.62
    alpha = k + shade * (1 - k)
    top = (art[..., :3] * k[..., None] + rgb(colors[0]) * 0.5 * (shade * (1 - k))[..., None]) / np.maximum(alpha, 1e-4)[..., None]
    if tag:
        pi, pa, pw = plate(tag, colors, stops, fontfile, 26, 15.5, Z, 10)
        y0, x0 = round((88 + 58 - 13) * Z), round((88 + 50 - pw / 2) * Z)
        sl = np.s_[y0:y0 + pi.shape[0], x0:x0 + pi.shape[1]]
        a = pa + alpha[sl] * (1 - pa)
        top[sl] = (pi * pa[..., None] + top[sl] * (alpha[sl] * (1 - pa))[..., None]) / np.maximum(a, 1e-4)[..., None]
        alpha[sl] = a
    return base, uri(top, alpha, (V * 2, V * 2))


def sweep():
    """바탕 위에서 천천히 도는 빛."""
    n = 352
    yy, xx = (np.mgrid[0:n, 0:n] + 0.5) / 2 - V / 2
    r, th = np.hypot(xx, yy), np.arctan2(yy, xx)
    a = 0.34 * bowtie(th, math.radians(-118), 14) * np.clip(r / 22, 0, 1) * np.clip((R_FIELD + 6 - r) / 14, 0, 1)
    return uri(np.ones((n, n, 3)), a, (V, V))


STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.o{opacity:0}}"
GLINT = "M0 -1C.03 -.09 .09 -.03 1 0C.09 .03 .03 .09 0 1C-.03 .09 -.09 .03 -1 0C-.09 -.03 -.03 -.09 0 -1Z"


def badge_svg(name, label, colors, stops, tag, font, light, shift):
    base, top = medal(name, colors, stops, tag, font)
    img = f'width="{V}" height="{V}" href='
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{V}" height="{V}" viewBox="0 0 {V} {V}" role="img" aria-label="{label}">'
            f'<defs><radialGradient id="h"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="c"><circle cx="88" cy="88" r="{R_FIELD - 1}"/></clipPath></defs>'
            f"<style>.l{{transform-origin:88px 88px;animation:l 9s ease-in-out {-shift}s infinite alternate}}@keyframes l{{from{{transform:rotate(-34deg)}}to{{transform:rotate(52deg)}}}}"
            f".o{{animation:o 7s ease-in-out {-shift * 1.7}s infinite}}@keyframes o{{0%,70%,100%{{opacity:0;transform:scale(.3)}}82%{{opacity:1;transform:scale(1)}}}}{STILL}</style>"
            f'<image {img}"{base}"/><g clip-path="url(#c)"><image class="l" {img}"{light}"/></g><image {img}"{top}"/>'
            f'<g transform="translate(39.5 22) scale(17)"><g class="o"><circle r=".34" fill="url(#h)"/><path d="{GLINT}" fill="#fff"/></g></g></svg>\n')


def plate_svg(text, colors, stops, font, shift):
    h, z = 26, 12
    img, alpha, w = plate(text, colors, stops, font, h, 13.2, z, 12)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{text}">'
            f'<defs><linearGradient id="b"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".42"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12"/></clipPath></defs>'
            f"<style>.s{{animation:s 7s cubic-bezier(.45,0,.4,1) {-shift}s infinite}}@keyframes s{{0%,30%{{transform:translateX(-40px)}}75%,100%{{transform:translateX({w + 20}px)}}}}{STILL}</style>"
            f'<image width="{w}" height="{h}" href="{uri(img, alpha, (w * 4, h * 4))}"/>'
            f'<g clip-path="url(#c)"><g class="s o2"><rect y="-10" width="24" height="46" fill="url(#b)" transform="rotate(20 12 13)"/></g></g></svg>\n')


def event_svg(text, stops, fontfile, shift):
    """트로피 명판: 모서리를 오목하게 딴 결 있는 금속판에 대회 이름을 음각한다."""
    z, h, fs, pad, notch = 12, 26, 12.4, 13, 4.2
    font = ImageFont.truetype(str(fontfile), round(fs * z))
    w = math.ceil(font.getlength(text) / z + pad * 2)
    yy, xx = (np.mgrid[0:h * z, 0:w * z] + 0.5) / z
    x, y = np.abs(xx - w / 2), np.abs(yy - h / 2)
    hw, hh = w / 2 - 1, h / 2 - 1.6
    d = np.maximum(np.maximum(x - hw, y - hh), notch - np.hypot(x - hw, y - hh))   # 안쪽이 음수
    aa = lambda v: np.clip(0.5 - v * z, 0, 1)
    ny, nx = np.gradient(d, 1 / z)
    # 가로로 길게 문지른 결과 비스듬히 지나가는 넓은 빛
    rng = np.random.default_rng(len(text))
    grain = np.asarray(Image.fromarray((rng.random((h * 3, max(2, w // 14))) * 255).astype(np.uint8)).resize((w * z, h * z), Image.BICUBIC), float) / 255 - 0.5
    u = (xx - 0.5 * yy) / w
    band = np.exp(-((u - 0.24) / 0.13) ** 2) + 0.55 * np.exp(-((u - 0.80) / 0.09) ** 2)
    img = rgb(stops[0][1]) * np.ones((h * z, w * z, 3))
    img = over(img, metal(nx * 0.55, ny * 0.55, stops), aa(d + 0.5))
    img = over(img, ramp(0.455 + 0.125 * band + 0.05 * grain - 0.006 * (yy - h / 2), stops), aa(d + 1.4))
    line = aa(np.abs(d + 3.3) - 0.22)
    img = over(img, rgb(stops[1][1]), line * 0.75)
    glyph = Image.new("L", (w * z, h * z))
    ImageDraw.Draw(glyph).text((w * z / 2, h * z / 2), text, font=font, fill=255, anchor="mm")
    m = np.asarray(glyph, float) / 255
    img = over(img, np.ones(3), np.roll(m, round(0.6 * z), axis=0) * 0.75)         # 홈 아래쪽에 걸리는 빛
    img = over(img, rgb(stops[0][1]), m)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{text}">'
            f'<defs><linearGradient id="b"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="c"><rect x="{1 + notch}" y="3" width="{w - 2 - 2 * notch}" height="{h - 6}"/></clipPath></defs>'
            f"<style>.s{{animation:s 8s cubic-bezier(.45,0,.4,1) {-shift}s infinite}}@keyframes s{{0%,35%{{transform:translateX(-50px)}}80%,100%{{transform:translateX({w + 20}px)}}}}{STILL}</style>"
            f'<image width="{w}" height="{h}" href="{uri(img, aa(d), (w * 4, h * 4))}"/>'
            f'<g clip-path="url(#c)"><g class="s"><rect y="-10" width="30" height="46" fill="url(#b)" transform="rotate(20 15 13)"/></g></g></svg>\n')


def main():
    font = sys.argv[1] if len(sys.argv) > 1 else Path.home() / "Library/Fonts/Pretendard-Bold.otf"
    labels, light = {b[0]: b[1] for b in A.BADGES}, sweep()
    for i, (name, y, text, stops, tag) in enumerate(BADGES):
        (OUT / f"{name}.svg").write_text(badge_svg(name, labels[name], COLORS[y], stops, tag, font, light, i * 1.3), encoding="utf-8")
        (OUT / f"year-{name}.svg").write_text(plate_svg(text, COLORS[y], stops, font, i * 0.9), encoding="utf-8")
        if name in EVENTS:
            (OUT / f"event-{name}.svg").write_text(event_svg(EVENTS[name], stops, font, i * 0.9 + 0.6), encoding="utf-8")


if __name__ == "__main__":
    main()
