import os
import uuid
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable, KeepTogether, Image as RLImage)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

STYLE_COLORS = {
    'Modern':           {'primary': colors.HexColor('#2D3436'), 'accent': colors.HexColor('#0984E3'), 'light': colors.HexColor('#F0F4F8')},
    'Traditional Indian':{'primary': colors.HexColor('#6D3B00'), 'accent': colors.HexColor('#C0830A'), 'light': colors.HexColor('#FDF6EC')},
    'Minimalist':       {'primary': colors.HexColor('#3D3D3D'), 'accent': colors.HexColor('#7A8C7E'), 'light': colors.HexColor('#F5F5F0')},
    'Luxury':           {'primary': colors.HexColor('#1A1A2E'), 'accent': colors.HexColor('#C9A227'), 'light': colors.HexColor('#F8F3E6')},
}

def generate_report(project, version, output_dir):
    """Generate a styled PDF report for a design version."""
    os.makedirs(output_dir, exist_ok=True)
    filename = f"report_{project.id}_v{version.version_number}_{uuid.uuid4().hex[:6]}.pdf"
    filepath = os.path.join(output_dir, filename)

    style_key = version.style or project.style or 'Modern'
    sc = STYLE_COLORS.get(style_key, STYLE_COLORS['Modern'])

    doc = SimpleDocTemplate(
        filepath, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('GATitle', parent=styles['Title'],
        fontSize=26, textColor=sc['primary'], spaceAfter=4,
        fontName='Helvetica-Bold', alignment=TA_LEFT)
    subtitle_style = ParagraphStyle('GASubtitle', parent=styles['Normal'],
        fontSize=12, textColor=sc['accent'], spaceAfter=16,
        fontName='Helvetica', alignment=TA_LEFT)
    h1_style = ParagraphStyle('GAH1', parent=styles['Heading1'],
        fontSize=14, textColor=sc['primary'], spaceBefore=16, spaceAfter=6,
        fontName='Helvetica-Bold', borderPad=0)
    h2_style = ParagraphStyle('GAH2', parent=styles['Heading2'],
        fontSize=11, textColor=sc['accent'], spaceBefore=10, spaceAfter=4,
        fontName='Helvetica-Bold')
    body_style = ParagraphStyle('GABody', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#333333'), spaceAfter=6,
        fontName='Helvetica', leading=16)
    label_style = ParagraphStyle('GALabel', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor('#666666'),
        fontName='Helvetica', leading=13)

    story = []
    analysis = version.get_analysis()
    furniture_recs = version.get_furniture_recs()
    budget = version.get_budget()

    # ── HEADER ──────────────────────────────────────────────
    story.append(Paragraph("Gruha Alankara", title_style))
    story.append(Paragraph("AI-Powered Interior Design Report", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=sc['accent'], spaceAfter=8))

    # Meta table
    meta_data = [
        ['Project', project.title or 'My Design', 'Style', version.style],
        ['Room Type', analysis.get('room_type', 'N/A'), 'Version', f"v{version.version_number}"],
        ['Lighting', analysis.get('lighting', 'N/A'), 'Generated', version.created_at.strftime('%d %b %Y, %H:%M')],
        ['User', project.user.username if project.user else 'N/A', 'Color Scheme', analysis.get('color_scheme', 'N/A')],
    ]
    meta_table = Table(meta_data, colWidths=[3.5*cm, 5.5*cm, 3.5*cm, 5.5*cm])
    meta_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,0), (0,-1), sc['primary']),
        ('TEXTCOLOR', (2,0), (2,-1), sc['primary']),
        ('TEXTCOLOR', (1,0), (1,-1), colors.HexColor('#333333')),
        ('TEXTCOLOR', (3,0), (3,-1), colors.HexColor('#333333')),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [sc['light'], colors.white]),
        ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor('#DDDDDD')),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 0.5*cm))

    # ── ROOM IMAGES ─────────────────────────────────────────
    story.append(Paragraph("Room Transformation", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=sc['accent'], spaceAfter=8))

    images_row = []
    orig_path = os.path.join('static', 'uploads', project.original_image)
    if os.path.exists(orig_path):
        try:
            orig_img = RLImage(orig_path, width=8*cm, height=6*cm)
            images_row.append(orig_img)
        except Exception:
            images_row.append(Paragraph("Original image unavailable", label_style))
    else:
        images_row.append(Paragraph("Original image unavailable", label_style))

    if version.generated_image:
        gen_path = os.path.join('static', 'outputs', version.generated_image)
        if os.path.exists(gen_path):
            try:
                gen_img = RLImage(gen_path, width=8*cm, height=6*cm)
                images_row.append(gen_img)
            except Exception:
                images_row.append(Paragraph("Generated image unavailable", label_style))
        else:
            images_row.append(Paragraph("Generated image unavailable", label_style))
    else:
        images_row.append(Paragraph("Not generated yet", label_style))

    if images_row:
        img_table = Table([
            [Paragraph("Original Room", label_style), Paragraph(f"Redesigned — {version.style}", label_style)],
            images_row
        ], colWidths=[8.5*cm, 8.5*cm])
        img_table.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('TEXTCOLOR', (0,0), (-1,0), sc['accent']),
            ('BOTTOMPADDING', (0,0), (-1,0), 4),
            ('TOPPADDING', (0,1), (-1,1), 4),
        ]))
        story.append(img_table)
    story.append(Spacer(1, 0.5*cm))

    # ── ROOM ANALYSIS ────────────────────────────────────────
    story.append(Paragraph("Room Analysis", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=sc['accent'], spaceAfter=8))

    analysis_items = [
        ('Room Type', analysis.get('room_type', 'N/A')),
        ('Lighting Condition', analysis.get('lighting', 'N/A')),
        ('Color Scheme', analysis.get('color_scheme', 'N/A')),
        ('Brightness Level', f"{analysis.get('brightness', 'N/A')} / 255"),
        ('Image Dimensions', analysis.get('image_dimensions', 'N/A')),
        ('Detected Elements', ', '.join(analysis.get('furniture_hints', [])) or 'N/A'),
    ]

    for label, value in analysis_items:
        row_data = [[Paragraph(label, ParagraphStyle('lbl', parent=label_style, fontName='Helvetica-Bold')),
                     Paragraph(str(value), body_style)]]
        t = Table(row_data, colWidths=[5*cm, 12*cm])
        t.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor('#EEEEEE')),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ]))
        story.append(t)

    if version.feedback:
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph("User Feedback Applied", h2_style))
        story.append(Paragraph(f'"{version.feedback}"', ParagraphStyle('quote', parent=body_style,
            textColor=sc['accent'], leftIndent=12, fontName='Helvetica-Oblique')))

    story.append(Spacer(1, 0.5*cm))

    # ── FURNITURE RECOMMENDATIONS ────────────────────────────
    if furniture_recs:
        story.append(Paragraph("Furniture Recommendations", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=sc['accent'], spaceAfter=8))

        furn_data = [['Item', 'Priority', 'Description', 'Est. Cost (₹)']]
        for rec in furniture_recs:
            cost_range = f"₹{rec['cost_min']:,} – ₹{rec['cost_max']:,}"
            furn_data.append([
                Paragraph(rec['name'], ParagraphStyle('fn', parent=body_style, fontSize=9, fontName='Helvetica-Bold')),
                Paragraph(rec['priority'], ParagraphStyle('fp', parent=label_style,
                    textColor=colors.green if rec['priority']=='Low' else (colors.orange if rec['priority']=='Medium' else colors.red))),
                Paragraph(rec.get('description', ''), label_style),
                Paragraph(cost_range, label_style),
            ])

        furn_table = Table(furn_data, colWidths=[4.5*cm, 2.2*cm, 6*cm, 4.3*cm])
        furn_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), sc['primary']),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 9),
            ('ALIGN', (0,0), (-1,0), 'CENTER'),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [sc['light'], colors.white]),
            ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor('#CCCCCC')),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        story.append(furn_table)
        story.append(Spacer(1, 0.5*cm))

    # ── BUDGET PLAN ──────────────────────────────────────────
    if budget:
        story.append(Paragraph("Budget Plan", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=sc['accent'], spaceAfter=8))

        budget_data = [['Category', 'Min (₹)', 'Max (₹)']]
        for item in budget.get('items', []):
            budget_data.append([item['name'], f"₹{item['min']:,}", f"₹{item['max']:,}"])

        labor = budget.get('labor', {})
        if labor:
            budget_data.append(['Labor & Installation', f"₹{labor.get('min',0):,}", f"₹{labor.get('max',0):,}"])

        misc = budget.get('miscellaneous', {})
        if misc:
            budget_data.append(['Miscellaneous', f"₹{misc.get('min',0):,}", f"₹{misc.get('max',0):,}"])

        total = budget.get('total', {})
        if total:
            budget_data.append(['TOTAL ESTIMATE', f"₹{total.get('min',0):,}", f"₹{total.get('max',0):,}"])

        budget_table = Table(budget_data, colWidths=[9*cm, 3.5*cm, 3.5*cm])
        last_row = len(budget_data) - 1
        budget_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), sc['primary']),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('ROWBACKGROUNDS', (0,1), (-1,-2), [sc['light'], colors.white]),
            ('BACKGROUND', (0, last_row), (-1, last_row), sc['accent']),
            ('TEXTCOLOR', (0, last_row), (-1, last_row), colors.white),
            ('FONTNAME', (0, last_row), (-1, last_row), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor('#CCCCCC')),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('ALIGN', (1,0), (-1,-1), 'RIGHT'),
        ]))
        story.append(budget_table)
        story.append(Spacer(1, 0.5*cm))

    # ── DESIGN PROMPT ────────────────────────────────────────
    if version.prompt_used:
        story.append(Paragraph("AI Generation Prompt", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=sc['accent'], spaceAfter=8))
        story.append(Paragraph(version.prompt_used, ParagraphStyle('prompt', parent=body_style,
            fontSize=9, textColor=colors.HexColor('#555555'), fontName='Helvetica-Oblique',
            backColor=sc['light'], borderPad=8, leftIndent=8, rightIndent=8)))
        story.append(Spacer(1, 0.3*cm))

    # ── FOOTER ───────────────────────────────────────────────
    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width="100%", thickness=1, color=sc['accent'], spaceAfter=6))
    story.append(Paragraph(
        f"Generated by Gruha Alankara AI Interior Design Studio • {datetime.now().strftime('%d %B %Y')}",
        ParagraphStyle('footer', parent=label_style, alignment=TA_CENTER, textColor=colors.HexColor('#999999'))
    ))

    doc.build(story)
    return filename
