@bp.route("/export/excel_analytics_charts")
def events_export_excel_analytics_charts():
    """
    Export all match events into Excel workbook with three sheets:
    - Score Events
    - Timer Events
    - Analytics Summary (with charts, including cumulative points line chart)
    """
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})

    # ✅ Score Events sheet
    ws_score = workbook.add_worksheet("Score Events")
    score_headers = [
        "Match ID", "Round", "Phase Level", "Status", "Timestamp",
        "Athlete", "Points", "Foul", "Phase"
    ]
    for col, header in enumerate(score_headers):
        ws_score.write(0, col, header)

    row_score = 1
    matches = Match.query.order_by(Match.id.asc()).all()
    for m in matches:
        for se in m.score_events:
            ws_score.write_row(row_score, 0, [
                m.id,
                m.round_name,
                m.phase_level or "",
                m.status,
                se.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                se.athlete.name if se.athlete else se.athlete_id,
                se.points,
                se.foul,
                se.phase or ""
            ])
            row_score += 1

    # ✅ Timer Events sheet
    ws_timer = workbook.add_worksheet("Timer Events")
    timer_headers = ["Match ID", "Round", "Phase Level", "Status", "Timestamp", "Extra"]
    for col, header in enumerate(timer_headers):
        ws_timer.write(0, col, header)

    row_timer = 1
    for m in matches:
        for te in m.timer_events:
            ws_timer.write_row(row_timer, 0, [
                m.id,
                m.round_name,
                m.phase_level or "",
                m.status,
                te.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                te.extra or "{}"
            ])
            row_timer += 1

    # ✅ Analytics Summary sheet
    ws_summary = workbook.add_worksheet("Analytics Summary")
    summary_headers = ["Match ID", "Round", "Phase Level", "Status", "Total Points", "Total Fouls", "Timer Events", "Cumulative Points"]
    for col, header in enumerate(summary_headers):
        ws_summary.write(0, col, header)

    row_summary = 1
    cumulative_points = 0
    for m in matches:
        total_points = sum(se.points for se in m.score_events)
        total_fouls = sum(1 for se in m.score_events if se.foul)
        timer_count = len(m.timer_events)
        cumulative_points += total_points

        ws_summary.write_row(row_summary, 0, [
            m.id,
            m.round_name,
            m.phase_level or "",
            m.status,
            total_points,
            total_fouls,
            timer_count,
            cumulative_points
        ])
        row_summary += 1

    # ✅ Add charts helper
    def add_chart(sheet, title, series_name, col_values, cell_location, y_axis_name, chart_type='column'):
        chart = workbook.add_chart({'type': chart_type})
        chart.add_series({
            'name': series_name,
            'categories': ['Analytics Summary', 1, 0, row_summary-1, 0],  # Match IDs
            'values':     ['Analytics Summary', 1, col_values, row_summary-1, col_values],
        })
        chart.set_title({'name': title})
        chart.set_x_axis({'name': 'Match ID'})
        chart.set_y_axis({'name': y_axis_name})
        sheet.insert_chart(cell_location, chart)

    # ✅ Column charts
    add_chart(ws_summary, "Points per Match", "Total Points", 4, 'I2', "Points")
    add_chart(ws_summary, "Fouls per Match", "Total Fouls", 5, 'I20', "Fouls")
    add_chart(ws_summary, "Timer Events per Match", "Timer Events", 6, 'I38', "Events")

    # ✅ Line chart for cumulative points
    add_chart(ws_summary, "Cumulative Points Trend", "Cumulative Points", 7, 'I56', "Cumulative Points", chart_type='line')

    workbook.close()
    output.seek(0)

    return Response(
        output.read(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=events_analytics_charts.xlsx"}
    )
