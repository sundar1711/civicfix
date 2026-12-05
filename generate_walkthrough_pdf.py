import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether

def generate_pdf():
    pdf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "VHNSNC_Complaint_Portal_Walkthrough.pdf")
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom Palette
    purple_main = colors.HexColor("#7c3aed")
    purple_dark = colors.HexColor("#0d0b14")
    purple_accent = colors.HexColor("#8b5cf6")
    text_dark = colors.HexColor("#1e293b")
    bg_light = colors.HexColor("#f8fafc")

    # Custom Paragraph Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=purple_main,
        alignment=1, # Center
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#64748b"),
        alignment=1,
        spaceAfter=20
    )

    h1_style = ParagraphStyle(
        'H1Style',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=purple_main,
        spaceBefore=14,
        spaceAfter=8
    )

    h2_style = ParagraphStyle(
        'H2Style',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#334155"),
        spaceBefore=10,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=text_dark,
        spaceAfter=6
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0f172a"),
        backColor=colors.HexColor("#f1f5f9"),
        borderColor=colors.HexColor("#cbd5e1"),
        borderWidth=0.5,
        borderPadding=6,
        spaceBefore=4,
        spaceAfter=8
    )

    elements = []

    # Title & Subtitle Header
    elements.append(Paragraph("VHNSNC Complaint Portal", title_style))
    elements.append(Paragraph("Full-Stack Implementation & Setup Walkthrough Documentation", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=purple_main, spaceBefore=0, spaceAfter=15))

    # Section 1: Overview
    elements.append(Paragraph("1. System Overview & Architecture", h1_style))
    elements.append(Paragraph(
        "The <b>VHNSNC Complaint Portal</b> is a full-stack automated complaint and maintenance management system built for Virudhunagar Hindu Nadars' Senthikumara Nadar College. It enables students, teaching staff, and non-teaching staff to report institution issues in plain text. The portal uses Machine Learning (scikit-learn) to classify complaints, predict priority, calculate target SLA resolution times, detect duplicates via cosine similarity, and recommend maintenance staff based on workload and proximity reasoning.",
        body_style
    ))

    # Section 2: Directory Structure
    elements.append(Paragraph("2. Project Directory Structure", h1_style))
    struct_code = """VHNSNC_Complaint_Portal/
├── model_training/
│   ├── generate_synthetic_dataset.py      (Generates 3,000 realistic campus records)
│   ├── dataset.csv                        (3,000 synthetic records)
│   ├── train_classification_model.py     (TF-IDF + LogisticRegression)
│   ├── train_severity_priority_model.py (TF-IDF + RandomForest)
│   └── saved_models/                      (category_model.pkl, priority_model.pkl)
├── project/
│   ├── backend/                           (app.py, ml_service.py, db_config.py, email_service.py, etc.)
│   ├── database/                          (schema.sql, vhnsnc_complaints.db)
│   └── static/                            (css/, js/, assets/logos/ transparent PNGs)
└── VHNSNC_Complaint_Portal_Walkthrough.pdf"""
    elements.append(Paragraph(struct_code.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style))

    # Section 3: Prerequisites & Environment Setup
    elements.append(Paragraph("3. Environment Setup & Requirements", h1_style))
    elements.append(Paragraph("Ensure Python 3.9+ and XAMPP (MySQL) are installed on your host system. Install required Python packages via pip:", body_style))
    pip_code = "pip install Flask scikit-learn pandas numpy pillow google-generativeai PyMySQL reportlab joblib"
    elements.append(Paragraph(pip_code, code_style))

    # Section 4: Database Setup (MySQL & XAMPP + SQLite Fallback)
    elements.append(Paragraph("4. MySQL & Database Initialization", h1_style))
    elements.append(Paragraph(
        "<b>MySQL / XAMPP Option:</b> Open XAMPP Control Panel, start Apache & MySQL, open phpMyAdmin (http://localhost/phpmyadmin), create a database named <code>vhnsnc_complaints</code>, and import <code>project/database/schema.sql</code>.<br/>"
        "<b>Automatic Fallback:</b> If XAMPP MySQL is not running, the application automatically initializes an SQLite database at <code>project/database/vhnsnc_complaints.db</code> with pre-configured seed staff and admin accounts out of the box.",
        body_style
    ))

    # Section 5: ML Training Steps
    elements.append(Paragraph("5. Synthetic Dataset Generation & Model Training", h1_style))
    elements.append(Paragraph("Execute the following commands to generate the 3,000-record dataset and train the ML models:", body_style))
    train_code = """python model_training/generate_synthetic_dataset.py
python model_training/train_classification_model.py
python model_training/train_severity_priority_model.py"""
    elements.append(Paragraph(train_code.replace("\n", "<br/>"), code_style))

    # Section 6: Configuration & Execution
    elements.append(Paragraph("6. Launching the Server & Environmental Configs", h1_style))
    elements.append(Paragraph(
        "Set optional environment variables for Gemini AI Chatbot grounding and SMTP Email notifications:<br/>"
        "<code>set GEMINI_API_KEY=your_google_gemini_api_key</code><br/>"
        "<code>set SMTP_USER=your_email@gmail.com</code> &nbsp;|&nbsp; <code>set SMTP_PASSWORD=your_app_password</code><br/>"
        "Then launch the Flask application server:",
        body_style
    ))
    run_code = "python project/backend/app.py"
    elements.append(Paragraph(run_code, code_style))
    elements.append(Paragraph("Open your web browser and navigate to: <b>http://127.0.0.1:5000</b>", body_style))

    # Section 7: Key Features & SLA Matrix Table
    elements.append(Paragraph("7. SLA Target Resolution & Priority Matrix", h1_style))
    
    table_data = [
        ["Priority Level", "Target Resolution Time", "Overdue Escalation Trigger"],
        ["Critical", "30 Minutes", "Automatic Overdue Flag + Admin Alert"],
        ["High", "2 Hours", "Automatic Overdue Flag"],
        ["Medium", "8 Hours", "Automatic Overdue Flag"],
        ["Low", "24 Hours", "Automatic Overdue Flag"]
    ]
    t = Table(table_data, colWidths=[130, 180, 200])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), purple_main),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 9),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('TOPPADDING', (0,0), (-1,0), 6),
        ('BACKGROUND', (0,1), (-1,-1), bg_light),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,1), (-1,-1), 8.5),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 15))

    elements.append(Paragraph("8. Summary of Completed Features", h1_style))
    elements.append(Paragraph(
        "&bull; <b>Pure Black & Purple Theme:</b> High contrast, responsive UI styled per institution guidelines.<br/>"
        "&bull; <b>Header Branding:</b> Primary logo top-left, emblem seal logo top-right, title centered.<br/>"
        "&bull; <b>Walking Cat Loader:</b> Purple animated walking cat screen on initial page load.<br/>"
        "&bull; <b>Bilingual EN/TA:</b> Instantaneous English ⇄ Tamil translation toggle on all pages & chatbot.<br/>"
        "&bull; <b>Transactional Email:</b> HTML confirmation on submit and resolution notification.<br/>"
        "&bull; <b>Grounded AI Chatbot:</b> Answers user complaint status & admin natural language DB queries.<br/>"
        "&bull; <b>Report Export:</b> CSV report download button on admin dashboard.",
        body_style
    ))

    doc.build(elements)
    print(f"PDF Walkthrough generated at: {pdf_path}")

if __name__ == "__main__":
    generate_pdf()
