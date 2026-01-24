from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import os

class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.black
        )
        
        self.header_style = ParagraphStyle(
            'CustomHeader',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=12,
            alignment=TA_LEFT,
            textColor=colors.black
        )
        
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=8,
            alignment=TA_LEFT,
            textColor=colors.black
        )
    
    def generate_sanction_letter(self, loan_data: dict, output_path: str = None) -> str:
        if not output_path:
            output_path = f"sanction_letter_{loan_data.get('application_id', 'APP123456')}.pdf"
        
        doc = SimpleDocTemplate(output_path, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        story = []
        
        # Title
        title = Paragraph("In-Principle e-Sanction Letter", self.title_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Date
        sanction_date = datetime.now().strftime("%d / %m / %Y")
        date_text = f"Sanction Date: {sanction_date}"
        story.append(Paragraph(date_text, self.header_style))
        story.append(Spacer(1, 12))
        
        # Greeting
        customer_name = loan_data.get('customer_name', 'Rajesh Kumar')
        greeting = f"Dear Mr {customer_name}"
        story.append(Paragraph(greeting, self.header_style))
        story.append(Spacer(1, 12))
        
        # Main content
        application_id = loan_data.get('application_id', 'APP123456')
        loan_type = loan_data.get('loan_type', 'Personal Loan')
        program_name = loan_data.get('program_name', 'INSTANT APPROVAL PROGRAM')
        
        main_text = f"""We are pleased to inform you that based on your Online Loan Application to Tata Capital Financial Services Limited (TCFSL) bearing Application No.: {application_id} we are offering you an in-principle e-Sanction based on the information provided by you, under the {program_name} program. This in principle e-sanction for your loan is subject to the following terms and conditions mentioned hereafter:"""
        
        story.append(Paragraph(main_text, self.body_style))
        story.append(Spacer(1, 12))
        
        # Property/Loan Details
        if loan_type.lower() == 'home loan':
            property_desc = f"Description of Property:<br/>(Address – {loan_data.get('property_address', 'Mumbai')})"
            story.append(Paragraph(property_desc, self.body_style))
            story.append(Spacer(1, 8))
        
        # Loan details table
        loan_details = [
            ['Product:', loan_type],
            ['Loan Amount:', f"₹ {loan_data.get('loan_amount', 478000):,} /-"],
            ['Loan Tenure:', f"{loan_data.get('tenure_years', 3)} Years"],
            ['Rate of Interest:', f"{loan_data.get('interest_rate', 10.25)} %"],
            ['Interest Type:', 'Floating'],
            ['EMI:', f"₹ {loan_data.get('emi', 16500):,} /-"],
            ['Processing Fees:', f"{loan_data.get('processing_fee_percent', 0.50)} % (Exclusive of GST)"]
        ]
        
        table = Table(loan_details, colWidths=[2*inch, 3*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 16))
        
        # Terms and Conditions
        terms_title = Paragraph("This in-principle sanction will be subject to the following Terms and Conditions:", self.header_style)
        story.append(terms_title)
        story.append(Spacer(1, 8))
        
        terms = [
            "Satisfactory track record in respect of any other finance facility availed by you.",
            "Positive verifications with respect to your income, employment details, or any other relevant aspect of your proposal, as conducted by TCFSL.",
            "The ROI / PF is subject to revision in terms of the final sanction letter /loan agreement basis verification of your profile / property or otherwise.",
            "The final sanction may be issued to you upon your making available all necessary information and documents pertaining to the property and KYC documents in terms of the KYC-AML Policy of the company. The final sanction shall be subject to clear due diligence of the documents and information provided by you, payment of processing fees and your meeting the eligibility criteria set by TCFSL under its credit policy.",
            "The in-principle sanction shall stand revoked and cancelled in case any statement made / information / details provided by you in the application or otherwise is found to be misleading, incorrect or untrue.",
            "This in-principle sanction will automatically expire in 60 days from the date hereof and does not create any binding obligations on TCFSL to disburse funds till issuance of final sanction letter and providing the relevant KYC documents and the execution of appropriate loan and security documents, and till such time, the same may be cancelled without any prior notice."
        ]
        
        for i, term in enumerate(terms, 1):
            bullet_text = f"• {term}"
            story.append(Paragraph(bullet_text, self.body_style))
            story.append(Spacer(1, 6))
        
        story.append(Spacer(1, 16))
        
        # Closing
        closing = "Yours truly,<br/>Tata Capital Financial Services Limited"
        story.append(Paragraph(closing, self.header_style))
        story.append(Spacer(1, 12))
        
        # Footer
        footer_text = "This is a system generated sanction letter and No signature is required.<br/><br/>For any assistance / query, you may contact us on 1800-209-8800 or write to us on customercare@tatacapital.com"
        story.append(Paragraph(footer_text, self.body_style))
        
        # Build PDF
        doc.build(story)
        return output_path
    
    def generate_loan_agreement(self, loan_data: dict, output_path: str = None) -> str:
        if not output_path:
            output_path = f"loan_agreement_{loan_data.get('application_id', 'APP123456')}.pdf"
        
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        
        # Title
        title = Paragraph("LOAN AGREEMENT", self.title_style)
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Agreement content
        agreement_text = f"""
        This Loan Agreement is entered into between Tata Capital Financial Services Limited (TCFSL) and {loan_data.get('customer_name', 'Rajesh Kumar')} for a loan amount of ₹{loan_data.get('loan_amount', 478000):,}.
        
        TERMS AND CONDITIONS:
        
        1. LOAN AMOUNT: ₹{loan_data.get('loan_amount', 478000):,}
        2. INTEREST RATE: {loan_data.get('interest_rate', 10.25)}% per annum
        3. TENURE: {loan_data.get('tenure_years', 3)} years
        4. EMI: ₹{loan_data.get('emi', 16500):,} per month
        5. REPAYMENT: Monthly EMI to be auto-debited from registered bank account
        6. PREPAYMENT: Allowed after 6 months with 2% + GST charges
        7. DEFAULT: Penal interest of 2% per month on overdue amounts
        
        By signing this agreement, the borrower agrees to all terms and conditions.
        """
        
        story.append(Paragraph(agreement_text, self.body_style))
        
        doc.build(story)
        return output_path