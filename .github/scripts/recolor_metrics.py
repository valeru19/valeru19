"""Раскрашивает языки в карточке lowlighter/metrics: в режиме indepth настройка цветов не применяется."""
import re
import sys

COLORS = {"Python": "#3b82f6", "Cython": "#f97316", "C": "#22c55e", "Go": "#06b6d4",
          "JavaScript": "#facc15", "HTML": "#ef4444", "SVG": "#ec4899", "CSS": "#a855f7",
          "TypeScript": "#14b8a6", "Java": "#a16207"}
SPARE = ["#84cc16", "#6366f1", "#f43f5e", "#0ea5e9"]

ITEM = re.compile(r'(<path fill=")([^"]*)("[^>]*/>\s*</svg>\s*([^<\n]+?)\s*</div>\s*<small>.*?([\d.]+)%)', re.S)
BAR = re.compile(r'(<rect mask="url\(#languages-bar\)"[^>]*? width=")([\d.]+)("[^>]*? fill=")([^"]*)(")')


def recolor(svg: str) -> str:
    shares = {}

    def color(name: str) -> str:
        return COLORS.get(name) or SPARE[sum(map(ord, name)) % len(SPARE)]

    def item(match):
        name = match[4]
        shares[name] = float(match[5])
        return match[1] + color(name) + match[3]

    svg = ITEM.sub(item, svg)
    if not shares:
        sys.exit("languages not found: the card layout has changed")
    # Сегменты полосы идут по убыванию доли; первый, нулевой ширины, служебный.
    order = iter(sorted(shares, key=shares.get, reverse=True))

    def bar(match):
        if float(match[2]) == 0:
            return match[0]
        name = next(order, None)
        return match[0] if name is None else match[1] + match[2] + match[3] + color(name) + match[5]

    return BAR.sub(bar, svg)


if __name__ == "__main__":
    source, target = sys.argv[1:3]
    with open(source, encoding="utf-8") as file:
        result = recolor(file.read())
    with open(target, "w", encoding="utf-8") as file:
        file.write(result)
