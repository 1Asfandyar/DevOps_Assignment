"""Recruitment starter: intentional defects; synthetic data only."""
import argparse
import glob
import logging
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from flask import Flask, jsonify

logging.basicConfig(level=logging.INFO)


def init_db(db):
    with sqlite3.connect(db) as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY, status TEXT NOT NULL CHECK(status IN (\'INFO\', \'ERROR\', \'TIMEOUT\')), message TEXT NOT NULL)')


def parse_line(line):
    try:
        record_id, status, message = line.split('|')
        return int(record_id), status.strip(), message
    except ValueError:
        logging.error(f"Failed to parse line: {line.strip()}")
        logging.info(f"Skipping broken record: {line.strip()}")
        return None, None, None
    


def process_file(path, conn):
    with open(path, encoding='utf-8') as file:
        for record in file:
            parsed_record = parse_line(record)
            if parsed_record[0] is None:
                continue
            conn.execute('INSERT OR IGNORE INTO records VALUES (?, ?, ?)', parsed_record)
        results = conn.commit()
        print(f"commit results ==> :{results}")


def ingest(paths, db):
    init_db(db)
    with sqlite3.connect(db,check_same_thread = False) as conn:
        with ThreadPoolExecutor(max_workers=5 ) as pool:
            for path in paths:
                pool.submit(process_file, path, conn).result()

def get_summary(db):

    query = """
                WITH total_count AS (
                    SELECT status, COUNT(*) AS total_count
                    FROM records
                ),
                total_info AS (
                    SELECT COUNT(status) AS total_info
                    FROM records
                    WHERE status = 'INFO'
                ),
                total_errors AS (
                    SELECT COUNT(status) AS total_errors
                    FROM records
                    WHERE status = 'ERROR'
                ),
                total_timeout AS (
                    SELECT COUNT(status) AS total_timeout
                    FROM records
                    WHERE status = 'TIMEOUT'
                )
                SELECT
                    total_count.total_count,
                    total_info.total_info,
                    total_errors.total_errors,
                    total_timeout.total_timeout
                FROM
                    total_count,
                    total_info,
                    total_errors,
                    total_timeout
            """
    with sqlite3.connect(db) as conn:
        results = conn.execute(query).fetchone()
        
        return results[0], results[1], results[2], results[3]


def create_app(db):
    app = Flask(__name__)

    @app.get('/summary')
    def summary():
        total, total_info, total_errors, total_timeouts = get_summary(db)
        return jsonify(total=total, info=total_info, errors=total_errors, timeouts=total_timeouts)  # TODO

    return app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['ingest', 'serve'])
    parser.add_argument('--db', default='results.db')
    parser.add_argument('paths', nargs='*')
    args = parser.parse_intermixed_args()
    if args.command == 'ingest':
        paths = []
        for p in args.paths or ['logs']:
            if Path(p).is_dir():
                paths.extend(sorted(str(f) for f in Path(p).glob('*.log')))
            elif glob.has_magic(p):
                paths.extend(sorted(glob.glob(p)))
            else:
                paths.append(p)
        ingest(paths, args.db)
    else:
        init_db(args.db)
        create_app(args.db).run(host='127.0.0.1', port=8000)


if __name__ == '__main__':
    main()