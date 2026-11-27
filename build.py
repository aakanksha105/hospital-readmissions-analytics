"""Rebuild the SQL tables and query outputs from the included data extracts."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def load(db, path, table, integer_columns=()):
    with path.open(newline='') as handle:
        rows = csv.reader(handle)
        columns = next(rows)
        schema = ', '.join(f'"{col}" {"INTEGER" if col in integer_columns else "TEXT"}' for col in columns)
        db.execute(f'CREATE TABLE {table} ({schema})')
        db.executemany(f'INSERT INTO {table} VALUES ({",".join("?" for _ in columns)})', rows)

def export(db, sql, path):
    result = db.execute(sql)
    with path.open('w', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow([col[0] for col in result.description])
        writer.writerows(result)

def build():
    health = ROOT
    (health / 'results').mkdir(exist_ok=True)
    with sqlite3.connect(':memory:') as db:
        load(db, health / 'data' / 'cms-input.csv', 'raw_cms')
        db.executescript((health / 'sql' / 'analysis.sql').read_text())
        assert db.execute('SELECT COUNT(*) = COUNT(DISTINCT facility_id || measure_id) FROM clean').fetchone()[0]
        for view in ('clean', 'state_summary', 'hf_ranking'):
            export(db, f'SELECT * FROM {view}', health / 'results' / f'{view}.csv')


if __name__ == '__main__':
    build()
