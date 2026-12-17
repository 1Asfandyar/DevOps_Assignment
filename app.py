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
        total, total_info, total_errors, total_timeouts = get_summary(get_db_connection(db))

        return jsonify({
            "status": "success",
            "summary": {
                "total": total,
                "INFO": total_info,
                "ERROR": total_errors,
                "TIMEOUT": total_timeouts,
            },
        }), 200
        
    return app

def parse_line(line):
    try:
        record_id, status, message = line.split('|')
        return int(record_id), status.strip(), message
    except ValueError:
        logging.info(f"[+] Failed to parse line: {line.strip()}. Skipping broken record.")
        return None, None, None

def process_file(path, db):
    with open(path, encoding='utf-8') as file:
        for record in file:
            parsed_record = parse_line(record)
            if parsed_record[0] is None:
                continue
            insert_record(parsed_record, get_db_connection(db))

def ingest(paths, db):
    init_db(get_db_connection(db))
    with ThreadPoolExecutor(max_workers=5 ) as pool:
        for path in paths:
            pool.submit(process_file, path, db).result()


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
        init_db(get_db_connection(args.db))
        create_app(args.db).run(host='127.0.0.1', port=8000)


if __name__ == '__main__':
    main()