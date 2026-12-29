"""Rebuild the SVG and Mermaid catalog using the embedded AWS symbols (offline)."""
import html
import json
import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "architecture" / "diagrams"


def symbols():
    """Keep the exact vector artwork used by the checked-in diagrams."""
    library = {}
    for file in sorted(FOLDER.glob("*.svg")):
        for key, body in re.findall(r'<symbol id="icon-([\w-]+)"(.*?)</symbol>', file.read_text(encoding="utf-8"), re.DOTALL):
            library[key] = f'<symbol id="icon-{key}"{body}</symbol>'
    return library


def text(x, y, value, size=18, bold=False, color="#232F3E", anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{700 if bold else 400}" fill="{color}">{html.escape(value)}</text>')


def diagram(title, description, height, content, icons, library):
    definitions = "\n".join(library[key] for key in sorted(set(icons)))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1280" height="{height}" viewBox="0 0 1280 {height}" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title desc">
<title id="title">{html.escape(title)}</title>
<desc id="desc">{html.escape(description)}</desc>
<defs>
<marker id="arrow" viewBox="0 0 10 10" markerUnits="userSpaceOnUse" refX="9" refY="5" markerWidth="12" markerHeight="12" orient="auto"><path d="M0 0 L10 5 L0 10 L2.5 5Z" fill="#364A5B"/></marker>
{definitions}
</defs>
<rect width="1280" height="{height}" fill="white"/>
{text(32, 49, title, 32, True, anchor="start")}
{text(1246, 47, PROJECT, 18, True, "#116B9E", "end")}
{chr(10).join(content)}
</svg>
"""


def arrow(route, dashed=False):
    style = ' stroke-dasharray="8 5"' if dashed else ""
    return f'<path d="{route}" fill="none" stroke="#364A5B" stroke-width="2.3"{style} marker-end="url(#arrow)"/>'


def icon(key, x, y, size=60):
    return (f'<use data-service="{key}" xlink:href="#icon-{key}" x="{x-size//2}" '
            f'y="{y-size//2}" width="{size}" height="{size}"/>')


def boundary(x, y, width, height, label, primary=False):
    stroke = "#116B9E" if primary else "#62788A"
    background = "#F2F8FC" if primary else "#FAFBFC"
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{background}" '
            f'stroke="{stroke}" stroke-width="1.6"/>\n'
            + text(x+20, y+33, label, 20, True, stroke, "start"))


def caption(value, length):
    return [line for part in value.split("|") for line in textwrap.wrap(part.strip(), length)]


def write(key, svg, mermaid):
    (FOLDER / f"{key}.svg").write_bytes(svg.encode())
    (FOLDER / f"{key}.mmd").write_bytes(("\n".join(mermaid) + "\n").encode())

PROJECT = "DevSecOps  /  Reference design"


def main():
    library = symbols()
    for key, title, groups, edges in json.loads((FOLDER / "source.json").read_bytes()):
        parts, icons, labels = [], [], []
        mermaid = ["flowchart LR"]
        for col, (group, nodes) in enumerate(groups):
            left = 28 + 427 * col
            parts.append(boundary(left, 86, 370, 642, group.title().replace("Aws", "AWS").replace("Github", "GitHub").replace("Iam", "IAM").replace("Sts", "STS"), col == 1))
            mermaid.extend([f'    subgraph boundary{col}["{group}"]', "        direction TB"])
            for row, (name, summary, symbol) in enumerate(nodes):
                y = 208 + 198 * row
                icons.append(symbol)
                labels.append(name)
                parts.append(icon(symbol, left+47, y, 56))
                parts.append(text(left+91, y-16, name, 20, True, anchor="start"))
                for j, line in enumerate(caption(summary, 29)):
                    parts.append(text(left+91, y+12+22*j, line, 17, color="#40586A", anchor="start"))
                detail = html.escape(summary.replace(" |", "|")).replace("|", "<br/>")
                mermaid.append(f'        n{col}{row}["{html.escape(name)}<br/>{detail}"]')
            mermaid.append("    end")
        for sc, sr, tc, tr in edges:
            x, y, target = 28 + sc*427, 208 + sr*198, 208 + tr*198
            if sc == tc and tr == sr+1:
                route = f"M{x+47} {y+43} V{target-44}"
            elif sc == tc:
                route = f"M{x+47} {y+43} v28 H{x-9} V{target} h24"
            else:
                left = x + 351 if tc > sc else x + 10
                right = 28 + tc*427 + (10 if tc > sc else 354)
                middle = (left+right)//2 + (sr-tr)*9
                route = f"M{left} {y + (tr-sr)*11} H{middle} V{target + (sr-tr)*11} H{right}"
            parts.append(arrow(route))
            mermaid.append(f"    n{sc}{sr} --> n{tc}{tr}")
        write(key, diagram(title, ". ".join(labels), 762, parts, icons, library), mermaid)


if __name__ == "__main__":
    main()
