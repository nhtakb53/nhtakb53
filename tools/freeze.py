"""CSS 애니메이션 SVG를 특정 시각에 멈춘 정지 SVG로 만든다.

Quick Look(qlmanage)은 CSS 애니메이션을 돌리지 않는다. 그래서 키프레임 값을 직접 계산해
style 속성에 박아 넣는다. 이 저장소 배너에 쓰는 기능만 다룬다:
@keyframes, animation 단축 속성(여러 개), animation-delay, alternate, steps(), cubic-bezier 계열,
transform / opacity / fill / stroke-dashoffset 보간.

사용:
  python3 -I tools/freeze.py sheet <out.svg> <src.svg> <t1> [t2 ...]   # 여러 시각을 세로로 붙인 한 장
  python3 -I tools/freeze.py one <out.svg> <src.svg> <t>               # 한 시각
"""
import math
import re
import sys
from pathlib import Path

TIMING = {
    "linear": None,
    "ease": (0.25, 0.1, 0.25, 1.0),
    "ease-in": (0.42, 0, 1, 1),
    "ease-out": (0, 0, 0.58, 1),
    "ease-in-out": (0.42, 0, 0.58, 1),
}


def bezier(p1x, p1y, p2x, p2y, x):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        bx = 3 * (1 - m) ** 2 * m * p1x + 3 * (1 - m) * m * m * p2x + m ** 3
        if bx < x:
            lo = m
        else:
            hi = m
    m = (lo + hi) / 2
    return 3 * (1 - m) ** 2 * m * p1y + 3 * (1 - m) * m * m * p2y + m ** 3


def ease(fn, x):
    fn = fn.strip()
    if fn.startswith("steps("):
        args = [a.strip() for a in fn[6:-1].split(",")]
        n = int(args[0])
        pos = args[1] if len(args) > 1 else "end"
        k = math.floor(x * n) if pos in ("end", "jump-end") else math.ceil(x * n)
        return min(max(k / n, 0), 1)
    if fn.startswith("cubic-bezier("):
        return bezier(*[float(a) for a in fn[13:-1].split(",")], x)
    c = TIMING.get(fn, TIMING["ease"])
    return x if c is None else bezier(*c, x)


def split_top(s, sep=","):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == sep and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


def parse_decls(body):
    d = {}
    for part in body.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip()] = v.replace("!important", "").strip()
    return d


def parse_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    keyframes, rules = {}, []
    i = 0
    while i < len(css):
        if css.startswith("@keyframes", i):
            m = re.match(r"@keyframes\s+([\w-]+)\s*\{", css[i:])
            name = m.group(1)
            j = i + m.end()
            depth, start = 1, j
            while depth:
                depth += {"{": 1, "}": -1}.get(css[j], 0)
                j += 1
            inner = css[start:j - 1]
            frames = []
            for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", inner):
                decls = parse_decls(body)
                for p in sel.split(","):
                    p = p.strip()
                    pct = 0.0 if p == "from" else 100.0 if p == "to" else float(p.rstrip("%"))
                    frames.append((pct / 100, decls))
            frames.sort(key=lambda f: f[0])
            keyframes[name] = frames
            i = j
        elif css[i] == "@":
            # @media 등은 건너뛴다(배너에서 prefers-reduced-motion 블록)
            j = css.index("{", i) + 1
            depth = 1
            while depth:
                depth += {"{": 1, "}": -1}.get(css[j], 0)
                j += 1
            i = j
        else:
            m = re.match(r"\s*([^{@]+)\{([^{}]*)\}", css[i:])
            if not m:
                i += 1
                continue
            sels = [s.strip() for s in m.group(1).split(",")]
            rules.append((sels, parse_decls(m.group(2))))
            i += m.end()
    return keyframes, rules


def parse_animation(value):
    anims = []
    for a in split_top(value):
        toks = re.findall(r"[\w.-]+\([^)]*\)|\S+", a)
        name, times, timing, alt = None, [], "ease", False
        for t in toks:
            if re.fullmatch(r"-?[0-9.]+m?s", t):
                times.append(float(t[:-2]) / 1000 if t.endswith("ms") else float(t[:-1]))
            elif t in TIMING or t.startswith(("steps(", "cubic-bezier(")):
                timing = t
            elif t == "alternate":
                alt = True
            elif t in ("infinite", "normal", "forwards", "backwards", "both", "none"):
                pass
            else:
                name = t
        anims.append({"name": name, "dur": times[0] if times else 0,
                      "delay": times[1] if len(times) > 1 else 0.0, "timing": timing, "alt": alt})
    return anims


NUM = re.compile(r"(-?[0-9]*\.?[0-9]+(?:e-?\d+)?)([a-z%]*)")


def parse_transform(v):
    if v in ("none", ""):
        return []
    return [(fn, [(float(n), u) for n, u in NUM.findall(args)])
            for fn, args in re.findall(r"([\w]+)\(([^)]*)\)", v)]


def fmt_transform(lst):
    return " ".join(f"{fn}({', '.join(f'{n:.3f}{u}' for n, u in args)})" for fn, args in lst)


def hex_rgb(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return [int(c[k:k + 2], 16) for k in (0, 2, 4)]


def lerp_value(prop, a, b, p):
    if prop == "transform":
        ta, tb = parse_transform(a), parse_transform(b)
        if [f for f, _ in ta] == [f for f, _ in tb] and all(len(x[1]) == len(y[1]) for x, y in zip(ta, tb)):
            return fmt_transform([(fa, [(na + (nb - na) * p, ua or ub) for (na, ua), (nb, ub) in zip(aa, ab)])
                                  for (fa, aa), (_, ab) in zip(ta, tb)])
        return a if p < 0.5 else b
    if a.startswith("#") and b.startswith("#"):
        ra, rb = hex_rgb(a), hex_rgb(b)
        return "#" + "".join(f"{round(x + (y - x) * p):02x}" for x, y in zip(ra, rb))
    ma, mb = NUM.fullmatch(a.strip()), NUM.fullmatch(b.strip())
    if ma and mb:
        return f"{float(ma.group(1)) + (float(mb.group(1)) - float(ma.group(1))) * p:.4f}{ma.group(2) or mb.group(2)}"
    return a if p < 0.5 else b


def sample(frames, timing, x):
    props = {}
    for prop in {k for _, d in frames for k in d if k != "animation-timing-function"}:
        fs = [(o, d) for o, d in frames if prop in d]
        if x <= fs[0][0]:
            props[prop] = fs[0][1][prop]
            continue
        if x >= fs[-1][0]:
            props[prop] = fs[-1][1][prop]
            continue
        for (o1, d1), (o2, d2) in zip(fs, fs[1:]):
            if o1 <= x <= o2:
                if o2 == o1:
                    props[prop] = d2[prop]
                else:
                    seg_t = d1.get("animation-timing-function", timing)
                    props[prop] = lerp_value(prop, d1[prop], d2[prop], ease(seg_t, (x - o1) / (o2 - o1)))
                break
    return props


def freeze(svg, t):
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", svg, flags=re.S))
    keyframes, rules = parse_css(css)
    by_class = {}
    for sels, decls in rules:
        for s in sels:
            m = re.fullmatch(r"\.([\w-]+)", s)
            if m:
                by_class.setdefault(m.group(1), {}).update(decls)

    def anims_for(classes, inline):
        decl = {}
        for c in classes:
            decl.update(by_class.get(c, {}))
        decl.update(inline)
        if "animation" not in decl or decl["animation"] == "none":
            return []
        anims = parse_animation(decl["animation"])
        if "animation-delay" in decl:
            ds = [float(x.strip().rstrip("s")) for x in decl["animation-delay"].split(",")]
            for k, a in enumerate(anims):
                a["delay"] = ds[k % len(ds)]
        return anims

    def repl(m):
        tag = m.group(0)
        cm = re.search(r'class="([^"]*)"', tag)
        sm = re.search(r'style="([^"]*)"', tag)
        inline = parse_decls(sm.group(1)) if sm else {}
        anims = anims_for(cm.group(1).split() if cm else [], inline)
        if not anims:
            return tag
        vals = {}
        for a in anims:
            if a["name"] not in keyframes or a["dur"] <= 0:
                continue
            local = t - a["delay"]
            if local < 0:
                continue
            it = math.floor(local / a["dur"])
            x = (local - it * a["dur"]) / a["dur"]
            if a["alt"] and it % 2 == 1:
                x = 1 - x
            vals.update(sample(keyframes[a["name"]], a["timing"], x))
        keep = {k: v for k, v in inline.items() if not k.startswith("animation")}
        keep.update(vals)
        keep["animation"] = "none"
        style = "; ".join(f"{k}: {v}" for k, v in keep.items())
        if sm:
            return tag.replace(sm.group(0), f'style="{style}"')
        return re.sub(r"^(<[\w:]+)", rf'\1 style="{style}"', tag)

    return re.sub(r"<[a-zA-Z][\w:]*\b[^<>]*?(?:class|style)=\"[^\"]*\"[^<>]*>", repl, svg)


def size(svg):
    w = float(re.search(r'<svg[^>]*\bwidth="([0-9.]+)', svg).group(1))
    h = float(re.search(r'<svg[^>]*\bheight="([0-9.]+)', svg).group(1))
    return w, h


def main():
    mode, out, src, *ts = sys.argv[1:]
    svg = Path(src).read_text().strip()
    if mode == "one":
        Path(out).write_text(freeze(svg, float(ts[0])))
        return
    w, h = size(svg)
    parts, y = [], 0.0
    for t in ts:
        f = freeze(svg, float(t))
        f = re.sub(r"^<svg ", f'<svg x="0" y="{y}" ', f, count=1)
        parts.append(f)
        parts.append(f'<text x="4" y="{y + 12}" font-size="11" font-family="Menlo" fill="#f0f">t={t}</text>')
        y += h + 8
    # Quick Look 썸네일은 정사각형으로 잘리므로 캔버스를 정사각형으로 만든다
    side = max(w, y)
    Path(out).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{side}" height="{side}" viewBox="0 0 {side} {side}">'
        f'<rect width="{side}" height="{side}" fill="#9aa"/>' + "".join(parts) + "</svg>")


if __name__ == "__main__":
    main()
