"""
PDF Invoice Generator using ReportLab
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from datetime import datetime
import os


def generate_invoice_pdf(sale, output_path: str = None):
    """Generate PDF invoice for a sale"""
    if not output_path:
        invoices_dir = 'invoices'
        os.makedirs(invoices_dir, exist_ok=True)
        output_path = os.path.join(invoices_dir, f"{sale.invoice_number}.pdf")
    
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    story = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#333333'),
        spaceAfter=12
    )
    
    # Header
    story.append(Paragraph("INVOICE", title_style))
    story.append(Spacer(1, 10))
    
    # Invoice details
    invoice_data = [
        ['Invoice Number:', sale.invoice_number],
        ['Date:', sale.created_at if sale.created_at else datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
        ['Payment Mode:', sale.payment_mode]
    ]
    
    if sale.customer_id:
        from models.customer import Customer
        customer = Customer.get_by_id(sale.customer_id)
        if customer:
            invoice_data.append(['Customer:', customer.name])
            if customer.phone:
                invoice_data.append(['Phone:', customer.phone])
            if customer.gstin:
                invoice_data.append(['GSTIN:', customer.gstin])
    
    invoice_table = Table(invoice_data, colWidths=[80*mm, 110*mm])
    invoice_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(invoice_table)
    story.append(Spacer(1, 20))
    
    # Items table
    items_data = [['S.No.', 'Product', 'Qty', 'Price', 'GST%', 'Discount%', 'Subtotal']]
    
    for idx, item in enumerate(sale.items, 1):
        # Handle both sqlite3.Row and dict
        if hasattr(item, 'keys'):
            # sqlite3.Row object - access by column name
            product_name = item['product_name'] if 'product_name' in item.keys() else 'N/A'
            quantity = item['quantity'] if 'quantity' in item.keys() else 0
            unit_price = item['unit_price'] if 'unit_price' in item.keys() else 0
            gst_percentage = item['gst_percentage'] if 'gst_percentage' in item.keys() else 0
            discount_percentage = item['discount_percentage'] if 'discount_percentage' in item.keys() else 0
            subtotal = item['subtotal'] if 'subtotal' in item.keys() else 0
        elif isinstance(item, dict):
            product_name = item.get('product_name', 'N/A')
            quantity = item.get('quantity', 0)
            unit_price = item.get('unit_price', 0)
            gst_percentage = item.get('gst_percentage', 0)
            discount_percentage = item.get('discount_percentage', 0)
            subtotal = item.get('subtotal', 0)
        else:
            # Tuple/list - column order: id, sale_id, product_id, quantity, unit_price, gst_percentage, discount_percentage, subtotal, product_name, barcode
            product_name = item[8] if len(item) > 8 else 'N/A'
            quantity = item[3] if len(item) > 3 else 0
            unit_price = item[4] if len(item) > 4 else 0
            gst_percentage = item[5] if len(item) > 5 else 0
            discount_percentage = item[6] if len(item) > 6 else 0
            subtotal = item[7] if len(item) > 7 else 0
        
        items_data.append([
            str(idx),
            product_name,
            str(quantity),
            f"₹{float(unit_price):.2f}",
            f"{float(gst_percentage):.2f}%",
            f"{float(discount_percentage):.2f}%",
            f"₹{float(subtotal):.2f}"
        ])
    
    items_table = Table(items_data, colWidths=[15*mm, 60*mm, 20*mm, 30*mm, 25*mm, 25*mm, 35*mm])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 20))
    
    # Summary
    summary_data = [
        ['Subtotal:', f"₹{sale.total_amount:.2f}"],
        ['Discount:', f"₹{sale.discount_amount:.2f}"],
        ['GST:', f"₹{sale.gst_amount:.2f}"],
        ['Total Amount:', f"₹{sale.final_amount:.2f}"]
    ]
    
    summary_table = Table(summary_data, colWidths=[150*mm, 40*mm])
    summary_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('FONTSIZE', (0, -1), (1, -1), 14),
        ('TEXTCOLOR', (0, -1), (1, -1), colors.HexColor('#1a1a1a')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('LINEABOVE', (0, -1), (1, -1), 2, colors.black),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 30))
    
    # Footer
    footer = Paragraph(
        "Thank you for your business!",
        ParagraphStyle('Footer', parent=styles['Normal'], alignment=TA_CENTER, fontSize=10)
    )
    story.append(footer)
    
    doc.build(story)
    return output_path

