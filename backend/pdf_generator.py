import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_educational_pdf(file_path: str, title: str, subject: str, department: str, 
                             semester: str, doc_type: str, author: str, content_sections: list):
    """
    Generates a professionally styled educational PDF document using ReportLab branded for CAMPUSNEST.
    """
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    doc = SimpleDocTemplate(
        file_path,
        pagesize=letter,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )
    
    styles = getSampleStyleSheet()
    
    # CampusNest 2.0 Palette
    primary_color = colors.HexColor('#8B5CF6')    # Electric Violet
    secondary_color = colors.HexColor('#7C3AED')  # Deep Violet
    accent_color = colors.HexColor('#22D3EE')     # Cyber Cyan
    dark_text = colors.HexColor('#0F172A')        # Dark Slate
    muted_text = colors.HexColor('#64748B')       # Slate Muted
    light_bg = colors.HexColor('#F8FAFC')         # Crisp Clean Tint
    border_color = colors.HexColor('#DDD6FE')     # Subtle Violet Border
    
    # Custom typography styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=secondary_color,
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=muted_text,
        spaceAfter=12
    )
    
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12.5,
        leading=16,
        textColor=primary_color,
        spaceBefore=14,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=dark_text,
        spaceAfter=6
    )
    
    bullet_style = ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=dark_text,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=3
    )
    
    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=13,
        textColor=secondary_color
    )

    story = []
    
    # 1. Header Banner Box
    header_data = [
        [
            Paragraph(f"<b>CAMPUSNEST</b> &bull; DIGITAL RESOURCE & KNOWLEDGE VAULT", ParagraphStyle('H1', fontName='Helvetica-Bold', fontSize=8, textColor=primary_color)),
            Paragraph(f"<b>TYPE:</b> {doc_type.upper()}", ParagraphStyle('H2', fontName='Helvetica-Bold', fontSize=8, alignment=2, textColor=muted_text))
        ],
        [
            Paragraph(f"<b>{title}</b>", title_style),
            Paragraph(f"<b>Dept:</b> {department}<br/><b>Sem:</b> {semester}<br/><b>Contributor:</b> {author}", subtitle_style)
        ]
    ]
    
    header_table = Table(header_data, colWidths=[360, 160])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), light_bg),
        ('BOX', (0, 0), (-1, -1), 1, border_color),
        ('PADDING', (0, 0), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    story.append(header_table)
    story.append(Spacer(1, 14))
    
    # 2. Content Sections
    for sec in content_sections:
        sec_title = sec.get('title', '')
        sec_type = sec.get('type', 'text')
        
        if sec_title:
            story.append(Paragraph(sec_title, h1_style))
            story.append(HRFlowable(width="100%", thickness=1, color=border_color, spaceBefore=2, spaceAfter=8))
            
        if sec_type == 'text':
            for para in sec.get('paragraphs', []):
                story.append(Paragraph(para, body_style))
                story.append(Spacer(1, 4))
                
        elif sec_type == 'bullets':
            for b in sec.get('items', []):
                story.append(Paragraph(f"&bull; {b}", bullet_style))
            story.append(Spacer(1, 4))
            
        elif sec_type == 'callout':
            box_text = sec.get('content', '')
            box_table = Table([[Paragraph(f"<b>CAMPUSNEST KEY TAKEAWAY:</b><br/>{box_text}", callout_style)]], colWidths=[520])
            box_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F3FF')),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#C4B5FD')),
                ('PADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ]))
            story.append(box_table)
            story.append(Spacer(1, 6))
            
        elif sec_type == 'table':
            table_rows = sec.get('rows', [])
            if table_rows:
                formatted_rows = []
                for r_idx, row in enumerate(table_rows):
                    row_cells = []
                    for c in row:
                        if r_idx == 0:
                            row_cells.append(Paragraph(f"<b>{c}</b>", ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=8.5, textColor=colors.white)))
                        else:
                            row_cells.append(Paragraph(str(c), ParagraphStyle('TD', fontName='Helvetica', fontSize=8.5, textColor=dark_text)))
                    formatted_rows.append(row_cells)
                
                col_width = 520 / len(table_rows[0])
                t = Table(formatted_rows, colWidths=[col_width]*len(table_rows[0]))
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), primary_color),
                    ('GRID', (0, 0), (-1, -1), 0.5, border_color),
                    ('PADDING', (0, 0), (-1, -1), 6),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ]))
                story.append(t)
                story.append(Spacer(1, 8))
                
        story.append(Spacer(1, 6))
        
    # Footer Note
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=border_color, spaceBefore=4, spaceAfter=6))
    footer_text = f"CAMPUSNEST &bull; Your Campus. Your Resources. Your Community. &bull; {subject} &bull; Page 1"
    story.append(Paragraph(footer_text, ParagraphStyle('DocFooter', fontName='Helvetica', fontSize=7.5, textColor=muted_text, alignment=1)))
    
    doc.build(story)
    return file_path
