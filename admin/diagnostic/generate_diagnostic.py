"""
LOGA CMS - Generate Diagnostic HTML Report (scripts/generate_diagnostic.py)
Runs verification checks for athletes, groups, matches, and countries,
then outputs results into an HTML file for admin dashboard viewing.
"""

import os
from collections import Counter
from extensions import db
from modelsCMS.models import Athlete, Match, Group, Country
from app import app  # Import the Flask app factory

EXPORTS_DIR = "exports"
HTML_FILE = os.path.join(EXPORTS_DIR, "blueprint_diagnostic.html")


def verify_athletes():
    athletes = Athlete.query.all()
    total = len(athletes)
    sports = Counter([a.sport for a in athletes if a.sport])
    levels = Counter([a.belt_or_award for a in athletes if a.belt_or_award])
    countries = Counter([a.country_code for a in athletes if a.country_code])
    waivers = Counter([a.waiver_signed for a in athletes])

    return {
        "total": total,
        "sports": sports,
        "levels": levels,
        "countries": countries,
        "waivers": waivers,
    }


def verify_groups():
    groups = Group.query.all()
    total = len(groups)
    sports = Counter([g.sport for g in groups if g.sport])
    comp_types = Counter([g.comp_type for g in groups if g.comp_type])

    return {
        "total": total,
        "sports": sports,
        "comp_types": comp_types,
    }


def verify_matches():
    matches = Match.query.all()
    total = len(matches)
    groups = Counter([m.group_id for m in matches if m.group_id])
    rounds = Counter([m.round_name for m in matches if m.round_name])
    statuses = Counter([m.status for m in matches if m.status])

    return {
        "total": total,
        "groups": groups,
        "rounds": rounds,
        "statuses": statuses,
    }


def verify_countries():
    countries = Country.query.order_by(Country.code.asc()).all()
    total = len(countries)
    codes = [c.code for c in countries]
    names = [c.name for c in countries]
    dup_codes = [code for code, count in Counter(codes).items() if count > 1]
    dup_names = [name for name, count in Counter(names).items() if count > 1]

    return {
        "total": total,
        "countries": [(c.code, c.name) for c in countries],
        "dup_codes": dup_codes,
        "dup_names": dup_names,
    }


def generate_html_report():
    with app.app_context():
        athlete_data = verify_athletes()
        group_data = verify_groups()
        match_data = verify_matches()
        country_data = verify_countries()

        os.makedirs(EXPORTS_DIR, exist_ok=True)

        html = ["<html><head><title>LOGA CMS Diagnostic Report</title></head><body>"]
        html.append("<h1>LOGA CMS Diagnostic Report</h1>")

        # Athletes
        html.append("<h2>Athletes</h2>")
        html.append(f"<p>Total athletes: {athlete_data['total']}</p>")
        html.append("<ul>")
        for sport, count in athlete_data["sports"].items():
            html.append(f"<li>{sport}: {count}</li>")
        html.append("</ul>")
        html.append("<ul>")
        for level, count in athlete_data["levels"].items():
            html.append(f"<li>{level}: {count}</li>")
        html.append("</ul>")
        html.append("<ul>")
        for country, count in athlete_data["countries"].items():
            html.append(f"<li>{country}: {count}</li>")
        html.append("</ul>")
        html.append(f"<p>Waivers signed: {athlete_data['waivers'].get(True,0)}, Not signed: {athlete_data['waivers'].get(False,0)}</p>")

        # Groups
        html.append("<h2>Groups</h2>")
        html.append(f"<p>Total groups: {group_data['total']}</p>")
        html.append("<ul>")
        for sport, count in group_data["sports"].items():
            html.append(f"<li>{sport}: {count}</li>")
        html.append("</ul>")
        html.append("<ul>")
        for comp_type, count in group_data["comp_types"].items():
            html.append(f"<li>{comp_type}: {count}</li>")
        html.append("</ul>")

        # Matches
        html.append("<h2>Matches</h2>")
        html.append(f"<p>Total matches: {match_data['total']}</p>")
        html.append("<ul>")
        for group_id, count in match_data["groups"].items():
            html.append(f"<li>Group {group_id}: {count}</li>")
        html.append("</ul>")
        html.append("<ul>")
        for round_name, count in match_data["rounds"].items():
            html.append(f"<li>{round_name}: {count}</li>")
        html.append("</ul>")
        html.append("<ul>")
        for status, count in match_data["statuses"].items():
            html.append(f"<li>{status}: {count}</li>")
        html.append("</ul>")

        # Countries
        html.append("<h2>Countries</h2>")
        html.append(f"<p>Total countries: {country_data['total']}</p>")
        html.append("<ul>")
        for code, name in country_data["countries"]:
            html.append(f"<li>{code} - {name}</li>")
        html.append("</ul>")
        if country_data["dup_codes"]:
            html.append(f"<p style='color:red;'>Duplicate codes: {country_data['dup_codes']}</p>")
        if country_data["dup_names"]:
            html.append(f"<p style='color:red;'>Duplicate names: {country_data['dup_names']}</p>")

        html.append("</body></html>")

        with open(HTML_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(html))

        print(f"[Diagnostic] Report generated at {HTML_FILE}")


if __name__ == "__main__":
    generate_html_report()
