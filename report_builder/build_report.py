"""
report_builder/build_report.py - Generates the complete academic PDF report
`Market_Basket_Analysis_Report.pdf` matching the layout, structure, typography,
diagrams, tables, charts, and citations of the reference report.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Dict, List, Tuple

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagrams import (
    fig_4_1_system_architecture,
    fig_4_2_system_flowchart,
    fig_4_3_dfd_level1,
    fig_4_4_dfd_level2,
    fig_4_5_use_case,
    fig_4_6_er_chen,
    fig_4_7_er_table,
)

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARTS_DIR = os.path.join(ROOT_DIR, "charts")
METRICS_PATH = os.path.join(ROOT_DIR, "artifacts", "metrics.json")
OUTPUT_PDF = os.path.join(ROOT_DIR, "Market_Basket_Analysis_Report.pdf")


class NumberedReportDoc(BaseDocTemplate):
    """Two-pass capable document tracking chapter page ranges and unnumbered front matter."""

    def __init__(self, filename: str, **kwargs):
        super().__init__(filename, **kwargs)
        self.chapter_starts: Dict[str, int] = {}
        self.chapter_ends: Dict[str, int] = {}
        self.numbered_start_pdf_page: int | None = None

    def handle_flowable(self, flowables):
        super().handle_flowable(flowables)

    def afterFlowable(self, flowable):
        if hasattr(flowable, "_chapter_key"):
            key = flowable._chapter_key
            if self.numbered_start_pdf_page is None:
                self.numbered_start_pdf_page = self.page
            rel_page = self.page - self.numbered_start_pdf_page + 1
            if key not in self.chapter_starts:
                self.chapter_starts[key] = rel_page
            self.chapter_ends[key] = rel_page
        elif hasattr(flowable, "_track_chapter"):
            key = flowable._track_chapter
            if self.numbered_start_pdf_page is not None:
                rel_page = self.page - self.numbered_start_pdf_page + 1
                self.chapter_ends[key] = rel_page


def _draw_page_number(canvas, doc):
    """Draw page number at top-right only once numbered chapters begin."""
    if doc.numbered_start_pdf_page is not None and doc.page >= doc.numbered_start_pdf_page:
        rel_page = doc.page - doc.numbered_start_pdf_page + 1
        canvas.saveState()
        canvas.setFont("Times-Roman", 10.5)
        canvas.drawRightString(A4[0] - 72, A4[1] - 46, str(rel_page))
        canvas.restoreState()


def build_styles() -> Dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "ChapterTitle": ParagraphStyle(
            "ChapterTitle",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=14,
            leading=18,
            alignment=TA_CENTER,
            spaceAfter=14,
            textColor=colors.black,
        ),
        "Heading2": ParagraphStyle(
            "Heading2",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=11.5,
            leading=15,
            alignment=TA_LEFT,
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=True,
            textColor=colors.black,
        ),
        "Heading3": ParagraphStyle(
            "Heading3",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=10.8,
            leading=14.5,
            alignment=TA_LEFT,
            spaceBefore=7,
            spaceAfter=3,
            keepWithNext=True,
            textColor=colors.black,
        ),
        "Body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10.8,
            leading=15.2,
            alignment=TA_JUSTIFY,
            spaceAfter=7,
            textColor=colors.black,
        ),
        "BulletItem": ParagraphStyle(
            "BulletItem",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10.8,
            leading=15.0,
            alignment=TA_JUSTIFY,
            leftIndent=22,
            firstLineIndent=-12,
            spaceAfter=4,
            textColor=colors.black,
        ),
        "NumberedObj": ParagraphStyle(
            "NumberedObj",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=10.8,
            leading=15.0,
            alignment=TA_LEFT,
            leftIndent=18,
            firstLineIndent=-14,
            spaceBefore=5,
            spaceAfter=3,
            keepWithNext=True,
            textColor=colors.black,
        ),
        "ObjBody": ParagraphStyle(
            "ObjBody",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10.8,
            leading=15.0,
            alignment=TA_JUSTIFY,
            leftIndent=18,
            spaceAfter=5,
            textColor=colors.black,
        ),
        "Caption": ParagraphStyle(
            "Caption",
            parent=base["Normal"],
            fontName="Times-Italic",
            fontSize=9.6,
            leading=12.5,
            alignment=TA_CENTER,
            spaceBefore=4,
            spaceAfter=10,
            textColor=colors.black,
        ),
        "TableHeader": ParagraphStyle(
            "TableHeader",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=9.6,
            leading=12.2,
            alignment=TA_LEFT,
            textColor=colors.black,
        ),
        "TableHeaderCenter": ParagraphStyle(
            "TableHeaderCenter",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=9.6,
            leading=12.2,
            alignment=TA_CENTER,
            textColor=colors.black,
        ),
        "TableCell": ParagraphStyle(
            "TableCell",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=9.5,
            leading=12.2,
            alignment=TA_LEFT,
            textColor=colors.black,
        ),
        "TableCellCenter": ParagraphStyle(
            "TableCellCenter",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=9.5,
            leading=12.2,
            alignment=TA_CENTER,
            textColor=colors.black,
        ),
        "CodeBlock": ParagraphStyle(
            "CodeBlock",
            parent=base["Normal"],
            fontName="Courier",
            fontSize=8.3,
            leading=11.0,
            alignment=TA_LEFT,
            textColor=colors.black,
        ),
        "RefCat": ParagraphStyle(
            "RefCat",
            parent=base["Normal"],
            fontName="Times-Bold",
            fontSize=10.5,
            leading=14,
            alignment=TA_LEFT,
            spaceBefore=8,
            spaceAfter=4,
            keepWithNext=True,
            textColor=colors.black,
        ),
        "RefItem": ParagraphStyle(
            "RefItem",
            parent=base["Normal"],
            fontName="Times-Roman",
            fontSize=10.2,
            leading=14.2,
            alignment=TA_JUSTIFY,
            leftIndent=24,
            firstLineIndent=-24,
            spaceAfter=5,
            textColor=colors.black,
        ),
    }


def _scaled_image(path: str, max_w: float, max_h: float | None = None, border: bool = False) -> Table | Image:
    with PILImage.open(path) as im:
        w, h = im.size
    ratio = h / float(w)
    target_w = max_w
    target_h = target_w * ratio
    if max_h is not None and target_h > max_h:
        target_h = max_h
        target_w = target_h / ratio
    img = Image(path, width=target_w, height=target_h)
    img.hAlign = "CENTER"
    if border:
        t = Table([[img]], colWidths=[target_w + 4])
        t.setStyle(
            TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#94a3b8")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 2),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ]
            )
        )
        t.hAlign = "CENTER"
        return t
    return img


def _styled_table(
    rows: List[List[Paragraph]],
    col_widths: List[float],
    caption: str,
    styles: Dict[str, ParagraphStyle],
    header_bg: str = "#e6e8eb",
) -> KeepTogether:
    t = Table(rows, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.75, colors.black),
                ("BOX", (0, 0), (-1, -1), 0.9, colors.black),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    t.hAlign = "CENTER"
    return KeepTogether([t, Paragraph(caption, styles["Caption"])])


def _chapter_title(text: str, key: str, styles: Dict[str, ParagraphStyle]) -> Paragraph:
    p = Paragraph(text, styles["ChapterTitle"])
    p._chapter_key = key
    return p


def _mark_chapter(flowable, key: str):
    flowable._track_chapter = key
    return flowable


def _bullet(text: str, styles: Dict[str, ParagraphStyle]) -> Paragraph:
    return Paragraph(f"&#8226;&nbsp;&nbsp;{text}", styles["BulletItem"])


def _check_item(text: str, styles: Dict[str, ParagraphStyle]) -> Paragraph:
    return Paragraph(
        f'<font name="ZapfDingbats">&#52;</font>&nbsp;&nbsp;{text}',
        styles["BulletItem"],
    )


def build_story(
    metrics: dict,
    styles: Dict[str, ParagraphStyle],
    index_ranges: Dict[str, str],
) -> List[object]:
    story: List[object] = []
    ds = metrics["dataset_summary"]
    pm = metrics["primary_mining_summary"]
    bench = metrics["algorithm_benchmark"]
    top_items = metrics["eda_summary"]["top_10_items"]
    top_pairs = metrics["eda_summary"]["top_10_pairs"]
    sens = metrics["eda_summary"]["sensitivity"]
    top_rules = metrics["top_20_rules"]

    usable_w = A4[0] - 144  # 451.28 pt

    def add_p(key: str, text: str, style_name: str = "Body"):
        p = Paragraph(text, styles[style_name])
        if key:
            _mark_chapter(p, key)
        story.append(p)

    # ==================================================================
    # UNNUMBERED FRONT MATTER: ACKNOWLEDGEMENT
    # ==================================================================
    story.append(Spacer(1, 14))
    story.append(Paragraph("ACKNOWLEDGEMENT", styles["ChapterTitle"]))
    story.append(
        Paragraph(
            "I sincerely express my gratitude to everyone who supported and guided me throughout the "
            "completion of this research project. First and foremost, I extend my heartfelt thanks to my "
            "project guide, <b>Ms. Samreen Jahan</b>, for her valuable guidance, constant encouragement, "
            "and constructive feedback, which greatly helped me understand the complexities of the topic "
            "and enhance the overall quality of this work. I also wish to thank <b>Anil Wagh Sir</b>, "
            "the Head of the MCA Department, and the esteemed Director, <b>Dr. Ejaz Qureshi Sir</b>, "
            "along with all faculty members of the <b>Rajarshi Shahu Institute of Management</b> for "
            "creating an inspiring academic environment and for providing the foundational knowledge "
            "that contributed significantly to my research. I am grateful to the college administration "
            "for offering the necessary facilities, resources, and infrastructure, including access to "
            "the library, laboratories, and digital tools, all of which played an essential role in the "
            "smooth progress of this project. I sincerely appreciate the open-source community and the "
            "authors of the public Groceries point-of-sale transaction dataset, whose freely available "
            "tools and data made the practical work of this study possible. My heartfelt thanks go to my "
            "friends and classmates for their encouragement, helpful discussions, and continuous moral "
            "support, which kept me motivated throughout this journey. Finally, I express my deep "
            "gratitude to my family for their unconditional love, patience, and unwavering support; "
            "their belief in me has been my greatest source of strength and inspiration. With deep "
            "respect and appreciation, I thank everyone who directly or indirectly contributed to the "
            "successful completion of this research project.",
            styles["Body"],
        )
    )
    story.append(PageBreak())

    # ==================================================================
    # UNNUMBERED FRONT MATTER: ABSTRACT
    # ==================================================================
    story.append(Spacer(1, 14))
    story.append(Paragraph("ABSTRACT", styles["ChapterTitle"]))
    story.append(
        Paragraph(
            "This research project presents a study on the concept, design, and implementation of a "
            "Market Basket Analysis System using Association Rule Mining. In today's highly competitive "
            "retail and e-commerce environment, supermarkets and online stores generate thousands of "
            "daily point-of-sale receipts, yet raw billing logs alone do not reveal which products "
            "customers tend to purchase together. Understanding co-purchasing behaviour enables "
            "retailers to design effective product bundles, optimise shelf placement, and deliver "
            "relevant cross-sell recommendations. The aim of this research is to explore how "
            "association rule mining can provide a transparent, data-driven solution to uncover "
            "meaningful buying patterns directly from historical transaction baskets.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            f"The study investigates the complete workflow required to build such a system, including "
            f"transaction data loading, data cleaning, exploratory basket analysis, one-hot Boolean "
            f"encoding, frequent itemset mining, rule generation, and comparative algorithm evaluation. "
            f"The publicly available Groceries point-of-sale dataset, containing {ds['total_transactions']:,} "
            f"customer transactions across {ds['unique_items']} distinct grocery items and "
            f"{ds['total_item_occurrences']:,} total item purchases, was analysed. A literature review "
            f"was conducted to study classical itemset mining algorithms, interestingness measures such "
            f"as support, confidence, and lift, and practical challenges such as sparse transaction "
            f"matrices and threshold selection.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            f"Methodologically, three classical association rule mining algorithms&#8212;Apriori, "
            f"FP-Growth, and Eclat&#8212;were implemented and benchmarked across five minimum support "
            f"thresholds ranging from 0.5% to 3.0%. All three algorithms discovered the exact same "
            f"{pm['frequent_itemsets_total']} frequent itemsets and {pm['rules_generated']} strong "
            f"association rules at a minimum support of 1.0% and minimum confidence of 25.0%, confirming "
            f"complete mathematical consistency. However, Eclat achieved the fastest execution time "
            f"({bench[1]['eclat_ms']:.2f} ms at 1.0% support and {bench[0]['eclat_ms']:.2f} ms at 0.5% "
            f"support) due to its vertical transaction-identifier intersection on sparse baskets "
            f"({ds['matrix_density_pct']}% matrix density), and was selected for the system. Strong "
            f"associations were observed between produce and dairy items, led by "
            f"<i>&#123;citrus fruit, other vegetables&#125; &#8594; &#123;root vegetables&#125;</i> "
            f"(lift {top_rules[0]['lift']:.2f}, confidence {top_rules[0]['confidence']*100:.1f}%) and "
            f"<i>&#123;beef&#125; &#8594; &#123;root vegetables&#125;</i> (lift {top_rules[2]['lift']:.2f}). "
            f"An interactive web application was also built using Streamlit, enabling a store manager "
            f"to select basket items and immediately obtain ranked cross-sell recommendations.",
            styles["Body"],
        )
    )
    story.append(
        Paragraph(
            "In conclusion, the research establishes that association rule mining is a practical and "
            "interpretable tool for retail merchandising and cross-selling. Unlike black-box "
            "recommender models, every rule produced by the system can be explained directly in terms "
            "of observed co-occurrence support, conditional confidence, and lift over random chance. "
            "The study also identifies pathways for future work, including temporal seasonal mining, "
            "profit-weighted utility rule mining, sequential pattern analysis, database integration, "
            "and automated point-of-sale checkout integration.",
            styles["Body"],
        )
    )
    story.append(PageBreak())

    # ==================================================================
    # UNNUMBERED FRONT MATTER: INDEX
    # ==================================================================
    story.append(Spacer(1, 14))
    story.append(Paragraph("INDEX", styles["ChapterTitle"]))
    story.append(Spacer(1, 8))
    idx_rows = [
        [
            Paragraph("Sr.No", styles["TableHeaderCenter"]),
            Paragraph("TITLE", styles["TableHeaderCenter"]),
            Paragraph("PAGE NUMBER", styles["TableHeaderCenter"]),
        ],
        [
            Paragraph("1", styles["TableCellCenter"]),
            Paragraph("Introduction &amp; Objectives", styles["TableCell"]),
            Paragraph(index_ranges.get("ch1", "1-3"), styles["TableCellCenter"]),
        ],
        [
            Paragraph("2", styles["TableCellCenter"]),
            Paragraph("Literature Review", styles["TableCell"]),
            Paragraph(index_ranges.get("ch2", "4-5"), styles["TableCellCenter"]),
        ],
        [
            Paragraph("3", styles["TableCellCenter"]),
            Paragraph("Research Methodology", styles["TableCell"]),
            Paragraph(index_ranges.get("ch3", "6-10"), styles["TableCellCenter"]),
        ],
        [
            Paragraph("4", styles["TableCellCenter"]),
            Paragraph("System Design / Experimental Setup", styles["TableCell"]),
            Paragraph(index_ranges.get("ch4", "11-22"), styles["TableCellCenter"]),
        ],
        [
            Paragraph("5", styles["TableCellCenter"]),
            Paragraph("Results &amp; Discussion", styles["TableCell"]),
            Paragraph(index_ranges.get("ch5", "23-31"), styles["TableCellCenter"]),
        ],
        [
            Paragraph("6", styles["TableCellCenter"]),
            Paragraph("Conclusion &amp; Future Scope", styles["TableCell"]),
            Paragraph(index_ranges.get("ch6", "32-33"), styles["TableCellCenter"]),
        ],
        [
            Paragraph("7", styles["TableCellCenter"]),
            Paragraph("References", styles["TableCell"]),
            Paragraph(index_ranges.get("ch7", "34-35"), styles["TableCellCenter"]),
        ],
    ]
    idx_table = Table(idx_rows, colWidths=[65, 270, 115])
    idx_table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.85, colors.black),
                ("BOX", (0, 0), (-1, -1), 1.0, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    idx_table.hAlign = "CENTER"
    story.append(idx_table)
    story.append(PageBreak())

    # ==================================================================
    # CHAPTER 1: INTRODUCTION & OBJECTIVES
    # ==================================================================
    story.append(_chapter_title("INTRODUCTION &amp; OBJECTIVES", "ch1", styles))
    add_p(
        "ch1",
        "Modern retail stores, supermarkets, and e-commerce platforms record vast volumes of "
        "customer checkout data every day. Each receipt represents a snapshot of real consumer "
        "preferences, capturing the exact combination of products that a shopper selected during a "
        "single visit. When analysed systematically, these historical baskets reveal valuable "
        "relationships among products that would otherwise remain hidden inside raw transaction logs. "
        "<b>Market Basket Analysis (MBA)</b> is the data mining discipline concerned with discovering "
        "such co-occurring product groups and turning them into actionable merchandising decisions.",
    )
    add_p(
        "ch1",
        "Increasing average basket value without raising customer acquisition spending is a central "
        "goal in retail management. A well-known example in retail analytics is cross-selling: if "
        "customers who purchase a staple or specialty ingredient reliably purchase a complementary "
        "product in the same trip, placing those items strategically or promoting them together can "
        "lift both unit sales and customer convenience. Earlier studies in retail data mining showed "
        "that affinity-based shelf allocation, targeted promotional bundles, and point-of-sale "
        "recommendations consistently outperform intuition-driven store layouts (Agrawal, "
        "Imieli&#324;ski, &amp; Swami, 1993; Berry &amp; Linoff, 2004).",
    )
    add_p(
        "ch1",
        "Traditionally, store managers relied on experience, supplier suggestions, or simple "
        "single-item sales rankings to plan store aisles and discounts. While high-volume items "
        "such as milk or bread are easy to spot from daily revenue totals, pairwise and "
        "multi-item synergies&#8212;especially among medium-frequency products&#8212;are far harder "
        "to detect manually across hundreds of stock-keeping units (SKUs). Furthermore, raw "
        "co-occurrence counts alone can be misleading: two popular staples may appear together "
        "frequently simply because both are bought by almost everyone, rather than because buying "
        "one truly increases the likelihood of buying the other.",
    )
    add_p(
        "ch1",
        "<b>Association Rule Mining (ARM)</b> provides a formal mathematical framework to overcome "
        "these limitations. Given a transactional database, ARM algorithms first identify "
        "<b>frequent itemsets</b> whose occurrence meets a user-defined minimum support threshold, "
        "and then derive conditional rules of the form <i>X &#8594; Y</i> evaluated by "
        "<b>support</b>, <b>confidence</b>, and <b>lift</b>. Classical algorithms such as Apriori "
        "(Agrawal &amp; Srikant, 1994), FP-Growth (Han, Pei, &amp; Yin, 2000), and Eclat (Zaki, "
        "2000) allow analysts to mine thousands of baskets reproducibly in milliseconds.",
    )
    add_p(
        "ch1",
        f"The dataset analysed in this project&#8212;the public Groceries point-of-sale dataset "
        f"(Hahsler, Hornik, &amp; Reutterer, 2006) containing {ds['total_transactions']:,} real "
        f"supermarket transactions across {ds['unique_items']} unique items&#8212;demonstrates both "
        f"the opportunity and the analytical challenge. While whole milk appears in "
        f"{top_items[0]['support_pct']:.2f}% of all baskets, strong non-trivial associations emerge "
        f"among fresh produce and dairy combinations, such as citrus fruit and other vegetables "
        f"predicting root vegetables with a lift of {top_rules[0]['lift']:.2f}.",
    )
    add_p(
        "ch1",
        "In this context, the present project designs and implements an end-to-end Market Basket "
        "Analysis System using Association Rule Mining. The system covers data cleaning, "
        "exploratory analysis through charts, one-hot transaction encoding, benchmarking of Apriori, "
        "FP-Growth, and Eclat, selection of the fastest algorithm, and delivery of an interactive "
        "Streamlit web application where users can test basket combinations and explore mined rules.",
    )

    add_p("ch1", "Objectives of the Research", "Heading2")
    objectives = [
        (
            "1. To understand consumer co-purchasing behaviour in retail grocery transactions.",
            "Before generating recommendation rules, it is necessary to study overall basket "
            "characteristics: how many items customers typically buy per trip, which staples dominate "
            "checkout receipts, and which product pairs co-occur most frequently.",
        ),
        (
            "2. To clean and transform raw variable-length receipts into a structured mining matrix.",
            "Point-of-sale transaction files store variable-length comma-separated item lists rather "
            "than fixed relational tables. One objective is to clean whitespace and duplicates and "
            "encode the transactions into a 9,835 &#215; 169 one-hot Boolean matrix.",
        ),
        (
            "3. To explore transaction patterns through clear visualisations.",
            "Exploratory data analysis is performed using charts to reveal top-selling items, "
            "basket size distribution, top co-occurring pairs, and how frequent itemset and rule "
            "counts respond to changing minimum support thresholds.",
        ),
        (
            "4. To implement and benchmark three association rule mining algorithms.",
            "Apriori, FP-Growth, and Eclat are executed on the exact same dataset across five "
            "minimum support levels (0.5% to 3.0%). Benchmarking multiple algorithms verifies rule "
            "completeness and reveals which algorithmic strategy executes fastest on sparse data.",
        ),
        (
            "5. To evaluate discovered rules using support, confidence, lift, leverage, and conviction.",
            "Because high-frequency staples can produce rules with high confidence by coincidence "
            "alone, rules are filtered and ranked using lift (&gt;= 1.0) alongside confidence "
            "(&gt;= 25.0%) and support (&gt;= 1.0%) to isolate genuinely meaningful associations.",
        ),
        (
            "6. To build an interactive web application for real-time basket recommendation.",
            "Analytical findings are practical only when store managers can query them easily. A "
            "Streamlit web application is developed in which users select items in a shopping "
            "basket and instantly view ranked cross-sell recommendations and visual analytics.",
        ),
        (
            "7. To translate statistical association rules into actionable retail strategies.",
            "The final objective is to interpret top-lift and top-confidence rules from a business "
            "perspective, supporting product bundling, aisle adjacency planning, and targeted "
            "checkout promotions.",
        ),
    ]
    for title, desc in objectives:
        add_p("ch1", title, "NumberedObj")
        add_p("ch1", desc, "ObjBody")
    story.append(PageBreak())

    # ==================================================================
    # CHAPTER 2: LITERATURE REVIEW
    # ==================================================================
    story.append(_chapter_title("LITERATURE REVIEW", "ch2", styles))
    add_p(
        "ch2",
        "Association rule mining has been a cornerstone of knowledge discovery in databases (KDD) "
        "since its formal introduction by Agrawal, Imieli&#324;ski, and Swami (1993). Studying "
        "supermarket point-of-sale receipts, they framed Market Basket Analysis as the search for "
        "implication rules <i>X &#8594; Y</i> over binary transaction records, introducing support "
        "and confidence as the primary pruning and ranking criteria. Shortly afterward, Agrawal and "
        "Srikant (1994) proposed the <b>Apriori</b> algorithm, demonstrating the downward-closure "
        "(anti-monotonicity) property: every subset of a frequent itemset must also be frequent. "
        "This insight enabled level-wise candidate generation and pruning, sparking decades of "
        "research in transactional pattern discovery.",
    )
    add_p(
        "ch2",
        "Despite its conceptual clarity, Apriori incurs substantial computational overhead when the "
        "minimum support threshold is low or when transactions are dense, because it generates large "
        "candidate sets and scans the database repeatedly for each itemset length <i>k</i>. To "
        "eliminate candidate generation, Han, Pei, and Yin (2000) introduced <b>FP-Growth</b> "
        "(Frequent Pattern Growth), which compresses the transactional database into a prefix-tree "
        "structure called an FP-tree in just two database scans and mines frequent itemsets "
        "recursively via conditional pattern bases. Around the same time, Zaki (2000) proposed "
        "<b>Eclat</b> (Equivalence Class Transformation), shifting from horizontal basket scans "
        "to a vertical layout in which each item stores its sorted list of transaction identifiers "
        "(TID-set). Frequency counting then reduces to fast set intersections in depth-first order.",
    )
    add_p(
        "ch2",
        "A second major strand of the literature addresses how to measure whether an association "
        "rule is genuinely interesting rather than a statistical artefact. Brin, Motwani, Ullman, "
        "and Tsur (1997) showed that confidence alone fails to account for the baseline popularity "
        "of the consequent item, and introduced <b>Lift</b> (originally termed interest) and "
        "<b>Conviction</b> to measure deviation from statistical independence. Piatetsky-Shapiro "
        "(1991) earlier formulated <b>Leverage</b> as the difference between observed joint support "
        "and expected independent support. Tan, Kumar, and Srivastava (2004) systematically "
        "compared twenty-one objective interestingness measures and demonstrated that lift, "
        "leverage, and conviction provide complementary perspectives when evaluating sparse retail "
        "data.",
    )
    add_p(
        "ch2",
        "Researchers have also validated Market Basket Analysis on real-world retail datasets and "
        "built software ecosystems around it. Hahsler, Hornik, and Reutterer (2006) curated and "
        "analysed the 9,835-transaction Groceries dataset in their work on the <i>arules</i> "
        "framework, establishing it as a standard benchmark for supermarket association mining "
        "(Hahsler et al., 2005; Lantz, 2013). Chen, Tang, Shen, and Hu (2005) applied association "
        "rules to multi-store retail merchandising, showing measurable improvements in cross-category "
        "sales. Raorane, Kulkarni, and Jitkar (2012) demonstrated how supermarket shelf-space "
        "allocation can be guided by Apriori lift scores, while Kaur and Kang (2016) explored "
        "adaptive support thresholds for retail recommendation engines.",
    )
    add_p(
        "ch2",
        "In the Python ecosystem, open-source libraries such as <i>pandas</i> (McKinney, 2010) and "
        "<i>mlxtend</i> (Raschka, 2018) have made transaction encoding, Apriori, FP-Growth, and rule "
        "metric computation accessible with clean, reproducible code. Visualisation tools such as "
        "<i>matplotlib</i> (Hunter, 2007) and <i>seaborn</i> (Waskom, 2021), paired with "
        "<i>Streamlit</i> (Streamlit, 2026), further allow researchers to package mined rules into "
        "interactive decision-support applications.",
    )
    add_p(
        "ch2",
        "<b>Gaps and implications for this research.</b> While the literature extensively proves "
        "the mathematical validity of association rule mining, three practical gaps remain for "
        "small retailers and academic implementations: (1) many studies benchmark a single mining "
        "algorithm in isolation without verifying rule equivalence or measuring runtime trade-offs "
        "across support thresholds; (2) technical papers rarely pair the mining pipeline with a "
        "live, non-technical web interface where store staff can test arbitrary basket items; and "
        "(3) complete end-to-end documentation linking raw transaction cleaning, encoding, "
        "algorithm comparison, and business interpretation in one reproducible workflow is often "
        "missing. Guided by these gaps, the present study implements and cross-validates Apriori, "
        "FP-Growth, and Eclat on a real public grocery dataset, selects the fastest method, and "
        "delivers the mined rule base through an easy-to-use Streamlit web application.",
    )
    story.append(PageBreak())

    # ==================================================================
    # CHAPTER 3: RESEARCH METHODOLOGY
    # ==================================================================
    story.append(_chapter_title("RESEARCH METHODOLOGY", "ch3", styles))
    add_p(
        "ch3",
        "The Research Methodology outlines the systematic procedure adopted to clean retail "
        "transaction data, discover frequent itemsets, extract association rules, benchmark "
        "competing algorithms, and deploy an interactive recommendation interface. Because the "
        "study aims to produce a working, reproducible software system rather than a purely "
        "theoretical discussion, a quantitative and experimental methodology was followed so that "
        "every metric, chart, and mined rule can be reproduced identically by re-running the code.",
    )

    add_p("ch3", "1. Research Approach", "Heading2")
    add_p(
        "ch3",
        "This study adopts a combined <b>descriptive and experimental</b> research approach:",
    )
    story.append(
        _mark_chapter(
            _bullet(
                "The <b>descriptive component</b> examines historical supermarket baskets: overall "
                "transaction volume, item purchase frequencies, basket size distribution, top "
                "co-occurring item pairs, and sensitivity to support thresholds.",
                styles,
            ),
            "ch3",
        )
    )
    story.append(
        _mark_chapter(
            _bullet(
                "The <b>experimental component</b> executes three association rule mining algorithms "
                "(Apriori, FP-Growth, and Eclat) under identical conditions across five support "
                "thresholds, verifies identical itemset output, compares median runtime, and "
                "evaluates generated rules using support, confidence, lift, leverage, and conviction.",
                styles,
            ),
            "ch3",
        )
    )
    add_p(
        "ch3",
        "This approach is appropriate because Market Basket Analysis is an unsupervised pattern "
        "discovery task over transactional records where no predefined target class label exists, "
        "and algorithm suitability depends on both rule quality and computational efficiency.",
    )

    add_p("ch3", "2. Research Design", "Heading2")
    add_p(
        "ch3",
        "A <b>quantitative research design based on secondary transactional data</b> was "
        "implemented. Quantitative analysis enabled objective measurement of item probabilities and "
        "execution latency, allowing the study to determine:",
    )
    design_bullets = [
        "The distribution of basket sizes and the dominant grocery staples in the store",
        "The most frequent item combinations and pairwise lift relationships",
        "The sensitivity of itemset and rule counts to the minimum support threshold",
        "The relative execution speed of Apriori, FP-Growth, and Eclat on sparse retail data",
        "The highest-lift and highest-confidence rules suitable for cross-sell deployment",
    ]
    for b in design_bullets:
        story.append(_mark_chapter(_bullet(b, styles), "ch3"))

    add_p("ch3", "3. Dataset Description", "Heading2")
    add_p(
        "ch3",
        f"The study uses the public <b>Groceries</b> transaction dataset (Hahsler, Hornik, &amp; "
        f"Reutterer, 2006; Lantz, 2013), stored in CSV basket format. Each line represents one "
        f"point-of-sale customer checkout basket containing a variable-length comma-separated list "
        f"of purchased items. Table 3.1 summarises the logical structure of the dataset.",
    )
    t31_rows = [
        [
            Paragraph("Component", styles["TableHeader"]),
            Paragraph("Description", styles["TableHeader"]),
            Paragraph("Value / Format", styles["TableHeaderCenter"]),
        ],
        [
            Paragraph("Record unit", styles["TableCell"]),
            Paragraph("One customer point-of-sale checkout transaction (basket)", styles["TableCell"]),
            Paragraph(f"{ds['total_transactions']:,} rows", styles["TableCellCenter"]),
        ],
        [
            Paragraph("Item vocabulary", styles["TableCell"]),
            Paragraph("Distinct grocery categories (e.g., whole milk, yogurt, beef)", styles["TableCell"]),
            Paragraph(f"{ds['unique_items']} items", styles["TableCellCenter"]),
        ],
        [
            Paragraph("Total item entries", styles["TableCell"]),
            Paragraph("Cumulative item purchases across all transactions", styles["TableCell"]),
            Paragraph(f"{ds['total_item_occurrences']:,} entries", styles["TableCellCenter"]),
        ],
        [
            Paragraph("Raw file format", styles["TableCell"]),
            Paragraph("Variable-length comma-separated item strings per line", styles["TableCell"]),
            Paragraph("CSV text", styles["TableCellCenter"]),
        ],
        [
            Paragraph("Encoded format", styles["TableCell"]),
            Paragraph("One-hot Boolean matrix (True if item present, else False)", styles["TableCell"]),
            Paragraph(f"{ds['total_transactions']:,} &#215; {ds['unique_items']}", styles["TableCellCenter"]),
        ],
    ]
    story.append(
        _mark_chapter(
            _styled_table(
                t31_rows,
                [115, 236, 100],
                "Table 3.1: Structure and summary attributes of the Groceries dataset",
                styles,
            ),
            "ch3",
        )
    )

    add_p("ch3", "4. Target Population and Sample Description", "Heading2")
    add_p(
        "ch3",
        "The target population consists of retail grocery shoppers completing point-of-sale "
        "checkout visits across fresh produce, dairy, bakery, beverages, meat, and household "
        "categories.",
    )
    add_p("ch3", "Sample Size", "Heading3")
    add_p(
        "ch3",
        f"The dataset comprises <b>{ds['total_transactions']:,} complete transactions</b> "
        f"containing <b>{ds['total_item_occurrences']:,} item purchases</b> across "
        f"<b>{ds['unique_items']} unique products</b>.",
    )
    add_p("ch3", "Sample Characteristics", "Heading3")
    sample_chars = [
        f"Basket sizes range from {ds['min_basket_size']} to {ds['max_basket_size']} items, with "
        f"a mean of {ds['mean_basket_size']} items and a median of {ds['median_basket_size']} items.",
        f"{ds['multi_item_baskets']:,} transactions ({ds['multi_item_baskets']/ds['total_transactions']*100:.1f}%) "
        f"contain two or more items and contribute to co-occurrence mining, while "
        f"{ds['single_item_baskets']:,} ({ds['single_item_baskets']/ds['total_transactions']*100:.1f}%) "
        f"are single-item trips.",
        f"After one-hot encoding into a {ds['total_transactions']:,} &#215; {ds['unique_items']} "
        f"matrix, only {ds['matrix_density_pct']}% of cells are True, reflecting a highly sparse "
        f"retail transaction space.",
        f"The most popular item, <i>{top_items[0]['item']}</i>, appears in "
        f"{top_items[0]['count']:,} baskets ({top_items[0]['support_pct']:.2f}%), followed by "
        f"<i>{top_items[1]['item']}</i> ({top_items[1]['support_pct']:.2f}%) and "
        f"<i>{top_items[2]['item']}</i> ({top_items[2]['support_pct']:.2f}%).",
    ]
    for s in sample_chars:
        story.append(_mark_chapter(_bullet(s, styles), "ch3"))

    add_p("ch3", "5. Transaction Encoding and Threshold Design", "Heading2")
    add_p(
        "ch3",
        "Unlike supervised classification, Association Rule Mining operates on the complete "
        "transactional corpus rather than an 80:20 train-test split, because its goal is to "
        "quantify population-level co-occurrence probabilities and evaluate algorithmic scalability "
        "across support levels. Table 3.2 records the sensitivity of discovered patterns across "
        "minimum support thresholds at a fixed minimum confidence of 25.0% and minimum lift of 1.0.",
    )
    t32_rows = [
        [
            Paragraph("Minimum Support", styles["TableHeaderCenter"]),
            Paragraph("Minimum Transactions", styles["TableHeaderCenter"]),
            Paragraph("Frequent Itemsets", styles["TableHeaderCenter"]),
            Paragraph("Strong Rules (Conf &gt;= 25%)", styles["TableHeaderCenter"]),
        ]
    ]
    for row in sens:
        ms = row["min_support"]
        min_tx = int(round(ms * ds["total_transactions"]))
        t32_rows.append(
            [
                Paragraph(f"{ms*100:.2f}%", styles["TableCellCenter"]),
                Paragraph(f"{min_tx:,}", styles["TableCellCenter"]),
                Paragraph(f"{row['frequent_itemsets']:,}", styles["TableCellCenter"]),
                Paragraph(f"{row['rules']:,}", styles["TableCellCenter"]),
            ]
        )
    story.append(
        _mark_chapter(
            _styled_table(
                t32_rows,
                [112, 118, 105, 116],
                "Table 3.2: Frequent itemsets and association rules across support thresholds",
                styles,
            ),
            "ch3",
        )
    )
    add_p(
        "ch3",
        "A primary support threshold of <b>1.0%</b> (at least 99 transactions) and confidence "
        "threshold of <b>25.0%</b> were selected for rule extraction, balancing pattern richness "
        "(333 itemsets and 169 rules) against noise from rare coincidental purchases.",
    )

    add_p("ch3", "6. Data Collection and Preparation Procedure", "Heading2")
    add_p(
        "ch3",
        "The dataset was obtained as secondary open-access data from the public repository and "
        "stored locally in <i>data/groceries.csv</i>. Before mining, the following deterministic "
        "cleaning and encoding steps were performed:",
    )
    prep_bullets = [
        "<b>Blank-line and whitespace removal:</b> Empty lines were skipped and leading/trailing "
        "whitespace around each item string was stripped.",
        "<b>Within-basket deduplication:</b> Duplicate item entries inside the same basket were "
        "checked and removed while preserving order (0 intra-basket duplicates existed in the raw file).",
        "<b>One-hot Boolean encoding:</b> Variable-length baskets were converted via "
        "<i>mlxtend.preprocessing.TransactionEncoder</i> into a 9,835 &#215; 169 Boolean DataFrame.",
        "<b>Vertical TID-list construction:</b> For Eclat, each of the 169 items was mapped to a "
        "Python set of transaction IDs (0 to 9,834) in which the item appeared.",
    ]
    for b in prep_bullets:
        story.append(_mark_chapter(_bullet(b, styles), "ch3"))

    add_p("ch3", "7. Data Analysis Technique", "Heading2")
    add_p("ch3", "a. Descriptive Statistical Analysis", "Heading3")
    add_p(
        "ch3",
        "Counts, support percentages, basket-size distributions, and pairwise co-occurrences were "
        "computed and visualised using <i>matplotlib</i> (Hunter, 2007) and <i>seaborn</i> "
        "(Waskom, 2021) to identify staple items, typical basket lengths, and support sensitivity.",
    )
    add_p("ch3", "b. Comparative Algorithm Analysis", "Heading3")
    add_p(
        "ch3",
        "Three classical frequent itemset mining algorithms were implemented and benchmarked across "
        "five support levels (0.5%, 1.0%, 1.5%, 2.0%, and 3.0%), using one warmup run followed by "
        "the median execution time across five timed runs:",
    )
    algo_bullets = [
        "<b>Apriori:</b> Breadth-first level-wise candidate generation with downward-closure "
        "pruning using <i>mlxtend.frequent_patterns.apriori</i>.",
        "<b>FP-Growth:</b> Prefix-tree compression and recursive conditional pattern-base mining "
        "without candidate generation using <i>mlxtend.frequent_patterns.fpgrowth</i>.",
        "<b>Eclat:</b> Depth-first equivalence-class search using vertical transaction-ID set "
        "intersections (<i>tids_a &amp; tids_b</i>).",
    ]
    for b in algo_bullets:
        story.append(_mark_chapter(_bullet(b, styles), "ch3"))

    add_p("ch3", "c. Evaluation Metrics", "Heading3")
    add_p(
        "ch3",
        "Generated rules of the form <i>A &#8594; C</i> were evaluated using five standard "
        "association interestingness metrics plus computational runtime:",
    )
    metric_bullets = [
        "<b>Support(A &#8594; C) = P(A &#8746; C):</b> Fraction of all 9,835 transactions "
        "containing both antecedent <i>A</i> and consequent <i>C</i>.",
        "<b>Confidence(A &#8594; C) = P(C | A) = Support(A &#8746; C) / Support(A):</b> "
        "Probability that a customer who buys <i>A</i> also buys <i>C</i>.",
        "<b>Lift(A &#8594; C) = Confidence(A &#8594; C) / Support(C):</b> Ratio of observed "
        "co-occurrence to expected independent co-occurrence. Lift &gt; 1 indicates positive affinity.",
        "<b>Leverage(A &#8594; C) = Support(A &#8746; C) &#8722; Support(A) &#215; Support(C):</b> "
        "Additional proportion of transactions where <i>A</i> and <i>C</i> appear together beyond chance.",
        "<b>Conviction(A &#8594; C) = (1 &#8722; Support(C)) / (1 &#8722; Confidence(A &#8594; C)):</b> "
        "Measure of implication strength capturing how often the rule would be wrong if independent.",
    ]
    for b in metric_bullets:
        story.append(_mark_chapter(_bullet(b, styles), "ch3"))

    add_p("ch3", "8. Research Scope", "Heading2")
    add_p("ch3", "The scope of this research includes:", "Body")
    for b in [
        "Analysing purchasing patterns in historical supermarket point-of-sale baskets",
        "Cleaning and transforming variable-length receipts into one-hot and vertical representations",
        "Visualising item frequencies, basket sizes, and co-occurrence patterns",
        "Benchmarking Apriori, FP-Growth, and Eclat for runtime and output consistency",
        "Building a local interactive Streamlit application for cross-sell recommendations",
    ]:
        story.append(_mark_chapter(_bullet(b, styles), "ch3"))
    add_p(
        "ch3",
        "The study is scoped to one public retail grocery dataset, three classical frequent "
        "itemset algorithms, and a local web application; it does not include cloud server "
        "deployment or integration with a live point-of-sale billing terminal.",
    )

    add_p("ch3", "9. Limitations of the Study", "Heading2")
    for b in [
        "The dataset captures a single historical snapshot of 9,835 baskets without item prices, "
        "profit margins, customer demographics, or seasonal timestamps.",
        "All items are treated with equal weight (unweighted binary presence), so unit quantities "
        "purchased within a single trip are not differentiated.",
        "Support and confidence thresholds (1.0% and 25.0%) discard niche specialty rules that "
        "occur in fewer than 99 transactions.",
        "Association rules reflect statistical co-occurrence rather than causal influence; store "
        "promotions should be A/B tested before full rollout.",
    ]:
        story.append(_mark_chapter(_bullet(b, styles), "ch3"))
    story.append(PageBreak())

    # ==================================================================
    # CHAPTER 4: SYSTEM DESIGN / EXPERIMENTAL SETUP
    # ==================================================================
    story.append(_chapter_title("SYSTEM DESIGN / EXPERIMENTAL SETUP", "ch4", styles))
    add_p(
        "ch4",
        "<b>Association Rule Mining Pipeline in the Proposed System</b>",
        "Heading2",
    )
    add_p(
        "ch4",
        "The system is structured as two main Python programs that work together cleanly. The "
        "first program, <b>train.py</b>, loads the raw transaction file, cleans and encodes the "
        "baskets, generates exploratory charts, benchmarks Apriori, FP-Growth, and Eclat, selects "
        "the fastest algorithm, extracts association rules, and saves the rule bundle and metrics. "
        "The second program, <b>app.py</b>, is an interactive Streamlit web application that loads "
        "the pre-mined rule bundle and returns real-time product recommendations for any basket "
        "selected by the user. Separating offline mining from online recommendation ensures "
        "sub-second UI response times. A third short script, <b>analysis.py</b>, prints every "
        "summary statistic, benchmark score, and rule table quoted in this report for full "
        "reproducibility.",
    )
    add_p(
        "ch4",
        "The system is built entirely with open-source Python libraries including <i>pandas</i>, "
        "<i>mlxtend</i>, <i>matplotlib</i>, <i>seaborn</i>, <i>joblib</i>, and <i>Streamlit</i> "
        "(Streamlit, 2026). It runs completely offline without an external database server: "
        "transactions reside in CSV format, mined rules in a serialized <i>.pkl</i> bundle, "
        "benchmark metrics in JSON, and visualisations as PNG images.",
    )

    add_p("ch4", "1. Role of the Modules in the System Architecture", "Heading2")
    add_p(
        "ch4",
        "The workflow is partitioned into seven logical modules. Modules (a) to (e) reside in "
        "<b>train.py</b>, while modules (f) and (g) operate inside <b>app.py</b>.",
    )
    modules = [
        (
            "a. Data Cleaning Module",
            "Reads <i>data/groceries.csv</i> line by line, strips whitespace, discards blank "
            "records, deduplicates items within each basket, and computes transaction summary statistics.",
        ),
        (
            "b. Exploratory Data Analysis Module",
            "Draws and saves four exploratory PNG charts: Top 10 Most Frequent Items, Basket Size "
            "Distribution, Top 10 Co-occurring Item Pairs, and Support Threshold Sensitivity.",
        ),
        (
            "c. Transaction Encoding Module",
            "Applies <i>TransactionEncoder</i> to construct the 9,835 &#215; 169 one-hot Boolean "
            "matrix required by Apriori and FP-Growth, and builds vertical TID-sets for Eclat.",
        ),
        (
            "d. Algorithm Benchmarking Module",
            "Executes Apriori, FP-Growth, and Eclat across five support thresholds (0.5% to 3.0%), "
            "verifies identical itemset discovery across all three algorithms, and records median "
            "execution times.",
        ),
        (
            "e. Rule Generation and Persistence Module",
            "Selects Eclat as the fastest mining algorithm, extracts 169 rules meeting "
            "min_support &gt;= 1.0%, min_confidence &gt;= 25.0%, and lift &gt;= 1.0, generates result "
            "charts, and saves <i>artifacts/association_rules.pkl</i> and <i>artifacts/metrics.json</i>.",
        ),
        (
            "f. Recommendation Engine Module (Web Application)",
            "Provides an interactive basket multiselect and threshold sliders (minimum confidence "
            "and minimum lift). Matching rules whose antecedents are subsets of the current basket "
            "and whose consequents are not yet in the basket are ranked by lift and confidence.",
        ),
        (
            "g. Visualisation and Rule Explorer Module",
            "Displays dataset KPIs, all four EDA charts, the algorithm benchmark table, result "
            "charts, and a searchable filterable table of all 169 mined association rules.",
        ),
    ]
    for m_title, m_desc in modules:
        add_p("ch4", m_title, "Heading3")
        add_p("ch4", m_desc, "Body")

    add_p("ch4", "2. System Architecture", "Heading2")
    add_p("ch4", "<b>Input Layer</b>", "Body")
    story.append(_mark_chapter(_bullet("Groceries Transaction Dataset (CSV file)", styles), "ch4"))
    story.append(
        _mark_chapter(_bullet("Customer basket selection &amp; thresholds (Web Form)", styles), "ch4")
    )
    add_p("ch4", "<b>Processing Layer</b>", "Body")
    for idx, step in enumerate(
        [
            "Data cleaning and within-basket deduplication",
            "Exploratory data analysis and chart generation",
            "One-hot Boolean matrix encoding and vertical TID-list indexing",
            "Frequent itemset mining (Apriori, FP-Growth, Eclat)",
            "Benchmark evaluation and fastest algorithm selection (Eclat)",
            "Association rule extraction and basket matching",
        ],
        start=1,
    ):
        add_p("ch4", f"{idx}.&nbsp;&nbsp;{step}", "BulletItem")
    add_p("ch4", "<b>Storage Layer</b>", "Body")
    for b in [
        "Serialized rules bundle (<i>artifacts/association_rules.pkl</i>)",
        "Benchmark and summary metrics (<i>artifacts/metrics.json</i>)",
        "Exploratory and result visualisations (<i>charts/*.png</i>)",
    ]:
        story.append(_mark_chapter(_bullet(b, styles), "ch4"))
    add_p("ch4", "<b>Output Layer</b>", "Body")
    for b in [
        "Ranked cross-sell product recommendations with confidence and lift",
        "Exploratory data insight charts and dataset metrics",
        "Algorithm comparison table, visualisations, and searchable rule explorer",
    ]:
        story.append(_mark_chapter(_bullet(b, styles), "ch4"))

    from reportlab.platypus import CondPageBreak
    story.append(_mark_chapter(CondPageBreak(290), "ch4"))
    add_p("ch4", "3. Experimental Setup", "Heading2")
    add_p("ch4", "a. Software and Hardware Used", "Heading3")
    t41_rows = [
        [
            Paragraph("Component", styles["TableHeader"]),
            Paragraph("Details", styles["TableHeader"]),
        ],
        [Paragraph("Programming language", styles["TableCell"]), Paragraph("Python 3.12.14", styles["TableCell"])],
        [Paragraph("Data handling", styles["TableCell"]), Paragraph("pandas 3.1.1, numpy 2.5.5", styles["TableCell"])],
        [Paragraph("Association rule mining", styles["TableCell"]), Paragraph("mlxtend 0.25.0 (Apriori, FP-Growth) &amp; custom Eclat", styles["TableCell"])],
        [Paragraph("Visualisation", styles["TableCell"]), Paragraph("matplotlib 3.11.2, seaborn 0.13.2", styles["TableCell"])],
        [Paragraph("Web application", styles["TableCell"]), Paragraph("Streamlit 1.67.0", styles["TableCell"])],
        [Paragraph("Artifact persistence", styles["TableCell"]), Paragraph("joblib 1.6.0", styles["TableCell"])],
        [Paragraph("Operating system", styles["TableCell"]), Paragraph("Windows 11", styles["TableCell"])],
        [Paragraph("Code editor", styles["TableCell"]), Paragraph("Visual Studio Code", styles["TableCell"])],
        [Paragraph("Hardware", styles["TableCell"]), Paragraph("Standard personal computer; no GPU required", styles["TableCell"])],
    ]
    story.append(
        _mark_chapter(
            _styled_table(
                t41_rows,
                [150, 301],
                "Table 4.1: Software and hardware configuration used in the study",
                styles,
            ),
            "ch4",
        )
    )

    add_p("ch4", "b. Algorithm Configuration", "Heading3")
    t42_rows = [
        [
            Paragraph("Algorithm", styles["TableHeader"]),
            Paragraph("Data Representation &amp; Main Settings", styles["TableHeader"]),
        ],
        [
            Paragraph("Apriori", styles["TableCell"]),
            Paragraph("Horizontal Boolean matrix; min_support = 0.005&#8211;0.03 (primary 0.01)", styles["TableCell"]),
        ],
        [
            Paragraph("FP-Growth", styles["TableCell"]),
            Paragraph("Compressed FP-tree; min_support = 0.005&#8211;0.03 (primary 0.01)", styles["TableCell"]),
        ],
        [
            Paragraph("Eclat", styles["TableCell"]),
            Paragraph("Vertical TID-set DFS intersection; min_support = 0.005&#8211;0.03 (primary 0.01)", styles["TableCell"]),
        ],
        [
            Paragraph("Rule Extraction", styles["TableCell"]),
            Paragraph("metric = 'confidence', min_confidence = 0.25, post-filter lift &gt;= 1.0", styles["TableCell"]),
        ],
    ]
    story.append(
        _mark_chapter(
            _styled_table(
                t42_rows,
                [130, 321],
                "Table 4.2: Configuration parameters of the evaluated mining algorithms",
                styles,
            ),
            "ch4",
        )
    )

    add_p("ch4", "c. Mining and Benchmarking Procedure", "Heading3")
    add_p(
        "ch4",
        "Each algorithm was executed on the identical 9,835-transaction dataset across five "
        "minimum support levels (0.5%, 1.0%, 1.5%, 2.0%, and 3.0%). To eliminate one-time Python "
        "dispatch jitter, a warmup pass was executed first, followed by five timed runs per "
        "threshold, recording the median elapsed time in milliseconds. Frequent itemset sets were "
        "cross-checked programmatically for exact equality across all three algorithms.",
    )

    add_p("ch4", "d. Testing Through Business Scenarios", "Heading3")
    add_p(
        "ch4",
        "After generating the rule bundle, the recommendation engine was validated using realistic "
        "grocery basket profiles such as produce shoppers (<i>citrus fruit + other vegetables</i>), "
        "meat buyers (<i>beef</i>), dairy-produce shoppers (<i>other vegetables + yogurt</i>), and "
        "snack/deli buyers (<i>rolls/buns + sausage</i>). Detailed outputs are presented in Chapter 5.",
    )

    add_p("ch4", "e. Ethical Considerations and Data Privacy", "Heading3")
    for b in [
        "The dataset is publicly available and contains strictly anonymous basket item names "
        "with zero customer names, payment card details, addresses, or phone numbers.",
        "No user tracking or personally identifiable profiling is performed by the application.",
        "Basket selections made inside the Streamlit web interface are processed in memory and "
        "are never logged or stored externally.",
    ]:
        story.append(_mark_chapter(_bullet(b, styles), "ch4"))

    add_p("ch4", "4. Advantages of the Proposed System", "Heading2")
    for chk in [
        "Uncovers non-obvious cross-selling patterns directly from point-of-sale history",
        "Ranks recommendations by Lift and Confidence rather than raw item popularity alone",
        "Verifies 100% mathematical equivalence across Apriori, FP-Growth, and Eclat",
        "Uses Eclat vertical TID-set mining for fast execution on sparse retail matrices",
        "Produces transparent, human-readable rules suitable for store managers",
        "Provides an intuitive interactive web interface requiring no programming expertise",
        "Built entirely with free, open-source Python tools running offline",
    ]:
        story.append(_mark_chapter(_check_item(chk, styles), "ch4"))

    story.append(PageBreak())

    # Diagrams pages (Figures 4.1 through 4.7)
    add_p("ch4", "5. System Architecture Diagram", "Heading2")
    story.append(Spacer(1, 6))
    d41 = fig_4_1_system_architecture()
    d41.hAlign = "CENTER"
    story.append(_mark_chapter(KeepTogether([d41, Paragraph("Figure 4.1: System architecture", styles["Caption"])]), "ch4"))
    story.append(PageBreak())

    add_p("ch4", "SYSTEM FLOWCHART", "Heading2")
    story.append(Spacer(1, 6))
    d42 = fig_4_2_system_flowchart()
    d42.hAlign = "CENTER"
    story.append(_mark_chapter(KeepTogether([d42, Paragraph("Figure 4.2: System flowchart", styles["Caption"])]), "ch4"))
    story.append(PageBreak())

    add_p("ch4", "DFD (DATA FLOW DIAGRAM) LEVEL 1", "Heading2")
    story.append(Spacer(1, 8))
    d43 = fig_4_3_dfd_level1()
    d43.hAlign = "CENTER"
    story.append(_mark_chapter(KeepTogether([d43, Paragraph("Figure 4.3: Data flow diagram, Level 1", styles["Caption"])]), "ch4"))
    story.append(PageBreak())

    add_p("ch4", "DFD LEVEL 2 &#8211; EXPANDED ASSOCIATION RULE MINING MODULE", "Heading2")
    story.append(Spacer(1, 8))
    d44 = fig_4_4_dfd_level2()
    d44.hAlign = "CENTER"
    story.append(_mark_chapter(KeepTogether([d44, Paragraph("Figure 4.4: Data flow diagram, Level 2", styles["Caption"])]), "ch4"))
    story.append(PageBreak())

    add_p("ch4", "USE CASE DIAGRAM", "Heading2")
    story.append(Spacer(1, 10))
    d45 = fig_4_5_use_case()
    d45.hAlign = "CENTER"
    story.append(_mark_chapter(KeepTogether([d45, Paragraph("Figure 4.5: Use case diagram", styles["Caption"])]), "ch4"))
    story.append(PageBreak())

    add_p("ch4", "ER DIAGRAM", "Heading2")
    add_p(
        "ch4",
        "The implemented pipeline reads transactions from a flat CSV file and persists rules in a "
        "serialized artifact. The Entity-Relationship diagram below illustrates the equivalent "
        "logical database schema if transactions, catalog items, benchmark runs, and mined rules "
        "were stored in a relational database.",
    )
    d46 = fig_4_6_er_chen()
    d46.hAlign = "CENTER"
    story.append(_mark_chapter(KeepTogether([d46, Paragraph("Figure 4.6: Entity-relationship diagram (Chen notation)", styles["Caption"])]), "ch4"))
    story.append(PageBreak())

    add_p("ch4", "ER DIAGRAM &#8211; TABLE VIEW", "Heading2")
    story.append(Spacer(1, 10))
    d47 = fig_4_7_er_table()
    d47.hAlign = "CENTER"
    story.append(_mark_chapter(KeepTogether([d47, Paragraph("Figure 4.7: Entity-relationship diagram showing tables, keys, and relationships", styles["Caption"])]), "ch4"))
    story.append(PageBreak())

    # Algorithm / Pseudocode Page
    add_p("ch4", "ALGORITHM / PSEUDOCODE", "Heading2")
    pseudocode_text = (
        "ALGORITHM: Market Basket Analysis using Association Rule Mining\n\n"
        "PART A : FREQUENT ITEMSET MINING &amp; RULE GENERATION (train.py)\n"
        " 1. START\n"
        " 2. READ transaction baskets from \"data/groceries.csv\"\n"
        " 3. STRIP whitespace, DROP empty entries, DEDUPLICATE items per basket\n"
        " 4. DRAW and SAVE exploratory charts (top items, basket size, pairs, sensitivity)\n"
        " 5. ENCODE transactions into one-hot Boolean matrix B (9835 x 169)\n"
        " 6. FOR each min_support IN {0.005, 0.010, 0.015, 0.020, 0.030} DO\n"
        " 7.     RUN Apriori(B, min_support) and record median runtime\n"
        " 8.     RUN FP-Growth(B, min_support) and record median runtime\n"
        " 9.     RUN Eclat(transactions, min_support) and record median runtime\n"
        "10.     ASSERT frequent_itemsets(Apriori) == frequent_itemsets(FP-Growth) == Eclat\n"
        "11. END FOR\n"
        "12. SELECT fastest algorithm at min_support = 0.01 (Eclat)\n"
        "13. EXTRACT frequent_itemsets using Eclat(transactions, min_support = 0.01)\n"
        "14. GENERATE rules FROM frequent_itemsets WHERE confidence >= 0.25 AND lift >= 1.0\n"
        "15. SORT rules by (lift DESC, confidence DESC, support DESC)\n"
        "16. DRAW and SAVE result charts (benchmark, scatter, lift heatmap, top rules)\n"
        "17. SAVE rules bundle as \"artifacts/association_rules.pkl\"\n"
        "18. SAVE benchmark and summary scores as \"artifacts/metrics.json\"\n"
        "19. STOP\n\n"
        "PART B : INTERACTIVE PRODUCT RECOMMENDATION (app.py)\n"
        " 1. START\n"
        " 2. IF \"artifacts/association_rules.pkl\" is missing THEN DISPLAY error and STOP\n"
        " 3. LOAD rules_df, items_list, and metrics from artifacts\n"
        " 4. READ basket_items, min_conf, min_lift selected in Streamlit web form\n"
        " 5. FILTER rules WHERE antecedents.issubset(basket_items)\n"
        "                     AND consequents.isdisjoint(basket_items)\n"
        "                     AND confidence >= min_conf AND lift >= min_lift\n"
        " 6. SORT matched rules by (lift DESC, confidence DESC, support DESC)\n"
        " 7. IF matched rules non-empty THEN\n"
        " 8.     DISPLAY top recommended item(s), confidence %, lift, and ranked table\n"
        " 9. ELSE\n"
        "10.     DISPLAY guidance to lower threshold or add staple items\n"
        "11. END IF\n"
        "12. STOP"
    )
    code_para = Paragraph(pseudocode_text.replace("\n", "<br/>").replace(" ", "&nbsp;"), styles["CodeBlock"])
    code_box = Table([[code_para]], colWidths=[usable_w])
    code_box.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.9, colors.black),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                ("BACKGROUND", (0, 0), (-1, -1), colors.white),
            ]
        )
    )
    story.append(_mark_chapter(code_box, "ch4"))
    story.append(PageBreak())

    # ==================================================================
    # CHAPTER 5: RESULTS & DISCUSSION
    # ==================================================================
    story.append(_chapter_title("RESULTS &amp; DISCUSSION", "ch5", styles))
    add_p(
        "ch5",
        f"This section presents the empirical findings obtained from analysing the "
        f"{ds['total_transactions']:,} supermarket checkout transactions, benchmarking the three "
        f"association rule mining algorithms, evaluating the {pm['rules_generated']} extracted "
        f"rules, and testing the interactive Streamlit web application. The discussion links "
        f"these quantitative results back to the research objectives.",
    )

    add_p("ch5", "1. Top-Selling Items and Frequency Distribution", "Heading2")
    add_p(
        "ch5",
        f"Across all {ds['total_transactions']:,} transactions ({ds['total_item_occurrences']:,} "
        f"total item entries across {ds['unique_items']} unique items), <b>{top_items[0]['item']}</b> "
        f"is by far the single most purchased product, appearing in {top_items[0]['count']:,} "
        f"baskets ({top_items[0]['support_pct']:.2f}%). It is followed by "
        f"<b>{top_items[1]['item']}</b> ({top_items[1]['count']:,}, {top_items[1]['support_pct']:.2f}%), "
        f"<b>{top_items[2]['item']}</b> ({top_items[2]['count']:,}, {top_items[2]['support_pct']:.2f}%), "
        f"<b>{top_items[3]['item']}</b> ({top_items[3]['count']:,}, {top_items[3]['support_pct']:.2f}%), "
        f"and <b>{top_items[4]['item']}</b> ({top_items[4]['count']:,}, {top_items[4]['support_pct']:.2f}%). "
        f"Because high-support staples naturally appear in many baskets, evaluating consequent "
        f"recommendations solely by confidence can falsely favour whole milk; incorporating Lift is "
        f"therefore essential.",
    )
    fig51 = _scaled_image(os.path.join(CHARTS_DIR, "eda_top_items.png"), max_w=390)
    story.append(
        _mark_chapter(
            KeepTogether([fig51, Paragraph("Figure 5.1: Top 10 most frequently purchased grocery items", styles["Caption"])]),
            "ch5",
        )
    )

    add_p("ch5", "2. Basket Size Distribution", "Heading2")
    add_p(
        "ch5",
        f"Customers purchased an average of <b>{ds['mean_basket_size']} items</b> per visit "
        f"(median {ds['median_basket_size']} items, range {ds['min_basket_size']} to "
        f"{ds['max_basket_size']}). Exactly {ds['single_item_baskets']:,} baskets (22.0%) "
        f"contained only a single item, whereas {ds['multi_item_baskets']:,} baskets (78.0%) "
        f"contained two or more items. This right-skewed distribution confirms that nearly four "
        f"out of five shoppers purchase multi-item combinations amenable to cross-selling.",
    )
    fig52 = _scaled_image(os.path.join(CHARTS_DIR, "eda_basket_size.png"), max_w=390)
    story.append(
        _mark_chapter(
            KeepTogether([fig52, Paragraph("Figure 5.2: Distribution of basket size across 9,835 transactions", styles["Caption"])]),
            "ch5",
        )
    )

    add_p("ch5", "3. Top Co-occurring Item Pairs and Support Sensitivity", "Heading2")
    add_p(
        "ch5",
        f"Counting exact pairwise combinations shows that <b>{top_pairs[0]['pair']}</b> is the "
        f"most frequent pair ({top_pairs[0]['count']} baskets, {top_pairs[0]['support_pct']:.2f}%), "
        f"followed by <b>{top_pairs[1]['pair']}</b> ({top_pairs[1]['count']}, "
        f"{top_pairs[1]['support_pct']:.2f}%) and <b>{top_pairs[2]['pair']}</b> "
        f"({top_pairs[2]['count']}, {top_pairs[2]['support_pct']:.2f}%). Furthermore, as minimum "
        f"support decreases from 5.0% to 0.5%, frequent itemsets rise sharply from {sens[-1]['frequent_itemsets']} "
        f"to {sens[0]['frequent_itemsets']:,} and strong rules rise from {sens[-1]['rules']} to "
        f"{sens[0]['rules']:,}. Choosing 1.0% yields a manageable, high-signal set of "
        f"{pm['frequent_itemsets_total']} itemsets ({pm['itemset_length_distribution']['1']} "
        f"singletons, {pm['itemset_length_distribution']['2']} pairs, and "
        f"{pm['itemset_length_distribution']['3']} triples) and {pm['rules_generated']} rules.",
    )
    fig53 = _scaled_image(os.path.join(CHARTS_DIR, "eda_top_pairs.png"), max_w=390)
    story.append(
        _mark_chapter(
            KeepTogether([fig53, Paragraph("Figure 5.3: Top 10 most frequent co-occurring item pairs", styles["Caption"])]),
            "ch5",
        )
    )
    fig54 = _scaled_image(os.path.join(CHARTS_DIR, "eda_support_sensitivity.png"), max_w=390)
    story.append(
        _mark_chapter(
            KeepTogether([fig54, Paragraph("Figure 5.4: Effect of minimum support on itemsets and rules generated", styles["Caption"])]),
            "ch5",
        )
    )

    add_p("ch5", "4. Top Association Rules Overview", "Heading2")
    add_p(
        "ch5",
        f"Across all {pm['rules_generated']} rules mined at min_support = 1.0% and "
        f"min_confidence = 25.0%, lift ranges from 1.04 to <b>{pm['max_lift']:.3f}</b> "
        f"(mean {pm['mean_lift']:.3f}) and confidence ranges from 25.1% to "
        f"<b>{pm['max_confidence']*100:.1f}%</b> (mean {pm['mean_confidence']*100:.1f}%). "
        f"Table 5.1 summarises the top ten association rules ranked by lift.",
    )
    t51_rows = [
        [
            Paragraph("Antecedents", styles["TableHeader"]),
            Paragraph("Consequents", styles["TableHeader"]),
            Paragraph("Support", styles["TableHeaderCenter"]),
            Paragraph("Confidence", styles["TableHeaderCenter"]),
            Paragraph("Lift", styles["TableHeaderCenter"]),
        ]
    ]
    for r in top_rules[:10]:
        t51_rows.append(
            [
                Paragraph(r["antecedents"], styles["TableCell"]),
                Paragraph(r["consequents"], styles["TableCell"]),
                Paragraph(f"{r['support']*100:.2f}%", styles["TableCellCenter"]),
                Paragraph(f"{r['confidence']*100:.1f}%", styles["TableCellCenter"]),
                Paragraph(f"{r['lift']:.2f}", styles["TableCellCenter"]),
            ]
        )
    story.append(
        _mark_chapter(
            _styled_table(
                t51_rows,
                [162, 108, 60, 66, 55],
                "Table 5.1: Top 10 association rules ranked by lift (min_support = 1.0%, min_confidence = 25.0%)",
                styles,
            ),
            "ch5",
        )
    )

    add_p("ch5", "5. Algorithm Performance Comparison", "Heading2")
    add_p(
        "ch5",
        "Table 5.2 compares the median execution time (in milliseconds over five runs) of "
        "Apriori, FP-Growth, and Eclat across five minimum support thresholds. All three algorithms "
        "returned the exact same frequent itemsets at every threshold.",
    )
    t52_rows = [
        [
            Paragraph("Min Support", styles["TableHeaderCenter"]),
            Paragraph("Frequent Itemsets", styles["TableHeaderCenter"]),
            Paragraph("Apriori (ms)", styles["TableHeaderCenter"]),
            Paragraph("FP-Growth (ms)", styles["TableHeaderCenter"]),
            Paragraph("Eclat (ms)", styles["TableHeaderCenter"]),
        ]
    ]
    for b in bench:
        t52_rows.append(
            [
                Paragraph(b["min_support_pct"], styles["TableCellCenter"]),
                Paragraph(f"{b['itemsets_count']:,}", styles["TableCellCenter"]),
                Paragraph(f"{b['apriori_ms']:.2f}", styles["TableCellCenter"]),
                Paragraph(f"{b['fpgrowth_ms']:.2f}", styles["TableCellCenter"]),
                Paragraph(f"<b>{b['eclat_ms']:.2f}</b>", styles["TableCellCenter"]),
            ]
        )
    story.append(
        _mark_chapter(
            _styled_table(
                t52_rows,
                [85, 100, 88, 92, 86],
                "Table 5.2: Median execution time comparison (ms) of Apriori, FP-Growth, and Eclat",
                styles,
            ),
            "ch5",
        )
    )
    ap1 = bench[1]["apriori_ms"]
    fp1 = bench[1]["fpgrowth_ms"]
    ec1 = bench[1]["eclat_ms"]
    ap0 = bench[0]["apriori_ms"]
    fp0 = bench[0]["fpgrowth_ms"]
    ec0 = bench[0]["eclat_ms"]
    add_p(
        "ch5",
        f"<b>Eclat</b> achieved the lowest execution latency across the primary and lower support "
        f"thresholds&#8212;{ec1:.2f} ms at 1.0% support ({ap1/ec1:.1f}&#215; faster than "
        f"Apriori and {fp1/ec1:.1f}&#215; faster than FP-Growth) and {ec0:.2f} ms at 0.5% "
        f"support ({ap0/ec0:.1f}&#215; faster than Apriori and {fp0/ec0:.1f}&#215; faster than FP-Growth). "
        f"Because the groceries matrix has only {ds['matrix_density_pct']}% density, vertical "
        f"TID-sets are small and set intersection avoids building an explicit prefix tree or "
        f"scanning wide Boolean columns. At 0.5% support, FP-Growth ({fp0:.2f} ms) also "
        f"outperformed Apriori ({ap0:.2f} ms) because Apriori's candidate generation expands "
        f"quadratically at low support. Eclat was therefore selected as the primary mining algorithm.",
    )
    fig55 = _scaled_image(os.path.join(CHARTS_DIR, "algo_comparison.png"), max_w=405)
    story.append(
        _mark_chapter(
            KeepTogether([fig55, Paragraph("Figure 5.5: Execution time comparison of Apriori, FP-Growth, and Eclat", styles["Caption"])]),
            "ch5",
        )
    )

    add_p("ch5", "6. Support-Confidence Trade-off and Pairwise Lift Heatmap", "Heading2")
    add_p(
        "ch5",
        "Figure 5.6 plots all 169 mined rules by support versus confidence, coloured by lift. "
        "Rules in the upper-left quadrant (1.0%&#8211;1.5% support, 50%&#8211;59% confidence) "
        "exhibit the highest lift values (above 2.5), whereas high-support pairs on the right "
        "(such as <i>other vegetables &#8594; whole milk</i> at 7.48% support) show moderate lift "
        "(1.51) because whole milk itself has a 25.55% baseline purchase rate.",
    )
    fig56 = _scaled_image(os.path.join(CHARTS_DIR, "support_confidence_lift.png"), max_w=395)
    story.append(
        _mark_chapter(
            KeepTogether([fig56, Paragraph("Figure 5.6: Support versus confidence coloured by lift across 169 rules", styles["Caption"])]),
            "ch5",
        )
    )

    add_p("ch5", "7. Pairwise Affinity and Top Rules Ranked by Lift", "Heading2")
    add_p(
        "ch5",
        "Figure 5.7 presents the pairwise lift matrix among the eight highest-volume grocery items. "
        "Two strong clusters stand out: <b>root vegetables + other vegetables</b> (pairwise lift "
        "2.25) and <b>yogurt + tropical fruit</b> (pairwise lift 2.00), while <b>soda + whole milk</b> "
        "(lift 0.90) exhibits slight negative independence&#8212;confirming that shoppers buying "
        "carbonated soft drinks are less likely to buy fresh milk in the same basket.",
    )
    fig57 = _scaled_image(os.path.join(CHARTS_DIR, "top_items_lift_heatmap.png"), max_w=375)
    story.append(
        _mark_chapter(
            KeepTogether([fig57, Paragraph("Figure 5.7: Pairwise lift heatmap among the top 8 grocery items", styles["Caption"])]),
            "ch5",
        )
    )
    fig58 = _scaled_image(os.path.join(CHARTS_DIR, "top_rules_lift.png"), max_w=405)
    story.append(
        _mark_chapter(
            KeepTogether([fig58, Paragraph("Figure 5.8: Top 10 association rules ranked by lift", styles["Caption"])]),
            "ch5",
        )
    )

    add_p("ch5", "8. Working of the Web Application", "Heading2")
    add_p(
        "ch5",
        "The mined rule bundle was integrated into the Streamlit web application featuring three "
        "tabs: <b>Recommend</b>, <b>Data Insights</b>, and <b>Rule Explorer &amp; Performance</b>. "
        "Table 5.3 presents the cross-sell recommendations returned by the application across four "
        "representative customer basket scenarios.",
    )
    t53_rows = [
        [
            Paragraph("No.", styles["TableHeaderCenter"]),
            Paragraph("Customer Basket", styles["TableHeader"]),
            Paragraph("Top Recommendation", styles["TableHeader"]),
            Paragraph("Confidence", styles["TableHeaderCenter"]),
            Paragraph("Lift", styles["TableHeaderCenter"]),
        ],
        [
            Paragraph("1", styles["TableCellCenter"]),
            Paragraph("citrus fruit, other vegetables", styles["TableCell"]),
            Paragraph("root vegetables", styles["TableCell"]),
            Paragraph("35.9%", styles["TableCellCenter"]),
            Paragraph("3.30", styles["TableCellCenter"]),
        ],
        [
            Paragraph("2", styles["TableCellCenter"]),
            Paragraph("beef", styles["TableCell"]),
            Paragraph("root vegetables", styles["TableCell"]),
            Paragraph("33.1%", styles["TableCellCenter"]),
            Paragraph("3.04", styles["TableCellCenter"]),
        ],
        [
            Paragraph("3", styles["TableCellCenter"]),
            Paragraph("other vegetables, yogurt", styles["TableCell"]),
            Paragraph("root vegetables", styles["TableCell"]),
            Paragraph("29.7%", styles["TableCellCenter"]),
            Paragraph("2.73", styles["TableCellCenter"]),
        ],
        [
            Paragraph("4", styles["TableCellCenter"]),
            Paragraph("rolls/buns, sausage", styles["TableCell"]),
            Paragraph("soda", styles["TableCell"]),
            Paragraph("25.9%", styles["TableCellCenter"]),
            Paragraph("1.48", styles["TableCellCenter"]),
        ],
    ]
    story.append(
        _mark_chapter(
            _styled_table(
                t53_rows,
                [32, 168, 125, 68, 58],
                "Table 5.3: Live web application recommendations for four sample basket scenarios",
                styles,
            ),
            "ch5",
        )
    )
    add_p(
        "ch5",
        "As expected, meal-preparation baskets containing citrus fruit and vegetables or beef "
        "strongly trigger root vegetables (lift &gt; 3.0), whereas quick-snack baskets containing "
        "rolls/buns and sausage recommend soda. Figures 5.9 and 5.10 show the live screenshots "
        "of the Streamlit web application.",
    )
    fig59 = _scaled_image(os.path.join(CHARTS_DIR, "app_tab_recommend.png"), max_w=415, border=True)
    story.append(
        _mark_chapter(
            KeepTogether([fig59, Paragraph("Figure 5.9: Recommend tab of the Streamlit web application showing Scenario 1", styles["Caption"])]),
            "ch5",
        )
    )
    fig510 = _scaled_image(os.path.join(CHARTS_DIR, "app_tab_performance.png"), max_w=415, border=True)
    story.append(
        _mark_chapter(
            KeepTogether([fig510, Paragraph("Figure 5.10: Rule Explorer &amp; Performance tab of the web application", styles["Caption"])]),
            "ch5",
        )
    )

    add_p("ch5", "9. Discussion", "Heading2")
    add_p(
        "ch5",
        "The empirical results demonstrate that grocery purchasing behaviour follows clear, "
        "interpretable meal and lifestyle clusters. Fresh produce combinations&#8212;specifically "
        "citrus fruit, tropical fruit, root vegetables, and other vegetables&#8212;exhibit the "
        "highest mutual lift (3.02 to 3.30), while cultured dairy items such as curd and yogurt "
        "pair closely with whole milk (confidence 58.2%, lift 2.28). These findings directly "
        "fulfil Objectives 1, 3, and 5.",
    )
    add_p(
        "ch5",
        "From an algorithmic standpoint, verifying exact output parity across Apriori, FP-Growth, "
        "and Eclat confirms implementation correctness, while benchmarking explains how matrix "
        "sparsity governs runtime. On a 2.61%-dense transaction matrix, Eclat's compact TID-set "
        "intersections avoid both Apriori's candidate explosion at low support and FP-Growth's "
        "tree-construction overhead, achieving the lowest runtime at 0.5%&#8211;2.0% support.",
    )
    add_p(
        "ch5",
        "From a retail decision-making perspective, store managers should keep the following "
        "principles in mind when applying the rules:",
    )
    for b in [
        "<b>Prioritise Lift over raw Support:</b> Rules involving whole milk appear frequently by "
        "chance, whereas high-lift produce and dairy rules isolate genuine cross-sell synergy.",
        "<b>Bundle complementary meal ingredients:</b> Placing root vegetables adjacent to meat "
        "(beef) and citrus/tropical fruit counters aligns with observed cooking baskets.",
        "<b>Test promotions before store-wide rollout:</b> Association rules measure statistical "
        "co-occurrence rather than causal uplift; discount bundles should be A/B tested.",
    ]:
        story.append(_mark_chapter(_bullet(b, styles), "ch5"))
    story.append(PageBreak())

    # ==================================================================
    # CHAPTER 6: CONCLUSION & FUTURE SCOPE
    # ==================================================================
    story.append(_chapter_title("CONCLUSION &amp; FUTURE SCOPE", "ch6", styles))
    add_p(
        "ch6",
        f"The present study explored the theory, architecture, and implementation of a Market "
        f"Basket Analysis System using Association Rule Mining. Analysis of "
        f"{ds['total_transactions']:,} real-world grocery transactions across {ds['unique_items']} "
        f"unique items showed that 78.0% of shopping baskets contain multiple items (mean 4.41 "
        f"items), with whole milk, other vegetables, rolls/buns, soda, and yogurt leading purchase "
        f"volume.",
    )
    add_p(
        "ch6",
        f"Three classical frequent itemset algorithms&#8212;Apriori, FP-Growth, and Eclat&#8212;were "
        f"benchmarked across five minimum support thresholds. All three produced identical frequent "
        f"itemsets ({pm['frequent_itemsets_total']} itemsets at 1.0% support) and {pm['rules_generated']} "
        f"strong rules (confidence &gt;= 25.0%, lift &gt;= 1.0), with Eclat delivering the fastest "
        f"execution time ({bench[1]['eclat_ms']:.2f} ms at 1.0% support). The strongest rules "
        f"reached a lift of {pm['max_lift']:.2f} and confidence of {pm['max_confidence']*100:.1f}%, "
        f"revealing actionable synergies between fresh produce, meat, and dairy categories. "
        f"Packaging the rule base in a three-tab Streamlit application allows non-technical users "
        f"to query cross-sell suggestions in real time.",
    )
    add_p(
        "ch6",
        "Overall, the project concludes that association rule mining offers a transparent, "
        "mathematically sound, and computationally lightweight foundation for retail cross-selling "
        "and merchandising decisions built entirely with open-source tools.",
    )

    add_p("ch6", "Future Scope", "Heading2")
    add_p(
        "ch6",
        "The current implementation provides a clean foundation that can be extended along several "
        "practical directions:",
    )
    future_items = [
        (
            "1. High-Utility and Profit-Weighted Rule Mining",
            "Incorporate unit prices and profit margins so the system prioritises bundles that "
            "maximise gross margin rather than transaction count alone.",
        ),
        (
            "2. Multi-Level Taxonomy Mining",
            "Group the 169 SKUs into department hierarchies (e.g., Dairy, Produce, Bakery) to mine "
            "cross-category rules alongside item-level rules.",
        ),
        (
            "3. Temporal and Seasonal Basket Analysis",
            "Add transaction timestamps to detect weekday versus weekend purchasing shifts and "
            "seasonal holiday product affinities.",
        ),
        (
            "4. Sequential Pattern Mining",
            "Extend single-visit basket rules with algorithms such as PrefixSpan to model repeat "
            "purchases across consecutive customer visits.",
        ),
        (
            "5. Negative Association Rule Discovery",
            "Identify substitute products (lift &lt; 1, such as soda and whole milk) to avoid "
            "cannibalising promotions or placing competing items in the same bundle.",
        ),
        (
            "6. Automated Dynamic Threshold Selection",
            "Automatically tune minimum support per category so rare, high-margin specialty items "
            "are not pruned alongside low-margin staples.",
        ),
        (
            "7. Interactive Rule Graph Visualisation",
            "Render directed network graphs inside the web application to let store planners "
            "visually explore multi-hop product clusters.",
        ),
        (
            "8. Bulk CSV Upload and Batch Scoring",
            "Allow retailers to upload their own custom POS transaction CSV files directly in the "
            "Streamlit UI to re-mine rules on demand.",
        ),
        (
            "9. Relational Database and POS Integration",
            "Connect the pipeline to a SQL database matching the ER schema in Chapter 4 and expose "
            "recommendations via a REST API for checkout terminals.",
        ),
        (
            "10. A/B Testing of Merchandising Interventions",
            "Deploy top-lift cross-sell bundles in live store pilots and track uplift in average "
            "order value over control periods.",
        ),
    ]
    for f_title, f_desc in future_items:
        add_p("ch6", f_title, "Heading3")
        add_p("ch6", f_desc, "Body")
    story.append(PageBreak())

    # ==================================================================
    # CHAPTER 7: REFERENCES
    # ==================================================================
    story.append(_chapter_title("REFERENCES", "ch7", styles))

    refs = [
        (
            "A. Association Rule Mining Foundations &amp; Algorithms",
            [
                '1. Agrawal, R., Imieli&#324;ski, T., &amp; Swami, A. (1993). "Mining Association Rules between Sets of Items in Large Databases." <i>Proceedings of the ACM SIGMOD International Conference on Management of Data</i>, 207&#8211;216.',
                '2. Agrawal, R., &amp; Srikant, R. (1994). "Fast Algorithms for Mining Association Rules in Large Databases." <i>Proceedings of the 20th International Conference on Very Large Data Bases (VLDB)</i>, 487&#8211;499.',
                '3. Han, J., Pei, J., &amp; Yin, Y. (2000). "Mining Frequent Patterns without Candidate Generation." <i>Proceedings of the ACM SIGMOD International Conference on Management of Data</i>, 1&#8211;12.',
                '4. Zaki, M. J. (2000). "Scalable Algorithms for Association Mining." <i>IEEE Transactions on Knowledge and Data Engineering</i>, 12(3), 372&#8211;390.',
            ],
        ),
        (
            "B. Interestingness Measures &amp; Evaluation",
            [
                '5. Piatetsky-Shapiro, G. (1991). "Discovery, Analysis, and Presentation of Strong Rules." In <i>Knowledge Discovery in Databases</i>, AAAI/MIT Press, 229&#8211;248.',
                '6. Brin, S., Motwani, R., Ullman, J. D., &amp; Tsur, S. (1997). "Dynamic Itemset Counting and Implication Rules for Market Basket Data." <i>Proceedings of the ACM SIGMOD International Conference on Management of Data</i>, 255&#8211;264.',
                '7. Tan, P.-N., Kumar, V., &amp; Srivastava, J. (2004). "Selecting the Right Objective Measure for Association Analysis." <i>Information Systems</i>, 29(4), 293&#8211;313.',
            ],
        ),
        (
            "C. Retail Market Basket Applications",
            [
                "8. Berry, M. J. A., &amp; Linoff, G. S. (2004). <i>Data Mining Techniques: For Marketing, Sales, and Customer Relationship Management</i> (2nd ed.). Wiley.",
                '9. Chen, M.-C., Chiu, A.-L., &amp; Chang, H.-H. (2005). "Mining Changes in Customer Behavior in Retail Marketing." <i>Expert Systems with Applications</i>, 28(4), 773&#8211;781.',
                '10. Hahsler, M., Gr&#252;n, B., &amp; Hornik, K. (2005). "arules &#8211; A Computational Environment for Mining Association Rules and Frequent Item Sets." <i>Journal of Statistical Software</i>, 14(15), 1&#8211;25.',
                '11. Hahsler, M., Hornik, K., &amp; Reutterer, T. (2006). "Implications of Probabilistic Data Modeling for Mining Association Rules." In <i>From Data and Information Analysis to Knowledge Engineering</i>, Springer, 598&#8211;605.',
                '12. Raorane, A. A., Kulkarni, R. V., &amp; Jitkar, B. D. (2012). "Association Rule &#8211; Extracting Knowledge Using Market Basket Analysis." <i>Research Journal of Recent Sciences</i>, 1(2), 19&#8211;27.',
                "13. Lantz, B. (2013). <i>Machine Learning with R</i>. Packt Publishing.",
                '14. Kaur, M., &amp; Kang, S. (2016). "Market Basket Analysis: Identify the Changing Trends of Market Data Using Association Rule Mining." <i>Procedia Computer Science</i>, 85, 78&#8211;85.',
            ],
        ),
        (
            "D. Tools, Libraries &amp; Data Source",
            [
                '15. Hunter, J. D. (2007). "Matplotlib: A 2D Graphics Environment." <i>Computing in Science &amp; Engineering</i>, 9(3), 90&#8211;95.',
                '16. McKinney, W. (2010). "Data Structures for Statistical Computing in Python." <i>Proceedings of the 9th Python in Science Conference</i>, 56&#8211;61.',
                '17. Raschka, S. (2018). "MLxtend: Providing Machine Learning and Data Science Utilities and Extensions to Python\'s Scientific Computing Stack." <i>Journal of Open Source Software</i>, 3(24), 638.',
                '18. Waskom, M. L. (2021). "seaborn: Statistical Data Visualization." <i>Journal of Open Source Software</i>, 6(60), 3021.',
                "19. Streamlit. (2026). <i>Streamlit Documentation</i>. Snowflake Inc. https://docs.streamlit.io (accessed November 2026).",
                "20. Lantz, B. / Hahsler, M. (n.d.). <i>Groceries Transaction Dataset</i> (9,835 transactions, 169 items). Public GitHub repository: https://github.com/stedy/Machine-Learning-with-R-datasets (accessed November 2026).",
            ],
        ),
    ]
    for cat, items in refs:
        add_p("ch7", cat, "RefCat")
        for item in items:
            add_p("ch7", item, "RefItem")

    return story


def compile_pass(metrics: dict, styles: Dict[str, ParagraphStyle], index_ranges: Dict[str, str]) -> Tuple[Dict[str, str], int]:
    frame = Frame(
        72,
        62,
        A4[0] - 144,
        A4[1] - 134,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    doc = NumberedReportDoc(OUTPUT_PDF, pagesize=A4)
    doc.addPageTemplates([PageTemplate(id="ReportPage", frames=[frame], onPage=_draw_page_number)])
    story = build_story(metrics, styles, index_ranges)
    doc.build(story)

    computed: Dict[str, str] = {}
    keys = ["ch1", "ch2", "ch3", "ch4", "ch5", "ch6", "ch7"]
    total_rel = (doc.page - doc.numbered_start_pdf_page + 1) if doc.numbered_start_pdf_page else doc.page
    for idx, key in enumerate(keys):
        s = doc.chapter_starts.get(key, 0)
        if idx + 1 < len(keys):
            next_s = doc.chapter_starts.get(keys[idx + 1], s + 1)
            e = max(s, next_s - 1)
        else:
            e = max(s, total_rel)
        computed[key] = f"{s}-{e}" if s != e else f"{s}"
    return computed, doc.page


def main() -> None:
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)
    styles = build_styles()

    # Pass 1: discover exact chapter start/end page numbers
    computed_ranges, total_pages = compile_pass(metrics, styles, {})
    # Pass 2: rebuild with exact INDEX page ranges
    computed_ranges_2, total_pages_2 = compile_pass(metrics, styles, computed_ranges)

    print(f"Generated {OUTPUT_PDF} ({total_pages_2} total PDF pages)")
    print("Chapter page ranges (numbered from Chapter 1 = page 1):")
    for k, v in computed_ranges_2.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
