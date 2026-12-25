"""Frame a reviewed foreground SVG with the pinned Bear & Moose artwork."""

import argparse
import base64
from pathlib import Path
import xml.etree.ElementTree as ET

BRAND = Path(__file__).resolve().parents[1] / "assets/bear-and-moose"
SVG = "{http://www.w3.org/2000/svg}"
HREF = "{http://www.w3.org/1999/xlink}href"
LANG = "{http://www.w3.org/XML/1998/namespace}lang"
ET.register_namespace("", SVG[1:-1])
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
SHAPES = {SVG + name for name in (
    "g", "rect", "circle", "ellipse", "line", "path", "polygon",
    "polyline", "text", "tspan", "use", "title", "desc",
)}
CLASSES = {"note", "label", "accent", "group", "internal", "external",
           "link", "return", "divider"}
ATTRIBUTES = set("id class x y x1 x2 y1 y2 cx cy r rx ry width height d points "
                 "transform text-anchor dx dy".split()) | {HREF}


def png(path):
    data = path.read_bytes()
    if not (data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR")
            and data.endswith(b"IEND\xaeB`\x82")):
        raise ValueError(f"Expected PNG artwork: {path}")
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def foreground(path, frame):
    layer = ET.parse(path).getroot()
    if layer.tag != SVG + "svg" or layer.get("viewBox") != frame.get("viewBox"):
        raise ValueError("Expected a foreground SVG with viewBox='0 0 1536 1024'")
    ids = {e.get("id") for e in frame.iter()} | {"content"}
    icons = {"#" + s.get("id") for s in frame.iter(SVG + "symbol")}
    for node in layer.iter():
        if node is layer:
            continue
        if node.tag not in SHAPES or set(node.attrib) - ATTRIBUTES:
            raise ValueError(f"Unsupported foreground element or attribute: {node.tag} {list(node.attrib)}")
        if "class" in node.attrib and node.get("class") not in CLASSES:
            raise ValueError(f"Unknown foreground class: {node.get('class')}")
        if node.get("id") is not None:
            if node.get("id") in ids:
                raise ValueError(f"Duplicate ID: {node.get('id')}")
            ids.add(node.get("id"))
        if node.tag == SVG + "use" or HREF in node.attrib:
            if node.tag != SVG + "use" or node.get(HREF) not in icons:
                raise ValueError("Use only local symbols from icons/symbols.svg")
    for key in ("title", "desc"):
        if len(layer.findall(SVG + key)) != 1 or not (layer.findtext(SVG + key) or "").strip():
            raise ValueError(f"Supply one nonempty {key} in the foreground")
    labels = ("".join(t.itertext()).strip() for t in layer.iter(SVG + "text"))
    if not layer.get(LANG, "").strip() or not any(labels):
        raise ValueError("Foreground needs xml:lang and visible text")
    return layer


def compose(source, project, logo):
    frame = ET.parse(BRAND / "header.svg").getroot()
    frame.find(SVG + "defs").extend(ET.parse(BRAND / "icons/symbols.svg").getroot())
    layer = foreground(source, frame)
    title = layer.findtext(SVG + "title").strip()
    frame.set(LANG, layer.get(LANG))
    frame.find(SVG + "title").text = f"{project} — {title}"
    frame.find(SVG + "desc").text = layer.findtext(SVG + "desc").strip()
    frame.find(".//*[@class='project']").text = project
    frame.find(".//*[@class='view']").text = title
    frame.find(".//*[@id='landscape']").set(HREF, png(BRAND / "background.png"))
    frame.find(".//*[@id='logo']").set(HREF, png(logo))
    content = ET.SubElement(frame, SVG + "g", id="content")
    content.extend(child for child in layer if child.tag not in (SVG + "title", SVG + "desc"))
    ET.indent(frame)
    return ET.tostring(frame, encoding="utf-8") + b"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--project", required=True)
    parser.add_argument("--logo", type=Path, required=True, help="Project logo as PNG")
    parser.add_argument("--output", type=Path, required=True, help="New standalone SVG")
    args = parser.parse_args()
    if not args.project.strip() or args.output.suffix.lower() != ".svg":
        parser.error("Supply a project name and an .svg destination")
    try:
        data = compose(args.source, args.project.strip(), args.logo)
        with args.output.open("xb") as output:
            output.write(data)
    except (OSError, ValueError, ET.ParseError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
