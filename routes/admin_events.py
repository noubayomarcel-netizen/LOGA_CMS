<!-- LOGA CMS - Admin Events Template (templates/adminevents.html) -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>LOGA CMS Admin - Match Events</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/diagnostic.css') }}">
    <style>
        .search-bar {
            margin: 20px 0;
        }
        .search-bar input[type="number"] {
            padding: 6px;
            width: 120px;
        }
        .search-bar button {
            padding: 6px 12px;
            background-color: #0066cc;
            color: #fff;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        .search-bar button:hover {
            background-color: #004080;
        }
    </style>
</head>
<body>
    <header>
        <h1>Match Events Log</h1>
        <nav>
            <ul>
                <li><a href="/admin/dashboard">Dashboard</a></li>
                <li><a href="/admin/diagnostic">Diagnostics Hub</a></li>
                <li><a href="/admin/schema">Schema Check</a></li>
                <li><a href="/admin/seed">Seed Verification</a></li>
                <li><a href="/admin/events" class="active">Match Events</a></li>
            </ul>
        </nav>
    </header>

    <main>
        <h2>Event Timeline</h2>
        <p>Below are all recorded <strong>ScoreEvents</strong> and <strong>MatchEvents</strong> grouped by match.</p>

        <!-- ✅ Search bar -->
        <div class="search-bar">
            <form method="get" action="/admin/events">
                <label for="match_id">Filter by Match ID:</label>
                <input type="number" id="match_id" name="match_id" placeholder="e.g. 12">
                <button type="submit">Search</button>
            </form>
        </div>

        {% for match in matches %}
        <section class="match-block">
            <h3>Match #{{ match.id }} - {{ match.round_name }} ({{ match.phase_level or "N/A" }})</h3>
            <p>Status: {{ match.status }}</p>
            <p>Red Athlete: {{ match.athlete_red.name if match.athlete_red else "TBD" }} |
               Blue Athlete: {{ match.athlete_blue.name if match.athlete_blue else "TBD" }}</p>

            <h4>Score Events</h4>
            {% if match.score_events %}
                <ul>
                {% for se in match.score_events %}
                    <li>
                        <span class="event-time">{{ se.timestamp.strftime("%Y-%m-%d %H:%M:%S") }}</span> —
                        Athlete {{ se.athlete.name if se.athlete else se.athlete_id }}:
                        <strong>{{ se.points }} pts</strong>,
                        Fouls: {{ se.foul }},
                        Phase: {{ se.phase or "N/A" }}
                    </li>
                {% endfor %}
                </ul>
            {% else %}
                <p class="note">No score events recorded.</p>
            {% endif %}

            <h4>Timer Events</h4>
            {% if match.timer_events %}
                <ul>
                {% for te in match.timer_events %}
                    <li>
                        <span class="event-time">{{ te.timestamp.strftime("%Y-%m-%d %H:%M:%S") }}</span> —
                        Event: <strong>{{ te.event }}</strong>,
                        Extra: {{ te.extra or "{}" }}
                    </li>
                {% endfor %}
                </ul>
            {% else %}
                <p class="note">No timer events recorded.</p>
            {% endif %}
        </section>
        {% endfor %}
    </main>

    <footer>
        <p>&copy; {{ now.year }} LOGA CMS — Events Diagnostic</p>
    </footer>
</body>
</html>
