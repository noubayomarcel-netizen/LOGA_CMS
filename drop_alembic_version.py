import sqlite3

# Connect to your LOGA_CMS.db (creates file if missing)
conn = sqlite3.connect("LOGA_CMS.db")
cursor = conn.cursor()

# Drop Alembic's version table if it exists
cursor.execute("DROP TABLE IF EXISTS alembic_version;")

# Commit and close
conn.commit()
conn.close()

print("Alembic version table dropped successfully.")
