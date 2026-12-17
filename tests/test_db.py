# test_db.py
import sqlite3
import pytest
from db import insert_record, get_summary

@pytest.fixture
def db_conn():
    conn = sqlite3.connect(":memory:")
    query = """
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY,
            status TEXT NOT NULL CHECK(status IN ('INFO', 'ERROR', 'TIMEOUT')),
            message TEXT NOT NULL
        )
    """
    conn.execute(query)
    yield conn
    conn.close()

def test_insert_valid_record(db_conn):
    record = (1, "INFO", "This is an info message")
    insert_record(record, db_conn)

    cursor = db_conn.cursor()
    cursor.execute("SELECT * FROM records WHERE id=1")

    assert cursor.fetchone() == record


def test_duplicate_primary_key_ignored(db_conn):
    record_1 = (1, "INFO", "This is an info message")
    record_2 = (1, "TIMEOUT", "This is Duplicate ID message")

    insert_record(record_1, db_conn)
    insert_record(record_2, db_conn)

    cursor = db_conn.cursor()
    cursor.execute("SELECT * FROM records WHERE status='TIMEOUT'")

    assert cursor.fetchone() is None


def test_invalid_status_ignored(db_conn):
    record = (12, "WARNING", "This is a WARNING message")
    insert_record(record, db_conn)

    cursor = db_conn.cursor()
    cursor.execute("SELECT * FROM records WHERE id=12")

    assert cursor.fetchone() is None

def test_get_summary_with_record(db_conn):
    record_1 = (1, "INFO", "This is an info message")
    record_2 = (2, "TIMEOUT", "This is Duplicate ID message")
    record_3 = (3, "ERROR", "This is an error message")

    insert_record(record_1, db_conn)
    insert_record(record_2, db_conn)
    insert_record(record_3, db_conn)

    results = get_summary(db_conn)

    assert results == (3,1,1,1) # represents total_count, total_info, total_error, total_timeout
