"""
report_builder/diagrams.py - Vector ReportLab diagrams for Chapter 4
(Figures 4.1 through 4.7), matching the academic style of the reference report.
"""

from __future__ import annotations

from reportlab.graphics.shapes import (
    Circle,
    Drawing,
    Line,
    Polygon,
    Rect,
    String,
)
from reportlab.lib import colors

INK = colors.HexColor("#1e293b")
BORDER = colors.HexColor("#334155")
LAYER_BG = colors.HexColor("#f1f5f9")
BOX_BG = colors.white
ACCENT_BG = colors.HexColor("#f8fafc")


def _arrow_head(x: float, y: float, direction: str, size: float = 5.0) -> Polygon:
    """Create a filled triangular arrowhead pointing in direction ('up','down','left','right')."""
    if direction == "down":
        pts = [x, y, x - size * 0.65, y + size * 1.2, x + size * 0.65, y + size * 1.2]
    elif direction == "up":
        pts = [x, y, x - size * 0.65, y - size * 1.2, x + size * 0.65, y - size * 1.2]
    elif direction == "right":
        pts = [x, y, x - size * 1.2, y - size * 0.65, x - size * 1.2, y + size * 0.65]
    else:  # left
        pts = [x, y, x + size * 1.2, y - size * 0.65, x + size * 1.2, y + size * 0.65]
    return Polygon(pts, fillColor=INK, strokeColor=INK, strokeWidth=0.5)


def _draw_arrow(d: Drawing, x1: float, y1: float, x2: float, y2: float, direction: str) -> None:
    d.add(Line(x1, y1, x2, y2, strokeColor=INK, strokeWidth=0.9))
    d.add(_arrow_head(x2, y2, direction))


def _draw_box(
    d: Drawing,
    x: float,
    y: float,
    w: float,
    h: float,
    lines: list[str],
    fill=BOX_BG,
    stroke=BORDER,
    font_size: float = 7.8,
    bold_first: bool = False,
    rx: float = 0,
) -> None:
    d.add(Rect(x, y, w, h, rx=rx, ry=rx, fillColor=fill, strokeColor=stroke, strokeWidth=0.9))
    n = len(lines)
    line_gap = font_size + 2.2
    start_y = y + h / 2 + ((n - 1) * line_gap) / 2 - font_size * 0.32
    for idx, text in enumerate(lines):
        font = "Helvetica-Bold" if (bold_first and idx == 0) else "Helvetica"
        d.add(
            String(
                x + w / 2,
                start_y - idx * line_gap,
                text,
                textAnchor="middle",
                fontName=font,
                fontSize=font_size,
                fillColor=INK,
            )
        )


def _draw_diamond(d: Drawing, cx: float, cy: float, hw: float, hh: float, lines: list[str], font_size: float = 7.5) -> None:
    pts = [cx, cy + hh, cx + hw, cy, cx, cy - hh, cx - hw, cy]
    d.add(Polygon(pts, fillColor=BOX_BG, strokeColor=BORDER, strokeWidth=0.9))
    line_gap = font_size + 1.8
    start_y = cy + ((len(lines) - 1) * line_gap) / 2 - font_size * 0.32
    for idx, text in enumerate(lines):
        d.add(
            String(
                cx,
                start_y - idx * line_gap,
                text,
                textAnchor="middle",
                fontName="Helvetica",
                fontSize=font_size,
                fillColor=INK,
            )
        )


def _draw_oval(
    d: Drawing,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    lines: list[str],
    font_size: float = 7.5,
    underline_first: bool = False,
) -> None:
    from reportlab.graphics.shapes import Ellipse

    d.add(Ellipse(cx, cy, rx, ry, fillColor=BOX_BG, strokeColor=BORDER, strokeWidth=0.9))
    line_gap = font_size + 1.8
    start_y = cy + ((len(lines) - 1) * line_gap) / 2 - font_size * 0.32
    for idx, text in enumerate(lines):
        ty = start_y - idx * line_gap
        d.add(
            String(
                cx,
                ty,
                text,
                textAnchor="middle",
                fontName="Helvetica",
                fontSize=font_size,
                fillColor=INK,
            )
        )
        if underline_first and idx == 0:
            tw = len(text) * font_size * 0.48
            d.add(Line(cx - tw / 2, ty - 1.5, cx + tw / 2, ty - 1.5, strokeColor=INK, strokeWidth=0.7))


def _draw_datastore(d: Drawing, x: float, y: float, w: float, h: float, code: str, label_lines: list[str]) -> None:
    d.add(Rect(x, y, w, h, fillColor=BOX_BG, strokeColor=BORDER, strokeWidth=0.9))
    split_x = x + 22
    d.add(Line(split_x, y, split_x, y + h, strokeColor=BORDER, strokeWidth=0.9))
    d.add(
        String(
            x + 11,
            y + h / 2 - 2.8,
            code,
            textAnchor="middle",
            fontName="Helvetica-Bold",
            fontSize=7.5,
            fillColor=INK,
        )
    )
    n = len(label_lines)
    gap = 9.0
    sy = y + h / 2 + ((n - 1) * gap) / 2 - 2.6
    for i, line in enumerate(label_lines):
        d.add(
            String(
                split_x + (w - 22) / 2,
                sy - i * gap,
                line,
                textAnchor="middle",
                fontName="Helvetica",
                fontSize=7.4,
                fillColor=INK,
            )
        )


def _draw_stick_figure(d: Drawing, cx: float, cy: float, label_lines: list[str]) -> None:
    d.add(Circle(cx, cy + 20, 7, fillColor=BOX_BG, strokeColor=INK, strokeWidth=1.0))
    d.add(Line(cx, cy + 13, cx, cy - 6, strokeColor=INK, strokeWidth=1.0))
    d.add(Line(cx - 12, cy + 6, cx + 12, cy + 6, strokeColor=INK, strokeWidth=1.0))
    d.add(Line(cx, cy - 6, cx - 10, cy - 22, strokeColor=INK, strokeWidth=1.0))
    d.add(Line(cx, cy - 6, cx + 10, cy - 22, strokeColor=INK, strokeWidth=1.0))
    for i, line in enumerate(label_lines):
        d.add(
            String(
                cx,
                cy - 33 - i * 9.5,
                line,
                textAnchor="middle",
                fontName="Helvetica",
                fontSize=7.6,
                fillColor=INK,
            )
        )


# ----------------------------------------------------------------------
# FIGURE 4.1: SYSTEM ARCHITECTURE
# ----------------------------------------------------------------------
def fig_4_1_system_architecture() -> Drawing:
    d = Drawing(450, 390)

    layers = [
        (308, 70, "Input Layer"),
        (206, 76, "Processing Layer"),
        (106, 70, "Storage Layer"),
        (8, 70, "Output Layer\n(Streamlit App)"),
    ]
    for ly, lh, title in layers:
        d.add(Rect(10, ly, 422, lh, fillColor=LAYER_BG, strokeColor=BORDER, strokeWidth=0.9))
        d.add(Line(36, ly, 36, ly + lh, strokeColor=BORDER, strokeWidth=0.9))
        parts = title.split("\n")
        from reportlab.graphics.shapes import Group

        g = Group()
        if len(parts) == 1:
            g.add(String(0, 0, parts[0], textAnchor="middle", fontName="Helvetica-Bold", fontSize=7.5, fillColor=INK))
        else:
            g.add(String(0, 4.5, parts[0], textAnchor="middle", fontName="Helvetica-Bold", fontSize=7.2, fillColor=INK))
            g.add(String(0, -4.5, parts[1], textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))
        g.translate(23, ly + lh / 2)
        g.rotate(90)
        d.add(g)

    # Input Layer boxes
    _draw_box(d, 52, 323, 136, 40, ["Groceries Transaction", "Dataset (CSV)"])
    _draw_box(d, 286, 323, 132, 40, ["Basket Items & Thresholds", "(Web Form)"])

    # Processing Layer boxes
    _draw_box(d, 48, 221, 72, 46, ["Data", "Cleaning"])
    _draw_box(d, 134, 221, 86, 46, ["One-Hot", "Transaction", "Encoding"])
    _draw_box(d, 234, 221, 90, 46, ["Frequent Itemset", "Mining (Apriori,", "FP-Growth, Eclat)"])
    _draw_box(d, 338, 221, 84, 46, ["Rule Generation", "& Algorithm", "Selection"])

    # Horizontal arrows in Processing Layer
    _draw_arrow(d, 120, 244, 134, 244, "right")
    _draw_arrow(d, 220, 244, 234, 244, "right")
    _draw_arrow(d, 324, 244, 338, 244, "right")

    # Storage Layer boxes
    _draw_box(d, 54, 121, 100, 40, ["Metrics & Benchmark", "(metrics.json)"])
    _draw_box(d, 184, 121, 92, 40, ["Charts", "(PNG)"])
    _draw_box(d, 304, 121, 114, 40, ["Rules Bundle", "(association_rules.pkl)"])

    # Output Layer boxes
    _draw_box(d, 54, 23, 106, 40, ["Rule Explorer &", "Performance"])
    _draw_box(d, 184, 23, 92, 40, ["Data Insights"])
    _draw_box(d, 304, 23, 114, 40, ["Cross-Sell", "Recommendations"])

    # Vertical / orthogonal connectors
    _draw_arrow(d, 84, 323, 84, 267, "down")
    # Encoding -> Charts
    d.add(Line(177, 221, 177, 192, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(177, 192, 230, 192, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 230, 192, 230, 161, "down")

    # Rule Generation -> Metrics, Charts, Rules Bundle
    d.add(Line(380, 221, 380, 192, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(104, 192, 380, 192, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 104, 192, 104, 161, "down")
    _draw_arrow(d, 361, 192, 361, 161, "down")

    # Storage -> Output
    _draw_arrow(d, 104, 121, 104, 63, "down")
    _draw_arrow(d, 230, 121, 230, 63, "down")
    d.add(Line(210, 121, 125, 63, strokeColor=INK, strokeWidth=0.9))
    d.add(_arrow_head(125, 63, "down"))
    _draw_arrow(d, 361, 121, 361, 63, "down")

    # Web form -> Cross-Sell Recommendations along right margin
    d.add(Line(418, 343, 442, 343, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(442, 343, 442, 43, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 442, 43, 418, 43, "left")

    return d


# ----------------------------------------------------------------------
# FIGURE 4.2: SYSTEM FLOWCHART
# ----------------------------------------------------------------------
def fig_4_2_system_flowchart() -> Drawing:
    d = Drawing(450, 435)

    # Left column (x center = 115)
    _draw_box(d, 68, 396, 94, 24, ["Start"], rx=11)
    _draw_box(d, 38, 344, 154, 26, ["Load groceries dataset"])
    _draw_box(d, 26, 288, 178, 30, ["Clean data (strip blanks,", "deduplicate basket items)"])
    _draw_box(d, 32, 236, 166, 26, ["Exploratory data analysis (charts)"])
    _draw_box(d, 32, 182, 166, 28, ["One-hot encode transactions", "(9,835 x 169 Boolean matrix)"])
    _draw_box(d, 28, 126, 174, 30, ["Mine frequent itemsets", "(Apriori, FP-Growth, Eclat)"])

    _draw_arrow(d, 115, 396, 115, 370, "down")
    _draw_arrow(d, 115, 344, 115, 318, "down")
    _draw_arrow(d, 115, 288, 115, 262, "down")
    _draw_arrow(d, 115, 236, 115, 210, "down")
    _draw_arrow(d, 115, 182, 115, 156, "down")

    # Right column (x center = 328)
    _draw_box(d, 246, 392, 164, 28, ["Benchmark runtime & verify", "identical frequent itemsets"])
    _draw_box(d, 246, 340, 164, 26, ["Select fastest algorithm (Eclat)"])
    _draw_box(d, 246, 288, 164, 26, ["Generate & save association rules"])
    _draw_box(d, 246, 232, 164, 30, ["Select customer basket items", "& thresholds in web app"])
    _draw_box(d, 246, 178, 164, 28, ["Match rules (supp >= 0.01,", "conf, lift thresholds)"])

    # Connector from left bottom to right top
    d.add(Line(202, 141, 224, 141, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(224, 141, 224, 406, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 224, 406, 246, 406, "right")

    _draw_arrow(d, 328, 392, 328, 366, "down")
    _draw_arrow(d, 328, 340, 328, 314, "down")
    _draw_arrow(d, 328, 288, 328, 262, "down")
    _draw_arrow(d, 328, 232, 328, 206, "down")

    # Decision Diamond
    _draw_diamond(d, 328, 126, 48, 28, ["Matching", "rules found ?"], font_size=7.4)
    _draw_arrow(d, 328, 178, 328, 154, "down")

    # Yes / No branches
    _draw_box(d, 204, 56, 108, 26, ["Display ranked", "recommendations"])
    _draw_box(d, 344, 56, 100, 26, ["Suggest relaxing", "filter thresholds"])

    d.add(Line(280, 126, 258, 126, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 258, 126, 258, 82, "down")
    d.add(String(268, 130, "Yes", fontName="Helvetica-Bold", fontSize=7.3, fillColor=INK))

    d.add(Line(376, 126, 394, 126, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 394, 126, 394, 82, "down")
    d.add(String(384, 130, "No", fontName="Helvetica-Bold", fontSize=7.3, fillColor=INK))

    # End
    _draw_box(d, 284, 10, 88, 24, ["End"], rx=11)
    d.add(Line(258, 56, 258, 22, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 258, 22, 284, 22, "right")
    d.add(Line(394, 56, 394, 22, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 394, 22, 372, 22, "left")

    return d


# ----------------------------------------------------------------------
# FIGURE 4.3: DFD LEVEL 1
# ----------------------------------------------------------------------
def fig_4_3_dfd_level1() -> Drawing:
    d = Drawing(450, 355)

    # Top row: Dataset Source -> D1
    _draw_box(d, 18, 298, 118, 40, ["Dataset Source", "(Groceries CSV)"])
    _draw_datastore(d, 198, 298, 112, 40, "D1", ["Transaction", "Dataset"])
    _draw_arrow(d, 136, 318, 198, 318, "right")
    d.add(String(167, 331, "raw basket", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))
    d.add(String(167, 323, "records", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    # Middle top: 1.0 Data Preparation -> 2.0 Frequent Itemset Mining -> 3.0 Rule Evaluation
    _draw_box(d, 198, 222, 112, 44, ["1.0", "Data Cleaning", "& Encoding"], rx=6, bold_first=True)
    _draw_box(d, 342, 222, 98, 44, ["2.0", "Frequent Itemset", "Mining"], rx=6, bold_first=True)
    _draw_box(d, 342, 142, 98, 44, ["3.0", "Rule Generation", "& Benchmarking"], rx=6, bold_first=True)

    _draw_arrow(d, 254, 298, 254, 266, "down")
    d.add(String(283, 280, "transactions", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    _draw_arrow(d, 310, 244, 342, 244, "right")
    d.add(String(326, 256, "encoded", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))
    d.add(String(326, 248, "matrix", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))

    _draw_arrow(d, 391, 222, 391, 186, "down")
    d.add(String(418, 202, "itemsets", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    # Data stores D3 & D2
    _draw_datastore(d, 18, 102, 104, 36, "D3", ["Metrics and", "Charts"])
    _draw_datastore(d, 198, 102, 112, 36, "D2", ["Association", "Rules Bundle"])

    # 3.0 -> D3
    d.add(Line(342, 174, 70, 174, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 70, 174, 70, 138, "down")
    d.add(String(164, 179, "benchmark scores, PNG charts", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    # 3.0 -> D2
    d.add(Line(342, 152, 254, 152, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 254, 152, 254, 138, "down")
    d.add(String(298, 157, "rules bundle", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    # Bottom row: 5.0 Result Display <- 4.0 Product Recommendation <- User
    _draw_box(d, 18, 32, 104, 42, ["5.0", "Result &", "Insight Display"], rx=6, bold_first=True)
    _draw_box(d, 198, 32, 112, 42, ["4.0", "Product", "Recommendation"], rx=6, bold_first=True)
    _draw_box(d, 356, 32, 84, 42, ["User", "(Store Manager)"])

    _draw_arrow(d, 70, 102, 70, 74, "down")
    d.add(String(102, 86, "metrics, charts", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    _draw_arrow(d, 254, 102, 254, 74, "down")
    d.add(String(278, 86, "rules", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    _draw_arrow(d, 356, 53, 310, 53, "left")
    d.add(String(333, 66, "basket", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))
    d.add(String(333, 58, "items", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))

    _draw_arrow(d, 198, 53, 122, 53, "left")
    d.add(String(160, 66, "ranked", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))
    d.add(String(160, 58, "items", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))

    # 5.0 -> User along bottom
    d.add(Line(70, 32, 70, 12, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(70, 12, 398, 12, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 398, 12, 398, 32, "up")
    d.add(String(234, 16, "cross-sell recommendations, charts", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    return d


# ----------------------------------------------------------------------
# FIGURE 4.4: DFD LEVEL 2
# ----------------------------------------------------------------------
def fig_4_4_dfd_level2() -> Drawing:
    d = Drawing(450, 385)

    _draw_datastore(d, 166, 338, 118, 38, "D1", ["Transaction", "Dataset"])
    _draw_box(d, 166, 266, 118, 42, ["2.1", "One-Hot Encode", "Transactions"], rx=6, bold_first=True)
    _draw_arrow(d, 225, 338, 225, 308, "down")
    d.add(String(258, 320, "cleaned baskets", textAnchor="middle", fontName="Helvetica", fontSize=7.0, fillColor=INK))

    # Three mining sub-processes
    _draw_box(d, 22, 186, 108, 42, ["2.2", "Apriori", "(Breadth-First)"], rx=6, bold_first=True)
    _draw_box(d, 171, 186, 108, 42, ["2.3", "FP-Growth", "(FP-Tree)"], rx=6, bold_first=True)
    _draw_box(d, 320, 186, 108, 42, ["2.4", "Eclat", "(Vertical TID-Set)"], rx=6, bold_first=True)

    # Split from 2.1 to 2.2, 2.3, 2.4
    d.add(Line(225, 266, 225, 248, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(76, 248, 374, 248, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 76, 248, 76, 228, "down")
    _draw_arrow(d, 225, 248, 225, 228, "down")
    _draw_arrow(d, 374, 248, 374, 228, "down")
    d.add(String(150, 253, "Boolean matrix", textAnchor="middle", fontName="Helvetica", fontSize=6.9, fillColor=INK))
    d.add(String(305, 253, "TID-lists", textAnchor="middle", fontName="Helvetica", fontSize=6.9, fillColor=INK))

    # 2.5 Benchmark & Verify
    _draw_box(d, 148, 112, 154, 42, ["2.5", "Verify Itemsets & Benchmark", "Execution Time (0.5%-3.0%)"], rx=6, bold_first=True)
    d.add(Line(76, 186, 76, 166, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(225, 186, 225, 154, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(374, 186, 374, 166, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(76, 166, 374, 166, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 225, 166, 225, 154, "down")
    d.add(String(148, 171, "frequent itemsets & timings", textAnchor="middle", fontName="Helvetica", fontSize=6.9, fillColor=INK))

    # 2.6 Generate & Filter Rules
    _draw_box(d, 148, 42, 154, 42, ["2.6", "Generate Rules & Filter", "(Support, Confidence, Lift)"], rx=6, bold_first=True)
    _draw_arrow(d, 225, 112, 225, 84, "down")
    d.add(String(268, 95, "selected itemsets", textAnchor="middle", fontName="Helvetica", fontSize=6.9, fillColor=INK))

    # Output data stores D3 and D2
    _draw_datastore(d, 12, 42, 102, 40, "D3", ["Metrics and", "Charts"])
    _draw_datastore(d, 336, 42, 102, 40, "D2", ["Rules", "Bundle"])

    d.add(Line(148, 132, 63, 132, strokeColor=INK, strokeWidth=0.9))
    _draw_arrow(d, 63, 132, 63, 82, "down")
    _draw_arrow(d, 148, 63, 114, 63, "left")
    _draw_arrow(d, 302, 63, 336, 63, "right")
    d.add(String(319, 70, "rules", textAnchor="middle", fontName="Helvetica", fontSize=6.9, fillColor=INK))

    return d


# ----------------------------------------------------------------------
# FIGURE 4.5: USE CASE DIAGRAM
# ----------------------------------------------------------------------
def fig_4_5_use_case() -> Drawing:
    d = Drawing(450, 310)

    # System boundary
    d.add(Rect(108, 12, 234, 286, fillColor=BOX_BG, strokeColor=BORDER, strokeWidth=1.0))
    d.add(
        String(
            225,
            283,
            "Market Basket Analysis System",
            textAnchor="middle",
            fontName="Helvetica-Bold",
            fontSize=8.5,
            fillColor=INK,
        )
    )

    # Left actor: User
    _draw_stick_figure(d, 46, 168, ["User", "(Store Manager)"])
    # Right actor: Developer / Analyst
    _draw_stick_figure(d, 404, 168, ["Developer /", "Analyst"])

    # Use cases
    uc_left = [
        (178, 250, ["Select Basket Items"]),
        (178, 192, ["Get Cross-Sell", "Recommendations"]),
        (178, 136, ["View Top Rules", "& Lift"]),
        (178, 82, ["View Data Insights"]),
        (178, 34, ["View Algorithm", "Performance"]),
    ]
    for cx, cy, lines in uc_left:
        _draw_oval(d, cx, cy, 56, 20, lines, font_size=7.1)
        d.add(Line(58, 168, cx - 56, cy, strokeColor=INK, strokeWidth=0.85))

    # Dashed <<include>> from Get Cross-Sell Recommendations to Select Basket Items
    d.add(Line(178, 212, 178, 230, strokeColor=INK, strokeWidth=0.85, strokeDashArray=[3, 2]))
    d.add(_arrow_head(178, 230, "up", size=4.2))
    d.add(String(206, 219, "<<include>>", textAnchor="middle", fontName="Helvetica", fontSize=6.6, fillColor=INK))

    uc_right = [
        (286, 224, ["Load & Clean", "Dataset"]),
        (286, 156, ["Mine & Benchmark", "Algorithms"]),
        (286, 88, ["Generate & Save", "Rules"]),
    ]
    for cx, cy, lines in uc_right:
        _draw_oval(d, cx, cy, 48, 20, lines, font_size=7.1)
        d.add(Line(392, 168, cx + 48, cy, strokeColor=INK, strokeWidth=0.85))

    return d


# ----------------------------------------------------------------------
# FIGURE 4.6: ER DIAGRAM (CHEN NOTATION)
# ----------------------------------------------------------------------
def fig_4_6_er_chen() -> Drawing:
    d = Drawing(450, 395)

    # Entities
    _draw_box(d, 185, 222, 80, 28, ["TRANSACTION"], bold_first=True)
    _draw_box(d, 185, 316, 80, 28, ["ITEM"], bold_first=True)
    _draw_box(d, 74, 118, 98, 28, ["ASSOCIATION_RULE"], bold_first=True)
    _draw_box(d, 284, 118, 84, 28, ["ALGORITHM"], bold_first=True)

    # Relationships (diamonds)
    _draw_diamond(d, 225, 282, 34, 18, ["contains"])
    _draw_diamond(d, 225, 132, 36, 18, ["generates"])
    _draw_diamond(d, 123, 212, 36, 18, ["matches"])

    # Connections between entities and relationships
    d.add(Line(225, 316, 225, 300, strokeColor=INK, strokeWidth=0.9))
    d.add(String(233, 306, "N", fontName="Helvetica-Bold", fontSize=7.5, fillColor=INK))
    d.add(Line(225, 264, 225, 250, strokeColor=INK, strokeWidth=0.9))
    d.add(String(233, 254, "M", fontName="Helvetica-Bold", fontSize=7.5, fillColor=INK))

    d.add(Line(284, 132, 261, 132, strokeColor=INK, strokeWidth=0.9))
    d.add(String(274, 137, "1", fontName="Helvetica-Bold", fontSize=7.5, fillColor=INK))
    d.add(Line(189, 132, 172, 132, strokeColor=INK, strokeWidth=0.9))
    d.add(String(180, 137, "N", fontName="Helvetica-Bold", fontSize=7.5, fillColor=INK))

    d.add(Line(185, 236, 123, 236, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(123, 236, 123, 230, strokeColor=INK, strokeWidth=0.9))
    d.add(String(173, 240, "M", fontName="Helvetica-Bold", fontSize=7.5, fillColor=INK))
    d.add(Line(123, 194, 123, 146, strokeColor=INK, strokeWidth=0.9))
    d.add(String(130, 166, "N", fontName="Helvetica-Bold", fontSize=7.5, fillColor=INK))

    # Attributes for ITEM
    item_attrs = [
        (78, 368, ["itemID"], True),
        (170, 374, ["itemName"], False),
        (280, 374, ["purchaseCount"], False),
        (372, 368, ["supportPct"], False),
    ]
    for ax, ay, lbl, pk in item_attrs:
        d.add(Line(ax, ay, 225, 344, strokeColor=INK, strokeWidth=0.75))
        _draw_oval(d, ax, ay, 42, 14, lbl, font_size=7.2, underline_first=pk)

    # Attributes for TRANSACTION
    txn_attrs = [
        (356, 252, ["transactionID"], True),
        (356, 214, ["itemCount"], False),
    ]
    for ax, ay, lbl, pk in txn_attrs:
        d.add(Line(265, 236, ax - 42, ay, strokeColor=INK, strokeWidth=0.75))
        _draw_oval(d, ax, ay, 44, 14, lbl, font_size=7.2, underline_first=pk)

    # Attributes for ASSOCIATION_RULE
    rule_attrs = [
        (46, 52, ["ruleID"], True),
        (123, 30, ["support"], False),
        (202, 52, ["confidence"], False),
        (42, 92, ["lift"], False),
    ]
    for ax, ay, lbl, pk in rule_attrs:
        d.add(Line(123, 118, ax, ay, strokeColor=INK, strokeWidth=0.75))
        _draw_oval(d, ax, ay, 36, 13, lbl, font_size=7.0, underline_first=pk)

    # Attributes for ALGORITHM
    algo_attrs = [
        (326, 46, ["algoName"], True),
        (404, 82, ["execTimeMs"], False),
        (404, 158, ["itemsetsCount"], False),
    ]
    for ax, ay, lbl, pk in algo_attrs:
        d.add(Line(326, 118, ax, ay, strokeColor=INK, strokeWidth=0.75))
        _draw_oval(d, ax, ay, 39, 13, lbl, font_size=7.0, underline_first=pk)

    return d


# ----------------------------------------------------------------------
# FIGURE 4.7: ER DIAGRAM - TABLE VIEW
# ----------------------------------------------------------------------
def _draw_schema_table(d: Drawing, x: float, y: float, w: float, title: str, rows: list[tuple[str, str, str]]) -> tuple[float, float]:
    row_h = 15.5
    header_h = 19.0
    total_h = header_h + len(rows) * row_h
    d.add(Rect(x, y, w, total_h, fillColor=BOX_BG, strokeColor=BORDER, strokeWidth=0.95))
    d.add(Rect(x, y + total_h - header_h, w, header_h, fillColor=LAYER_BG, strokeColor=BORDER, strokeWidth=0.95))
    d.add(
        String(
            x + w / 2,
            y + total_h - header_h + 6,
            title,
            textAnchor="middle",
            fontName="Helvetica-Bold",
            fontSize=8.0,
            fillColor=INK,
        )
    )
    col1_x = x + 28
    col2_x = x + w - 34
    d.add(Line(col1_x, y, col1_x, y + total_h - header_h, strokeColor=BORDER, strokeWidth=0.7))
    d.add(Line(col2_x, y, col2_x, y + total_h - header_h, strokeColor=BORDER, strokeWidth=0.7))
    for i, (key_tag, col_name, dtype) in enumerate(rows):
        ry = y + total_h - header_h - (i + 1) * row_h
        if i < len(rows) - 1:
            d.add(Line(x, ry, x + w, ry, strokeColor=colors.HexColor("#cbd5e1"), strokeWidth=0.6))
        d.add(String(x + 14, ry + 4.5, key_tag, textAnchor="middle", fontName="Helvetica-Bold", fontSize=6.8, fillColor=INK))
        d.add(String(col1_x + 4, ry + 4.5, col_name, textAnchor="start", fontName="Helvetica", fontSize=7.0, fillColor=INK))
        d.add(String(col2_x + 4, ry + 4.5, dtype, textAnchor="start", fontName="Helvetica", fontSize=6.9, fillColor=INK))
    return (x, y + total_h)


def _draw_crows_foot(d: Drawing, x: float, y: float, direction: str) -> None:
    if direction == "right":
        d.add(Line(x, y, x - 9, y - 5, strokeColor=INK, strokeWidth=0.9))
        d.add(Line(x, y, x - 9, y + 5, strokeColor=INK, strokeWidth=0.9))
    elif direction == "left":
        d.add(Line(x, y, x + 9, y - 5, strokeColor=INK, strokeWidth=0.9))
        d.add(Line(x, y, x + 9, y + 5, strokeColor=INK, strokeWidth=0.9))
    elif direction == "down":
        d.add(Line(x, y, x - 5, y + 9, strokeColor=INK, strokeWidth=0.9))
        d.add(Line(x, y, x + 5, y + 9, strokeColor=INK, strokeWidth=0.9))


def fig_4_7_er_table() -> Drawing:
    d = Drawing(450, 340)

    # Top left: TRANSACTION
    _draw_schema_table(
        d,
        10,
        252,
        128,
        "TRANSACTION",
        [
            ("PK", "transactionID", "int"),
            ("", "itemCount", "int"),
            ("", "isMultiItem", "bool"),
        ],
    )

    # Top center: BASKET_ITEM
    _draw_schema_table(
        d,
        162,
        244,
        134,
        "BASKET_ITEM",
        [
            ("PK,FK", "transactionID", "int"),
            ("PK,FK", "itemID", "int"),
            ("", "quantity", "int"),
        ],
    )

    # Top right: ITEM
    _draw_schema_table(
        d,
        320,
        236,
        120,
        "ITEM",
        [
            ("PK", "itemID", "int"),
            ("", "itemName", "text"),
            ("", "count", "int"),
            ("", "support", "float"),
        ],
    )

    # Bottom left: ALGORITHM
    _draw_schema_table(
        d,
        10,
        44,
        152,
        "ALGORITHM_BENCHMARK",
        [
            ("PK", "benchID", "int"),
            ("", "algoName", "text"),
            ("", "minSupport", "float"),
            ("", "itemsetsCount", "int"),
            ("", "execTimeMs", "float"),
        ],
    )

    # Bottom right: ASSOCIATION_RULE
    _draw_schema_table(
        d,
        228,
        16,
        204,
        "ASSOCIATION_RULE",
        [
            ("PK", "ruleID", "int"),
            ("FK", "benchID", "int"),
            ("FK", "consequentItemID", "int"),
            ("", "antecedents", "text"),
            ("", "consequents", "text"),
            ("", "support", "float"),
            ("", "confidence", "float"),
            ("", "lift", "float"),
        ],
    )

    # Relationship lines: TRANSACTION (1) --< BASKET_ITEM (N)
    d.add(Line(138, 286, 162, 286, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(142, 281, 142, 291, strokeColor=INK, strokeWidth=0.9))
    _draw_crows_foot(d, 162, 286, "right")
    d.add(String(150, 294, "1:N", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))

    # ITEM (1) --< BASKET_ITEM (N)
    d.add(Line(320, 286, 296, 286, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(316, 281, 316, 291, strokeColor=INK, strokeWidth=0.9))
    _draw_crows_foot(d, 296, 286, "left")
    d.add(String(308, 294, "1:N", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))

    # ALGORITHM_BENCHMARK (1) --< ASSOCIATION_RULE (N)
    d.add(Line(162, 92, 228, 92, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(167, 87, 167, 97, strokeColor=INK, strokeWidth=0.9))
    _draw_crows_foot(d, 228, 92, "right")
    d.add(String(195, 98, "generates (1:N)", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))

    # ITEM (1) --< ASSOCIATION_RULE (N)
    d.add(Line(388, 236, 388, 160, strokeColor=INK, strokeWidth=0.9))
    d.add(Line(383, 231, 393, 231, strokeColor=INK, strokeWidth=0.9))
    _draw_crows_foot(d, 388, 160, "down")
    d.add(String(416, 198, "recommends", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))
    d.add(String(416, 189, "(1:N)", textAnchor="middle", fontName="Helvetica", fontSize=6.8, fillColor=INK))

    return d
