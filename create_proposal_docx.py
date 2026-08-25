"""
create_proposal_docx.py
=======================
Generates a professional, university-formatted Microsoft Word (.docx) proposal
for Listowell Nana Gyasi (Index No: 052341360210), Kumasi Technical University.
"""

import os
import zipfile
import html
from xml.sax.saxutils import escape

def make_p(text="", style=None, bold=False, italic=False, size=24, align=None, space_after=120, space_before=0):
    """Generate a single paragraph XML element."""
    p_pr = ["<w:pPr>"]
    if style:
        p_pr.append(f'<w:pStyle w:val="{style}"/>')
    if align:
        p_pr.append(f'<w:jc w:val="{align}"/>')
    p_pr.append(f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="360" w:lineRule="auto"/>')
    p_pr.append("</w:pPr>")
    
    if not text:
        return f"<w:p>{''.join(p_pr)}</w:p>"

    r_pr = ["<w:rPr>"]
    if bold:
        r_pr.append("<w:b/>")
    if italic:
        r_pr.append("<w:i/>")
    if size:
        r_pr.append(f'<w:sz w:val="{size}"/>')
        r_pr.append(f'<w:szCs w:val="{size}"/>')
    r_pr.append('<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>')
    r_pr.append("</w:rPr>")

    escaped_text = escape(text)
    r_xml = f"<w:r>{''.join(r_pr)}<w:t xml:space=\"preserve\">{escaped_text}</w:t></w:r>"
    return f"<w:p>{''.join(p_pr)}{r_xml}</w:p>"

def make_heading(text, level=1):
    if level == 1:
        return make_p(text, bold=True, size=28, space_before=240, space_after=120)
    elif level == 2:
        return make_p(text, bold=True, size=26, space_before=180, space_after=100)
    else:
        return make_p(text, bold=True, italic=True, size=24, space_before=120, space_after=80)

def make_bullet(text, bold_prefix=""):
    p_pr = (
        '<w:pPr>'
        '<w:pStyle w:val="ListBullet"/>'
        '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
        '<w:spacing w:before="40" w:after="80" w:line="360" w:lineRule="auto"/>'
        '</w:pPr>'
    )
    runs = []
    if bold_prefix:
        runs.append(
            '<w:r>'
            '<w:rPr><w:b/><w:sz w:val="24"/><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(bold_prefix)}</w:t>'
            '</w:r>'
        )
    runs.append(
        '<w:r>'
        '<w:rPr><w:sz w:val="24"/><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr>'
        f'<w:t xml:space="preserve">{escape(text)}</w:t>'
        '</w:r>'
    )
    return f'<w:p>{p_pr}{"".join(runs)}</w:p>'

def make_table(headers, rows, col_widths=None):
    """Generate a clean styled table XML."""
    tbl_pr = (
        '<w:tblPr>'
        '<w:tblW w:w="9500" w:type="dxa"/>'
        '<w:tblBorders>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="2B3A42"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="2B3A42"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="D3D3D3"/>'
        '<w:insideV w:val="none"/>'
        '<w:left w:val="none"/>'
        '<w:right w:val="none"/>'
        '</w:tblBorders>'
        '<w:tblCellMar>'
        '<w:top w:w="120" w:type="dxa"/>'
        '<w:left w:w="160" w:type="dxa"/>'
        '<w:bottom w:w="120" w:type="dxa"/>'
        '<w:right w:w="160" w:type="dxa"/>'
        '</w:tblCellMar>'
        '</w:tblPr>'
    )

    tr_list = []
    
    # Header row
    hdr_cells = []
    for i, h in enumerate(headers):
        w_val = f' w:w="{col_widths[i]}"' if col_widths else ''
        cell = (
            f'<w:tc><w:tcPr><w:tcW{w_val} w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="EBF2F7"/></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:before="60" w:after="60"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:sz w:val="22"/><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr>'
            f'<w:t>{escape(h)}</w:t></w:r></w:p></w:tc>'
        )
        hdr_cells.append(cell)
    tr_list.append(f'<w:tr><w:trPr><w:tblHeader/></w:trPr>{"".join(hdr_cells)}</w:tr>')

    # Data rows
    for row in rows:
        row_cells = []
        for i, c in enumerate(row):
            w_val = f' w:w="{col_widths[i]}"' if col_widths else ''
            cell = (
                f'<w:tc><w:tcPr><w:tcW{w_val} w:type="dxa"/></w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:before="60" w:after="60"/></w:pPr>'
                f'<w:r><w:rPr><w:sz w:val="22"/><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr>'
                f'<w:t>{escape(str(c))}</w:t></w:r></w:p></w:tc>'
            )
            row_cells.append(cell)
        tr_list.append(f'<w:tr>{"".join(row_cells)}</w:tr>')

    return f'<w:tbl>{tbl_pr}{"".join(tr_list)}</w:tbl>'

def generate_document_xml():
    body = []

    # ==================== COVER / TITLE PAGE ====================
    body.append(make_p("KUMASI TECHNICAL UNIVERSITY", bold=True, size=32, align="center", space_before=100, space_after=60))
    body.append(make_p("FACULTY OF APPLIED SCIENCE AND TECHNOLOGY", bold=True, size=26, align="center", space_after=60))
    body.append(make_p("DEPARTMENT OF COMPUTER SCIENCE", bold=True, size=24, align="center", space_after=360))

    body.append(make_p("PROJECT PROPOSAL", bold=True, size=28, align="center", space_after=180))
    body.append(make_p("TOPIC:", bold=True, size=24, align="center", space_after=80))
    body.append(make_p("DEVELOPMENT OF A TWI TOKENIZER FOR NATURAL LANGUAGE PROCESSING APPLICATIONS IN GHANA", bold=True, size=28, align="center", space_after=400))

    body.append(make_p("BY", bold=True, size=22, align="center", space_after=120))
    body.append(make_p("LISTOWELL NANA GYASI", bold=True, size=26, align="center", space_after=60))
    body.append(make_p("INDEX NUMBER: 052341360210", bold=True, size=24, align="center", space_after=60))
    body.append(make_p("PROGRAM: BTECH COMPUTER TECHNOLOGY", size=22, align="center", space_after=400))

    body.append(make_p("PROPOSED SUPERVISOR:", bold=True, size=22, align="center", space_after=60))
    body.append(make_p("DR. MAVIS SARAH GYIMAH", bold=True, size=24, align="center", space_after=360))

    body.append(make_p("A Project Proposal Submitted to the Department of Computer Science, Faculty of Applied Science and Technology, Kumasi Technical University, in Partial Fulfilment of the Requirements for the Award of the Degree of Bachelor of Technology (BTech) in Computer Technology.", italic=True, size=22, align="center", space_after=300))
    body.append(make_p("MAY 2026", bold=True, size=24, align="center", space_after=200))

    # Page Break
    body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    # ==================== 1. INTRODUCTION ====================
    body.append(make_heading("1. INTRODUCTION AND BACKGROUND OF THE STUDY", level=1))
    body.append(make_p(
        "Natural Language Processing (NLP), a subfield of Artificial Intelligence (AI) and computational linguistics, focuses on enabling computational systems to understand, interpret, process, and generate human language. Over the past decade, NLP has achieved remarkable breakthroughs, powering modern technologies such as machine translation, conversational AI, voice assistants, information retrieval, and text summarisation."
    ))
    body.append(make_p(
        "However, these computational advancements have predominantly benefited high-resource languages such as English, French, and Mandarin, which possess vast digital archives and established processing tools. In contrast, African languages—including Twi, a principal dialect of the Akan language family spoken by over 9 million people in Ghana—remain underrepresented and classified as low-resource languages in computational linguistics."
    ))
    body.append(make_p(
        "Tokenization is the foundational first stage of any NLP pipeline. It is the process of breaking continuous text into discrete, meaningful linguistic units called tokens (words, numbers, punctuation, and symbols). Downstream models, from Part-of-Speech taggers to Large Language Models (LLMs), depend entirely on tokenization fidelity. Generic tokenizers (such as NLTK, spaCy, and default Hugging Face models) were engineered for English orthography and break on Twi text by corrupting open vowels (ɛ, ɔ, Ɛ, Ɔ), fragmenting decimals (3.5), and mishandling Ghanaian currencies (GH₵50) and contractions (m'ani). This study develops a specialized Twi Tokenization Suite to resolve these fundamental barriers."
    ))

    # ==================== 2. PROBLEM STATEMENT ====================
    body.append(make_heading("2. STATEMENT OF THE PROBLEM", level=1))
    body.append(make_p(
        "Despite Twi being the most widely spoken indigenous language in Ghana across education, media, commerce, and governance, computational resources for processing Twi text remain severely constrained. Existing NLP tokenizers make structural assumptions that fail on Twi orthography in the following specific ways:"
    ))
    body.append(make_bullet(" The open front vowel 'ɛ/Ɛ' (U+025B/U+0190) and open back vowel 'ɔ/Ɔ' (U+0254/U+0186) are frequently stripped, escaped, or mistakenly split from word stems, altering lexical meaning.", bold_prefix="1. Orthographic Corruption: "))
    body.append(make_bullet(" Decimals (e.g. '3.5 kg' split into '3', '.', '5') and repeated punctuation marks ('Wow!!!') are fragmented.", bold_prefix="2. Numeric & Punctuation Distortions: "))
    body.append(make_bullet(" Ghanaian Cedi notations ('GH₵50', 'GH¢ 100') and apostrophe contractions ('m'ani', 'w'ase') are segmented improperly.", bold_prefix="3. Cultural & Contraction Blindness: "))
    body.append(make_bullet(" Because tokenization is the foundational layer in NLP, errors at this stage propagate to machine translation, sentiment analysis, speech transcription, and search indexing.", bold_prefix="4. Downstream Error Propagation: "))
    body.append(make_p(
        "Without an accurate, Twi-aware tokenizer, building reliable Twi language applications remains impossible. There is an urgent need to engineer a dedicated, high-precision tokenizer for Twi."
    ))

    # ==================== 3. AIM & OBJECTIVES ====================
    body.append(make_heading("3. AIM AND OBJECTIVES OF THE STUDY", level=1))
    body.append(make_heading("3.1 Aim", level=2))
    body.append(make_p(
        "The primary aim of this study is to design, develop, and evaluate a specialized, high-performance Rule-Based and Subword (BPE) Tokenizer for the Twi (Akan) language to serve as a standard preprocessing toolkit for NLP applications in Ghana."
    ))
    body.append(make_heading("3.2 Specific Objectives", level=2))
    body.append(make_bullet(" Study the linguistic characteristics, vowel systems (ɛ, ɔ), compound structures, and punctuation conventions of Twi relevant to computational tokenization.", bold_prefix="Objective 1: "))
    body.append(make_bullet(" Assemble and preprocess a representative multi-domain Twi corpus (90 starter sentences) alongside a 20-sentence hand-checked gold-standard evaluation set.", bold_prefix="Objective 2: "))
    body.append(make_bullet(" Design a rule-based tokenization algorithm with Unicode NFC normalization, vowel preservation, decimal integrity, and Ghanaian currency recognition.", bold_prefix="Objective 3: "))
    body.append(make_bullet(" Implement the tokenizer in Python with dual engines (Regular Expressions and State-Machine Scanner) and build a Byte-Pair Encoding (BPE) subword training pipeline.", bold_prefix="Objective 4: "))
    body.append(make_bullet(" Evaluate tokenizer performance using Exact Sentence Accuracy, Precision, Recall, F1-Score, and Processing Latency against the gold standard.", bold_prefix="Objective 5: "))
    body.append(make_bullet(" Develop a Command-Line Interface (CLI), REST API microservice, and interactive Web Playground UI for easy adoption by developers and researchers.", bold_prefix="Objective 6: "))

    # ==================== 4. RESEARCH QUESTIONS ====================
    body.append(make_heading("4. RESEARCH QUESTIONS", level=1))
    body.append(make_bullet(" What specific linguistic and orthographic features of Twi cause generic NLP tokenizers to fail?", bold_prefix="RQ 1: "))
    body.append(make_bullet(" How can a deterministic rule-based algorithm be structured to preserve Twi vowels (ɛ, ɔ, Ɛ, Ɔ), decimals, and currency symbols with near-zero latency?", bold_prefix="RQ 2: "))
    body.append(make_bullet(" What level of tokenization accuracy, precision, recall, and F1-score can the developed tokenizer achieve against a hand-annotated gold standard?", bold_prefix="RQ 3: "))
    body.append(make_bullet(" How does the developed Twi tokenizer quantitatively compare with existing generic tools like NLTK?", bold_prefix="RQ 4: "))
    body.append(make_bullet(" How can subword Byte-Pair Encoding (BPE) be trained to prepare Twi text for modern Large Language Models (LLMs)?", bold_prefix="RQ 5: "))

    # ==================== 5. SIGNIFICANCE ====================
    body.append(make_heading("5. SIGNIFICANCE AND JUSTIFICATION OF THE STUDY", level=1))
    body.append(make_bullet(" Provides documented computational tools and reproducibility benchmarks for Akan/Twi language processing.", bold_prefix="Academic Contribution: "))
    body.append(make_bullet(" Provides Ghanaian developers and institutions with an open-source Python library ('twi-tokenizer'), CLI ('twi-tok'), and REST API for immediate integration.", bold_prefix="Technological Infrastructure: "))
    body.append(make_bullet(" Enables English-Twi machine translation, automated transcription of Twi radio broadcasts, banking/telecom chatbots, and educational spelling/grammar tools.", bold_prefix="Downstream AI Enablement: "))
    body.append(make_bullet(" Promotes digital inclusion and preserves Akan cultural heritage in the artificial intelligence era.", bold_prefix="Socio-Cultural Impact: "))

    # ==================== 6. SCOPE & LIMITATIONS ====================
    body.append(make_heading("6. SCOPE AND DELIMITATIONS", level=1))
    body.append(make_p(
        "Scope: The project covers Asante Twi and Akuapem Twi orthographies, Unicode NFC normalization, rule-based word and punctuation segmentation, subword BPE model training, REST API microservices, and an interactive Web UI."
    ))
    body.append(make_p(
        "Delimitations: The study focuses strictly on the tokenization (preprocessing) phase of NLP and does not attempt full downstream semantic modeling or speech synthesis, though it produces the token streams necessary for those models."
    ))

    # ==================== 7. METHODOLOGY ====================
    body.append(make_heading("7. RESEARCH METHODOLOGY AND SYSTEM DESIGN", level=1))
    body.append(make_p(
        "The project follows a structured engineering lifecycle combined with empirical linguistic evaluation:"
    ))
    body.append(make_bullet(" Collect 90 multi-domain sentences (conversational, news, religious, educational, storybook, mixed) and a 20-sentence gold-standard evaluation set.", bold_prefix="1. Data Collection & Preprocessing: "))
    body.append(make_bullet(" Implement 8 linguistic rules covering whitespace splitting, punctuation isolation, vowel preservation (ɛ, ɔ, Ɛ, Ɔ), decimal numbers (3.5), repeated punctuation (Wow!!!), currency (GH₵50), contractions (m'ani), and compounds (Twi-Akan).", bold_prefix="2. Rule Formulation: "))
    body.append(make_bullet(" Dual-engine Python implementation with high-speed compiled regular expressions and character-by-character state-machine scanner.", bold_prefix="3. Dual Engine Architecture: "))
    body.append(make_bullet(" Statistical Byte-Pair Encoding subword vocabulary learner for Hugging Face Transformer readiness.", bold_prefix="4. Subword BPE Pipeline: "))
    body.append(make_bullet(" Precision, Recall, F1-Score, Exact Accuracy, and Latency measurement.", bold_prefix="5. Empirical Metrics: "))

    # Add evaluation targets table
    headers_eval = ["Evaluation Metric", "Target Standard", "Measured Prototype Benchmark"]
    rows_eval = [
        ["Exact Sentence Accuracy", ">= 85.0%", "90.0% (95.0% w/ compound preserve)"],
        ["Macro Precision", ">= 90.0%", "95.86%"],
        ["Macro Recall", ">= 90.0%", "97.75%"],
        ["Macro F1-Score", ">= 90.0%", "96.67%"],
        ["Mean Latency per Sentence", "< 1.00 ms", "0.0152 ms (Ultra-Fast)"]
    ]
    body.append(make_table(headers_eval, rows_eval, [3000, 3000, 3500]))
    body.append(make_p("", space_after=120))

    # ==================== 8. WORK PLAN ====================
    body.append(make_heading("8. PROJECT WORK PLAN AND SCHEDULE", level=1))
    headers_plan = ["Phase", "Milestone / Activity", "Duration", "Deliverables"]
    rows_plan = [
        ["Phase 1", "Proposal defense & Twi linguistic analysis", "Weeks 1 - 2", "Approved Proposal & Review"],
        ["Phase 2", "Corpus compilation & gold-standard set", "Weeks 3 - 4", "data/twi_corpus.csv, gold JSON"],
        ["Phase 3", "Rule-based engine & scanner implementation", "Weeks 5 - 6", "twi_tokenizer/rule_based.py"],
        ["Phase 4", "ML Subword (BPE) model pipeline", "Weeks 7 - 8", "twi_tokenizer/ml_subword.py"],
        ["Phase 5", "CLI packaging & REST API microservice", "Weeks 9 - 10", "twi_tokenizer/cli.py, api/app.py"],
        ["Phase 6", "Web Playground UI, evaluation & report", "Weeks 11 - 12", "Web App & Final Thesis Report"]
    ]
    body.append(make_table(headers_plan, rows_plan, [1200, 3200, 1800, 3300]))
    body.append(make_p("", space_after=120))

    # ==================== 9. RESOURCES ====================
    body.append(make_heading("9. REQUIRED RESOURCES AND BUDGET", level=1))
    headers_res = ["Item / Resource", "Description / Specification", "Estimated Cost (GH₵)"]
    rows_res = [
        ["Development Hardware", "Core i3/Ryzen 3 Laptop, 8GB RAM", "Existing Student Resource"],
        ["Software & Development Tools", "Python 3.10+, VS Code, Git (Open Source)", "GH₵ 0.00 (Free)"],
        ["Data Collection & Transcripts", "Public domain Twi texts, GBC/GNA transcripts", "GH₵ 150.00"],
        ["Documentation & Final Binding", "Proposal printing, binding & thesis report copies", "GH₵ 250.00"],
        ["Total Estimated Budget", "Covers materials, printing, and data acquisition", "GH₵ 400.00"]
    ]
    body.append(make_table(headers_res, rows_res, [3000, 4200, 2300]))
    body.append(make_p("", space_after=120))

    # ==================== 10. EXPECTED DELIVERABLES ====================
    body.append(make_heading("10. EXPECTED DELIVERABLES", level=1))
    body.append(make_bullet(" Production Python package ('twi-tokenizer') implementing rule-based and BPE tokenization.", bold_prefix="1. Core Library: "))
    body.append(make_bullet(" 90-sentence Twi starter corpus across 6 categories and 20 gold-standard evaluation sentences.", bold_prefix="2. Annotated Corpus: "))
    body.append(make_bullet(" Interactive Web Playground with live glowing token chips, inspector, and JSON/CSV/CoNLL-U export.", bold_prefix="3. Web Application: "))
    body.append(make_bullet(" Terminal CLI tool ('twi-tok') and FastAPI REST API microservice.", bold_prefix="4. Developer Tools: "))
    body.append(make_bullet(" Comprehensive academic dissertation report submitted to Kumasi Technical University.", bold_prefix="5. Thesis Dissertation: "))

    # ==================== 11. REFERENCES ====================
    body.append(make_heading("11. REFERENCES (APA 7th Edition)", level=1))
    refs = [
        "Agyepong, D. P. (2017). The structure of Akan. Legon: Department of Linguistics, University of Ghana.",
        "Bird, S., Klein, E., & Loper, E. (2009). Natural language processing with Python. O'Reilly Media.",
        "Dolatian, H., & Rawski, J. (2020). Morphological analysis and tokenization for low-resource languages. Proceedings of LREC 2020, 452–460.",
        "Honnibal, M., & Montani, I. (2017). spaCy 2: Natural language understanding. Explosion AI.",
        "Marivate, V., & Sefara, T. (2020). Improving African language processing through low-resource text classification. arXiv preprint arXiv:2004.00783.",
        "Nekoto, W., Marivate, V., et al. (2020). Participatory research for low-resource natural language processing: A case study in African languages. Findings of EMNLP 2020, 2144–2160.",
        "Sennrich, R., Haddow, B., & Birch, A. (2016). Neural machine translation of rare words with subword units. Proceedings of ACL 2016, 1715–1725.",
        "Webster, J. J., & Kit, C. (1992). Tokenization as the initial phase in NLP. COLING 1992, 1106–1110."
    ]
    for r in refs:
        body.append(make_p(r, size=22, space_after=80))

    # ==================== SIGNATURES ====================
    body.append(make_p("", space_before=200, space_after=100))
    body.append(make_heading("12. APPROVAL AND SUBMISSION SIGNATURES", level=1))
    body.append(make_p("Student Name: Listowell Nana Gyasi", bold=True, size=24, space_after=40))
    body.append(make_p("Index Number: 052341360210", bold=True, size=24, space_after=40))
    body.append(make_p("Signature: _________________________________        Date: ________________________", size=24, space_after=200))

    body.append(make_p("Supervisor Name: Dr. Mavis Sarah Gyimah", bold=True, size=24, space_after=40))
    body.append(make_p("Department: Computer Science Department, Kumasi Technical University", size=24, space_after=40))
    body.append(make_p("Signature: _________________________________        Date: ________________________", size=24, space_after=100))

    # Section properties (Margins, Page size Letter/A4)
    sect_pr = (
        '<w:sectPr>'
        '<w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>'
        '<w:cols w:space="720"/>'
        '<w:docGrid w:linePitch="360"/>'
        '</w:sectPr>'
    )

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<w:body>{"".join(body)}{sect_pr}</w:body>'
        '</w:document>'
    )
    return doc_xml

def build_docx(output_filename="Project_Proposal_Listowell_Nana_Gyasi.docx"):
    template_docx = "Twi_Tokenizer_Full_Report (2).docx"
    doc_xml_content = generate_document_xml()

    with zipfile.ZipFile(template_docx, 'r') as src_zip:
        with zipfile.ZipFile(output_filename, 'w', compression=zipfile.ZIP_DEFLATED) as dst_zip:
            for item in src_zip.infolist():
                if item.filename == "word/document.xml":
                    dst_zip.writestr(item.filename, doc_xml_content.encode("utf-8"))
                else:
                    dst_zip.writestr(item, src_zip.read(item.filename))

    print(f"Successfully generated Word Proposal: {output_filename} ({os.path.getsize(output_filename)} bytes)")

if __name__ == "__main__":
    build_docx()
