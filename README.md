# Portfolio Architecture Diagrams

End-to-end architecture diagrams for 8 portfolio projects, generated programmatically from a structured Q&A design session with Claude Code. Each diagram targets hiring managers evaluating system design scope and business impact.

## Session Summary

**Date:** 2026-06-10
**Duration:** Single session
**Input:** Resume golden dataset (`docs/resume.md`) — 4 open-source bullets + 4 project bullets
**Output:** 8 Excalidraw diagrams + Google Apps Script for Slides export

### What Happened

1. **Requirements extraction** — Claude Code reviewed each resume bullet and asked targeted questions across 6 dimensions: problem statement, system design, data architecture, AI/ML components, backend services, and frontend/delivery. Four rounds of structured Q&A surfaced the real architecture behind each bullet (e.g., the "Embedded Edge AI" bullet expanded into a full VLA-inspired two-stage architecture with RPi 5, Hailo-8L, Qwen2-VL-2B, and Pico W motor control).

2. **Plan mode** — A formal implementation plan was drafted, reviewed, and approved before any code was written. The plan captured all 8 architectures with their data flows, tech stacks, and color-coding taxonomy.

3. **Programmatic generation** — A Python script (`scripts/generate_architecture_diagrams.py`) generates all 8 Excalidraw JSON files with consistent styling, color-coding, and layout. A second script (`scripts/excalidraw_to_gas.py`) converts them to a Google Apps Script that creates native Google Slides.

4. **Validation** — Structural validation confirmed valid JSON, correct element cross-references (bound text → container, arrow bindings → shape IDs), and consistent formatting across all 8 files.

## File Inventory

```
docs/architecture/
├── README.md                              # This file
├── 01_rag_portfolio_agent.excalidraw      # Vectorless RAG portfolio agent
├── 02_agentic_cicd_pipeline.excalidraw    # CI/CD LinkedIn posting pipeline
├── 03_slides_as_code_mcp.excalidraw       # Slides-as-Code MCP tool
├── 04_arxiv_research_agent.excalidraw     # arXiv research agent & newsletter
├── 05_websocket_puzzle_agent.excalidraw   # Real-time WebSocket puzzle agent
├── 06_edge_ai_vla_dog_toy.excalidraw      # VLA-inspired edge AI dog toy
├── 07_agentic_video_pipeline.excalidraw   # Agentic video editing pipeline
├── 08_document_etl_chrome_ext.excalidraw  # Document ETL Chrome extension
└── create_slides.gs                       # Generated Google Apps Script

scripts/
├── generate_architecture_diagrams.py      # Excalidraw JSON generator (source of truth)
└── excalidraw_to_gas.py                   # Excalidraw → Google Apps Script converter
```

## Architecture Summary

| # | Project | Pattern | Trigger | AI/ML | Output | Outcome |
|---|---------|---------|---------|-------|--------|---------|
| 1 | RAG Portfolio Agent | Vectorless RAG | Portfolio visitor | Gemini free tier + guardrails | Chat response | 10+ engineers adopted |
| 2 | CI/CD LinkedIn Pipeline | Agentic CI/CD | GitHub CRON | LLM orchestration + EDA model | LinkedIn posts | 7 posts/week, 5+ hrs saved |
| 3 | Slides-as-Code MCP | MCP tool chain | Claude Code CLI | GAS backend on GCP | Google Slides | 75% time reduction |
| 4 | arXiv Research Agent | Cross-cloud pipeline | GitHub CRON | 4-bit 7B on OCI + AI Studio fallback | Gmail newsletter | 100% free-forever |
| 5 | WebSocket Puzzle Agent | LLM-first dispatch | WebSocket server | Gemini 2.5 Flash function calling | Sub-4s answers | 107 tests, 6 checkpoints |
| 6 | Edge AI Dog Toy | Two-stage VLA | Camera frames | Qwen2-VL-2B on Hailo-8L (40 TOPS) | Motor commands | Sub-500ms, $527, zero cloud |
| 7 | Video Editing Pipeline | Agent-directed editing | Local CLI | Custom agent loop + Chirp 3 STT | YouTube upload | 80% time reduction |
| 8 | Document ETL Extension | Upload-extract-inject | Chrome extension | Google ADK + Claude | Form auto-fill | Hours to seconds |

### Color Legend

| Color | Hex | Category | Example |
|-------|-----|----------|---------|
| Blue | `#a5d8ff` / `#1971c2` | Trigger / Entry point | Portfolio visitor, GitHub CRON, Chrome extension |
| Green | `#b2f2bb` / `#2f9e44` | Backend / Processing | API routes, Python scripts, FFmpeg |
| Orange | `#ffd8a8` / `#e8590c` | AI/ML | LLM APIs, model inference, guardrails |
| Purple (dashed) | `#d0bfff` / `#7048e8` | External / Third-party | arXiv API, LinkedIn API, Wikipedia |
| Gray | `#dee2e6` / `#495057` | Output / Delivery | Chat response, motor commands, form fill |
| Yellow | `#fff3bf` / `#e67700` | Outcome metrics | Bottom bar on each diagram |

## Standard Operating Procedure

### How to Recreate This Workflow

**Prerequisites:** Python 3.12+, access to excalidraw.com (for visual review), Google account (for Slides export)

#### Step 1: Extract Architecture Details

For each resume bullet, ask across 6 dimensions:

```
1. Problem Statement — What problem does this solve? Who experiences it? What's the cost of not solving it?
2. System Design    — What are the components? How do they connect? What are the boundaries?
3. Data             — What is the data source? How does data flow? What's the storage strategy?
4. AI/ML            — Which models? What inference strategy? What guardrails/evaluation?
5. Backend          — What services? What orchestration? What deployment?
6. Frontend         — What's the user interface? How is output delivered?
```

Capture answers in structured format. Each answer should include specific technology choices and the reasoning behind them (e.g., "OCI over GCP because free-tier persistent servers without wake-up pings").

#### Step 2: Generate Excalidraw Diagrams

```bash
python3 scripts/generate_architecture_diagrams.py
```

This creates 8 `.excalidraw` files in `docs/architecture/`. To modify a diagram, edit the corresponding function in `generate_architecture_diagrams.py` and regenerate.

#### Step 3: Visual Review

Open each `.excalidraw` file at [excalidraw.com](https://excalidraw.com):
- Verify node positions don't overlap
- Check text readability at diagram scale
- Confirm arrow routing is clear
- Adjust manually if needed (save back to `.excalidraw`)

#### Step 4: Export to Google Slides

```bash
# Generate the GAS script from current Excalidraw files
python3 scripts/excalidraw_to_gas.py
```

Then:
1. Go to [script.google.com](https://script.google.com) and create a new project
2. Paste the contents of `docs/architecture/create_slides.gs` into `Code.gs`
3. Run `createArchitecturePresentation()`
4. Authorize when prompted (needs Google Slides permission)
5. Open the generated presentation URL from the execution log

#### Step 5: Iterate

```
Edit generate_architecture_diagrams.py
  → python3 scripts/generate_architecture_diagrams.py
  → python3 scripts/excalidraw_to_gas.py
  → Re-run GAS script
```

The generator script is the single source of truth. Manual Excalidraw edits are overwritten on regeneration.

### Prompt Patterns Used

The Claude Code session used these prompt engineering patterns:

| Pattern | Where Used | Purpose |
|---------|-----------|---------|
| **Structured multi-option Q&A** | Architecture extraction | Presented 3 options per dimension to anchor the conversation and surface the real design |
| **Plan mode** | Implementation planning | Enforced design-before-code; plan was reviewed and approved before execution |
| **Programmatic generation** | Diagram creation | Python script generates all 8 diagrams for consistency, not manual JSON editing |
| **Cross-reference validation** | Post-generation | Verified bound text IDs, arrow bindings, and container references programmatically |
| **Hiring manager framing** | Diagram content | Each diagram structured as Problem → Architecture → Outcome with business metrics |

## Workflow Critique

### Rating: 7/10

Good for a single-session design sprint. The programmatic approach and structured Q&A were the right calls. Significant gaps remain in visual QA and maintainability.

### Strengths

| Area | Detail |
|------|--------|
| **Structured extraction** | 4 rounds of multi-option Q&A surfaced real architecture details that resume bullets obscure. The Edge AI project expanded from a 2-line bullet into a full VLA two-stage architecture with specific hardware, models, and latency targets. |
| **Programmatic consistency** | Python generator ensures all 8 diagrams share identical color coding, node sizing, spacing, and layout patterns. No manual drift. |
| **Plan-before-code** | Plan mode forced architectural decisions before implementation. The approved plan served as a contract between design and execution. |
| **Structural validation** | Cross-reference checks caught potential broken bindings before delivery. Every bound text references a real container; every arrow binding references a real shape. |
| **Audience-appropriate framing** | Problem → Architecture → Outcome structure with yellow outcome bar matches what hiring managers scan for: scope, tech breadth, and measurable impact. |
| **Two-format output** | Excalidraw for editing flexibility + GAS for native Google Slides delivery covers both iteration and presentation use cases. |

### Weaknesses and Mitigations Applied

| # | Weakness | Severity | Mitigation Applied in This Version |
|---|----------|----------|------------------------------------|
| 1 | **No visual rendering verification** — diagrams were validated structurally (JSON, cross-refs) but never rendered to confirm layout. Text may overlap, arrows may cross nodes. | High | Added Step 3 (Visual Review) to the SOP. The generator uses conservative spacing (180px nodes, 60px gaps) to reduce overlap risk, but manual review remains necessary. |
| 2 | **Font size heuristic in GAS export** — the converter scales fonts by `min(SCALE_X, SCALE_Y) * 1.1`, which produces 6-7pt text on most labels. Borderline readable on a projected slide. | Medium | The GAS script produces native Slides shapes, so font sizes are editable after generation. A future improvement would be to compute font sizes from slide dimensions rather than Excalidraw coordinates. |
| 3 | **No automated tests** — neither the generator nor the converter has unit tests. A broken change to `make_rect` silently corrupts all 8 diagrams. | Medium | Structural validation (JSON parse + cross-ref check) serves as a smoke test. A proper test suite would assert element counts, color values, and binding integrity per diagram. |
| 4 | **Text width is a character-count heuristic** — `len(text) * fontSize * 0.6` doesn't account for proportional fonts. Excalidraw auto-resizes on open, but the initial JSON may have incorrect bounding boxes. | Low | Excalidraw recalculates text bounds when the file is opened. This only matters for programmatic consumers that don't re-render (e.g., the GAS converter uses its own sizing). |
| 5 | **No CI/CD pipeline** — diagrams are not regenerated automatically when the resume or generator script changes. | Low | Documented the manual regeneration workflow in the SOP. A GitHub Actions workflow could run the generator on push and validate output. |
| 6 | **Single-session, no checkpoint commits** — all work was done in one session. A crash would have lost everything. | Low | Mitigated by the plan file (recoverable design intent) and the generator script (deterministic re-execution). Future sessions should commit after each phase. |
| 7 | **Arrow labels use midpoint positioning** — labels placed at the geometric midpoint between start and end may overlap with nodes in dense diagrams (especially #5 WebSocket with fan-out arrows). | Medium | The generator offsets labels 18px above the midpoint. Dense diagrams (#5, #8) should be visually reviewed and labels repositioned manually if needed. |

### Improvements Not Implemented (Backlog)

1. **Headless Excalidraw renderer** — Use `@excalidraw/utils` in Node.js to render PNG/SVG exports without a browser, enabling automated visual regression testing.
2. **GitHub Actions workflow** — Regenerate diagrams on push to `docs/resume.md` or `scripts/generate_architecture_diagrams.py`, with PNG export artifacts.
3. **Unit tests** — Assert element counts, color hex values, bound text relationships, and arrow binding integrity per diagram function.
4. **Slide template** — Pre-build a Google Slides template with title slide, color legend slide, and placeholder layouts so the GAS script populates a polished deck rather than blank slides.
5. **Interactive diagram** — Render Mermaid or D3.js versions for the portfolio website, with clickable nodes linking to project repos.

## How to View

### Excalidraw (recommended for editing)
1. Go to [excalidraw.com](https://excalidraw.com)
2. Click the hamburger menu (top-left) → Open
3. Select any `.excalidraw` file from `docs/architecture/`

### Google Slides (recommended for presenting)
1. Go to [script.google.com](https://script.google.com) → New Project
2. Paste `docs/architecture/create_slides.gs` into `Code.gs`
3. Run `createArchitecturePresentation()`
4. Authorize and open the generated presentation URL

### Raw JSON
Each `.excalidraw` file is valid JSON conforming to the [Excalidraw file format](https://github.com/excalidraw/excalidraw/blob/master/packages/excalidraw/data/types.ts). Can be consumed by any tool that reads the format.
