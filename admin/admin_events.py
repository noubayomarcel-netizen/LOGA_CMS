from flask import render_template, Response
import io, os
from weasyprint import HTML
import matplotlib.pyplot as plt

@bp.route("/export/pdf")
def events_export_pdf():
    """
    Export analytics summary as a PDF report with charts.
    """
    matches = Match.query.order_by(Match.id.asc()).all()

    enriched_matches = []
    cumulative_points = 0
    for m in matches:
        total_points = sum(se.points for se in m.score_events)
        total_fouls = sum(1 for se in m.score_events if se.foul)
        timer_count = len(m.timer_events)
        cumulative_points += total_points

        enriched_matches.append({
            "id": m.id,
            "round_name": m.round_name,
            "phase_level": m.phase_level or "",
            "status": m.status,
            "total_points": total_points,
            "total_fouls": total_fouls,
            "timer_count": timer_count,
            "cumulative_points": cumulative_points,
        })

    # ✅ Precompute arrays
    match_ids = [m["id"] for m in enriched_matches]
    points_data = [m["total_points"] for m in enriched_matches]
    fouls_data = [m["total_fouls"] for m in enriched_matches]
    timer_data = [m["timer_count"] for m in enriched_matches]
    cumulative_data = [m["cumulative_points"] for m in enriched_matches]

    # ✅ Ensure charts directory exists
    charts_dir = os.path.join("static", "charts")
    os.makedirs(charts_dir, exist_ok=True)

    # ✅ Helper to save charts
    def save_chart(x, y, title, filename, chart_type="bar", color="blue"):
        plt.figure(figsize=(6,4))
        if chart_type == "bar":
            plt.bar(x, y, color=color)
        elif chart_type == "line":
            plt.plot(x, y, marker="o", color=color)
        plt.title(title)
        plt.xlabel("Match ID")
        plt.ylabel(title)
        plt.tight_layout()
        plt.savefig(os.path.join(charts_dir, filename))
        plt.close()

    # Generate charts
    save_chart(match_ids, points_data, "Points per Match", "points_chart.png", "bar", "#007bff")
    save_chart(match_ids, fouls_data, "Fouls per Match", "fouls_chart.png", "bar", "#ffc107")
    save_chart(match_ids, timer_data, "Timer Events per Match", "timer_chart.png", "bar", "#17a2b8")
    save_chart(match_ids, cumulative_data, "Cumulative Points Trend", "cumulative_chart.png", "line", "#28a745")

    # ✅ Render HTML for PDF
    html_content = render_template(
        "admin/events_pdf.html",
        matches=enriched_matches
    )

    pdf_file = io.BytesIO()
    HTML(string=html_content, base_url=".").write_pdf(pdf_file)
    pdf_file.seek(0)

    return Response(
        pdf_file.read(),
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=events_analytics.pdf"}
    )
