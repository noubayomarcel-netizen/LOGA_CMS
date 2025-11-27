"""
LOGA CMS - Results blueprint (blueprints/results.py)
Handles computing and displaying competition results and exports.
"""

from flask import Blueprint, render_template, Response, flash, jsonify
import io
import csv
from services.results import compute_results

# ✅ Blueprint setup
bp = Blueprint(
    "results",
    __name__,
    url_prefix="/results",
    template_folder="../templates/results"
)

# Common headers
RESULT_HEADERS = ["Group", "Athlete", "Medal", "Wins", "Losses", "Matches", "Points"]


@bp.route("/")
def show_results():
    """
    Compute and display competition results.
    The compute_results() service returns structured data:
    list of groups with ranked athlete stats.
    """
    try:
        data = compute_results()
    except Exception as e:
        data = []
        print(f"[Results] Error computing results: {e}")
        flash("Unable to compute results at this time.", "danger")

    return render_template("results/resultsCMS.html", data=data)


# ✅ CSV Export
@bp.route("/export/csv")
def export_csv():
    """
    Export results as CSV for all groups.
    Includes medals for top 3 athletes.
    """
    try:
        data = compute_results()
    except Exception as e:
        data = []
        print(f"[Results] Error computing results for CSV export: {e}")
        flash("Unable to export results at this time.", "danger")

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(RESULT_HEADERS)

    for group_data in data:
        g = group_data.get("group")
        for row in group_data.get("results", []):
            a = row.get("athlete")
            writer.writerow([
                getattr(g, "label", ""),
                getattr(a, "name", ""),
                row.get("medal", ""),
                row.get("wins", 0),
                row.get("losses", 0),
                row.get("matches", 0),
                row.get("points", 0),
            ])

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=results.csv"
    return response


# ✅ Excel Export
@bp.route("/export/excel")
def export_excel():
    """
    Export results as Excel (.xlsx) for all groups.
    Includes medals for top 3 athletes.
    """
    try:
        data = compute_results()
    except Exception as e:
        data = []
        print(f"[Results] Error computing results for Excel export: {e}")
        flash("Unable to export results at this time.", "danger")

    import xlsxwriter
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet("Results")

    # Header row
    for col, header in enumerate(RESULT_HEADERS):
        worksheet.write(0, col, header)

    row_index = 1
    for group_data in data:
        g = group_data.get("group")
        for row in group_data.get("results", []):
            a = row.get("athlete")
            worksheet.write(row_index, 0, getattr(g, "label", ""))
            worksheet.write(row_index, 1, getattr(a, "name", ""))
            worksheet.write(row_index, 2, row.get("medal", ""))
            worksheet.write(row_index, 3, row.get("wins", 0))
            worksheet.write(row_index, 4, row.get("losses", 0))
            worksheet.write(row_index, 5, row.get("matches", 0))
            worksheet.write(row_index, 6, row.get("points", 0))
            row_index += 1

    workbook.close()
    output.seek(0)

    response = Response(
        output.read(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response.headers["Content-Disposition"] = "attachment; filename=results.xlsx"
    return response


# ✅ JSON Export (for APIs or integrations)
@bp.route("/export/json")
def export_json():
    """
    Export results as JSON for all groups.
    Useful for API integrations or external systems.
    """
    try:
        data = compute_results()
    except Exception as e:
        data = []
        print(f"[Results] Error computing results for JSON export: {e}")
        flash("Unable to export results at this time.", "danger")

    return jsonify(data)
