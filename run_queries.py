import sqlite3
import csv
import os
import glob
import sys
import re


def sanitize(col):
    # Remove BOM and control characters, trim whitespace
    if col is None:
        return ''
    s = col.strip()
    # strip common BOM
    s = s.lstrip('\ufeff')
    # remove non-printable/control chars
    s = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', s)
    # replace spaces with underscore
    s = s.replace(' ', '_')
    # allow only alphanumeric and underscore
    s = re.sub(r'[^0-9A-Za-z_]', '', s)
    # avoid empty column names
    if not s:
        s = 'col'
    return s


def create_table(conn, table_name, headers):
    cols = [f'"{sanitize(h)}" TEXT' for h in headers]
    sql = f'CREATE TABLE IF NOT EXISTS "{table_name}" ({", ".join(cols)});'
    conn.execute(sql)
    conn.commit()


def import_csv_to_table(conn, csv_path, table_name):
    with open(csv_path, encoding='utf-8') as f:
        reader = csv.reader(f)
        try:
            headers = next(reader)
        except StopIteration:
            return
        headers_s = [sanitize(h) for h in headers]
        create_table(conn, table_name, headers)
        placeholders = ','.join('?' for _ in headers_s)
        insert_sql = f'INSERT INTO "{table_name}" ({",".join(["\""+h+"\"" for h in headers_s])}) VALUES ({placeholders})'
        rows = [tuple(row) for row in reader]
        if rows:
            conn.executemany(insert_sql, rows)
            conn.commit()


def run_sql_file(conn, sql_file_path):
    with open(sql_file_path, encoding='utf-8') as f:
        raw = f.read()

    # Naive split on semicolon to get statements; skip empty and comment-only chunks
    statements = [s.strip() for s in raw.split(';')]

    for idx, stmt in enumerate(statements, start=1):
        if not stmt:
            continue
        # remove leading/trailing SQL line comments for detection
        stripped = '\n'.join(line for line in stmt.splitlines() if not line.strip().startswith('--')).strip()
        if not stripped:
            continue

        try:
            first_word = stripped.split(None, 1)[0].upper()
        except Exception:
            first_word = ''

        print(f'--- Executing statement #{idx}: {first_word}')

        try:
            if first_word == 'SELECT' or stripped.upper().startswith('WITH'):
                cur = conn.execute(stripped)
                cols = [d[0] for d in cur.description] if cur.description else []
                rows = cur.fetchall()
                if cols:
                    print('| ' + ' | '.join(cols) + ' |')
                for r in rows:
                    print('| ' + ' | '.join(str(c) if c is not None else 'NULL' for c in r) + ' |')
                print(f'-- rows: {len(rows)}\n')
            else:
                conn.execute(stripped)
                conn.commit()
                print('-- OK\n')
        except Exception as e:
            print(f'-- ERROR executing statement #{idx}: {e}\n')


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)

    db_path = os.path.join(base_dir, 'ecommerce.db')
    sql_file = os.path.join(base_dir, 'ecommerce_sql_queries.sql')

    if not os.path.exists(sql_file):
        print(f'Error: SQL file not found at {sql_file}')
        sys.exit(2)

    csv_files = glob.glob(os.path.join(base_dir, '*.csv'))
    if not csv_files:
        print('No CSV files found in directory to import.')

    conn = sqlite3.connect(db_path)

    print(f'Using SQLite DB at: {db_path}\n')

    for csv_path in csv_files:
        table_name = os.path.splitext(os.path.basename(csv_path))[0]
        print(f'Importing "{csv_path}" into table "{table_name}"...')
        try:
            import_csv_to_table(conn, csv_path, table_name)
            print('-- imported\n')
        except Exception as e:
            print(f'-- ERROR importing {csv_path}: {e}\n')

    print('\nRunning SQL file and printing SELECT outputs:\n')
    run_sql_file(conn, sql_file)

    conn.close()


if __name__ == '__main__':
    main()
