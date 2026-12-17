
import sqlite3

def get_db_connection(db):
    conn = sqlite3.connect(db, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db):
    with get_db_connection(db) as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY, status TEXT NOT NULL CHECK(status IN (\'INFO\', \'ERROR\', \'TIMEOUT\')), message TEXT NOT NULL)')

def insert_record(record, conn):
    conn.execute('INSERT OR IGNORE INTO records VALUES (?, ?, ?)', record)
    conn.commit()

def get_summary(db):
    query = """
                WITH total_count AS (
                    SELECT status, COUNT(*) OVER() AS total_count
                    FROM records
                ),
                total_info AS (
                    SELECT *, COUNT(status) FILTER(WHERE status='INFO') OVER() AS total_info
                    FROM total_count
                ),
                total_errors AS (
                    SELECT *, COUNT(status) FILTER(WHERE status='ERROR') OVER() AS total_error
                    FROM total_info
                ),
                total_timeout AS (
                    SELECT *, COUNT(status) FILTER(WHERE status='TIMEOUT') OVER() AS total_timeout
                    FROM total_errors
                )
                SELECT total_count, total_info, total_error, total_timeout FROM total_timeout
            """
    with get_db_connection(db) as conn:
        results = conn.execute(query).fetchone()        
        return results[0], results[1], results[2], results[3]
