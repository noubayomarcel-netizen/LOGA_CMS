"""
LOGA CMS - Results Routes (routes/results.py)
Provides results display and export (CSV/Excel).
"""

import csv
import io
from flask import Blueprint, render_template, Response
from datetime import datetime
from services.results import compute_results
import xlsxwriter

results_bp = Blueprint("results", __name__)

@results_bp.route("/admin/results")
def results_page():
    data = compute_results()
    return render_template("results.html", data=data, now=datetime.utcnow())


@results_bp.route("/admin/results/export/csv")
def export_csv():
    data = compute_results()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Group", "Rank", "Athlete", "Medal", "Wins", "Losses", "Matches", "Points"])

    for group_data in data:
        for idx, row in enumerate(group_data["results"], start=1):
            writer.writerow([
                group_data["group"].label,
                idx,
                row["athlete"].name,
                row["medal"] or "",
                row["wins"],
                row["losses"],
                row["matches"],
                row["points"],
            ])

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=competition_results.csv"
    return response


@results_bp.route("/admin/results/export/excel")
def export_excel():
    data = compute_results()

    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet("Results")

    headers = ["Group", "Rank", "Athlete", "Medal", "Wins", "Losses", "Matches", "Points"]
    for col, header in enumerate(headers):
        worksheet.write(0, col, header)

    row_idx = 1
    for group_data in data:
        for idx, row in enumerate(group_data["results"], start=1):
            worksheet.write(row_idx, 0, group_data["group"].label)
            worksheet.write(row_idx, 1, idx)
            worksheet.write(row_idx, 2, row["athlete"].name)
            worksheet.write(row_idx, 3, row["medal"] or "")
            worksheet.write(row_idx, 4, row["wins"])
            worksheet.write(row_idx, 5, row["losses"])
            worksheet.write(row_idx, 6, row["matches"])
            worksheet.write(row_idx, 7, row["points"])
            row_idx += 1

    workbook.close()
    response = Response(output.getvalue(), mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response.headers["Content-Disposition"] = "attachment; filename=competition_results.xlsx"
    return response
