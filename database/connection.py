import psycopg2

import os
import psycopg2


def connect_db():
    """Connect to the PharmaCare PostgreSQL database.

    Set PHARMACARE_DB_PASSWORD in your environment before starting the app.
    """
    try:
        return psycopg2.connect(
            host=os.getenv("PHARMACARE_DB_HOST", "localhost"),
            database=os.getenv("PHARMACARE_DB_NAME", "Pharmacy_management_system"),
            user=os.getenv("PHARMACARE_DB_USER", "postgres"),
            password=os.getenv("PHARMACARE_DB_PASSWORD", "@October31"),
            port=os.getenv("PHARMACARE_DB_PORT", "5432")
        )
    except psycopg2.Error as error:
        print("Database connection failed:", error)
        return None
