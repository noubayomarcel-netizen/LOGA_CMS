"""
LOGA Competition Management System (LOGA CMS)
Static diagnostic script to list blueprint names, route functions,
cross-check against app.register_blueprint calls,
and export results to CSV, JSON, and HTML.
"""

import os
import re
import csv
import json

CMS_DIR = os.path.join(os.path.dirname(__file__), "")
APP_FILE = os.path.join(os.path.dirname(__file__), "app.py")
EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

def scan_routes():
    print("\n=== Static Blueprint Diagnostic for LOGA CMS ===")

    defined_blueprints = {}

    # Scan all routes.py files
    for root, dirs, files in os.walk(CMS_DIR):
        for file in files:
            if file == "routes.py":
                path = os.path.join(root, file)
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()

                    bp_matches = re.findall(r'Blueprint\("([^"]+)"', content)
                    if bp_matches:
                        print(f"\n📂 {path}")
                        for bp_name in bp_matches:
                            print(f"   Blueprint name: {bp_name}")
                            routes = re.findall(r'def\s+(\w+)\s*\(', content)
                            for r in routes:
                                print(f"   └── Route function: {r}")

                            defined_blueprints[bp_name] = {
                                "path": path,
                                "routes": routes
                            }

    # Scan app.py for registered blueprints
    registered_blueprints = []
    if os.path.exists(APP_FILE):
        with open(APP_FILE, "r", encoding="utf-8") as f:
            app_content = f.read()
            registered_blueprints = re.findall(r'app\.register_blueprint\((\w+)', app_content)

    print("\n=== Cross-check with app.register_blueprint ===")
    results = []
    for bp, info in defined_blueprints.items():
        registered = bp in registered_blueprints
        print(f"{'✔' if registered else '⚠'} Blueprint '{bp}' "
              f"{'registered' if registered else 'NOT registered'} "
              f"(file: {info['path']})")
        results.append({
            "blueprint": bp,
            "file": info["path"],
            "routes": info["routes"],
            "registered": registered
        })

    for bp in registered_blueprints:
        if bp not in defined_blueprints:
            print(f"⚠ Registered blueprint '{bp}' not found in any routes.py")
            results.append({
                "blueprint": bp,
                "file": None,
                "routes": [],
                "registered": True,
                "warning": "Registered but not defined"
            })

    print("===============================================\n")

    # Export to CSV
    csv_file = os.path.join(EXPORT_DIR, "blueprint_diagnostic.csv")
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Blueprint", "File", "Routes", "Registered", "Warning"])
        for r in results:
            writer.writerow([
                r["blueprint"],
                r.get("file"),
                ";".join(r.get("routes", [])),
                r.get("registered"),
                r.get("warning", "")
            ])

    # Export to JSON
    json_file = os.path.join(EXPORT_DIR, "blueprint_diagnostic.json")
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    # Export to HTML
    html_file = os.path.join(EXPORT_DIR, "blueprint_diagnostic.html")
    with open(html_file, "w", encoding="utf-8") as f:
        f.write("<!doctype html><html lang='en'><head><meta charset='utf-8'>")
        f.write("<title>LOGA CMS Blueprint Diagnostic</title>")
        f.write("<link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css' rel='stylesheet'>")
        f.write("</head><body class='p-4'>")
        f.write("<h2>LOGA CMS Blueprint Diagnostic</h2>")
        f.write("<table class='table table-striped table-bordered mt-3'>")
        f.write("<thead class='table-dark'><tr><th>Blueprint</th><th>File</th><th>Routes</th><th>Registered</th><th>Warning</th></tr></thead><tbody>")
        for r in results:
            f.write("<tr>")
            f.write(f"<td>{r['blueprint']}</td>")
            f.write(f"<td>{r.get('file') or '—'}</td>")
            f.write(f"<td>{'; '.join(r.get('routes', []))}</td>")
            f.write(f"<td>{'✔' if r.get('registered') else '⚠'}</td>")
            f.write(f"<td>{r.get('warning','')}</td>")
            f.write("</tr>")
        f.write("</tbody></table></body></html>")
    print(f"Results exported to:\n - {csv_file}\n - {json_file}\n - {html_file}")

if __name__ == "__main__":
    scan_routes()
