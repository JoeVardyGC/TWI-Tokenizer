#!/usr/bin/env python3
"""
generate_report_diagrams.py
===========================
Generates professional academic diagrams for Chapter 3 of the final year report:
1. System Architecture Diagram
2. Context-Level DFD (Level 0)
3. Level 1 Data Flow Diagram (DFD)
4. Use Case Diagram
5. Tokenization Algorithm Flowchart
"""

import os
from PIL import Image, ImageDraw, ImageFont

DIAGRAM_DIR = "/home/thejoevardy/Downloads/Twi Tokenizer/scratch/diagrams"
os.makedirs(DIAGRAM_DIR, exist_ok=True)

def get_font(size=14, bold=False):
    # Try standard TrueType fonts
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    ]
    for p in font_paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

def draw_rounded_rect(draw, box, radius, fill, outline, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def draw_arrow(draw, start, end, color=(37, 99, 235), width=2, arrow_size=8):
    x1, y1 = start
    x2, y2 = end
    draw.line([start, end], fill=color, width=width)
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    # arrow head
    xa = x2 - arrow_size * math.cos(angle - math.pi / 6)
    ya = y2 - arrow_size * math.sin(angle - math.pi / 6)
    xb = x2 - arrow_size * math.cos(angle + math.pi / 6)
    yb = y2 - arrow_size * math.sin(angle + math.pi / 6)
    draw.polygon([(x2, y2), (xa, ya), (xb, yb)], fill=color)

# 1. SYSTEM ARCHITECTURE DIAGRAM
def make_architecture_diagram():
    w, h = 1000, 680
    im = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(im)
    
    font_title = get_font(18, bold=True)
    font_header = get_font(14, bold=True)
    font_body = get_font(12, bold=False)
    font_body_bold = get_font(12, bold=True)

    # Title
    draw.text((w // 2, 25), "Figure 3.1: Layered System Architecture of Twi Tokenizer Suite", fill=(15, 23, 42), font=font_title, anchor="mt")

    layers = [
        ("Layer 1: Presentation & User Interface (Client Tier)", 
         ["• HTML5 & CSS3 Light Theme UI", "• Real-Time Visual Tokenizer Playground", "• 17k Corpus Explorer & Paginator", "• Live Benchmark & Metric Visualizer", "• Subword BPE Retraining Dropzone"],
         (239, 246, 255), (59, 130, 246), 70),
        
        ("Layer 2: Application & REST API Services (Controller Tier)",
         ["• Zero-Dependency Multithreaded HTTP Server (Port 8000)", "• POST /api/v1/tokenize & /api/v1/batch-tokenize", "• GET /api/v1/corpus (Pagination & Filter)", "• POST /api/v1/evaluate (Gold-Standard Benchmark)", "• POST /api/v1/train-subword (BPE Training API)"],
         (240, 253, 244), (34, 197, 94), 210),

        ("Layer 3: Core NLP Processing Engine (Business Logic Tier)",
         ["• Unicode NFC Normalization Module", "• Rule-Based Regex Scanner (Vowels, Currency, Decimals)", "• Subword Byte-Pair Encoding (BPE) Segmenter", "• Linguistic Token Classifier (Word, Entity, Number)", "• Evaluation & Benchmark Metric Engine (F1/Precision/Recall)"],
         (254, 243, 199), (217, 119, 6), 350),

        ("Layer 4: Data & Knowledge Persistence (Storage Tier)",
         ["• Production Corpus: 17,662 Sentences across 6 Domains (CSV/TXT)", "• Pre-trained BPE Subword Model (models/twi_bpe_model.json)", "• Gold-Standard Human-Annotated Benchmark (20 Test Sentences)", "• Export Converters (JSON, CSV, CoNLL-U Formats)"],
         (248, 250, 252), (100, 116, 139), 490)
    ]

    for title, items, fill_col, border_col, y in layers:
        draw_rounded_rect(draw, (60, y, w - 60, y + 110), 12, fill_col, border_col, 2)
        draw.text((80, y + 10), title, fill=border_col, font=font_header)
        
        # Draw items in 2 columns
        col1 = items[:3]
        col2 = items[3:]
        for idx, it in enumerate(col1):
            draw.text((90, y + 38 + idx * 22), it, fill=(30, 41, 59), font=font_body)
        for idx, it in enumerate(col2):
            draw.text((540, y + 38 + idx * 22), it, fill=(30, 41, 59), font=font_body)

    # Inter-layer connector arrows
    draw_arrow(draw, (w // 2, 182), (w // 2, 208), (100, 116, 139), 2)
    draw_arrow(draw, (w // 2, 322), (w // 2, 348), (100, 116, 139), 2)
    draw_arrow(draw, (w // 2, 462), (w // 2, 488), (100, 116, 139), 2)

    # Outer border
    draw_rounded_rect(draw, (20, 10, w - 20, h - 15), 16, None, (203, 213, 225), 1)

    out_path = os.path.join(DIAGRAM_DIR, "fig_3_1_architecture.png")
    im.save(out_path)
    print("Saved:", out_path)
    return out_path

# 2. CONTEXT LEVEL DFD (LEVEL 0)
def make_context_dfd():
    w, h = 900, 520
    im = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(im)

    font_title = get_font(18, bold=True)
    font_box_title = get_font(14, bold=True)
    font_body = get_font(11, bold=False)

    draw.text((w // 2, 20), "Figure 3.2: Context-Level Data Flow Diagram (DFD Level 0)", fill=(15, 23, 42), font=font_title, anchor="mt")

    # Central System Bubble
    draw_rounded_rect(draw, (320, 180, 580, 340), 24, (239, 246, 255), (37, 99, 235), 3)
    draw.text((450, 235), "0.0\nTwi NLP Tokenizer\n& Suite System", fill=(30, 58, 138), font=font_box_title, align="center", anchor="mm")

    # External Entity 1: End User / Linguist (Left)
    draw_rounded_rect(draw, (40, 190, 200, 330), 10, (241, 245, 249), (71, 85, 105), 2)
    draw.text((120, 260), "End User /\nAkan Linguist", fill=(15, 23, 42), font=font_box_title, align="center", anchor="mm")

    # External Entity 2: NLP Application / Researcher (Right)
    draw_rounded_rect(draw, (700, 190, 860, 330), 10, (241, 245, 249), (71, 85, 105), 2)
    draw.text((780, 260), "External NLP App\n/ Researcher", fill=(15, 23, 42), font=font_box_title, align="center", anchor="mm")

    # Arrows Left -> Center
    draw_arrow(draw, (200, 225), (320, 225), (37, 99, 235), 2)
    draw.text((260, 210), "Raw Twi Text Input", fill=(30, 41, 59), font=font_body, anchor="mm")

    draw_arrow(draw, (200, 295), (320, 295), (37, 99, 235), 2)
    draw.text((260, 280), "Model Training Dataset", fill=(30, 41, 59), font=font_body, anchor="mm")

    # Arrows Center -> Left
    draw_arrow(draw, (320, 260), (200, 260), (5, 150, 105), 2)
    draw.text((260, 245), "Visual Token Chips & Metrics", fill=(5, 150, 105), font=font_body, anchor="mm")

    # Arrows Right -> Center
    draw_arrow(draw, (700, 225), (580, 225), (37, 99, 235), 2)
    draw.text((640, 210), "REST API Tokenize Request", fill=(30, 41, 59), font=font_body, anchor="mm")

    draw_arrow(draw, (700, 295), (580, 295), (37, 99, 235), 2)
    draw.text((640, 280), "Corpus Query Request", fill=(30, 41, 59), font=font_body, anchor="mm")

    # Arrows Center -> Right
    draw_arrow(draw, (580, 260), (700, 260), (5, 150, 105), 2)
    draw.text((640, 245), "Structured JSON/CoNLL-U Tokens", fill=(5, 150, 105), font=font_body, anchor="mm")

    # Outer border
    draw_rounded_rect(draw, (15, 10, w - 15, h - 15), 16, None, (203, 213, 225), 1)

    out_path = os.path.join(DIAGRAM_DIR, "fig_3_2_context_dfd.png")
    im.save(out_path)
    print("Saved:", out_path)
    return out_path

# 3. LEVEL 1 DFD
def make_level1_dfd():
    w, h = 950, 620
    im = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(im)

    font_title = get_font(18, bold=True)
    font_box_title = get_font(13, bold=True)
    font_body = get_font(11, bold=False)

    draw.text((w // 2, 20), "Figure 3.3: Level 1 Data Flow Diagram (DFD Level 1)", fill=(15, 23, 42), font=font_title, anchor="mt")

    # 4 Processes
    p1 = (80, 120, 280, 220)
    p2 = (380, 120, 580, 220)
    p3 = (680, 120, 880, 220)
    p4 = (230, 360, 430, 460)
    p5 = (530, 360, 730, 460)

    draw_rounded_rect(draw, p1, 16, (239, 246, 255), (37, 99, 235), 2)
    draw.text((180, 170), "1.0\nNFC Unicode\nNormalization", fill=(30, 58, 138), font=font_box_title, align="center", anchor="mm")

    draw_rounded_rect(draw, p2, 16, (240, 253, 244), (34, 197, 94), 2)
    draw.text((480, 170), "2.0\nRule-Based Regex\nScanning & Classify", fill=(20, 83, 45), font=font_box_title, align="center", anchor="mm")

    draw_rounded_rect(draw, p3, 16, (254, 243, 199), (217, 119, 6), 2)
    draw.text((780, 170), "3.0\nSubword BPE\nEncoding & Merging", fill=(120, 53, 15), font=font_box_title, align="center", anchor="mm")

    draw_rounded_rect(draw, p4, 16, (248, 250, 252), (100, 116, 139), 2)
    draw.text((330, 410), "4.0\nCorpus Query &\nPagination Engine", fill=(15, 23, 42), font=font_box_title, align="center", anchor="mm")

    draw_rounded_rect(draw, p5, 16, (253, 242, 248), (219, 39, 119), 2)
    draw.text((630, 410), "5.0\nGold Benchmark\nEvaluation Suite", fill=(131, 24, 67), font=font_box_title, align="center", anchor="mm")

    # Connectors
    draw_arrow(draw, (280, 170), (380, 170), (37, 99, 235), 2)
    draw.text((330, 155), "Normalized Text", fill=(71, 85, 105), font=font_body, anchor="mm")

    draw_arrow(draw, (580, 170), (680, 170), (37, 99, 235), 2)
    draw.text((630, 155), "Base Tokens", fill=(71, 85, 105), font=font_body, anchor="mm")

    # Arrow from P1 down to P4
    draw_arrow(draw, (180, 220), (280, 360), (100, 116, 139), 2)

    # Arrow from P2 down to P5
    draw_arrow(draw, (480, 220), (580, 360), (100, 116, 139), 2)

    # Data Store at bottom: 17k Corpus & BPE Model
    draw_rounded_rect(draw, (200, 520, 760, 580), 8, (241, 245, 249), (51, 65, 85), 2)
    draw.text((480, 550), "D1: Multi-Domain Corpus (17,662 Rows) & BPE Model (2,000 Vocab)", fill=(15, 23, 42), font=font_box_title, align="center", anchor="mm")

    draw_arrow(draw, (330, 460), (330, 520), (51, 65, 85), 2)
    draw_arrow(draw, (630, 460), (630, 520), (51, 65, 85), 2)

    # Outer border
    draw_rounded_rect(draw, (15, 10, w - 15, h - 15), 16, None, (203, 213, 225), 1)

    out_path = os.path.join(DIAGRAM_DIR, "fig_3_3_level1_dfd.png")
    im.save(out_path)
    print("Saved:", out_path)
    return out_path

# 4. USE CASE DIAGRAM
def make_usecase_diagram():
    w, h = 900, 620
    im = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(im)

    font_title = get_font(18, bold=True)
    font_actor = get_font(13, bold=True)
    font_uc = get_font(12, bold=False)

    draw.text((w // 2, 20), "Figure 3.4: Use Case Diagram for Twi Tokenizer Suite", fill=(15, 23, 42), font=font_title, anchor="mt")

    # Actors: User (Left), Developer / NLP Researcher (Right)
    draw_rounded_rect(draw, (30, 240, 160, 380), 12, (241, 245, 249), (71, 85, 105), 2)
    draw.text((95, 310), "Student /\nAkan Linguist\n(User)", fill=(15, 23, 42), font=font_actor, align="center", anchor="mm")

    draw_rounded_rect(draw, (740, 240, 870, 380), 12, (241, 245, 249), (71, 85, 105), 2)
    draw.text((805, 310), "Software Dev /\nNLP Engineer\n(Client)", fill=(15, 23, 42), font=font_actor, align="center", anchor="mm")

    # System boundary box
    draw_rounded_rect(draw, (200, 70, 700, 580), 16, (248, 250, 252), (148, 163, 184), 2)
    draw.text((450, 95), "Twi Tokenizer System Boundary", fill=(71, 85, 105), font=font_actor, anchor="mm")

    use_cases = [
        (130, "Input Twi Text & Click Presets"),
        (190, "Insert Special Twi Vowels (ɛ, ɔ, Ɛ, Ɔ, GH₵)"),
        (250, "Select Engine (Rule-Based vs Subword BPE)"),
        (310, "Export Tokens (JSON, CSV, CoNLL-U)"),
        (370, "Search & Paginate 17k Multi-Domain Corpus"),
        (430, "Upload Dataset & Train Custom Subword Model"),
        (490, "Execute Real-Time Gold Benchmark Evaluation"),
        (540, "Integrate via REST API & CLI")
    ]

    for y, uc_text in use_cases:
        draw_rounded_rect(draw, (230, y - 18, 670, y + 18), 18, (255, 255, 255), (37, 99, 235), 2)
        draw.text((450, y), uc_text, fill=(30, 58, 138), font=font_uc, anchor="mm")

        # Lines to Actors
        if y <= 490:
            draw.line([(160, 310), (230, y)], fill=(148, 163, 184), width=1)
        if y >= 310:
            draw.line([(670, y), (740, 310)], fill=(148, 163, 184), width=1)

    # Outer border
    draw_rounded_rect(draw, (15, 10, w - 15, h - 15), 16, None, (203, 213, 225), 1)

    out_path = os.path.join(DIAGRAM_DIR, "fig_3_4_use_case.png")
    im.save(out_path)
    print("Saved:", out_path)
    return out_path

# 5. TOKENIZATION FLOWCHART
def make_flowchart():
    w, h = 850, 750
    im = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(im)

    font_title = get_font(18, bold=True)
    font_box_title = get_font(13, bold=True)
    font_body = get_font(11, bold=False)

    draw.text((w // 2, 20), "Figure 3.5: Execution Flowchart of the Twi Tokenizer Engine", fill=(15, 23, 42), font=font_title, anchor="mt")

    steps = [
        ("Start: Raw Twi String Input", (250, 70, 600, 120), (239, 246, 255), (37, 99, 235), 20),
        ("Step 1: Unicode NFC Normalization (unicodedata.normalize)", (200, 150, 650, 200), (241, 245, 249), (71, 85, 105), 10),
        ("Step 2: Engine Mode Check: Rule-Based or Subword (BPE)?", (180, 230, 670, 290), (254, 243, 199), (217, 119, 6), 14),
        ("Branch A (Rule): Match Regex Patterns (Vowels, GH₵, Decimals, Elisions)", (80, 330, 420, 410), (240, 253, 244), (34, 197, 94), 10),
        ("Branch B (BPE): Query Learned Merge Rules & Segment to Subwords", (440, 330, 770, 410), (253, 242, 248), (219, 39, 119), 10),
        ("Step 3: Token Feature Classification (Twi Vowel, Number, Currency, Word, Punct)", (150, 450, 700, 510), (248, 250, 252), (100, 116, 139), 10),
        ("Step 4: Compute Latency & Generate Structured Token Objects", (180, 540, 670, 600), (239, 246, 255), (37, 99, 235), 10),
        ("End: Render Visual Token Chips & Return API JSON Response", (220, 630, 630, 680), (240, 253, 244), (22, 163, 74), 20),
    ]

    for label, box, fill_col, border_col, radius in steps:
        draw_rounded_rect(draw, box, radius, fill_col, border_col, 2)
        bx = (box[0] + box[2]) // 2
        by = (box[1] + box[3]) // 2
        draw.text((bx, by), label, fill=(15, 23, 42), font=font_box_title, align="center", anchor="mm")

    # Draw flow arrows
    draw_arrow(draw, (425, 120), (425, 150))
    draw_arrow(draw, (425, 200), (425, 230))
    
    # Split from Step 2 to Branch A & Branch B
    draw_arrow(draw, (320, 290), (250, 330))
    draw_arrow(draw, (530, 290), (600, 330))

    # Merge from Branch A & B into Step 3
    draw_arrow(draw, (250, 410), (350, 450))
    draw_arrow(draw, (600, 410), (500, 450))

    draw_arrow(draw, (425, 510), (425, 540))
    draw_arrow(draw, (425, 600), (425, 630))

    # Outer border
    draw_rounded_rect(draw, (15, 10, w - 15, h - 15), 16, None, (203, 213, 225), 1)

    out_path = os.path.join(DIAGRAM_DIR, "fig_3_5_flowchart.png")
    im.save(out_path)
    print("Saved:", out_path)
    return out_path

if __name__ == "__main__":
    make_architecture_diagram()
    make_context_dfd()
    make_level1_dfd()
    make_usecase_diagram()
    make_flowchart()
    print("All diagrams generated successfully.")
