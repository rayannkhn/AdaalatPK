import os
from io import BytesIO
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

RTI_AUTHORITIES = {
    "Punjab": {
        "police": ("Inspector General of Police, Punjab", "complaints@punjabpolice.gov.pk"),
        "court": ("Registrar, Lahore High Court", "registrar@lhc.gov.pk"),
    },
    "Sindh": {
        "police": ("Inspector General of Police, Sindh", "igp@sindhpolice.gov.pk"),
        "court": ("Registrar, Sindh High Court", "registrar@sindhhighcourt.gov.pk"),
    },
    "KPK": {
        "police": ("Inspector General of Police, KPK", "complaints@kppolice.gov.pk"),
        "court": ("Registrar, Peshawar High Court", "registrar@peshawarhighcourt.gov.pk"),
    },
    "Balochistan": {
        "police": ("Inspector General of Police, Balochistan", "igpoffice@balochistanpolice.gov.pk"),
        "court": ("Registrar, Balochistan High Court", "registrar@bhc.gov.pk"),
    },
}


def get_authority_for_province(province: str, authority_type: str = "police") -> tuple:
    province_data = RTI_AUTHORITIES.get(province, RTI_AUTHORITIES["Punjab"])
    return province_data.get(authority_type, province_data["police"])


def generate_rti_pdf(
    requester_name: str,
    requester_email: str,
    case_title: str,
    case_details: dict,
    province: str,
    authority_type: str = "police",
) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            topMargin=0.8*inch, bottomMargin=0.8*inch)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "RTITitle",
        parent=styles["Heading1"],
        fontSize=16,
        leading=20,
        spaceAfter=12,
    )
    body_style = ParagraphStyle(
        "RTIBody",
        parent=styles["Normal"],
        fontSize=11,
        leading=15,
        spaceAfter=8,
    )
    date_style = ParagraphStyle(
        "RTIDate",
        parent=styles["Normal"],
        fontSize=10,
        alignment=2,
    )

    authority_name, authority_email = get_authority_for_province(province, authority_type)
    today = datetime.now().strftime("%B %d, %Y")

    elements = []

    elements.append(Paragraph("RIGHT TO INFORMATION REQUEST", title_style))
    elements.append(Paragraph(f"Under Section 11 of the Punjab Transparency & Right to Information Act 2013 / "
                               f"KPK Right to Information Act 2013 / Sindh Transparency & Right to Information Act 2016",
                               body_style))
    elements.append(Spacer(1, 0.2*inch))

    elements.append(Paragraph(f"Date: {today}", date_style))
    elements.append(Spacer(1, 0.1*inch))

    elements.append(Paragraph(f"To,", body_style))
    elements.append(Paragraph(f"The {authority_name}", body_style))
    elements.append(Paragraph(f"Email: {authority_email}", body_style))
    elements.append(Spacer(1, 0.15*inch))

    elements.append(Paragraph(f"From,", body_style))
    elements.append(Paragraph(f"{requester_name}", body_style))
    elements.append(Paragraph(f"Email: {requester_email}", body_style))
    elements.append(Spacer(1, 0.2*inch))

    elements.append(Paragraph(f"Subject: Request for information regarding case <b>{case_title}</b>", body_style))
    elements.append(Spacer(1, 0.15*inch))

    elements.append(Paragraph("Dear Sir/Madam,", body_style))
    elements.append(Spacer(1, 0.1*inch))

    elements.append(Paragraph(
        f"I am writing to request the following information under the Right to Information Act, "
        f"with respect to the above-mentioned case:", body_style
    ))
    elements.append(Spacer(1, 0.1*inch))

    requests_list = [
        "1. Has a First Information Report (FIR) been registered in this case? If yes, please provide the FIR number, date, and the section(s) of law under which it was registered.",
        "2. What is the current status of the investigation?",
        "3. Have any arrests been made in connection with this case? If yes, please provide details of the accused persons.",
        "4. Has a challan (charge sheet) been submitted in court? If yes, please provide the date and court details.",
        "5. What is the current stage of the trial proceedings?",
        "6. Has a final verdict been pronounced? If yes, please provide the decision and sentence.",
        "7. If the case is still pending, what is the next scheduled hearing date?",
    ]

    for req in requests_list:
        elements.append(Paragraph(req, body_style))
    elements.append(Spacer(1, 0.15*inch))

    elements.append(Paragraph(
        "I request that the information be provided within the statutory period of 14 days "
        "as prescribed under the RTI Act. If my request is denied, kindly provide the reasons for refusal "
        "along with the relevant legal provisions.",
        body_style
    ))
    elements.append(Spacer(1, 0.15*inch))

    elements.append(Paragraph("Thank you.", body_style))
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph("Sincerely,", body_style))
    elements.append(Paragraph(f"{requester_name}", body_style))
    elements.append(Paragraph(f"{requester_email}", body_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer
