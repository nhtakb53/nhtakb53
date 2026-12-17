"""배너 SVG 속 캐릭터 그림을 art.py의 새 그림으로 바꾼다.

장면 구성과 움직임(키프레임, 잔디, 말풍선)은 그대로 두고, class로 찾은 리그 그룹의 안쪽만 갈아 끼운다.
여러 번 돌려도 결과가 같다.

사용: python3 -I tools/banners/build.py [assets 폴더]
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import art  # noqa: E402


def find_group(svg, opener, nth=0):
    """opener로 시작하는 <g ...>의 (안쪽 시작, 안쪽 끝) 위치."""
    starts = [m.start() for m in re.finditer(re.escape(opener), svg)]
    if len(starts) <= nth:
        raise ValueError(f"그룹 없음: {opener} #{nth}")
    i = starts[nth]
    inner_start = svg.index(">", i) + 1
    depth = 0
    for m in re.finditer(r"<g\b|</g>", svg[i:]):
        depth += 1 if m.group(0) == "<g" else -1
        if depth == 0:
            return inner_start, i + m.start()
    raise ValueError(f"닫힘 없음: {opener}")


def replace_inner(svg, opener, inner, nth=0):
    a, b = find_group(svg, opener, nth)
    return svg[:a] + inner + svg[b:]


def build_stack(svg):
    svg = replace_inner(svg, '<g class="dbody">', art.spd_lines(12, 1.8) + art.dalkong_run(head_extra=art.PENCIL, mouth="hold"))
    svg = replace_inner(svg, '<g class="pstand">', art.dalkong_stand_pencil())
    svg = replace_inner(svg, '<g class="ubob">', art.unnie_run("shout"))
    svg = replace_inner(svg, '<g class="uerap">', art.unnie_erase())
    return svg


def build_lawn(svg):
    svg = replace_inner(svg, '<g class="dbody">', art.dalkong_run(mouth="open", tongue_cls="dtongue"))
    svg = replace_inner(svg, '<g transform="translate(16 0) rotate(-16) translate(-16 0)">', art.dalkong_strain_body())
    svg = replace_inner(svg, '<g class="ubob">', art.unnie_run("call"))
    return svg


def main():
    assets = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "assets")
    for name, fn in (("stack-title.svg", build_stack), ("dalkong-lawn.svg", build_lawn)):
        f = assets / name
        f.write_text(fn(f.read_text()))
        print("built", f)


if __name__ == "__main__":
    main()
