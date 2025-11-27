# LOGA Competition Management System (LOGA CMS)

LOGA CMS is a modular, branded competition management system designed to handle athlete registration, bracket generation, scorekeeping, and referee/admin dashboards.  
It is built with **Flask**, **SQLAlchemy**, and **Bootstrap**, with a focus on clarity, usability, and maintainability.

---

## 🚀 Features

- **Athlete Management**
  - Bulk CSV import, inline editing, and deletion
  - Internationalization with ISO 3166‑1 alpha‑2 country codes and flags
- **Bracket Management**
  - Automatic knockout bracket seeding
  - Hybrid formats (Group Stage → Knockout)
  - Phase verification utilities
- **Scorekeeping**
  - BJJ and Wrestling scoring service (`scoring6.py`)
  - Fouls, resets, and undo/error recovery
  - JSON persistence for live scoreboard/monitor views
- **Admin Dashboard**
  - CRUD controls for athletes, matches, and settings
  - Diagnostics view (`/admin/diagnostic`) showing blueprint/route coverage
- **Configuration**
  - Environment‑driven settings via `ConfigLoader`
  - Separate `configCMS.py` for Flask app defaults
- **Utilities**
  - Seed scripts for athletes, countries, and matches
  - Static diagnostic scripts for blueprints and routes
  - Export diagnostics to CSV, JSON, and HTML

---

## 📂 Project Structure

