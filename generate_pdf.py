import os
import sys

def create_pdf():
    pdf_path = os.path.join(os.path.dirname(__file__), "AI_EvalPro_Documentation.pdf")
    
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        @page {
            size: A4;
            margin: 20mm 15mm 20mm 15mm;
        }
        body {
            font-family: Arial, Helvetica, sans-serif;
            color: #1e293b;
            line-height: 1.5;
            font-size: 10pt;
        }
        h1 {
            color: #0f172a;
            font-size: 22pt;
            border-bottom: 2px solid #f59e0b;
            padding-bottom: 5px;
            margin-top: 0;
            margin-bottom: 10px;
        }
        h2 {
            color: #1e3a8a;
            font-size: 14pt;
            border-bottom: 1px solid #cbd5e1;
            padding-bottom: 3px;
            margin-top: 18px;
            margin-bottom: 8px;
        }
        h3 {
            color: #0f766e;
            font-size: 11pt;
            margin-top: 12px;
            margin-bottom: 4px;
        }
        p {
            margin-top: 4px;
            margin-bottom: 8px;
        }
        ul, ol {
            margin-top: 4px;
            margin-bottom: 8px;
            padding-left: 20px;
        }
        li {
            margin-bottom: 3px;
        }
        code {
            font-family: 'Courier New', Courier, monospace;
            background-color: #f1f5f9;
            padding: 2px 4px;
            border-radius: 3px;
            font-size: 9pt;
            color: #0f172a;
        }
        pre {
            background-color: #0f172a;
            color: #f8fafc;
            padding: 10px;
            border-radius: 5px;
            font-family: 'Courier New', Courier, monospace;
            font-size: 8.5pt;
            line-height: 1.3;
            overflow-x: auto;
            white-space: pre-wrap;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 8px;
            margin-bottom: 12px;
            font-size: 9pt;
        }
        th, td {
            border: 1px solid #cbd5e1;
            padding: 6px 8px;
            text-align: left;
        }
        th {
            background-color: #f8fafc;
            color: #0f172a;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f8fafc;
        }
        .badge {
            display: inline-block;
            background-color: #f59e0b;
            color: #ffffff;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 8pt;
            font-weight: bold;
        }
        .footer {
            margin-top: 30px;
            padding-top: 10px;
            border-top: 1px solid #e2e8f0;
            font-size: 8pt;
            color: #64748b;
            text-align: center;
        }
    </style>
    </head>
    <body>
        <h1>AI EvalPro — System Documentation</h1>
        <p><strong>Version:</strong> 1.0.0 &nbsp;|&nbsp; <strong>Engine:</strong> Sentence Transformers + PyTorch Neural Network + OCR &nbsp;|&nbsp; <strong>Date:</strong> August 2026</p>
        
        <h2>1. Executive Summary</h2>
        <p><strong>AI EvalPro</strong> is an automated descriptive answer evaluation system designed to grade typed and handwritten student responses against reference answer keys. It integrates sentence-level transformer semantic embeddings (<code>all-MiniLM-L6-v2</code>), vector retrieval-augmented concept coverage analysis, structural blueprint component matching, and a trained PyTorch Feedforward Neural Network to deliver accurate, objective, and detailed grade feedback.</p>

        <h2>2. System Architecture</h2>
        <pre>
 [User / Educator Interface (React + Vite + TailwindCSS)]
                          │ (REST API / Axios)
                          ▼
           [FastAPI Backend Server (Port 8000)]
                          │
         ┌────────────────┴────────────────┐
         ▼                                 ▼
[Document & OCR Engine]         [AI Evaluation Core Engine]
 • EasyOCR (Handwriting)         • Sentence Transformer (all-MiniLM-L6-v2)
 • PyMuPDF (PDF Parser)          • Vector RAG Concept Coverage
 • OpenCV Preprocessor           • Structural Blueprint Component Matcher
 • Regex Question Splitter       • PyTorch Scoring Neural Network (4-32-16-8-1)
        </pre>

        <h2>3. Key Modules & Directory Structure</h2>
        <ul>
            <li><code>backend/main.py</code>: FastAPI REST API server handling standard CORS, background AI engine pre-loading, and routing.</li>
            <li><code>backend/evaluator.py</code>: Core AI grading engine combining cosine semantic similarity, keyword overlap, vector chunk coverage, blueprint validation, and PyTorch score calibration.</li>
            <li><code>backend/text_extractor.py</code>: Multi-format document parser supporting PDF, DOCX, TXT, and scanned image OCR with EasyOCR and PyTesseract fallbacks.</li>
            <li><code>frontend/src/App.jsx</code>: Wizard state container managing the 4-step workflow (Configure &rarr; Input &rarr; Processing &rarr; Results).</li>
        </ul>

        <h2>4. AI/ML Evaluation Algorithm</h2>
        <p>Each answer pair is evaluated across 5 key dimensions:</p>
        <ol>
            <li><strong>Semantic Similarity:</strong> Computes 384-dimensional sentence embeddings using <code>all-MiniLM-L6-v2</code> and calculates cosine similarity.</li>
            <li><strong>Vector RAG Concept Coverage:</strong> Chunks reference keys into concept units, builds a vector space, and searches for maximum concept overlap in student answers.</li>
            <li><strong>Structural Blueprint Analysis:</strong> Detects required technical structures (Definitions, Explanations, Examples, Advantages/Disadvantages, Formulas, Steps, Diagrams).</li>
            <li><strong>Neural Network Calibration:</strong> Features <code>[semantic, keyword, concept, length_ratio]</code> are passed to a PyTorch Feedforward Neural Network to output calibrated base scores.</li>
            <li><strong>Strictness Cutoff:</strong> If composite similarity drops below 20%, a strict zero-cutoff rule forces 0 marks across all modes.</li>
        </ol>

        <h2>5. Evaluation Strictness Modes</h2>
        <table>
            <thead>
                <tr>
                    <th>Mode</th>
                    <th>Semantic Wt</th>
                    <th>Keyword Wt</th>
                    <th>Concept Wt</th>
                    <th>Length Wt</th>
                    <th>NN Wt</th>
                    <th>Bonus / Penalty</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Lenient</strong></td>
                    <td>50%</td>
                    <td>10%</td>
                    <td>15%</td>
                    <td>10%</td>
                    <td>15%</td>
                    <td>+15% Bonus</td>
                </tr>
                <tr>
                    <td><strong>Easy</strong></td>
                    <td>45%</td>
                    <td>15%</td>
                    <td>20%</td>
                    <td>10%</td>
                    <td>10%</td>
                    <td>+10% Bonus</td>
                </tr>
                <tr>
                    <td><strong>Medium</strong></td>
                    <td>40%</td>
                    <td>20%</td>
                    <td>20%</td>
                    <td>5%</td>
                    <td>15%</td>
                    <td>Baseline (0%)</td>
                </tr>
                <tr>
                    <td><strong>Tough</strong></td>
                    <td>30%</td>
                    <td>25%</td>
                    <td>25%</td>
                    <td>5%</td>
                    <td>15%</td>
                    <td>-10% Penalty</td>
                </tr>
            </tbody>
        </table>

        <h2>6. API Endpoints Specification</h2>
        <ul>
            <li><code>GET /api/health</code> &mdash; Returns server health and AI model loading status.</li>
            <li><code>GET /api/model-status</code> &mdash; Returns transformer metadata (model name, parameter architecture).</li>
            <li><code>POST /api/evaluate/manual</code> &mdash; Accepts JSON array of manual question-answer pairs for direct evaluation.</li>
            <li><code>POST /api/evaluate/file</code> &mdash; Accepts multipart file uploads (Answer Key PDF/Image + Student Answer PDF/Image) and automatically extracts, splits, and grades responses.</li>
        </ul>

        <h2>7. Quick Start & Execution</h2>
        <p>To run the system on Windows, execute the root batch script:</p>
        <pre>d:\\DL-pro\\start.bat</pre>
        <p>The backend will start at <code>http://localhost:8000</code> and the frontend will launch at <code>http://localhost:3000</code>.</p>

        <div class="footer">
            AI EvalPro System Documentation &bull; Generated Automatically
        </div>
    </body>
    </html>
    """

    try:
        import fitz  # PyMuPDF
        doc = fitz.open()
        page = doc.new_page(width=595, height=842) # A4 size in points
        
        # PyMuPDF Story rendering
        try:
            story = fitz.Story(html_content)
            writer = fitz.DocumentWriter(pdf_path)
            more = True
            while more:
                page = doc.new_page(width=595, height=842)
                rect = fitz.Rect(36, 36, 559, 806) # Margins: 0.5 inch (36pt)
                more, _ = story.place(rect)
                story.draw(page)
            doc.save(pdf_path)
            print(f"PDF successfully generated via PyMuPDF Story at: {pdf_path}")
            return pdf_path
        except Exception as story_err:
            print(f"Story API failed: {story_err}. Falling back to canvas drawing...")
    except ImportError:
        print("PyMuPDF not installed, trying reportlab...")

    # Fallback to reportlab if fitz is missing or Story API fails
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

        doc = SimpleDocTemplate(pdf_path, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=20, leading=24, textColor=colors.HexColor('#0f172a'))
        h2_style = ParagraphStyle('H2Style', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=13, leading=17, textColor=colors.HexColor('#1e3a8a'), spaceBefore=12, spaceAfter=6)
        body_style = ParagraphStyle('BodyStyle', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, leading=13.5, textColor=colors.HexColor('#1e293b'))
        code_style = ParagraphStyle('CodeStyle', parent=styles['Code'], fontName='Courier', fontSize=8, leading=10, textColor=colors.HexColor('#f8fafc'), backColor=colors.HexColor('#0f172a'), spaceBefore=4, spaceAfter=6, leftIndent=6, rightIndent=6)

        elements = []
        elements.append(Paragraph("AI EvalPro — System Documentation", title_style))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("<b>Version:</b> 1.0.0 | <b>Engine:</b> Sentence Transformers + PyTorch + EasyOCR", body_style))
        elements.append(Spacer(1, 10))

        elements.append(Paragraph("1. Executive Summary", h2_style))
        elements.append(Paragraph("<b>AI EvalPro</b> is an automated descriptive answer evaluation system designed to grade typed and handwritten student responses against reference answer keys. It integrates sentence-level transformer semantic embeddings (<code>all-MiniLM-L6-v2</code>), vector retrieval-augmented concept coverage analysis, structural blueprint component matching, and a trained PyTorch Feedforward Neural Network to deliver accurate, objective, and detailed grade feedback.", body_style))

        elements.append(Paragraph("2. System Architecture", h2_style))
        arch_text = """ [User / Educator Interface (React + Vite + TailwindCSS)]
                          │ (REST API / Axios)
                          ▼
           [FastAPI Backend Server (Port 8000)]
                          │
         ┌────────────────┴────────────────┐
         ▼                                 ▼
[Document & OCR Engine]         [AI Evaluation Core Engine]
 • EasyOCR (Handwriting)         • Sentence Transformer (all-MiniLM-L6-v2)
 • PyMuPDF (PDF Parser)          • Vector RAG Concept Coverage
 • OpenCV Preprocessor           • Structural Blueprint Matcher
 • Regex Question Splitter       • PyTorch Scoring NN (4-32-16-8-1)"""
        elements.append(Preformatted(arch_text, code_style))

        elements.append(Paragraph("3. Key Modules & Directory Structure", h2_style))
        modules = [
            "<b>backend/main.py</b>: FastAPI REST API server handling standard CORS, background AI engine pre-loading, and routing.",
            "<b>backend/evaluator.py</b>: Core AI grading engine combining cosine semantic similarity, keyword overlap, vector chunk coverage, blueprint validation, and PyTorch score calibration.",
            "<b>backend/text_extractor.py</b>: Multi-format document parser supporting PDF, DOCX, TXT, and scanned image OCR with EasyOCR and PyTesseract fallbacks.",
            "<b>frontend/src/App.jsx</b>: Wizard state container managing the 4-step workflow (Configure → Input → Processing → Results)."
        ]
        for m in modules:
            elements.append(Paragraph(f"• {m}", body_style))

        elements.append(Paragraph("4. Evaluation Strictness Modes", h2_style))
        table_data = [
            ["Mode", "Semantic Wt", "Keyword Wt", "Concept Wt", "Length Wt", "NN Wt", "Bonus/Penalty"],
            ["Lenient", "50%", "10%", "15%", "10%", "15%", "+15% Bonus"],
            ["Easy", "45%", "15%", "20%", "10%", "10%", "+10% Bonus"],
            ["Medium", "40%", "20%", "20%", "5%", "15%", "Baseline (0%)"],
            ["Tough", "30%", "25%", "25%", "5%", "15%", "-10% Penalty"]
        ]
        t = Table(table_data, colWidths=[65, 75, 75, 75, 70, 55, 95])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f5f9')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0f172a')),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 8.5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f8fafc')])
        ]))
        elements.append(t)

        elements.append(Paragraph("5. API Endpoints Specification", h2_style))
        apis = [
            "<b>GET /api/health</b>: Returns server health and AI model loading status.",
            "<b>GET /api/model-status</b>: Returns transformer metadata (all-MiniLM-L6-v2 architecture).",
            "<b>POST /api/evaluate/manual</b>: Accepts JSON array of manual question-answer pairs for evaluation.",
            "<b>POST /api/evaluate/file</b>: Accepts multipart file uploads (Answer Key + Student Answer) and automatically extracts & grades responses."
        ]
        for api in apis:
            elements.append(Paragraph(f"• {api}", body_style))

        elements.append(Spacer(1, 10))
        elements.append(Paragraph("<b>Start Command:</b> <code>d:\\DL-pro\\start.bat</code> (Backend: http://localhost:8000 | Frontend: http://localhost:3000)", body_style))

        doc.build(elements)
        print(f"PDF successfully generated via ReportLab at: {pdf_path}")
        return pdf_path
    except Exception as e:
        print(f"Reportlab PDF generation error: {e}")
        return None

if __name__ == "__main__":
    create_pdf()
