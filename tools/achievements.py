"""주인 이력 업적 배지(PNG).

달콩이는 양파쿵야, 고라파덕, 케로로, 미니언즈의 공통점을 살려 그린다.
한 덩어리 콩 몸, 작은 눈동자가 박힌 큰 눈(멍한 얼굴), 짧은 팔다리, 단색 몸에 굵은 외곽선, 상징 소품.
진짜 달콩이처럼 크림색 털, 쫑긋한 귀, 갈색 코, 말린 꼬리.

사용: python3 -I tools/achievements.py [출력 폴더 [배지 이름...]]   (기본: assets/achievements)
SVG로 그린 뒤 macOS Quick Look(qlmanage)으로 흰 바탕과 검은 바탕에 한 번씩 래스터화해
가장자리 투명도를 되살린 PNG로 저장한다.
"""
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

INK = "#3a2418"
CREAM, CREAM_SH, CREAM_HI = "#f7e0c0", "#e8c294", "#fff7eb"
EAR_IN = "#f6a6a1"
NOSE = "#6e3f33"
BLUSH = "#ff9cb3"
PUPIL = "#1c110b"
WHITE = "#ffffff"
MOUTH_IN, TONGUE = "#7a2b2b", "#ff8aa0"
STEEL, STEEL_SH, STEEL_HI = "#c9d3de", "#8b98aa", "#eef2f6"

SIZE, C, R_OUT, R_IN = 128, 64, 61, 56
PX, OUT_PX = 768, 256


# ---------------------------------------------------------------- 그리기 도우미

def P(d, fill="none", stroke=INK, w=2.2, extra=""):
    s = f' stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s}{extra}/>'


def E(cx, cy, rx, ry, fill, stroke=INK, w=2.2, extra=""):
    s = f' stroke="{stroke}" stroke-width="{w}"' if stroke else ""
    return f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx}" ry="{ry}" fill="{fill}"{s}{extra}/>'


def G(inner, transform="", extra=""):
    t = f' transform="{transform}"' if transform else ""
    return f"<g{t}{extra}>{inner}</g>"


def tube(d, w, fill, ink_w=2.2):
    return P(d, stroke=INK, w=w + ink_w * 2) + P(d, stroke=fill, w=w)


HEART = ("M0 0.9 C-0.4 0.62 -1 0.2 -1 -0.36 C-1 -0.76 -0.7 -1 -0.4 -1 C-0.2 -1 -0.06 -0.9 0 -0.7 "
         "C0.06 -0.9 0.2 -1 0.4 -1 C0.7 -1 1 -0.76 1 -0.36 C1 0.2 0.4 0.62 0 0.9 Z")


def heart(x, y, s, fill, stroke=INK, w=2.0):
    return G(P(HEART, fill, stroke=stroke, w=w / s), transform=f"translate({x} {y}) scale({s})")


def sparkle(x, y, s=1.0, fill=WHITE):
    d = "M0 -6 C0.8 -1.6 1.6 -0.8 6 0 C1.6 0.8 0.8 1.6 0 6 C-0.8 1.6 -1.6 0.8 -6 0 C-1.6 -0.8 -0.8 -1.6 0 -6 Z"
    return G(P(d, fill, stroke=None), transform=f"translate({x} {y}) scale({s})")


def rays(cx, cy, n, color, opacity=0.5, width=0.26):
    out = ""
    for k in range(n):
        a = k * 2 * math.pi / n
        out += (f'<path d="M{cx} {cy} L{cx + 100 * math.cos(a):.1f} {cy + 100 * math.sin(a):.1f} '
                f'L{cx + 100 * math.cos(a + width):.1f} {cy + 100 * math.sin(a + width):.1f} Z" '
                f'fill="{color}" opacity="{opacity}"/>')
    return out


# ---------------------------------------------------------------- 달콩이

BODY = "M0 -30 C18 -30 30 -19 31.5 -2 C33 16 27 32 0 32 C-27 32 -33 16 -31.5 -2 C-30 -19 -18 -30 0 -30 Z"
EAR = "M-27 -12 C-30 -27 -28 -40 -22.5 -49 C-15 -44 -8.5 -35 -6.5 -26 Z"
EAR_INNER = "M-23.6 -18 C-25.4 -28 -24.6 -36 -21.6 -42 C-17 -38 -13 -32 -11.6 -26 Z"
MUZZLE = "M-15 -1 C-15 -7 -8 -9.5 0 -9.5 C8 -9.5 15 -7 15 -1 C15 6 8 10 0 10 C-8 10 -15 6 -15 -1 Z"
EYE_X, EYE_Y, EYE_RX, EYE_RY = 12, -13, 7.8, 8.6


def eye(cx, kind, look=(0, 0), lid=CREAM):
    cy = EYE_Y
    if kind == "happy":
        return P(f"M{cx - 5.6} {cy + 2.4} C{cx - 3} {cy - 4.6} {cx + 3} {cy - 4.6} {cx + 5.6} {cy + 2.4}", w=3)
    if kind == "heart":
        return heart(cx, cy + 0.6, 7.6, "#ff4f8b", w=2.2) + E(cx - 3, cy - 3, 1.4, 1.1, WHITE, stroke=None)
    out = E(cx, cy, EYE_RX, EYE_RY, WHITE, w=2.4)
    px, py = cx + look[0], cy + look[1]
    if kind == "meh":
        py += 3
    out += E(px, py, 2.5, 2.8, PUPIL, stroke=None) + E(px - 0.8, py - 1.1, 0.8, 0.8, WHITE, stroke=None)
    if kind == "meh":
        # 위 눈꺼풀이 반쯤 덮은 시큰둥한 눈
        out += P(f"M{cx - EYE_RX} {cy - 0.2} A{EYE_RX} {EYE_RY} 0 0 1 {cx + EYE_RX} {cy - 0.2} Z", lid, w=2.4)
    if kind == "fierce":
        sg = 1 if cx > 0 else -1
        out += P(f"M{cx + 7.4 * sg} {cy - 12.4} L{cx - 5.4 * sg} {cy - 8.2}", w=3.2)
    return out


def mouth(kind):
    if kind == "open":
        return (P("M-4.8 2.4 C-4.8 9.4 4.8 9.4 4.8 2.4 C2 3.6 -2 3.6 -4.8 2.4 Z", MOUTH_IN, w=1.8)
                + E(0, 6.8, 2.6, 1.5, TONGUE, stroke=None))
    if kind == "shout":
        return (P("M-6.2 2.2 C-6.2 12.6 6.2 12.6 6.2 2.2 C3 3.6 -3 3.6 -6.2 2.2 Z", MOUTH_IN, w=1.8)
                + E(0, 9, 3.4, 1.9, TONGUE, stroke=None))
    if kind == "flat":
        return P("M0 0.8 L0 3 M-3.6 4 C-1.4 3.2 1.4 3.2 3.6 4", w=1.9)
    return P("M0 0.8 L0 2.6 M-5 2.8 C-4.2 5.6 -1.2 5.8 0 2.6 C1.2 5.8 4.2 5.6 5 2.8", w=1.9)


def arm(x, y, rot, fill=CREAM, paw=None):
    """어깨(x, y)에서 rot도 돌린 짧은 팔. rot 0은 아래, 양수는 시계 방향."""
    inner = E(0, 6, 5.4, 8.2, fill)
    if paw:
        inner += E(0, 11.4, 4.6, 3.6, paw, stroke=None) + P("M-4.6 10.6 C-2 12.6 2 12.6 4.6 10.6", w=1.6)
    return G(inner, transform=f"translate({x} {y}) rotate({rot})")


def arm_tip(x, y, rot, length=12.5):
    a = math.radians(rot)
    return x - length * math.sin(a), y + length * math.cos(a)


def feet(fill=CREAM, which=(-1, 1)):
    out = ""
    for sx in which:
        x = 11 * sx
        out += E(x, 31, 8.2, 5, fill) + P(f"M{x - 2.4} 33.2 L{x - 2.4} 35.4 M{x + 2.4} 33.2 L{x + 2.4} 35.4", w=1.4)
    return out


def kong(uid, eyes="blank", mouth_kind="w", look=(0, 0), look_r=None, arms=None, feet_svg=None, tail=True,
         ear_fill=CREAM, ear_in=EAR_IN, costume="", head="", mid="", front="", back="", blush=True, extra_face=""):
    """콩 몸 달콩이. 원점은 몸 가운데, 귀 끝 y=-49, 발 아래 y=36."""
    out = back
    if tail:
        out += tube("M25 16 C37 17 43 7 39 -1 C36 -6 30 -4 32 1", 6.4, CREAM)
    ear = P(EAR, ear_fill, w=2.4) + P(EAR_INNER, ear_in, stroke=None)
    out += ear + G(ear, transform="scale(-1 1)")
    clip = f"kb-{uid}"
    out += f'<defs><clipPath id="{clip}"><path d="{BODY}"/></clipPath></defs>'
    body = (P(BODY, CREAM_SH, stroke=None)
            + G(P(BODY, CREAM, stroke=None), transform="translate(-3.4 -3.6)")
            + E(0, 22, 14, 9, CREAM_HI, stroke=None)
            + G(E(0, 0, 8, 4.4, WHITE, stroke=None, extra=' opacity=".5"'), transform="translate(-15 -20) rotate(-35)")
            + costume)
    out += G(body, extra=f' clip-path="url(#{clip})"') + P(BODY, w=2.6)
    out += P(MUZZLE, CREAM_HI, stroke=None)
    out += eye(-EYE_X, eyes, look) + eye(EYE_X, eyes, look if look_r is None else look_r)
    if blush:
        out += (E(-21, -2, 4, 2.4, BLUSH, stroke=None, extra=' opacity=".7"')
                + E(21, -2, 4, 2.4, BLUSH, stroke=None, extra=' opacity=".7"'))
    out += P("M-3.8 -3.2 C-3.8 -5 3.8 -5 3.8 -3.2 C3.8 -0.6 1.4 0.8 0 0.8 C-1.4 0.8 -3.8 -0.6 -3.8 -3.2 Z", NOSE, w=1.6)
    out += E(-1.2, -3.6, 1.2, 0.7, WHITE, stroke=None, extra=' opacity=".8"')
    out += mouth(mouth_kind) + extra_face + head + mid
    out += arms if arms is not None else arm(-27, 2, 25) + arm(27, 2, -25)
    out += feet() if feet_svg is None else feet_svg
    return out + front


# ---------------------------------------------------------------- 배지 틀

def frame(uid, bg, art, over=""):
    return "".join([
        f'<defs><clipPath id="c-{uid}"><circle cx="{C}" cy="{C}" r="{R_IN}"/></clipPath></defs>',
        f'<circle cx="{C}" cy="{C}" r="{R_OUT}" fill="{WHITE}" stroke="{INK}" stroke-width="2.6"/>',
        f'<g clip-path="url(#c-{uid})"><circle cx="{C}" cy="{C}" r="{R_IN}" fill="{bg}"/>{art}</g>',
        f'<circle cx="{C}" cy="{C}" r="{R_IN}" fill="none" stroke="{INK}" stroke-width="2.4"/>',
        f'<path d="M22 48 A43 43 0 0 1 48 21" fill="none" stroke="{WHITE}" stroke-width="4" stroke-linecap="round" opacity=".5"/>',
        over,
    ])


def tier_pill(text, fill="#e6e9ee", ink="#4a5058"):
    return (f'<rect x="82" y="96" width="38" height="22" rx="11" fill="{fill}" stroke="{INK}" stroke-width="2.4"/>'
            f'<text x="101" y="112" text-anchor="middle" font-family="Verdana, \'DejaVu Sans\', sans-serif" '
            f'font-weight="bold" font-size="13" fill="{ink}">{text}</text>')


def place(svg, x=64, y=72, s=0.86):
    return G(svg, transform=f"translate({x} {y}) scale({s})")


def drop(x, y):
    return P(f"M{x:.1f} {y:.1f} C{x - 1.6:.1f} {y + 2:.1f} {x - 1.6:.1f} {y + 3.6:.1f} {x:.1f} {y + 4:.1f} "
             f"C{x + 1.6:.1f} {y + 3.6:.1f} {x + 1.6:.1f} {y + 2:.1f} {x:.1f} {y:.1f} Z", WHITE, w=1.3)


# ---------------------------------------------------------------- 배지 7개

def swim():
    """3.8km 완영: 멍한 얼굴로 개헤엄 치는 달콩이."""
    art = ""
    for i in range(10):
        x = 2 + i * 13.6
        art += (f'<rect x="{x:.1f}" y="{26 + i * 0.9:.1f}" width="11.6" height="6.6" rx="3.3" '
                f'fill="{"#ff5a5a" if i % 2 else WHITE}" stroke="{INK}" stroke-width="1.4"/>')
    for x, y, r in ((22, 52, 2.4), (104, 46, 3), (98, 60, 1.7)):
        art += f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{WHITE}" stroke-width="1.4" opacity=".9"/>'
    tx, ty = arm_tip(-24, 2, 128)
    drops = drop(tx - 9, ty - 8) + drop(tx - 2, ty - 12) + drop(tx - 13, ty) + drop(36, 6)
    dog = kong("swim", eyes="blank", mouth_kind="open",
               arms=arm(-24, 2, 128, paw=CREAM_HI) + arm(25, 8, -35), feet_svg="", tail=False, front=drops)
    art += place(dog, 64, 76, 0.9)
    water = ("M0 86 C8 81 16 81 24 86 C32 91 40 91 48 86 C56 81 64 81 72 86 C80 91 88 91 96 86 "
             "C104 81 112 81 120 86 C124 89 126 90 128 90 L128 128 L0 128 Z")
    art += P(water, "#3aa6ec", w=2.2, extra=' fill-opacity=".92"')
    art += P("M6 92 C14 88 20 88 28 92 M52 93 C60 89 66 89 74 93 M98 92 C106 88 112 88 120 92",
             stroke=WHITE, w=2, extra=' opacity=".75"')
    art += P("M30 84 C36 80 44 80 48 83 M80 83 C86 80 94 80 98 84", stroke=WHITE, w=1.8, extra=' opacity=".9"')
    return frame("swim", "#7fd0fb", art)


def iron():
    """철인3종 완주: 철갑옷 입은 인조인간 달콩이, 표정은 시큰둥."""
    art = rays(64, 64, 12, "#3f5684", 0.6)
    art += P("M8 40 H26 V30 H38 M90 20 V30 H106 V42 M12 98 H28 V108 M102 94 H118", stroke="#6f86b8", w=1.6)
    for x, y in ((38, 30), (106, 42), (28, 108), (118, 94)):
        art += f'<circle cx="{x}" cy="{y}" r="2.2" fill="#ff7fb8"/>'
    plate = (P("M-40 3 L40 3 L40 40 L-40 40 Z", STEEL, stroke=None)
             + P("M-40 3 L40 3", w=2.2) + P("M-26 30 L26 30", stroke=STEEL_SH, w=2)
             + "".join(E(x, 8, 1.4, 1.4, STEEL_SH, stroke=None) for x in (-24, -14, 14, 24))
             + E(0, 17, 7.4, 7.4, "#2b2f45", w=2) + heart(0, 17.4, 4.4, "#ff5fa2", stroke=None)
             + E(-1.6, 15.4, 1.1, 0.8, WHITE, stroke=None))
    helmet = (P("M-31.5 -8 C-31.5 -30 -17 -36 0 -36 C17 -36 31.5 -30 31.5 -8 "
                "C25 -20 13.6 -25 0 -25 C-13.6 -25 -25 -20 -31.5 -8 Z", STEEL, w=2.2)
              + P("M-16 -32 C-6 -34.6 6 -34.6 16 -32", stroke=STEEL_HI, w=2.2)
              + E(0, -30, 3.4, 2.4, "#7fd8ff", w=1.4)
              + P("M0 -36 L0 -44", w=2) + E(0, -46, 2.6, 2.6, "#ff5fa2", w=1.6))
    for sx in (-1, 1):
        helmet += P(f"M{31.2 * sx} -9 C{34 * sx} -1 {33 * sx} 7 {28.6 * sx} 11 L{25 * sx} 3 "
                    f"C{27 * sx} -1 {28 * sx} -5 {28.4 * sx} -9 Z", STEEL, w=2)

    def metal_arm(x, y, r):
        return arm(x, y, r, fill=STEEL) + G(P("M-5.2 4 L5.2 4", stroke=STEEL_SH, w=2), transform=f"translate({x} {y}) rotate({r})")

    boots = "".join(E(11 * sx, 31, 8.6, 5.4, STEEL) + P(f"M{11 * sx - 6} 30 L{11 * sx + 6} 30", stroke=STEEL_SH, w=1.6)
                    for sx in (-1, 1))
    dog = kong("iron", eyes="meh", mouth_kind="flat", ear_fill=STEEL, ear_in=STEEL_SH, costume=plate, head=helmet,
               arms=metal_arm(-27, 4, 22) + metal_arm(27, 4, -22), feet_svg=boots, blush=False)
    art += place(dog, 64, 74, 0.86)
    return frame("iron", "#2e4370", art)


def bronze():
    """평영 50m 3위: 수영모 쓰고 동메달 든 달콩이. 귀는 수영모 위로 삐져나옴."""
    art = rays(64, 60, 10, "#5fdbcd", 0.6, 0.3)
    cap = (P("M-30 -14 C-30 -32 -16 -38 0 -38 C16 -38 30 -32 30 -14 C22 -19 12 -21 0 -21 C-12 -21 -22 -19 -30 -14 Z",
             "#ff8a3d", w=2.2)
           + P("M-12 -35.6 C-6 -37.6 6 -37.6 12 -35.6", stroke="#ffd0a8", w=2.4)
           + P("M-31 -20 C-14 -26 14 -26 31 -20", stroke="#2b2f45", w=2.6))
    for sx in (-1, 1):
        cap += E(9.6 * sx, -25, 7, 5, "#7fd8ff", w=2) + E(9.6 * sx - 2.2, -26.4, 2, 1.2, WHITE, stroke=None)
    medal = (P("M-11 3 L-3 18 L3 18 L11 3 L5 3 L0 12 L-5 3 Z", "#3d7bd9", w=1.8)
             + E(0, 23, 9.6, 9.6, "#cd7f3a", w=2.2) + E(0, 23, 6.8, 6.8, "#e09a58", stroke=None)
             + '<text x="0" y="27.4" text-anchor="middle" font-family="Verdana, sans-serif" font-weight="bold" '
               'font-size="12" fill="#ffffff" stroke="#8a4b1c" stroke-width="2" paint-order="stroke">3</text>')
    dog = kong("bronze", eyes="happy", mouth_kind="open", head=cap, mid=medal,
               arms=arm(-26, 4, -38, paw=CREAM_HI) + arm(26, 4, 38, paw=CREAM_HI))
    art += place(dog, 64, 72, 0.86)
    art += P("M0 116 C10 112 20 112 30 116 C40 120 50 120 60 116 C70 112 80 112 90 116 C100 120 110 120 128 114 "
             "L128 128 L0 128 Z", "#2fb3a6", w=1.8)
    return frame("bronze", "#3cc7b8", art)


def uaena():
    """유애나 7~9기: 하트 눈으로 응원봉 흔드는 달콩이. 3기수라 x3."""
    art = ""
    for x, y, s in ((22, 34, 1.1), (30, 80, 0.8), (104, 74, 0.9), (60, 14, 0.7), (16, 58, 0.6)):
        art += sparkle(x, y, s)
    for x, y, s in ((104, 96, 3.6), (20, 98, 3), (40, 16, 2.6)):
        art += heart(x, y, s, "#ffd1e6", stroke=None)
    band = P("M-23 -24 C-12 -33 12 -33 23 -24", stroke="#ff5fa2", w=3.4)
    for sx in (-1, 1):
        band += P(f"M{9 * sx} -31 C{10 * sx} -35 {8 * sx} -38 {10 * sx} -41", w=1.6) + heart(10 * sx, -44, 4, "#ff5fa2", w=1.6)
    tx, ty = arm_tip(27, 0, -158)
    stick = (tube(f"M{tx:.1f} {ty + 2:.1f} L{tx + 4:.1f} {ty - 18:.1f}", 4.6, "#f2f2f7")
             + E(tx + 5, ty - 27, 10.6, 10.6, WHITE, w=2.2, extra=' fill-opacity=".6"')
             + heart(tx + 5, ty - 27, 6.4, "#ff7fbf", w=1.8) + sparkle(tx + 16, ty - 36, 0.55) + sparkle(tx - 6, ty - 36, 0.45))
    dog = kong("uaena", eyes="heart", mouth_kind="open", head=band, mid=stick,
               arms=arm(-27, 2, 140, paw=CREAM_HI) + arm(27, 0, -158, paw=CREAM_HI))
    art += place(dog, 62, 74, 0.84)
    return frame("uaena", "#a98af0", art, over=tier_pill("x3"))


def taekwondo():
    """태권도 3품: 도복에 품띠 매고 옆차기하는 달콩이."""
    art = '<circle cx="64" cy="62" r="42" fill="#ff6b6b"/><circle cx="64" cy="62" r="28" fill="#ff8a8a"/>'
    dobok = (P("M-40 3 L40 3 L40 40 L-40 40 Z", WHITE, stroke=None)
             + P("M-12 3 L0 15 L12 3", stroke=INK, w=1.8)
             + P("M-12 3 L-7.6 3 L0 11 L0 15 Z", "#1f1f24", stroke=None) + P("M12 3 L7.6 3 L0 11 L0 15 Z", "#d62f2f", stroke=None)
             + P("M-40 18 L0 18 L0 24 L-40 24 Z", "#1f1f24", stroke=None) + P("M0 18 L40 18 L40 24 L0 24 Z", "#d62f2f", stroke=None)
             + P("M-40 18 L40 18 M-40 24 L40 24", w=1.8))
    knot = (P("M-4 17 L4 17 L3 25 L-3 25 Z", "#d62f2f", w=1.6) + P("M-2 25 L-7 34 L-2.4 34 L0 26 Z", "#1f1f24", w=1.4)
            + P("M2 25 L7 34 L2.4 34 L0 26 Z", "#d62f2f", w=1.4))
    leg = tube("M14 24 L42 16", 10, WHITE) + E(47, 14.6, 6.6, 5, CREAM, extra=' transform="rotate(-16 47 14.6)"')
    lines = P("M50 2 L60 -1 M54 26 L64 26 M46 -6 L54 -12", stroke=WHITE, w=2.4)
    tx, ty = arm_tip(-27, 4, 88, length=14)
    punch = P(f"M{tx - 6:.1f} {ty - 6:.1f} L{tx - 14:.1f} {ty - 8:.1f} M{tx - 6:.1f} {ty + 5:.1f} L{tx - 14:.1f} {ty + 7:.1f}", stroke=WHITE, w=2.4)
    guard = arm(-27, 4, 88, fill=WHITE, paw=CREAM) + arm(27, 4, -18, fill=WHITE, paw=CREAM) + punch
    dog = kong("tkd", eyes="fierce", mouth_kind="shout", costume=dobok, mid=knot + leg, arms=guard,
               feet_svg=feet(which=(-1,)), front=lines)
    art += place(dog, 58, 72, 0.84)
    return frame("tkd", "#e84a4a", art)


def lions():
    """삼성 라이온즈 어린이회원(1999): 파란 모자와 줄무늬 유니폼, 방망이 멘 달콩이."""
    blue = "#1f5fc4"
    art = P("M8 18 C34 40 34 88 8 110", stroke=WHITE, w=2.6, extra=' opacity=".35"')
    art += P("M120 18 C94 40 94 88 120 110", stroke=WHITE, w=2.6, extra=' opacity=".35"')
    for k in range(7):
        y = 28 + k * 11
        dx = abs(k - 3) * 2.2
        art += P(f"M{18 + dx} {y} l5 -3 M{110 - dx} {y} l-5 -3", stroke="#ff6b6b", w=2, extra=' opacity=".7"')
    jersey = (P("M-40 3 L40 3 L40 40 L-40 40 Z", WHITE, stroke=None)
              + "".join(P(f"M{x} 3 L{x} 40", stroke="#c9d6f0", w=1) for x in (-24, -16, -8, 8, 16, 24))
              + P("M-11 3 L0 12 L11 3", stroke=blue, w=3) + P("M0 12 L0 40", stroke="#b5c4e2", w=1.4)
              + f'<text x="0" y="24" text-anchor="middle" font-family="\'Brush Script MT\', \'Segoe Script\', cursive" '
                f'font-style="italic" font-weight="bold" font-size="12" fill="{blue}" stroke="#ffffff" stroke-width="2" '
                f'paint-order="stroke" transform="rotate(-8 0 21)">Lions</text>'
              + P("M-40 3 L40 3", stroke=blue, w=2.4))
    cap = (P("M-28 -22 C-28 -38 -15 -44 0 -44 C15 -44 28 -38 28 -22 Z", blue, w=2.2)
           + P("M-12 -41.6 C-6 -44 6 -44 12 -41.6", stroke="#5b8fe0", w=2.2) + E(0, -44, 3, 1.8, blue, w=1.6)
           + P("M-28 -22 C-12 -26 12 -26 28 -22 C31 -19 25 -16.4 0 -17.4 C-25 -16.4 -31 -19 -28 -22 Z", "#17489a", w=2.2)
           + '<text x="0" y="-27.6" text-anchor="middle" font-family="Verdana, sans-serif" font-weight="bold" '
             'font-size="11" fill="#ffffff">L</text>')
    bat = tube("M30 14 L40 -4", 3.6, "#c98a4b") + tube("M40 -4 L50 -24", 7.4, "#e0ad74")
    ball = (E(-33, 15, 6.6, 6.6, WHITE, w=2)
            + P("M-37 10.6 C-34.4 13.6 -34.4 16.6 -37 19.6 M-29 10.6 C-31.6 13.6 -31.6 16.6 -29 19.6", stroke="#e23b3b", w=1.3))
    dog = kong("lions", eyes="blank", mouth_kind="w", look=(0.6, 0.4), costume=jersey, head=cap, mid=bat,
               arms=arm(-27, 3, 30, fill=WHITE, paw=CREAM) + arm(27, 3, -62, fill=WHITE, paw=CREAM), front=ball)
    art += place(dog, 62, 74, 0.84)
    return frame("lions", "#3f7be0", art)


def doljanchi():
    """돌잔치 장거리상(다수 수상): 봇짐 메고 먼 길 걸어온 달콩이, 표정은 시큰둥."""
    art = ""
    for x, y, w, h in ((8, 66, 30, 22), (92, 64, 30, 26), (34, 10, 26, 16)):
        art += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#ffe7a3" opacity=".8"/>'
    art += P("M16 34 C26 10 70 2 88 14", stroke=WHITE, w=3.2, extra=' stroke-dasharray="1 7"')
    art += P("M16 37 C10 29 10 23 16 20 C22 23 22 29 16 37 Z", "#ff5fa2", w=1.8) + E(16, 26.4, 2.4, 2.4, WHITE, stroke=None)
    bundle = (P("M-10 0 C-12 -10 -6 -14 0 -12 C6 -14 12 -10 10 0 C9 7 4 10 0 10 C-4 10 -9 7 -10 0 Z", "#4f7fe0", w=2)
              + "".join(E(x, y, 1.5, 1.5, WHITE, stroke=None) for x, y in ((-5, -4), (3, -6), (-1, 2), (6, 3), (-7, 4)))
              + P("M0 -11 C-4 -16 -9 -18 -10 -15 C-10 -12 -5 -11 0 -11 Z M0 -11 C4 -16 9 -18 10 -15 C10 -12 5 -11 0 -11 Z",
                  "#4f7fe0", w=1.8)
              + E(0, -11, 2.6, 2.2, "#3a63c4", w=1.6))
    tx, ty = arm_tip(-27, 2, 148)
    stick = (tube(f"M{tx + 6:.1f} {ty + 10:.1f} L{tx - 10:.1f} {ty - 16:.1f}", 3.4, "#b07a48")
             + G(bundle, transform=f"translate({tx - 12:.1f} {ty - 24:.1f})"))
    sweat = P("M24 -26 C21.6 -21.6 21.6 -18.6 24 -17.4 C26.4 -18.6 26.4 -21.6 24 -26 Z", "#8fd3ff", w=1.6)
    dog = kong("dol", eyes="meh", mouth_kind="flat", mid=stick, extra_face=sweat,
               arms=arm(-27, 2, 148, paw=CREAM_HI) + arm(27, 3, -22))
    art += place(dog, 60, 74, 0.84)
    cake = (P("M-14 8 C-14 12 14 12 14 8 L14 -2 L-14 -2 Z", WHITE, w=1.8)
            + P("M-14 -2 L14 -2 L14 2 C12 5 10 1 8 4 C6 7 4 2 2 5 C0 7 -2 2 -4 5 C-6 7 -8 2 -10 5 C-12 6 -14 3 -14 2 Z",
                "#ff9fc8", w=1.6)
            + P("M-8 -2 L-8 -10 L8 -10 L8 -2", WHITE, w=1.8)
            + P("M-1 -10 L-1 -22 L-4 -19 M-1 -22 L1 -22 L1 -10", "#ffd34d", w=1.6)
            + P("M0 -24 C-2.4 -27 0 -31 0.6 -32 C1.4 -30 3 -27 0 -24 Z", "#ff8a3d", w=1.2))
    art += G(cake, transform="translate(100 82) scale(0.86)")
    return frame("dol", "#ffd060", art, over=tier_pill("xN", fill="#ffd34d", ink="#6b4a00"))


# 파일 이름, 접근성 이름, 그림 함수. 연도와 대회 이름은 README 글자로 쓴다.
BADGES = [
    ("swim", "멍한 얼굴로 개헤엄 치는 달콩이 배지", swim),
    ("triathlon", "철갑옷 입은 인조인간 달콩이 배지", iron),
    ("breaststroke", "수영모 쓰고 동메달 든 달콩이 배지", bronze),
    ("uaena", "하트 눈으로 응원봉 든 달콩이 배지, 3기수", uaena),
    ("doljanchi", "봇짐 메고 먼 길 온 달콩이 배지", doljanchi),
    ("taekwondo", "도복 입고 옆차기하는 달콩이 배지", taekwondo),
    ("lions", "야구 유니폼 입고 방망이 멘 달콩이 배지", lions),
]


# ---------------------------------------------------------------- PNG로 굽기

def badge_svg(label, art, bg=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PX}" height="{PX}" viewBox="0 0 {SIZE} {SIZE}" '
            f'role="img" aria-label="{label}">{bg}{art}</svg>\n')


def rasterize(label, art, out_png, out_px=OUT_PX):
    """흰 바탕과 검은 바탕에 한 번씩 그려 알파를 되살린다: a = 1 - (흰 - 검) / 255."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        shots = {}
        for name, color in (("w", "#ffffff"), ("k", "#000000")):
            f = td / f"{name}.svg"
            f.write_text(badge_svg(label, art, f'<rect x="-8" y="-8" width="144" height="144" fill="{color}"/>'))
            subprocess.run(["qlmanage", "-t", "-s", str(PX), "-o", str(td), str(f)], check=True, capture_output=True)
            shots[name] = np.asarray(Image.open(td / f"{name}.svg.png").convert("RGB"), dtype=np.float32)
        w, k = shots["w"], shots["k"]
        alpha = np.clip(1 - (w - k).mean(axis=2) / 255, 0, 1)
        rgb = np.where(alpha[..., None] > 1e-3, k / np.maximum(alpha[..., None], 1e-3), 0)
        rgba = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).round().astype(np.uint8)
        Image.fromarray(rgba, "RGBA").resize((out_px, out_px), Image.LANCZOS).save(out_png, optimize=True)


def main():
    root = Path(__file__).resolve().parents[1] / "assets"
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "achievements"
    out.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[2:])
    for name, label, fn in BADGES:
        if only and name not in only:
            continue
        rasterize(label, fn(), out / f"{name}.png")
        print(out / f"{name}.png")


if __name__ == "__main__":
    main()
