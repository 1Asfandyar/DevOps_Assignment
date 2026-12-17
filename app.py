"""Recruitment starter: intentional defects; synthetic data only."""
import argparse
import glob
import logging
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from flask import Flask, jsonify
from db import get_db_connection, init_db, get_summary, insert_record

logging.basicConfig(level=logging.INFO)


def create_app(db):
    app = Flask(__name__)

    @app.route("/")
    def home():
        return "Home Page"

    @app.get('/summary')
    def summary():
        total, total_info, total_errors, total_timeouts = get_summary(db)
        return jsonify(total=total, info=total_info, errors=total_errors, timeouts=total_timeouts)
    return app

def parse_line(line):
    try:
        record_id, status, message = line.split('|')
        return int(record_id), status.strip(), message
    except ValueError:
        logging.info(f"[+] Failed to parse line: {line.strip()}. Skipping broken record.")
        return None, None, None

def process_file(path, conn):
    with open(path, encoding='utf-8') as file:
        for record in file:
            parsed_record = parse_line(record)
            if parsed_record[0] is None:
                continue
            insert_record(parsed_record, conn)

def ingest(paths, db):
    init_db(db)
    with get_db_connection(db) as conn:
        with ThreadPoolExecutor(max_workers=5 ) as pool:
            for path in paths:
                pool.submit(process_file, path, conn).result()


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