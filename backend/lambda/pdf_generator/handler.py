#!/usr/bin/env python3
"""
AWS Lambda handler for PDF report generation
Generates weekly security audit reports
"""

import json
from datetime import datetime, timedelta
import boto3
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from io import BytesIO

dynamodb = boto3.resource("dynamodb")
s3_client = boto3.client("s3")

threats_table = dynamodb.Table("SecurityThreats")


def get_threat_summary(days: int = 7) -> dict:
    """Get threat summary for the past N days"""
    try:
        # Query threats from past N days
        cutoff_time = (datetime.utcnow() - timedelta(days=days)).isoformat()
        
        response = threats_table.scan(
            FilterExpression="detectedAt >= :cutoff",
            ExpressionAttributeValues={":cutoff": cutoff_time}
        )
        
        threats = response.get("Items", [])
        
        # Aggregate threat data
        threat_counts = {}
        severity_counts = {}
        top_ips = {}
        
        for threat in threats:
            threat_type = threat.get("threatType", "UNKNOWN")
            severity = threat.get("severity", "UNKNOWN")
            ip = threat.get("ipAddress")
            
            threat_counts[threat_type] = threat_counts.get(threat_type, 0) + 1
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            top_ips[ip] = top_ips.get(ip, 0) + 1
        
        return {
            "period": f"Last {days} days",
            "total_threats": len(threats),
            "threat_types": threat_counts,
            "severity_distribution": severity_counts,
            "top_ips": sorted(top_ips.items(), key=lambda x: x[1], reverse=True)[:10]
        }
    except Exception as e:
        print(f"Error getting threat summary: {e}")
        return {}


def generate_pdf_report(summary: dict) -> bytes:
    """Generate PDF report from threat summary"""
    buffer = BytesIO()
    
    # Create PDF
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#d32f2f'),
        spaceAfter=30,
    )
    story.append(Paragraph("Security Audit Report", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Report period
    report_date = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    story.append(Paragraph(f"<b>Report Generated:</b> {report_date}", styles['Normal']))
    story.append(Paragraph(f"<b>Period:</b> {summary.get('period', 'N/A')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Executive Summary
    story.append(Paragraph("Executive Summary", styles['Heading2']))
    total_threats = summary.get('total_threats', 0)
    story.append(Paragraph(f"Total Threats Detected: <b>{total_threats}</b>", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # Threat Types Table
    story.append(Paragraph("Threats by Type", styles['Heading2']))
    threat_types = summary.get('threat_types', {})
    threat_data = [['Threat Type', 'Count']]
    for threat_type, count in sorted(threat_types.items()):
        threat_data.append([threat_type, str(count)])
    
    threat_table = Table(threat_data, colWidths=[3*inch, 1*inch])
    threat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f1f1f')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f5f5f5')),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(threat_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Top Malicious IPs
    story.append(Paragraph("Top Malicious IPs", styles['Heading2']))
    top_ips = summary.get('top_ips', [])
    ip_data = [['IP Address', 'Incidents']]
    for ip, count in top_ips:
        ip_data.append([ip, str(count)])
    
    ip_table = Table(ip_data, colWidths=[3*inch, 1*inch])
    ip_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f1f1f')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f5f5f5')),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(ip_table)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def upload_to_s3(pdf_bytes: bytes, filename: str, bucket: str = "cyber-shield-reports") -> str:
    """Upload PDF to S3 and return URL"""
    try:
        s3_client.put_object(
            Bucket=bucket,
            Key=filename,
            Body=pdf_bytes,
            ContentType="application/pdf"
        )
        url = f"https://{bucket}.s3.amazonaws.com/{filename}"
        print(f"PDF uploaded to: {url}")
        return url
    except Exception as e:
        print(f"Error uploading to S3: {e}")
        return None


def lambda_handler(event, context):
    """
    Lambda handler for generating PDF reports
    """
    try:
        # Get threat summary for the past week
        summary = get_threat_summary(days=7)
        
        # Generate PDF
        pdf_bytes = generate_pdf_report(summary)
        
        # Upload to S3
        filename = f"security-report-{datetime.utcnow().strftime('%Y-%m-%d')}.pdf"
        s3_url = upload_to_s3(pdf_bytes, filename)
        
        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "PDF report generated successfully",
                "url": s3_url,
                "summary": summary
            })
        }
    
    except Exception as e:
        print(f"Error in lambda_handler: {e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
