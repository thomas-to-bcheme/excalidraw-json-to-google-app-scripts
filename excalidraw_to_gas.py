#!/usr/bin/env python3
"""Convert Excalidraw architecture diagrams to a Google Apps Script
that creates a Google Slides presentation with native shapes."""

import json
import os
import glob

ARCH_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "architecture")
OUTPUT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "architecture", "create_slides.gs")

# Excalidraw canvas bounds (approximate from our diagrams)
EXCAL_MAX_X = 1600
EXCAL_MAX_Y = 540

# Google Slides widescreen dimensions in points
SLIDE_W = 720
SLIDE_H = 405

# Margins inside the slide (points)
MARGIN = 20

USABLE_W = SLIDE_W - 2 * MARGIN
USABLE_H = SLIDE_H - 2 * MARGIN

SCALE_X = USABLE_W / EXCAL_MAX_X
SCALE_Y = USABLE_H / EXCAL_MAX_Y


def hex_to_rgb_gas(hex_color):
    """Convert #rrggbb to GAS-compatible hex string for SlidesApp."""
    return hex_color.upper()


def transform_x(x):
    return round(x * SCALE_X + MARGIN, 1)


def transform_y(y):
    return round(y * SCALE_Y + MARGIN, 1)


def transform_w(w):
    return round(max(w * SCALE_X, 10), 1)


def transform_h(h):
    return round(max(h * SCALE_Y, 8), 1)


def escape_gas_string(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def load_excalidraw(filepath):
    with open(filepath) as f:
        return json.load(f)


def generate_slide_code(slide_var, data, slide_index):
    """Generate GAS code for one slide from Excalidraw data."""
    lines = []
    elements = data["elements"]

    # Build ID → element map for container lookups
    id_map = {e["id"]: e for e in elements}

    # Separate elements by type
    rects = [e for e in elements if e["type"] == "rectangle"]
    arrows = [e for e in elements if e["type"] == "arrow"]
    texts = [e for e in elements if e["type"] == "text"]

    # Bound text IDs (skip standalone rendering for these)
    bound_text_ids = set()
    for r in rects:
        for be in r.get("boundElements", []):
            if be.get("type") == "text":
                bound_text_ids.add(be["id"])

    shape_counter = 0

    # Draw rectangles with their bound text
    for r in rects:
        sx = transform_x(r["x"])
        sy = transform_y(r["y"])
        sw = transform_w(r["width"])
        sh = transform_h(r["height"])
        bg = r.get("backgroundColor", "transparent")
        stroke = r.get("strokeColor", "#1e1e1e")
        is_dashed = r.get("strokeStyle") == "dashed"
        var = f"shape_{slide_index}_{shape_counter}"
        shape_counter += 1

        lines.append(f'  var {var} = {slide_var}.insertShape(SlidesApp.ShapeType.ROUND_RECTANGLE, {sx}, {sy}, {sw}, {sh});')

        if bg and bg != "transparent":
            lines.append(f'  {var}.getFill().setSolidFill("{hex_to_rgb_gas(bg)}");')
        else:
            lines.append(f'  {var}.getFill().setTransparent();')

        lines.append(f'  {var}.getBorder().getLineFill().setSolidFill("{hex_to_rgb_gas(stroke)}");')
        lines.append(f'  {var}.getBorder().setWeight(1.5);')
        if is_dashed:
            lines.append(f'  {var}.getBorder().setDashStyle(SlidesApp.DashStyle.DASH);')

        # Find bound text
        for be in r.get("boundElements", []):
            if be.get("type") == "text" and be["id"] in id_map:
                txt_elem = id_map[be["id"]]
                txt = escape_gas_string(txt_elem["text"])
                font_size = max(round(txt_elem.get("fontSize", 14) * min(SCALE_X, SCALE_Y) * 1.1), 6)
                lines.append(f'  {var}.getText().setText("{txt}");')
                lines.append(f'  {var}.getText().getTextStyle().setFontSize({font_size});')
                lines.append(f'  {var}.getText().getTextStyle().setFontFamily("Arial");')
                lines.append(f'  {var}.getText().getParagraphStyle().setParagraphAlignment(SlidesApp.ParagraphAlignment.CENTER);')
                break

    # Draw standalone text elements (not bound to a container)
    for t in texts:
        if t["id"] in bound_text_ids:
            continue
        if t.get("containerId"):
            continue

        txt = escape_gas_string(t["text"])
        sx = transform_x(t["x"])
        sy = transform_y(t["y"])
        font_size = t.get("fontSize", 16)
        color = t.get("strokeColor", "#1e1e1e")

        # Scale font size
        scaled_font = max(round(font_size * min(SCALE_X, SCALE_Y) * 1.1), 5)
        # Estimate text box width from content
        max_line = max(txt.split("\\n") if "\\n" in txt else [txt], key=len)
        tw = max(round(len(max_line) * scaled_font * 0.65), 30)
        line_count = txt.count("\\n") + 1
        th = max(round(line_count * scaled_font * 1.4), 12)

        var = f"txt_{slide_index}_{shape_counter}"
        shape_counter += 1

        lines.append(f'  var {var} = {slide_var}.insertTextBox("{txt}", {sx}, {sy}, {tw}, {th});')
        lines.append(f'  {var}.getText().getTextStyle().setFontSize({scaled_font});')
        lines.append(f'  {var}.getText().getTextStyle().setForegroundColor("{hex_to_rgb_gas(color)}");')
        lines.append(f'  {var}.getText().getTextStyle().setFontFamily("Arial");')

        # Bold for titles (font_size >= 20)
        if font_size >= 20:
            lines.append(f'  {var}.getText().getTextStyle().setBold(true);')

    # Draw arrows
    for a in arrows:
        pts = a.get("points", [])
        if len(pts) < 2:
            continue

        x1 = transform_x(a["x"] + pts[0][0])
        y1 = transform_y(a["y"] + pts[0][1])
        x2 = transform_x(a["x"] + pts[-1][0])
        y2 = transform_y(a["y"] + pts[-1][1])
        color = a.get("strokeColor", "#1e1e1e")

        var = f"arrow_{slide_index}_{shape_counter}"
        shape_counter += 1

        lines.append(f'  var {var} = {slide_var}.insertLine(SlidesApp.LineCategory.STRAIGHT, {x1}, {y1}, {x2}, {y2});')
        lines.append(f'  {var}.getLineFill().setSolidFill("{hex_to_rgb_gas(color)}");')
        lines.append(f'  {var}.setWeight(1.5);')
        lines.append(f'  {var}.setEndArrow(SlidesApp.ArrowStyle.FILL_ARROW);')

    return "\n".join(lines)


def generate_gas_script():
    files = sorted(glob.glob(os.path.join(ARCH_DIR, "*.excalidraw")))
    if not files:
        print("No .excalidraw files found!")
        return

    slide_names = [
        "Vectorless RAG Portfolio Agent",
        "Agentic CI/CD LinkedIn Pipeline",
        "Slides-as-Code MCP",
        "arXiv Research Agent & Newsletter",
        "Real-Time WebSocket Puzzle Agent",
        "VLA-Inspired Edge AI Dog Toy",
        "Agentic Video Editing Pipeline",
        "Document ETL Chrome Extension",
    ]

    gas_lines = []
    gas_lines.append("/**")
    gas_lines.append(" * Auto-generated Google Apps Script")
    gas_lines.append(" * Creates architecture diagram slides from Excalidraw data.")
    gas_lines.append(" * Run createArchitecturePresentation() from the Apps Script editor.")
    gas_lines.append(" */")
    gas_lines.append("")
    gas_lines.append("function createArchitecturePresentation() {")
    gas_lines.append('  var presentation = SlidesApp.create("Portfolio Architecture Diagrams");')
    gas_lines.append("")
    gas_lines.append("  // Remove default blank slide")
    gas_lines.append("  var slides = presentation.getSlides();")
    gas_lines.append("  if (slides.length > 0) {")
    gas_lines.append("    slides[0].remove();")
    gas_lines.append("  }")
    gas_lines.append("")

    for i, filepath in enumerate(files):
        data = load_excalidraw(filepath)
        name = slide_names[i] if i < len(slide_names) else os.path.basename(filepath)

        gas_lines.append(f"  // ─── Slide {i + 1}: {name} ───")
        slide_var = f"slide{i + 1}"
        gas_lines.append(f"  var {slide_var} = presentation.appendSlide(SlidesApp.PredefinedLayout.BLANK);")
        gas_lines.append(f'  {slide_var}.getBackground().setSolidFill("#FFFFFF");')
        gas_lines.append("")

        slide_code = generate_slide_code(slide_var, data, i + 1)
        gas_lines.append(slide_code)
        gas_lines.append("")

    gas_lines.append('  var url = presentation.getUrl();')
    gas_lines.append('  Logger.log("Presentation created: " + url);')
    gas_lines.append("  try {")
    gas_lines.append('    SlidesApp.getUi().alert("Presentation created!\\n" + url);')
    gas_lines.append("  } catch (e) {")
    gas_lines.append('    Logger.log("(Open from Apps Script > View > Logs to see the URL)");')
    gas_lines.append("  }")
    gas_lines.append("}")

    script = "\n".join(gas_lines)

    with open(OUTPUT_PATH, "w") as f:
        f.write(script)

    print(f"Generated: {OUTPUT_PATH}")
    print(f"  {len(files)} slides")
    print(f"  {len(script)} characters")
    print()
    print("Instructions:")
    print("  1. Go to https://script.google.com and create a new project")
    print("  2. Paste the contents of create_slides.gs into Code.gs")
    print("  3. Run createArchitecturePresentation()")
    print("  4. Authorize when prompted (Slides + UI permissions)")
    print("  5. The presentation URL will be logged and shown in an alert")


if __name__ == "__main__":
    generate_gas_script()
