import csv
import io
from datetime import datetime, timezone
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_project_pdf_bytes(project: Any) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(f"BuildWise AI — Comprehensive Project Report", styles["Title"]))
    story.append(Paragraph(f"<b>{project.project_name}</b> | {project.project_type} | {project.city}, {project.state}", styles["Heading2"]))
    story.append(Paragraph(f"Generated UTC: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} | Owner: {project.owner_full_name}", styles["Normal"]))
    story.append(Spacer(1, 12))

    # 1. Overview Table
    land = project.land_property
    req = project.building_requirement
    overview_rows = [
        ["Parameter", "Value"],
        ["Project Type / Style", f"{project.project_type} / {project.architectural_style}"],
        ["Location", f"{project.city}, {project.district}, {project.state}, {project.country}"],
        ["Plot Dimensions", f"{land.width_ft:.0f} ft x {land.length_ft:.0f} ft ({land.total_area_sqft:.0f} sqft)" if land else "Not specified"],
        ["Orientation & Road", f"{land.plot_orientation} | {land.road_access}" if land else "Not specified"],
        ["Floors / Occupants", f"{project.floors} floors / {project.occupant_count} occupants"],
        ["Requirements", f"{req.bedrooms} BHK, {req.bathrooms} Baths, Built-up ~{req.built_up_area_sqft:.0f} sqft" if req else "Not specified"],
        ["Target Budget", f"INR {project.available_budget:,.0f}"],
        ["Current Savings / Income", f"INR {project.current_savings:,.0f} / INR {project.monthly_income:,.0f} per month"],
    ]
    t1 = Table(overview_rows, colWidths=[180, 340])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    story.append(Paragraph("1. Project & Requirements Overview", styles["Heading3"]))
    story.append(t1)
    story.append(Spacer(1, 12))

    # 2. Location Intelligence
    loc = project.location_data
    if loc:
        story.append(Paragraph("2. Location Intelligence Summary", styles["Heading3"]))
        story.append(Paragraph(f"Address: {loc.formatted_address} | Lat/Lon: {loc.latitude:.4f}, {loc.longitude:.4f}", styles["Normal"]))
        story.append(Paragraph(f"Accessibility Score: {loc.accessibility_score}/100 | Source: {loc.data_source}", styles["Normal"]))
        story.append(Paragraph(f"Connectivity: {loc.road_connectivity}", styles["Normal"]))
        story.append(Paragraph(f"Zoning Note: {loc.zoning_notes}", styles["Normal"]))
        story.append(Spacer(1, 10))

    # 3. Cost Estimation
    if project.cost_estimates:
        ce = project.cost_estimates[-1]
        story.append(Paragraph("3. Construction Cost Breakdown (Indicative Estimate)", styles["Heading3"]))
        story.append(Paragraph(f"Total Construction: INR {ce.total_construction_cost:,.0f} (@ INR {ce.cost_per_sqft:,.0f}/sqft) | Ref Date: {ce.price_reference_date}", styles["Normal"]))
        cost_rows = [["Code", "Cost Head", "Category", "Amount (INR)"]]
        for item in (ce.line_items or []):
            cost_rows.append([item["code"], item["head"], item["category"], f"{item['amount_inr']:,.0f}"])
        t2 = Table(cost_rows, colWidths=[40, 240, 110, 130])
        t2.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#065f46")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ]))
        story.append(t2)
        story.append(Spacer(1, 10))

    # 4. Financial Analysis
    if project.financial_plans:
        fp = project.financial_plans[-1]
        story.append(Paragraph("4. Financial Intelligence & Affordability", styles["Heading3"]))
        story.append(Paragraph(
            f"Total Cost: INR {fp.total_project_cost:,.0f} | Available Resources: INR {fp.available_resources:,.0f} | "
            f"Loan Required: INR {fp.estimated_loan_required:,.0f} | Est. EMI: INR {fp.monthly_emi:,.0f}/mo | "
            f"Affordability Score: {fp.affordability_score}/100 ({fp.risk_assessment})",
            styles["Normal"],
        ))
        story.append(Spacer(1, 10))

    # 5. Vastu & Panchanga
    if project.vastu_reports:
        vr = project.vastu_reports[-1]
        story.append(Paragraph("5. Vastu Cultural Assessment", styles["Heading3"]))
        story.append(Paragraph(f"Overall Traditional Alignment: {vr.overall_score}/100 | Kitchen: {vr.kitchen_analysis.get('status', '')}", styles["Normal"]))
        story.append(Spacer(1, 8))

    if project.panchanga_reports:
        pr = project.panchanga_reports[-1]
        pd = pr.panchanga_data or {}
        story.append(Paragraph("6. Panchanga Reference", styles["Heading3"]))
        story.append(Paragraph(f"Date: {pr.target_date} ({pr.location_name}) | {pd.get('summary', '')}", styles["Normal"]))
        story.append(Paragraph(f"Source: {pr.calculation_source}", styles["Normal"]))
        story.append(Spacer(1, 8))

    # 6. Schedule & Expenses Summary
    tasks = project.construction_tasks or []
    if tasks:
        avg_prog = round(sum(t.progress_pct for t in tasks) / len(tasks), 1)
        total_spent = sum(e.actual_amount_inr for e in (project.expenses or []))
        story.append(Paragraph("7. Project Schedule & Expense Tracking", styles["Heading3"]))
        story.append(Paragraph(f"Total Stages: {len(tasks)} | Overall Progress: {avg_prog}% | Recorded Expenses: INR {total_spent:,.0f}", styles["Normal"]))
        story.append(Spacer(1, 10))

    # 7. Disclaimer
    story.append(Paragraph("8. Engineering & Legal Disclaimer", styles["Heading3"]))
    story.append(Paragraph(
        "BuildWise AI is a planning and decision-support platform. AI-generated designs are conceptual only. "
        "Structural design, geotechnical soil investigation, electrical/fire safety, municipal permits, and legal title "
        "must be verified and approved by licensed professionals. Vastu & Panchanga are traditional cultural guidance.",
        styles["Normal"],
    ))

    doc.build(story)
    return buf.getvalue()


def generate_project_excel_bytes(project: Any) -> bytes:
    wb = Workbook()
    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    # Sheet 1: Overview
    ws = wb.active
    ws.title = "Project Overview"
    ws.append(["Field", "Value"])
    for c in ws[1]:
        c.fill = header_fill
        c.font = header_font
    ws.append(["Project Name", project.project_name])
    ws.append(["Owner", project.owner_full_name])
    ws.append(["Type", project.project_type])
    ws.append(["Location", f"{project.city}, {project.district}, {project.state}"])
    ws.append(["Floors", project.floors])
    ws.append(["Budget (INR)", project.available_budget])
    ws.append(["Current Savings (INR)", project.current_savings])
    ws.append(["Monthly Income (INR)", project.monthly_income])

    # Sheet 2: Cost Estimate & Materials
    ws_cost = wb.create_sheet("Cost Breakdown")
    ws_cost.append(["Code", "Cost Head", "Category", "Estimated Amount (INR)"])
    for c in ws_cost[1]:
        c.fill = header_fill
        c.font = header_font
    if project.cost_estimates:
        ce = project.cost_estimates[-1]
        for item in (ce.line_items or []):
            ws_cost.append([item["code"], item["head"], item["category"], item["amount_inr"]])
        ws_cost.append([])
        ws_cost.append(["Material", "Quantity", "Unit", "Total Cost (INR)"])
        for mq in ce.material_quantities:
            ws_cost.append([mq.material_name, mq.quantity, mq.unit, mq.total_cost_inr])

    # Sheet 3: Schedule (25 Stages)
    ws_sch = wb.create_sheet("Construction Schedule")
    ws_sch.append(["Stage", "Task", "Phase", "Start", "End", "Duration (Days)", "Allocated (INR)", "Spent (INR)", "Progress %", "Status"])
    for c in ws_sch[1]:
        c.fill = header_fill
        c.font = header_font
    for t in sorted(project.construction_tasks, key=lambda x: x.stage_number):
        ws_sch.append([t.stage_number, t.title, t.phase_group, t.start_date.isoformat(), t.end_date.isoformat(), t.duration_days, t.budget_allocated_inr, t.actual_spent_inr, t.progress_pct, t.status])

    # Sheet 4: Expenses
    ws_exp = wb.create_sheet("Expenses")
    ws_exp.append(["Date", "Category", "Description", "Vendor", "Planned (INR)", "Actual (INR)", "Status"])
    for c in ws_exp[1]:
        c.fill = header_fill
        c.font = header_font
    for e in project.expenses:
        ws_exp.append([e.expense_date.isoformat(), e.category, e.description, e.vendor_name, e.planned_amount_inr, e.actual_amount_inr, e.payment_status])

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def generate_project_csv_bytes(project: Any) -> bytes:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Section", "Item", "Category", "Quantity_or_Progress", "Unit_or_Status", "Amount_INR"])
    writer.writerow(["Project", project.project_name, project.project_type, project.floors, project.city, project.available_budget])
    if project.cost_estimates:
        ce = project.cost_estimates[-1]
        for item in (ce.line_items or []):
            writer.writerow(["CostHead", f"{item['code']}. {item['head']}", item["category"], "", ce.construction_quality, item["amount_inr"]])
    for t in sorted(project.construction_tasks, key=lambda x: x.stage_number):
        writer.writerow(["Schedule", t.title, t.phase_group, f"{t.progress_pct}%", t.status, t.budget_allocated_inr])
    for e in project.expenses:
        writer.writerow(["Expense", e.description, e.category, e.expense_date.isoformat(), e.payment_status, e.actual_amount_inr])
    return out.getvalue().encode("utf-8")
