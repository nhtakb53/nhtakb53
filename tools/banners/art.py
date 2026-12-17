"""배너 캐릭터 그림: 달콩이(옆모습 리그)와 언니.

리그의 관절 위치와 class 이름은 기존 배너 애니메이션과 같다. 그림만 바꾼다.
좌표는 리그 원점(발바닥 중앙, y=0이 땅) 기준이고 오른쪽을 본다.

달콩이 관절: 몸 dbody / 앞다리 (14,-20)(18,-20) / 뒷다리 (-14,-20)(-10,-20)
            꼬리 (-22,-33) / 머리 (24,-40) / 귀 머리 기준 (-6,-11)(4,-12)
언니 관절:   뒷팔 (-7,-59) / 다리 (-5,-17)(5,-17) / 치마 (0,-43) / 머리카락 (-1,-99) / 앞팔 (8,-59)
"""

INK = "#3a2418"
LW = 2.0  # 기본 외곽선 두께(리그 단위)

# 달콩이 색: 앱 아이콘의 살구빛 크림 털, 흰 주둥이와 가슴
FUR = "#f8ddb4"
FUR_SH = "#ecbd84"
FUR_DEEP = "#df9d5e"
FUR_FAR = "#ecc896"
WHITE = "#fff8ee"
WHITE_SH = "#f0dcc4"
EAR_IN = "#f5a7a0"
BLUSH = "#ff8fa8"
NOSE = "#4e2b20"
EYE = "#22140d"
BANDANA = "#ff5fa2"
BANDANA_SH = "#e23d86"


def P(d, fill="none", stroke=INK, w=LW, extra=""):
    st = f' stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{st}{extra}/>'


def E(cx, cy, rx, ry, fill, stroke=None, w=LW, extra=""):
    st = f' stroke="{stroke}" stroke-width="{w}"' if stroke else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{st}{extra}/>'


def G(inner, transform=None, cls=None, style=None):
    a = ""
    if cls:
        a += f' class="{cls}"'
    if transform:
        a += f' transform="{transform}"'
    if style:
        a += f' style="{style}"'
    return f"<g{a}>{inner}</g>"


# ---------------------------------------------------------------- 달콩이

def d_leg(kind, far=False):
    """다리 하나. 관절 기준, 아래로 20 내려가 발바닥이 땅(y≈20)에 닿는다."""
    if kind == "front":
        fill = FUR_FAR if far else WHITE
        d = ("M-4.2 -8 C-4.6 1 -3.4 8 -3 14 C-3.6 17.6 -1.8 20 1.6 20 "
             "C4.8 20 6.8 18.8 6.2 16.6 C5.8 15.2 4.4 14.8 3.2 14.2 C3.2 8 4.4 0 4.2 -8 Z")
    else:
        fill = FUR_FAR if far else FUR
        d = ("M-5.6 -8 C-6.2 0 -3 5 -2.8 9 C-2.6 11 -3.4 12.6 -3.2 14.6 C-3.4 17.8 -1.6 20 1.6 20 "
             "C4.8 20 6.8 18.8 6.2 16.6 C5.8 15.2 4.4 14.8 3.4 14.4 C3.2 11 4.6 6 5 -8 Z")
    toe = P("M2.4 17.4 L2.6 19.6 M4.4 17 L4.6 19.2", stroke=INK, w=1.1)
    paw = "" if far else P("M-3.2 15.6 C-1 16.6 2 16.6 3.6 15.4", fill="none", stroke=WHITE_SH, w=1.4)
    return P(d, fill) + paw + toe


def d_tail():
    """진도 말린 꼬리. 엉덩이 위 관절 기준."""
    outer = ("M-1 4 C-9 0 -13 -11 -9 -19 C-5 -27 6 -28 11 -21 C15 -15 11 -8 5 -9 "
             "C1 -9.6 0.6 -14 4 -15 C1.4 -19 -4 -17 -4.6 -12 C-5.4 -6 -1 -1 5 1.5 Z")
    under = "M-3 0 C-8 -4 -9.6 -11 -7.4 -16 C-6 -11 -3 -5 4 -1 Z"
    tip = "M3 -26.2 C7.4 -26 11.6 -23.6 12.4 -19 C10.4 -21.6 6.6 -23.6 3 -26.2 Z"
    return P(outer, FUR) + P(under, WHITE, stroke=None) + P(tip, FUR_SH, stroke=None) + P(outer, "none")


def d_torso(bandana=True):
    body = ("M15 -39 C5 -43.5 -13 -43.5 -22 -38 C-30.5 -33 -30.5 -20 -22.5 -15.5 "
            "C-13 -12 1 -13 10 -15.5 C19 -18 27.5 -23 26.5 -31 C25.8 -36 21 -38.6 15 -39 Z")
    saddle = ("M15 -39 C5 -43.5 -13 -43.5 -22 -38 C-26.6 -35.4 -28.4 -31.4 -28 -27.6 "
              "C-20 -32 -8 -34 4 -33.6 C10 -33.4 14 -35.6 15 -39 Z")
    belly = ("M26.5 -31 C27.5 -23 19 -18 10 -15.5 C2 -13.2 -8 -13 -14 -14.4 "
             "C-6 -17.6 4 -19 11 -22.6 C17 -25.6 21 -30.6 22 -36.6 C24.6 -35.4 26.2 -33.4 26.5 -31 Z")
    thigh = "M-15.4 -31.6 C-10.6 -29.6 -9 -24 -10.4 -18.6"
    out = P(body, FUR, stroke=None) + P(saddle, FUR_SH, stroke=None) + P(belly, WHITE, stroke=None)
    out += P(body, "none") + P(thigh, stroke=INK, w=1.4)
    if bandana:
        band = "M14 -31.6 C19 -28.6 25 -27.8 29.6 -29.6 C28.6 -25 26 -19.6 22.4 -16.8 C19.6 -20.6 16.4 -26.4 14 -31.6 Z"
        out += P(band, BANDANA, w=1.8) + P("M18.4 -27.6 C20.6 -24.6 22 -21.8 22.8 -19.4", stroke=BANDANA_SH, w=1.2)
        out += E(24.6, -25.2, 1.0, 1.0, "#ffffff", extra=' opacity=".9"') + E(20.4, -24.2, 0.8, 0.8, "#ffffff", extra=' opacity=".9"') + E(26.8, -28.2, 0.7, 0.7, "#ffffff", extra=' opacity=".9"')
    return out


def d_ear(near):
    if near:
        d = "M-3 1.5 C-1.4 -5 0.4 -11.6 2.6 -16.4 C3.4 -18 5.2 -18 5.6 -16.2 C7 -10 7.8 -4 7.6 2.4 Z"
        inner = "M-0.4 0 C0.6 -5 1.8 -9.6 3.4 -13 C4.6 -8.6 5.2 -4.4 5.2 0 Z"
    else:
        d = "M-5 1.5 C-5.8 -5 -6.4 -11.4 -5.2 -16.6 C-4.8 -18.4 -3 -18.6 -2.2 -17.4 C0.8 -12.4 3.8 -6.4 6 -1 Z"
        inner = "M-3.4 -0.6 C-3.8 -5.4 -4 -9.6 -3.6 -13.4 C-1.6 -9.6 0.6 -5.6 2.6 -1.6 Z"
    tuft = "M0 -1 C0.6 -3 1.6 -4.4 2.6 -5.2" if near else "M-2.6 -1.6 C-2 -3.4 -1 -4.6 0 -5.4"
    return P(d, FUR_DEEP) + P(inner, EAR_IN, stroke=None) + P(tuft, stroke=WHITE, w=1.3)


HEAD = ("M-13 2 C-16 -6 -12.4 -15.4 -2 -16.8 C8 -18.2 15.4 -12.6 16.4 -6 "
        "C17 -2.4 16.6 1.6 14.6 4.6 C11.6 10 5.8 13 0 13 C-2.6 13.8 -4.8 12.4 -6 12.8 "
        "C-8 13.2 -10 11.4 -10 10 C-12 10 -14 8 -13 6 C-14.6 5 -14 3 -13 2 Z")
MASK = ("M-9.6 7 C-8.6 2 -3.6 0 1.6 0.6 C6 1.2 8.4 -1.6 11 -3.4 C14 -5.4 17 -3.4 17 0 "
        "L17 6 C13 11 6 13 0 13 C-2.6 13.8 -4.8 12.4 -6 12.8 C-8 13.2 -10 11.4 -9.6 7 Z")
MUZZLE = "M9 -2.4 C14 -5.4 23 -4.6 25.4 -0.4 C27 2.6 25.4 7 21.2 8.6 C17 10.2 11.4 9.8 8.4 7.4 Z"
MUZZLE_LINE = "M10.2 -3.2 C15 -5.4 23 -4.6 25.4 -0.4 C27 2.6 25.4 7 21.2 8.6 C17 10.2 12 9.8 9.2 7.8"
NOSE_D = "M21.4 -1.6 C23.4 -3.2 27.2 -2.4 27.2 0.2 C27.2 2.6 24.6 3.8 22.6 3 C21 2.4 20.2 -0.4 21.4 -1.6 Z"


def d_eye(cx, cy, rx, ry, look=(0, 0)):
    lx, ly = look
    return (E(cx + lx, cy + ly, rx, ry, EYE)
            + E(cx + lx - rx * 0.34, cy + ly - ry * 0.38, rx * 0.36, ry * 0.32, "#ffffff")
            + E(cx + lx + rx * 0.4, cy + ly + ry * 0.42, rx * 0.16, ry * 0.14, "#ffffff", extra=' opacity=".85"'))


def d_face(mouth="smile", look=(0, 0), blink=False):
    out = P(MUZZLE, WHITE, stroke=None) + P(MUZZLE_LINE, "none")
    if blink == "squint":
        out += P("M-1.4 -7.6 L4 -4.2 L-1.4 -1", stroke=EYE, w=2)
        out += P("M14.6 -8.6 L9.4 -5.2 L14.6 -2", stroke=EYE, w=2)
    elif blink:
        out += P("M-1.6 -4 C0.4 -1.6 3.6 -1.6 5.4 -4", stroke=EYE, w=1.8)
        out += P("M8.6 -5 C10.4 -2.8 13 -2.8 14.6 -5", stroke=EYE, w=1.8)
    else:
        out += d_eye(2, -4, 3.5, 4.1, look) + d_eye(11.4, -5, 3.0, 3.8, look)
    out += E(-4.2, 5.4, 3.6, 2.2, BLUSH, extra=' opacity=".7"')
    out += P(NOSE_D, NOSE, w=1.4) + E(23.8, -0.9, 1.1, 0.7, "#ffffff", extra=' opacity=".85"')
    if mouth == "smile":
        out += P("M23.6 3.4 C23.8 5.4 22.6 6.8 20.6 6.8 C19.2 6.8 18.2 6.2 17.6 5.2", w=1.4)
    elif mouth == "open":
        out += P("M14.6 6.6 C15.6 13.4 23 14.6 25 5.4 C21.6 7.6 17.6 8 14.6 6.6 Z", "#6e2626", w=1.5)
        out += P("M16.6 10.6 C17.6 13.6 21.8 14 23.2 10.4 C21 9.4 18.6 9.4 16.6 10.6 Z", "#ff7f9a", stroke=None)
    elif mouth == "hold":
        out += P("M23.6 3.4 C23.8 5.6 22.4 7.4 20 7.6", w=1.4)
    elif mouth == "wavy":
        out += P("M15.4 7.6 C16.6 6 17.8 6 19 7.6 C20.2 9.2 21.4 9.2 22.6 7.6 C23.4 6.6 24 5.4 23.8 3.6", w=1.5)
    return out


PENCIL = ('<path d="M5.21 11.10 L10.05 12.34 L11.64 6.14 L6.79 4.90 Z" fill="#ff9fb6" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>'
          '<path d="M10.05 12.34 L12.95 13.09 L14.54 6.89 L11.64 6.14 Z" fill="#c9ccd6" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>'
          '<path d="M12.95 13.09 L36.46 19.11 L38.05 12.91 L14.54 6.89 Z" fill="#ffd34d" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>'
          '<path d="M14.72 10.24 L36.28 15.76" stroke="#f0b400" stroke-width="1.4"/>'
          '<path d="M36.46 19.11 L45.00 18.00 L38.05 12.91 Z" fill="#f2c99a" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>'
          '<path d="M41.80 18.42 L45.00 18.00 L42.39 16.09 Z" fill="#3a3a46"/>').format(ink=INK)


def d_tongue():
    return P("M-1.2 -0.4 C-1.4 3.6 0 6.4 2.4 6.4 C4.8 6.4 5.6 3.6 4.8 -0.6 Z", "#ff7f9a", w=1.4) + \
        P("M1.8 0.6 L1.9 3.6", stroke="#e0566f", w=1)


def d_head(ears_cls=("dear", "dear2"), mouth="smile", look=(0, 0), extra="", tongue_cls=None, blink=False):
    far = G(d_ear(False), cls=ears_cls[0]) if ears_cls[0] else d_ear(False)
    near = G(d_ear(True), cls=ears_cls[1]) if ears_cls[1] else d_ear(True)
    # 두 귀 모두 머리 뒤에 둔다. 머리 윗선 위로 나온 부분만 보인다
    out = G(far, transform="translate(-6 -11)") + G(near, transform="translate(4 -12)")
    out += P(HEAD, FUR, stroke=None) + P(MASK, WHITE, stroke=None)
    out += P("M-7 -15.4 C-2 -18 5 -18.4 10 -16.4 C4 -13.6 -2 -13.4 -7 -15.4 Z", FUR_SH, stroke=None, extra=' opacity=".8"')
    out += P(HEAD, "none")
    if tongue_cls:
        out += G(G(d_tongue(), cls=tongue_cls), transform="translate(18.6 10.8)")
    out += d_face(mouth, look, blink) + extra
    return out


def dalkong_parts(head_inner, legs, tail_cls="dtail", bandana=True):
    """legs: [(pivot, kind, far, cls, style, rot)] 순서대로 먼 다리 → 몸 → 가까운 다리."""
    def leg(p):
        (x, y), kind, far, cls, style, rot = p
        inner = d_leg(kind, far)
        tr = f"translate({x} {y})" + (f" rotate({rot})" if rot else "")
        return G(G(inner, cls=cls, style=style) if cls else inner, transform=tr)
    far_legs = "".join(leg(p) for p in legs if p[2])
    near_legs = "".join(leg(p) for p in legs if not p[2])
    tail = G(G(d_tail(), cls=tail_cls) if tail_cls else d_tail(), transform="translate(-22 -33)")
    return far_legs + near_legs + tail + d_torso(bandana) + head_inner


RUN_LEGS = [
    ((18, -20), "front", True, "dlf", "animation-delay:-0.05s", 0),
    ((-10, -20), "back", True, "dlb", "animation-delay:-0.05s", 0),
    ((14, -20), "front", False, "dlf", "animation-delay:0.0s", 0),
    ((-14, -20), "back", False, "dlb", "animation-delay:0.0s", 0),
]


def dalkong_run(head_extra="", mouth="open", tongue_cls=None, spd=""):
    head = G(G(d_head(mouth=mouth, extra=head_extra, tongue_cls=tongue_cls), cls="dhead"), transform="translate(24 -40)")
    return spd + dalkong_parts(head, RUN_LEGS)


def spd_lines(length=12, w=1.8):
    return "".join(
        f'<path class="spd" style="animation-delay:{dl}" d="M{x} {y} h-{length}" stroke="{INK}" stroke-width="{w}" stroke-linecap="round"/>'
        for dl, x, y in (("0.00s", -36, -34), ("-0.09s", -39, -24), ("-0.18s", -42, -14)))


def dalkong_stand_pencil():
    """연필 물고 글씨 쓰는 자세(stack-title pstand). 머리는 hrot으로 움직인다."""
    legs = [((18, -20), "front", True, None, None, 4), ((-10, -20), "back", True, None, None, -4),
            ((14, -20), "front", False, None, None, 0), ((-14, -20), "back", False, None, None, 2)]
    head = G(G(d_head(mouth="hold", look=(1.4, 1.6), extra=PENCIL), cls="hrot"), transform="translate(24 -40)")
    return dalkong_parts(head, legs)


def dalkong_strain_body():
    """똥 싸는 자세(lawn dvs). 기존 strain 안쪽 회전 그룹의 내용."""
    legs = [((18, -20), "front", True, None, None, 12), ((-10, -20), "back", True, None, None, -42),
            ((14, -20), "front", False, None, None, 16), ((-14, -20), "back", False, None, None, -45)]
    far = G(d_ear(False), transform="translate(-6 -11) rotate(-8)")
    near = G(d_ear(True), transform="translate(4 -12) rotate(-6)")
    head = far + near + P(HEAD, FUR, stroke=None) + P(MASK, WHITE, stroke=None) + P(HEAD, "none")
    head += d_face("wavy", blink="squint")
    head = G(head, transform="translate(24 -40) rotate(14)")
    out = "".join(G(d_leg(k, f), transform=f"translate({x} {y}) rotate({r})") for (x, y), k, f, _, _, r in legs)
    out += G(d_tail(), transform="translate(-22 -33) rotate(-26)")
    return out + d_torso() + head


# ---------------------------------------------------------------- 언니

SKIN = "#fbe0cc"
SKIN_SH = "#f1c6ab"
HAIR = "#7b4a2e"
HAIR_HI = "#a0673f"
HAIR_SH = "#5e3621"
CARDI = "#f0d09a"
CARDI_SH = "#dcb173"
SHIRT = "#ffffff"
SKIRT = "#6e9156"
SKIRT_SH = "#56763f"
SHOE = "#a86f4a"
SOCK = "#ffffff"
GLASS = "#3a2418"


def u_arm():
    sleeve = "M-3.6 -3 C-4.4 3 -4.2 8.6 -3.6 12.4 L3.6 12.4 C4.2 8.6 4.4 3 3.6 -3 C2 -4.6 -2 -4.6 -3.6 -3 Z"
    cuff = "M-3.8 10.4 L3.8 10.4 L3.6 13.4 L-3.6 13.4 Z"
    hand = E(0, 15.6, 3.6, 3.4, SKIN, INK)
    return P(sleeve, CARDI) + P(cuff, SHIRT, w=1.6) + hand


def u_leg():
    leg = "M-2.4 -1 L-2.4 9 L2.4 9 L2.4 -1 Z"
    sock = "M-2.8 7.6 L2.8 7.6 L2.8 13 L-2.8 13 Z"
    shoe = "M-3.4 11.6 C-4 15.6 -1 16.8 2.6 16.8 C6.4 16.8 8.4 15.6 7.6 13.6 C7 12 4 11.4 2.6 11.6 Z"
    return P(leg, SKIN, w=1.8) + P(sock, SOCK, w=1.8) + P(shoe, SHOE, w=1.8) + \
        P("M-2.6 14.6 C0.6 15.4 4.4 15.4 7.6 14.4", stroke="#c99a74", w=1.1)


def u_skirt():
    sk = "M-12 0 L13 0 L18.6 25.4 C7 28.6 -6 28.6 -17.6 25.4 Z"
    pleats = "M-6 1.4 L-9.6 26.6 M0.5 1.4 L0.6 27.6 M7 1.4 L10.6 26.6"
    shade = "M0.5 1.4 L7 1.4 L10.6 26.6 C7 27.4 3.6 27.6 0.6 27.6 Z"
    return P(sk, SKIRT, stroke=None) + P(shade, SKIRT_SH, stroke=None, extra=' opacity=".55"') + \
        P(pleats, stroke=INK, w=1.3) + P(sk, "none") + P("M-12 0 L13 0", stroke=INK, w=2.4)


def u_torso():
    shirt = "M-11 -63 C-4 -65.4 5 -65.4 12 -63 L13 -42 L-12 -42 Z"
    cardi = "M-11 -63 C-7 -64.2 -4 -64.4 -2 -64.2 L2 -51 L6 -64.2 C8.6 -64 10.6 -63.6 12 -63 L13 -42 L-12 -42 Z"
    shade = "M-12 -42 L-11 -63 C-9.6 -63.4 -8.4 -63.8 -7.4 -64 L-6 -42 Z"
    collar = "M-2 -64.2 L2 -58.6 L6 -64.2"
    return P(shirt, SHIRT, stroke=None) + P(cardi, CARDI, stroke=None) + \
        P(shade, CARDI_SH, stroke=None, extra=' opacity=".7"') + P(cardi, "none") + \
        P(collar, stroke=INK, w=1.4) + E(2.2, -48.4, 1.3, 1.3, "#8a5a32") + E(2.2, -44.8, 1.3, 1.3, "#8a5a32")


def u_hair_back():
    # 단발 뒷머리. 머리카락 관절(-1,-99) 기준
    d = ("M-18.6 34 C-27 21 -25.6 -2.6 1 -2.6 C24.6 -2.6 30 16 25 34.4 "
         "C21 36.6 16.4 35.4 13.6 33 L-9 33 C-12 35.8 -16.4 36.6 -18.6 34 Z")
    hi = "M-14 6 C-10 0 -4 -0.6 2 -0.4 C-5 1.6 -10 5 -12.6 11 Z"
    return P(d, HAIR, stroke=None) + P(hi, HAIR_HI, stroke=None, extra=' opacity=".8"') + P(d, "none")


def u_face(expr="shout", look=(0, 0)):
    lx, ly = look
    out = E(6, -79, 15.6, 16, SKIN, INK)
    # 앞머리: 가르마 쪽으로 쓸어 넘긴 둥근 단발 앞머리
    bangs = ("M-10.6 -80 C-10 -92 -1 -98.6 8 -98 C17 -97.4 22.6 -91.6 22.4 -83 "
             "C19.6 -86.8 15.6 -88.6 11.4 -88.4 C8.4 -88.2 6.6 -86.4 5.6 -84.6 "
             "C4.8 -87 2.6 -88.4 0.4 -88 C-4.6 -87.2 -8.2 -84 -10.6 -80 Z")
    out += P(bangs, HAIR) + P("M2 -95.4 C6 -97 11 -97 15 -95.6", stroke=HAIR_HI, w=1.4)
    # 눈과 안경
    if expr == "focus":
        out += P("M-1 -76.4 C1.4 -74.6 4.6 -74.6 6.4 -76.6", stroke=EYE, w=1.8)
        out += P("M11.4 -76.4 C13.4 -74.8 16.2 -74.8 17.6 -76.6", stroke=EYE, w=1.8)
    else:
        for cx, rx, ry in ((2.8, 2.9, 3.4), (14.6, 2.6, 3.2)):
            out += E(cx + lx, -77 + ly, rx, ry, EYE)
            out += E(cx + lx - 0.9, -78.3 + ly, 1.0, 1.0, "#ffffff")
    out += E(2.4, -77.2, 6.2, 5.8, "#ffffff", GLASS, w=1.7, extra=' fill-opacity=".22"')
    out += E(14.6, -77.2, 5.4, 5.6, "#ffffff", GLASS, w=1.7, extra=' fill-opacity=".22"')
    out += P("M8.6 -77.6 C8.9 -78.6 8.9 -78.6 9.2 -77.6", stroke=GLASS, w=1.6)
    out += P("M-1.6 -80.6 L-0.4 -79.6 M10.8 -80.2 L12 -79.2", stroke="#ffffff", w=1.1, extra=' opacity=".9"')
    # 눈썹
    if expr in ("shout", "grr"):
        out += P("M-3.4 -86.6 L5 -83.6 M11 -83.4 L18.6 -86.4", stroke=INK, w=1.9)
    else:
        out += P("M-2.6 -85.6 C0 -87 3 -87 5 -86 M11 -86 C13 -87 16 -87 18 -85.6", stroke=INK, w=1.6)
    out += E(-3.6, -70.2, 3.6, 2.2, BLUSH, extra=' opacity=".65"') + E(19, -70.4, 3, 2, BLUSH, extra=' opacity=".65"')
    out += P("M9.6 -73.6 C8.4 -72 8.6 -70.8 10.4 -70.6", stroke=INK, w=1.3)
    if expr in ("shout", "call"):
        out += P("M2.4 -67.6 C5 -60.4 14 -60.4 17.4 -68.4 C12 -66.2 7 -66 2.4 -67.6 Z", "#a5323f", w=1.6)
        out += P("M6 -63.2 C9 -61.8 12 -62 14.4 -63.8 C11.6 -64.8 8.6 -64.8 6 -63.2 Z", "#ff8a9a", stroke=None)
    elif expr == "grr":
        out += P("M4 -66.6 L16 -67.2", stroke=INK, w=1.6) + P("M4.4 -66.6 C6 -64.4 14 -64.6 15.6 -67.2", "#ffffff", w=1.3)
    else:
        out += P("M5 -67.4 C8 -65.6 12 -65.6 15 -67.6", stroke=INK, w=1.5)
    return out


def u_arm_eraser():
    """지우개 든 팔(class rub 안쪽). 지우개 가루는 crumb 애니메이션."""
    sleeve = "M-3.6 -3 C-4.4 3 -4.2 8.6 -3.6 12.4 L3.6 12.4 C4.2 8.6 4.4 3 3.6 -3 C2 -4.6 -2 -4.6 -3.6 -3 Z"
    out = P(sleeve, CARDI) + P("M-3.8 10.4 L3.8 10.4 L3.6 13.4 L-3.6 13.4 Z", SHIRT, w=1.6)
    out += f'<rect x="-4.8" y="15.4" width="9.6" height="8.4" rx="1.8" fill="#ff9fb6" stroke="{INK}" stroke-width="1.5"/>'
    out += f'<rect x="-4.8" y="19.6" width="9.6" height="4.2" rx="1.2" fill="#7fb6ff" stroke="{INK}" stroke-width="1.5"/>'
    for dl, x in (("0.00s", -4.0), ("-0.11s", -0.8), ("-0.22s", 2.4)):
        out += f'<rect class="crumb" style="animation-delay:{dl}" x="{x}" y="24.6" width="2.2" height="2.2" rx=".6" fill="#ff9fb6"/>'
    return out + E(0, 15.6, 3.6, 3.4, SKIN, INK)


def unnie_erase():
    """허리를 35도 숙이고 지우는 자세(stack-title uerap 안쪽)."""
    bend = "translate(0 -43) rotate(35) translate(0 43)"
    out = G(G(u_arm(), transform="translate(-7 -59) rotate(-25)"), transform=bend)
    out += G(u_leg(), transform="translate(-5 -17) rotate(8)") + G(u_leg(), transform="translate(5 -17) rotate(-6)")
    out += G(u_skirt(), transform="translate(0 -43)")
    upper = u_torso() + G(u_hair_back(), transform="translate(-1 -99)") + u_face("grr", look=(1.2, 1.8))
    upper += G(G(u_arm_eraser(), cls="rub"), transform="translate(8 -59)")
    return out + G(upper, transform=bend)


def unnie_run(expr="shout"):
    """ubob 안쪽 전체(뒷팔, 다리, 치마, 몸, 머리, 앞팔). 기존 리그와 같은 class."""
    out = G(G(u_arm(), cls="uab", style="animation-delay:-0.2s"), transform="translate(-7 -59)")
    out += G(G(u_leg(), cls="ulb", style="animation-delay:-0.2s"), transform="translate(-5 -17)")
    out += G(G(u_leg(), cls="ulf", style="animation-delay:0.0s"), transform="translate(5 -17)")
    out += G(G(u_skirt(), cls="usk"), transform="translate(0 -43)")
    out += u_torso()
    out += G(G(u_hair_back(), cls="uhair"), transform="translate(-1 -99)")
    out += u_face(expr)
    out += G(G(u_arm(), cls="uaf", style="animation-delay:0.0s"), transform="translate(8 -59)")
    return out
