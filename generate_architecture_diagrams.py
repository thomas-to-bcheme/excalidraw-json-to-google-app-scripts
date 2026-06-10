#!/usr/bin/env python3
"""Generate 8 Excalidraw architecture diagrams for portfolio projects."""

import json
import uuid
import os

# Color palette
COLORS = {
    "trigger_bg": "#a5d8ff",
    "trigger_stroke": "#1971c2",
    "backend_bg": "#b2f2bb",
    "backend_stroke": "#2f9e44",
    "ai_bg": "#ffd8a8",
    "ai_stroke": "#e8590c",
    "external_bg": "#d0bfff",
    "external_stroke": "#7048e8",
    "output_bg": "#dee2e6",
    "output_stroke": "#495057",
    "title_color": "#1e1e1e",
    "subtitle_color": "#868e96",
    "outcome_bg": "#fff3bf",
    "outcome_stroke": "#e67700",
    "annotation_color": "#495057",
}

NODE_WIDTH = 180
NODE_HEIGHT = 70
H_GAP = 60
V_GAP = 40
START_X = 80
START_Y = 120
TITLE_Y = 20
SUBTITLE_Y = 55


def _id():
    return str(uuid.uuid4())[:20]


def _seed():
    return int.from_bytes(os.urandom(4), "big")


def _base(elem_type, x, y, w, h):
    return {
        "type": elem_type,
        "version": 1,
        "versionNonce": _seed(),
        "id": _id(),
        "fillStyle": "solid",
        "strokeWidth": 2,
        "strokeStyle": "solid",
        "roughness": 0,
        "opacity": 100,
        "angle": 0,
        "x": x,
        "y": y,
        "strokeColor": "#1e1e1e",
        "backgroundColor": "transparent",
        "width": w,
        "height": h,
        "seed": _seed(),
        "groupIds": [],
        "frameId": None,
        "roundness": None,
        "boundElements": [],
        "updated": 1718000000000,
        "link": None,
        "locked": False,
        "isDeleted": False,
    }


def make_rect(x, y, w, h, bg, stroke, stroke_style="solid", label=None):
    elements = []
    rect = _base("rectangle", x, y, w, h)
    rect["backgroundColor"] = bg
    rect["strokeColor"] = stroke
    rect["strokeStyle"] = stroke_style
    rect["roundness"] = {"type": 3}
    rect_id = rect["id"]

    if label:
        txt = make_text(label, x, y, w, h, size=14, align="center", container_id=rect_id)
        rect["boundElements"] = [{"id": txt["id"], "type": "text"}]
        elements.append(rect)
        elements.append(txt)
    else:
        elements.append(rect)
    return elements, rect_id


def make_text(text, x, y, w=None, h=None, size=16, align="left", color="#1e1e1e", container_id=None):
    line_height = 1.25
    lines = text.split("\n")
    text_h = len(lines) * size * line_height
    if w is None:
        w = len(max(lines, key=len)) * size * 0.6
    if h is None:
        h = text_h

    if container_id:
        tx = x + w / 2 - (len(max(lines, key=len)) * size * 0.35)
        ty = y + h / 2 - text_h / 2
    else:
        tx = x
        ty = y

    t = _base("text", tx, ty, w, text_h)
    t["strokeColor"] = color
    t["fontSize"] = size
    t["fontFamily"] = 1
    t["text"] = text
    t["rawText"] = text
    t["textAlign"] = align
    t["verticalAlign"] = "middle" if container_id else "top"
    t["containerId"] = container_id
    t["originalText"] = text
    t["lineHeight"] = line_height
    t["autoResize"] = True
    return t


def make_arrow(x1, y1, x2, y2, label=None, color="#1e1e1e", stroke_style="solid", start_id=None, end_id=None):
    elements = []
    dx = x2 - x1
    dy = y2 - y1
    a = _base("arrow", x1, y1, abs(dx), abs(dy))
    a["strokeColor"] = color
    a["strokeStyle"] = stroke_style
    a["roundness"] = {"type": 2}
    a["startBinding"] = {"elementId": start_id, "focus": 0, "gap": 5, "fixedPoint": None} if start_id else None
    a["endBinding"] = {"elementId": end_id, "focus": 0, "gap": 5, "fixedPoint": None} if end_id else None
    a["lastCommittedPoint"] = None
    a["startArrowhead"] = None
    a["endArrowhead"] = "arrow"
    a["points"] = [[0, 0], [dx, dy]]
    a["elbowed"] = False

    if label:
        lx = x1 + dx / 2 - len(label) * 4
        ly = y1 + dy / 2 - 18
        lt = make_text(label, lx, ly, size=11, color="#868e96")
        elements.append(a)
        elements.append(lt)
    else:
        elements.append(a)
    return elements, a["id"]


def make_dashed_rect(x, y, w, h, bg, stroke, label=None):
    return make_rect(x, y, w, h, bg, stroke, stroke_style="dashed", label=label)


def build_excalidraw(elements):
    return {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": elements,
        "appState": {
            "gridSize": 20,
            "gridStep": 5,
            "gridModeEnabled": False,
            "viewBackgroundColor": "#ffffff",
        },
        "files": {},
    }


def add_title_and_subtitle(elements, title, subtitle, outcome, canvas_width=1400):
    elements.append(make_text(title, START_X, TITLE_Y, size=24, color=COLORS["title_color"]))
    elements.append(make_text(subtitle, START_X, SUBTITLE_Y, size=13, color=COLORS["subtitle_color"]))
    oe, _ = make_rect(
        START_X, 480, canvas_width - 160, 36,
        COLORS["outcome_bg"], COLORS["outcome_stroke"], label=outcome,
    )
    elements.extend(oe)


def row_of_nodes(nodes, start_x, y, node_w=NODE_WIDTH, node_h=NODE_HEIGHT, gap=H_GAP):
    all_elements = []
    ids = []
    cx = start_x
    for label, category in nodes:
        bg = COLORS[f"{category}_bg"]
        stroke = COLORS[f"{category}_stroke"]
        dashed = category == "external"
        if dashed:
            elems, rid = make_dashed_rect(cx, y, node_w, node_h, bg, stroke, label=label)
        else:
            elems, rid = make_rect(cx, y, node_w, node_h, bg, stroke, label=label)
        all_elements.extend(elems)
        ids.append((rid, cx, y, node_w, node_h))
        cx += node_w + gap
    return all_elements, ids


def connect_horizontal(ids, elements, labels=None):
    for i in range(len(ids) - 1):
        rid1, x1, y1, w1, h1 = ids[i]
        rid2, x2, y2, w2, h2 = ids[i + 1]
        lbl = labels[i] if labels and i < len(labels) else None
        ax1 = x1 + w1
        ay1 = y1 + h1 / 2
        ax2 = x2
        ay2 = y2 + h2 / 2
        ae, _ = make_arrow(ax1, ay1, ax2, ay2, label=lbl, start_id=rid1, end_id=rid2)
        elements.extend(ae)


def connect_vertical(id_from, id_to, elements, label=None):
    _, x1, y1, w1, h1 = id_from
    _, x2, y2, w2, h2 = id_to
    ax1 = x1 + w1 / 2
    ay1 = y1 + h1
    ax2 = x2 + w2 / 2
    ay2 = y2
    ae, _ = make_arrow(ax1, ay1, ax2, ay2, label=label, start_id=id_from[0], end_id=id_to[0])
    elements.extend(ae)


# ─── Diagram 1: Vectorless RAG Portfolio Agent ───

def diagram_rag_agent():
    elements = []
    add_title_and_subtitle(
        elements,
        "Vectorless RAG Portfolio Agent",
        "Problem: Engineers behind NDAs can't demonstrate enterprise RAG capability",
        "Outcome: 10+ engineers adopted | PoC for enterprise hybrid + agentic RAG",
    )

    row1_nodes = [
        ("Portfolio\nVisitor", "trigger"),
        ("Next.js / React\nFrontend", "backend"),
        ("API Route\n+ Resume Context", "backend"),
        ("Gemini\nFree Tier API", "ai"),
        ("Output\nGuardrails", "ai"),
        ("Chat\nResponse", "output"),
    ]
    r1e, r1ids = row_of_nodes(row1_nodes, START_X, START_Y)
    elements.extend(r1e)
    connect_horizontal(r1ids, elements)

    ann_x = r1ids[3][1]
    ann_y = START_Y + NODE_HEIGHT + 30
    elements.append(make_text(
        "No vector DB | No chunking\nResume fits in context window",
        ann_x - 20, ann_y, size=12, color=COLORS["annotation_color"],
    ))
    elements.append(make_text(
        "Free token cap = anti-abuse\n(intentional rate limit)",
        ann_x + 200, ann_y, size=12, color=COLORS["annotation_color"],
    ))

    dep_e, dep_id = make_rect(
        START_X + 100, START_Y + NODE_HEIGHT + 100, 160, 40,
        "#e7f5ff", "#1971c2", label="Deployed on Vercel",
    )
    elements.extend(dep_e)

    return build_excalidraw(elements)


# ─── Diagram 2: Agentic CI/CD LinkedIn Pipeline ───

def diagram_cicd_pipeline():
    elements = []
    add_title_and_subtitle(
        elements,
        "Agentic CI/CD LinkedIn Pipeline",
        "Problem: Manual content creation burns 5+ hours/week; engineers need public portfolios",
        "Outcome: 7 posts/week automated | 5+ hours/week saved | Model monitoring on Vertex AI",
    )

    main_row = [
        ("GitHub Actions\nCRON", "trigger"),
        ("Python\nScripts", "backend"),
        ("LLM\nOrchestration", "ai"),
        ("Output\nGuardrails", "ai"),
        ("LinkedIn\nAPI", "external"),
    ]
    r1e, r1ids = row_of_nodes(main_row, START_X, START_Y)
    elements.extend(r1e)
    connect_horizontal(r1ids, elements)

    eda_row = [
        ("Kaggle Dataset\n(Job Descriptions)", "external"),
        ("EDA + Feature\nEngineering", "backend"),
        ("Salary Estimation\nModel", "ai"),
    ]
    r2e, r2ids = row_of_nodes(eda_row, START_X + 120, START_Y + NODE_HEIGHT + V_GAP + 40)
    elements.extend(r2e)
    connect_horizontal(r2ids, elements)

    infra_row = [
        ("Hugging Face\n(Model Host)", "external"),
        ("Vercel\n(Access Layer)", "backend"),
        ("Google Vertex AI\n(Monitoring)", "external"),
    ]
    r3e, r3ids = row_of_nodes(infra_row, START_X + 120, START_Y + 2 * (NODE_HEIGHT + V_GAP) + 80)
    elements.extend(r3e)
    connect_horizontal(r3ids, elements)

    connect_vertical(r2ids[2], r3ids[0], elements, label="deploy")
    connect_vertical(r1ids[1], r2ids[1], elements, label="data")

    return build_excalidraw(elements)


# ─── Diagram 3: Slides-as-Code MCP ───

def diagram_slides_mcp():
    elements = []
    add_title_and_subtitle(
        elements,
        "Slides-as-Code MCP",
        "Problem: Presentation creation takes 4x longer than needed for engineers",
        "Outcome: 75% reduction in presentation time | Shipped via Claude Code marketplace",
    )

    main_row = [
        ("Claude Code\nCLI", "trigger"),
        ("MCP Protocol\nCall", "backend"),
        ("Custom MCP\nServer (TS)", "backend"),
        ("Google Apps Script\nBackend (GCP)", "ai"),
        ("Google Slides\nAPI", "external"),
        ("Generated\nPresentation", "output"),
    ]
    r1e, r1ids = row_of_nodes(main_row, START_X, START_Y)
    elements.extend(r1e)
    connect_horizontal(r1ids, elements)

    elements.append(make_text(
        "Public API endpoints\non GCP",
        r1ids[3][1], START_Y + NODE_HEIGHT + 20, size=12, color=COLORS["annotation_color"],
    ))
    elements.append(make_text(
        "Custom from-scratch\nAPI + MCP backend",
        r1ids[2][1] - 10, START_Y + NODE_HEIGHT + 20, size=12, color=COLORS["annotation_color"],
    ))

    return build_excalidraw(elements)


# ─── Diagram 4: arXiv Research Agent & Newsletter ───

def diagram_arxiv_agent():
    elements = []
    add_title_and_subtitle(
        elements,
        "arXiv Research Agent & Newsletter",
        "Problem: Keeping up with AI/ML research is time-consuming; existing services are paid",
        "Outcome: 100% free-forever production service | Cross-platform cloud (GitHub → OCI → Google → AWS)",
        canvas_width=1600,
    )

    main_row = [
        ("GitHub Actions\nCRON", "trigger"),
        ("Python Script\n(Fetch)", "backend"),
        ("arXiv API\n(Metadata)", "external"),
        ("OCI Server\nllama.cpp 7B", "ai"),
        ("Semantic\nRanking", "ai"),
        ("Format +\nCompose", "backend"),
        ("Gmail API\n(Newsletter)", "output"),
    ]
    r1e, r1ids = row_of_nodes(main_row, START_X, START_Y, node_w=160)
    elements.extend(r1e)
    connect_horizontal(r1ids, elements)

    fb_e, fb_id = make_dashed_rect(
        r1ids[3][1] + 40, START_Y + NODE_HEIGHT + V_GAP + 20, 180, 50,
        COLORS["external_bg"], COLORS["external_stroke"],
        label="Google AI Studio\n(Fallback)",
    )
    elements.extend(fb_e)
    ae, _ = make_arrow(
        r1ids[3][1] + r1ids[3][3] / 2, START_Y + NODE_HEIGHT,
        r1ids[3][1] + 130, START_Y + NODE_HEIGHT + V_GAP + 20,
        label="overflow / multimodal", start_id=r1ids[3][0], end_id=fb_id,
    )
    elements.extend(ae)

    elements.append(make_text(
        "4-bit quantized | Persistent server\nFree tier (no wake-up ping needed)",
        r1ids[3][1] - 30, START_Y + NODE_HEIGHT + V_GAP + 90, size=12, color=COLORS["annotation_color"],
    ))

    aws_e, _ = make_dashed_rect(
        r1ids[6][1] - 10, START_Y + NODE_HEIGHT + 30, 190, 40,
        "#e7f5ff", "#1971c2",
        label="Paper URLs → arXiv (AWS)",
    )
    elements.extend(aws_e)

    return build_excalidraw(elements)


# ─── Diagram 5: Real-Time WebSocket Puzzle Agent ───

def diagram_websocket_agent():
    elements = []
    add_title_and_subtitle(
        elements,
        "Real-Time WebSocket Puzzle Agent",
        "Problem: Competitive challenge requiring sub-4s responses across 6 puzzle types",
        "Outcome: 6 checkpoint types | 107 test cases | Sub-millisecond deterministic dispatch",
    )

    entry_nodes = [
        ("Challenge\nWebSocket Server", "external"),
        ("Node.js Client\n(Persistent Conn)", "backend"),
        ("Gemini 2.5 Flash\nFunction Calling", "ai"),
    ]
    r1e, r1ids = row_of_nodes(entry_nodes, START_X, START_Y)
    elements.extend(r1e)
    connect_horizontal(r1ids, elements, labels=["puzzle", "LLM-first dispatch"])

    tool_y = START_Y + NODE_HEIGHT + V_GAP + 30
    tools = [
        ("Regex\nHandler", "backend"),
        ("Math Parser\n(Recursive Descent)", "backend"),
        ("Wikipedia\nREST API", "external"),
        ("LLM Direct\nReasoning", "ai"),
    ]
    r2e, r2ids = row_of_nodes(tools, START_X + 100, tool_y, node_w=160)
    elements.extend(r2e)

    for tid in r2ids:
        ae, _ = make_arrow(
            r1ids[2][1] + r1ids[2][3] / 2, START_Y + NODE_HEIGHT,
            tid[1] + tid[3] / 2, tool_y,
            start_id=r1ids[2][0], end_id=tid[0],
        )
        elements.extend(ae)

    answer_e, answer_id = make_rect(
        START_X + 350, tool_y + NODE_HEIGHT + V_GAP + 20, 200, 50,
        COLORS["output_bg"], COLORS["output_stroke"],
        label="Submit Answer < 4s",
    )
    elements.extend(answer_e)

    for tid in r2ids:
        ae, _ = make_arrow(
            tid[1] + tid[3] / 2, tool_y + NODE_HEIGHT,
            START_X + 450, tool_y + NODE_HEIGHT + V_GAP + 20,
            start_id=tid[0], end_id=answer_id,
        )
        elements.extend(ae)

    elements.append(make_text(
        "tool calls",
        r1ids[2][1] + 20, START_Y + NODE_HEIGHT + 5, size=11, color=COLORS["annotation_color"],
    ))
    elements.append(make_text(
        "Sub-ms for deterministic paths",
        START_X + 100, tool_y + NODE_HEIGHT + 5, size=11, color=COLORS["annotation_color"],
    ))

    return build_excalidraw(elements)


# ─── Diagram 6: VLA-Inspired Edge AI Dog Toy ───

def diagram_edge_ai():
    elements = []
    add_title_and_subtitle(
        elements,
        "VLA-Inspired Edge AI Dog Toy",
        "Problem: Dog toys lack real-time perception-action; no autonomous interaction capability",
        "Outcome: Sub-500ms inference | Zero cloud dependency | $527 compute stack | Mirrors NVIDIA Alpamayo architecture",
        canvas_width=1500,
    )

    s1_label_e = make_text(
        "Stage 1: Perception + Reasoning (RPi 5)",
        START_X, START_Y - 15, size=14, color=COLORS["ai_stroke"],
    )
    elements.append(s1_label_e)

    stage1 = [
        ("2x Wide NoIR\nCameras", "trigger"),
        ("RPi 5 +\nHailo-8L (40 TOPS)", "backend"),
        ("Qwen2-VL-2B\nStructured Prompt", "ai"),
        ("JSON Action\nToken", "output"),
    ]
    r1e, r1ids = row_of_nodes(stage1, START_X, START_Y + 10)
    elements.extend(r1e)
    connect_horizontal(r1ids, elements, labels=["frames", "inference", ""])

    elements.append(make_text(
        '{"scene": "dog 0.8m ahead",\n "action": "turn_left",\n "confidence": 0.82}',
        r1ids[3][1] - 20, START_Y + NODE_HEIGHT + 20, size=11, color=COLORS["annotation_color"],
    ))

    s2_y = START_Y + NODE_HEIGHT + V_GAP + 90
    s2_label_e = make_text(
        "Stage 2: Actuation (Pico W)",
        START_X, s2_y - 15, size=14, color=COLORS["backend_stroke"],
    )
    elements.append(s2_label_e)

    stage2 = [
        ("Local WiFi\nMessage", "backend"),
        ("Pico W\nWeb Server", "backend"),
        ("Differential Drive\nMotor Commands", "output"),
    ]
    r2e, r2ids = row_of_nodes(stage2, START_X + 120, s2_y + 10)
    elements.extend(r2e)
    connect_horizontal(r2ids, elements)

    connect_vertical(r1ids[3], r2ids[0], elements, label="action token")

    elements.append(make_text(
        "Scene field = persistent audit log",
        r2ids[2][1] + 10, s2_y + NODE_HEIGHT + 15, size=12, color=COLORS["annotation_color"],
    ))

    return build_excalidraw(elements)


# ─── Diagram 7: Agentic Video Editing Pipeline ───

def diagram_video_pipeline():
    elements = []
    add_title_and_subtitle(
        elements,
        "Agentic Video Editing Pipeline",
        "Problem: Educational video production is manual; silence/filler removal burns hours",
        "Outcome: 80% reduction in video production time | Open-source, agent-directed editing",
    )

    main_row = [
        ("Local CLI\n(Screen Rec)", "trigger"),
        ("Google Chirp 3\nSTT", "external"),
        ("Custom Agent\nLoop (LLM)", "ai"),
        ("Edit Decisions\n(Silence, Fillers)", "ai"),
        ("FFmpeg\nProcessing", "backend"),
        ("YouTube OAuth\nAPI (SEO)", "external"),
    ]
    r1e, r1ids = row_of_nodes(main_row, START_X, START_Y)
    elements.extend(r1e)
    connect_horizontal(r1ids, elements, labels=["audio", "transcript", "decisions", "video", "upload"])

    elements.append(make_text(
        "Agent-directed: LLM decides cuts\nNot rule-based pipeline",
        r1ids[2][1] - 10, START_Y + NODE_HEIGHT + 20, size=12, color=COLORS["annotation_color"],
    ))
    elements.append(make_text(
        "From-scratch reasoning\nfor edge case handling",
        r1ids[3][1] - 10, START_Y + NODE_HEIGHT + 20, size=12, color=COLORS["annotation_color"],
    ))
    elements.append(make_text(
        "Potential Web UI via\nOpenRouter (paid tier)",
        r1ids[0][1] - 10, START_Y + NODE_HEIGHT + 20, size=12, color=COLORS["annotation_color"],
    ))

    return build_excalidraw(elements)


# ─── Diagram 8: Document ETL Chrome Extension ───

def diagram_chrome_ext():
    elements = []
    add_title_and_subtitle(
        elements,
        "Document ETL Chrome Extension",
        "Problem: Manual law firm/passport form filling takes hours per document",
        "Outcome: Multi-hour manual process → seconds | No database by design (in-memory only)",
    )

    top_row = [
        ("Chrome\nExtension", "trigger"),
        ("File Upload\n(Hash + Encrypt)", "backend"),
        ("Vercel Backend\nReact/Next.js", "backend"),
        ("LLM Extraction\nGoogle ADK + Claude", "ai"),
    ]
    r1e, r1ids = row_of_nodes(top_row, START_X, START_Y)
    elements.extend(r1e)
    connect_horizontal(r1ids, elements, labels=["upload", "in-memory", "extract"])

    bot_row = [
        ("Field\nMapping", "ai"),
        ("Chrome Extension\nContent Script", "backend"),
        ("HTML Tag\nParsing", "backend"),
        ("Target Form\nAuto-Population", "output"),
    ]
    bot_y = START_Y + NODE_HEIGHT + V_GAP + 30
    r2e, r2ids = row_of_nodes(bot_row, START_X + 80, bot_y)
    elements.extend(r2e)
    connect_horizontal(r2ids, elements, labels=["metadata", "inject", "deterministic"])

    ae, _ = make_arrow(
        r1ids[3][1] + r1ids[3][3] / 2, START_Y + NODE_HEIGHT,
        r2ids[0][1] + r2ids[0][3] / 2, bot_y,
        label="mapped fields", start_id=r1ids[3][0], end_id=r2ids[0][0],
    )
    elements.extend(ae)

    elements.append(make_text(
        "No database: hashing + encryption\n+ in-memory only",
        r1ids[1][1] - 10, START_Y + NODE_HEIGHT + 15, size=12, color=COLORS["annotation_color"],
    ))
    elements.append(make_text(
        "URL-scoped Chrome\nsecurity permissions",
        r2ids[1][1] - 10, bot_y + NODE_HEIGHT + 15, size=12, color=COLORS["annotation_color"],
    ))

    return build_excalidraw(elements)


# ─── Generate all diagrams ───

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "architecture")

diagrams = {
    "01_rag_portfolio_agent": diagram_rag_agent,
    "02_agentic_cicd_pipeline": diagram_cicd_pipeline,
    "03_slides_as_code_mcp": diagram_slides_mcp,
    "04_arxiv_research_agent": diagram_arxiv_agent,
    "05_websocket_puzzle_agent": diagram_websocket_agent,
    "06_edge_ai_vla_dog_toy": diagram_edge_ai,
    "07_agentic_video_pipeline": diagram_video_pipeline,
    "08_document_etl_chrome_ext": diagram_chrome_ext,
}

if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for name, fn in diagrams.items():
        data = fn()
        path = os.path.join(OUTPUT_DIR, f"{name}.excalidraw")
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Generated: {path} ({len(data['elements'])} elements)")
    print(f"\nAll {len(diagrams)} diagrams written to {OUTPUT_DIR}/")
