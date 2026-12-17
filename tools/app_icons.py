"""달콩이 유니버스 앱 아이콘(PNG). 업적 배지와 같은 콩 몸 달콩이를 둥근 네모 앱 아이콘 틀에 그린다.

사용: python3 -I tools/app_icons.py [출력 폴더 [아이콘 이름...]]   (기본: assets/apps)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from achievements import (CREAM, CREAM_HI, INK, WHITE, E, G, P, arm, kong, place,  # noqa: E402
                          rasterize, rays, sparkle)

OUT_PX = 192
KFONT = "'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', sans-serif"


def squircle(uid, bg, art):
    """앱 아이콘 틀: 흰 테두리 둥근 네모, 안쪽은 잘라서 그림을 넣는다."""
    return "".join([
        f'<defs><clipPath id="q-{uid}"><rect x="11" y="11" width="106" height="106" rx="28"/></clipPath></defs>',
        f'<rect x="6" y="6" width="116" height="116" rx="33" fill="{WHITE}" stroke="{INK}" stroke-width="2.6"/>',
        f'<g clip-path="url(#q-{uid})"><rect x="11" y="11" width="106" height="106" fill="{bg}"/>{art}</g>',
        f'<rect x="11" y="11" width="106" height="106" rx="28" fill="none" stroke="{INK}" stroke-width="2.4"/>',
        f'<path d="M22 44 C22 30 28 23 42 22" fill="none" stroke="{WHITE}" stroke-width="4" stroke-linecap="round" opacity=".5"/>',
    ])


def label(x, y, text, size=12, fill=INK):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{KFONT}" font-weight="800" '
            f'font-size="{size}" fill="{fill}">{text}</text>')


def held_arms(spread=26, rot=38):
    return arm(-spread, 4, -rot, paw=CREAM_HI) + arm(spread, 4, rot, paw=CREAM_HI)


# ---------------------------------------------------------------- 앱 5개

def sudokong():
    """스도콩: 숫자 모르는 개가 스도쿠 판을 들고 눈이 따로 논다."""
    art = "".join(P(f"M{x} 11 L{x} 117", stroke="#a9cdf5", w=1) for x in range(20, 117, 12))
    art += "".join(P(f"M11 {y} L117 {y}", stroke="#a9cdf5", w=1) for y in range(20, 117, 12))
    grid = P("M-16 4 L16 4 L16 30 L-16 30 Z", WHITE, w=2)
    grid += "".join(P(f"M{x} 4 L{x} 30", stroke="#7aa6d8", w=1.2 if x % 2 else 0.6) for x in (-5.3, 5.3))
    grid += "".join(P(f"M-16 {y} L16 {y}", stroke="#7aa6d8", w=1.2) for y in (12.7, 21.3))
    grid += "".join(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Verdana, sans-serif" font-weight="bold" '
                    f'font-size="6.4" fill="{c}">{t}</text>'
                    for x, y, t, c in ((-10.6, 10.8, "5", INK), (0, 19.4, "?", "#ff5fa2"), (10.6, 27.8, "7", INK), (10.6, 10.8, "?", "#ff5fa2")))
    q = (label(30, -36, "?", 16, "#ff5fa2") + label(40, -24, "?", 11, "#ff5fa2"))
    dog = kong("sudo", eyes="blank", mouth_kind="flat", look=(-2.4, -1.6), look_r=(2.4, 1.6), mid=grid,
               arms=held_arms(), front=q)
    return squircle("sudo", "#cfe6ff", place(dog, 62, 72, 0.84))


def smartria():
    """스마트리아: 말로 불 켜는 앱. 달콩이가 '불 켜!' 하고 외치면 전구가 켜진다."""
    art = rays(96, 32, 12, "#3b4290", 0.9, 0.24)
    for x, y, s in ((24, 26, 0.6), (40, 18, 0.4), (110, 70, 0.5)):
        art += sparkle(x, y, s, "#ffe48a")
    bulb = (E(96, 30, 13, 13, "#ffe066", w=2.2)
            + P("M90 41 L90 47 L102 47 L102 41", "#c9d3de", w=2) + P("M91 50 L101 50", w=2)
            + P("M90.6 33 L93.2 28 L95.8 33 L98.4 28 L101 33", stroke="#ff9f1c", w=1.8)
            + E(91, 25, 3, 2, WHITE, stroke=None, extra=' opacity=".8"'))
    for a, b, c, d in ((96, 10, 96, 14), (78, 18, 81, 21), (114, 18, 111, 21), (74, 32, 78, 32), (118, 32, 114, 32)):
        bulb += P(f"M{a} {b} L{c} {d}", stroke="#ffe066", w=2.4)
    bubble = (P("M14 34 C14 26 20 22 34 22 C48 22 54 26 54 34 C54 42 48 46 36 46 L30 52 L30 46 C20 46 14 42 14 34 Z", WHITE, w=2)
              + label(34, 38.4, "불 켜!", 11))
    dog = kong("smart", eyes="happy", mouth_kind="shout",
               arms=arm(-27, 3, 22) + arm(27, 0, -150, paw=CREAM_HI))
    return squircle("smart", "#262b63", art + bulb + place(dog, 58, 80, 0.8) + bubble)


def jarinkongbi():
    """자린콩비: 굴비 걸어 두고 밥만 먹음. 갓 쓴 달콩이가 굴비를 쳐다보며 밥그릇을 든다."""
    fish = lambda: (P("M0 0 C5 3 6 13 3 22 C2 26 -2 26 -3 22 C-6 13 -5 3 0 0 Z", "#d9a441", w=1.8)
                    + P("M-3 22 L-6 29 L0 26 L6 29 L3 22", "#c48a2e", w=1.6)
                    + E(-1.2, 5, 1.2, 1.2, INK, stroke=None) + P("M-3 12 C-1 13 1 13 3 12 M-3 16 C-1 17 1 17 3 16", stroke="#a06d22", w=1))
    art = P("M11 22 L117 22", stroke="#8a5a32", w=2.4)
    art += P("M92 22 L92 30", w=1.4) + G(fish(), transform="translate(92 30)")
    art += P("M106 22 L106 34", w=1.4) + G(fish(), transform="translate(106 34) scale(0.8)")
    gat = (P("M-8 -31 L-7 -47 C-4 -49 4 -49 7 -47 L8 -31 Z", "#2a2a2a", w=2, extra=' fill-opacity=".88"')
           + E(0, -31, 31, 5.4, "#2a2a2a", w=2, extra=' fill-opacity=".8"')
           + P("M-24 -29 C-28 -14 -26 0 -21 8 M24 -29 C28 -14 26 0 21 8", stroke="#2a2a2a", w=1.2, extra=' stroke-dasharray="2 2"'))
    bowl = (P("M-15 10 C-15 6 15 6 15 10 Z", WHITE, w=1.8)
            + P("M-14 4 C-10 -3 10 -3 14 4 C14 7 -14 7 -14 4 Z", WHITE, w=1.8)
            + P("M-16 10 L16 10 C15 21 8 26 0 26 C-8 26 -15 21 -16 10 Z", "#e05a4f", w=2)
            + P("M-10 16 C-4 18 4 18 10 16", stroke="#ffd0c8", w=1.6))
    dog = kong("jarin", eyes="blank", mouth_kind="flat", look=(2.6, -2.6), head=gat, mid=bowl, arms=held_arms(24, 40))
    return squircle("jarin", "#ffd45c", art + place(dog, 56, 78, 0.8))


def doctorkong():
    """닥터콩: 면허 없음, 진찰 안 함. 이마 반사경과 청진기만 그럴듯하다."""
    art = "".join(P(f"M{x - 5} {y} L{x + 5} {y} M{x} {y - 5} L{x} {y + 5}", stroke="#8fe0d4", w=3) for x, y in ((24, 28), (104, 34), (100, 96), (22, 92)))
    coat = (P("M-40 3 L40 3 L40 40 L-40 40 Z", WHITE, stroke=None)
            + P("M-12 3 L-2 24 M12 3 L2 24", stroke=INK, w=1.8)
            + P("M-12 3 L-6 3 L0 16 L-2 24 Z M12 3 L6 3 L0 16 L2 24 Z", "#e8f7f4", stroke=None)
            + P("M14 20 L24 20 L24 28 L14 28 Z", "#e8f7f4", w=1.4) + P("M17 18 L17 21 M20 18 L20 21", stroke="#4aa3ff", w=1.4))
    mirror = (P("M-26 -24 C-14 -31 14 -31 26 -24", stroke="#4a5058", w=2.6)
              + E(0, -30, 7, 6, "#dfe6ee", w=2) + E(0, -30, 3, 2.6, "#ffffff", w=1.2) + E(-2, -32, 1.2, 1, WHITE, stroke=None))
    scope = (P("M-14 3 C-18 14 -10 24 -2 24 C6 24 12 20 12 12", stroke="#4a5058", w=2.4)
             + P("M14 3 C16 8 14 11 12 12", stroke="#4a5058", w=2.4)
             + E(12, 14, 4.2, 4.2, "#c9d3de", w=2))
    dog = kong("doc", eyes="blank", mouth_kind="w", costume=coat, head=mirror, mid=scope,
               arms=arm(-27, 3, 24, fill=WHITE, paw=CREAM) + arm(27, 3, -24, fill=WHITE, paw=CREAM))
    return squircle("doc", "#c7f2ec", art + place(dog, 64, 76, 0.84))


def chronokong():
    """크로노콩: 시간 되돌려 야구 경기 바꿈. 거꾸로 도는 시계 앞에서 야구공을 든 달콩이."""
    clock = (E(64, 52, 40, 40, "#ffffff", w=2.4, extra=' fill-opacity=".3"')
             + "".join(P(f"M{64 + 34 * dx} {52 + 34 * dy} L{64 + 38 * dx} {52 + 38 * dy}", stroke=WHITE, w=2.4)
                       for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)))
             + P("M64 52 L64 24 M64 52 L44 44", stroke=WHITE, w=3)
             + P("M98 30 C90 18 78 12 64 12", stroke="#ffe066", w=3.4) + P("M70 6 L62 12 L70 18", stroke="#ffe066", w=3.4))
    ball = E(-31, 14, 7, 7, WHITE, w=2) + P("M-35.4 9.4 C-32.6 12.4 -32.6 15.6 -35.4 18.6 M-26.6 9.4 C-29.4 12.4 -29.4 15.6 -26.6 18.6", stroke="#e23b3b", w=1.3)
    dog = kong("chrono", eyes="happy", mouth_kind="open",
               arms=arm(-27, 3, 34, paw=CREAM_HI) + arm(27, 2, -140, paw=CREAM_HI), front=ball)
    return squircle("chrono", "#6f63ff", clock + place(dog, 64, 80, 0.8))


def design_guide():
    """디자인 가이드: 실제 앱 아이콘 넷(tools/sources)을 담은 앱 폴더."""
    import base64
    sources = Path(__file__).resolve().parent / "sources"
    art = ""
    for (x, y), name in zip(((18, 18), (68, 18), (18, 68), (68, 68)), ("sudokong", "jarinkongbi", "doctorkong", "catchkong")):
        data = base64.b64encode((sources / f"{name}.png").read_bytes()).decode()
        art += f'<image x="{x}" y="{y}" width="42" height="42" href="data:image/png;base64,{data}"/>'
    return squircle("guide", "#e9edf3", art)


def real(name, bg):
    """실제 앱 아이콘(tools/sources)을 같은 틀에 넣는다."""
    import base64
    data = base64.b64encode((Path(__file__).resolve().parent / "sources" / f"{name}.png").read_bytes()).decode()
    return squircle(f"real-{name}", bg, f'<image x="11" y="11" width="106" height="106" href="data:image/png;base64,{data}"/>')


# (파일 이름, 설명, 그림, 크기). 실제 아이콘은 README의 디자인 가이드에서도 크게 쓰므로 더 크게 뽑는다.
ICONS = [
    ("sudokong", "스도콩 아이콘: 스도쿠 판 든 달콩이", lambda: real("sudokong", "#cfe0fb"), 384),
    ("smartria", "스마트리아 아이콘: 불 켜라고 외치는 달콩이", smartria, OUT_PX),
    ("jarinkongbi", "자린콩비 아이콘: 갓 쓰고 굴비 옆에서 밥 먹는 달콩이", lambda: real("jarinkongbi", "#ffcb3d"), 384),
    ("chronokong", "크로노콩 아이콘: 거꾸로 도는 시계 앞 야구공 든 달콩이", chronokong, OUT_PX),
    ("catchkong", "캐치콩 아이콘: 기차표 문 달콩이", lambda: real("catchkong", "#fdfaf4"), 384),
]


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "assets" / "apps"
    out.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[2:])
    for name, label_, fn, px in ICONS:
        if only and name not in only:
            continue
        rasterize(label_, fn(), out / f"{name}.png", px)
        print(out / f"{name}.png")


if __name__ == "__main__":
    main()
