import sqlite3
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'ecommerce.db')
SQL_FILE = os.path.join(BASE, 'ecommerce_sql_queries.sql')
OUT_FILE = os.path.join(BASE, 'sql_output.txt')

def clean_stmt(stmt):
    return '\n'.join(line for line in stmt.splitlines() if not line.strip().startswith('--')).strip()

def is_select(stmt):
    s = stmt.lstrip().upper()
    return s.startswith('SELECT') or s.startswith('WITH')

def write_line(f, line=''):
    f.write(line + '\n')

def main():
    if not os.path.exists(DB):
        print('Database not found at', DB)
        sys.exit(1)
    if not os.path.exists(SQL_FILE):
        print('SQL file not found at', SQL_FILE)
        sys.exit(2)

    with open(SQL_FILE, encoding='utf-8') as fh:
        raw = fh.read()

    statements = [p.strip() for p in raw.split(';') if p.strip()]

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    with open(OUT_FILE, 'w', encoding='utf-8') as out:
        write_line(out, 'SQL Execution Output')
        write_line(out, '====================')
        write_line(out, '')

        for idx, stmt in enumerate(statements, start=1):
            cleaned = clean_stmt(stmt)
            if not cleaned:
                continue
            header = f'--- Statement #{idx} ---'
            write_line(out, header)
            write_line(out, cleaned)
            write_line(out, '')

            try:
                if is_select(cleaned):
                    cur.execute(cleaned)
                    cols = [d[0] for d in cur.description] if cur.description else []
                    rows = cur.fetchall()
                    if cols:
                        write_line(out, '| ' + ' | '.join(cols) + ' |')
                    for r in rows:
                        write_line(out, '| ' + ' | '.join('NULL' if v is None else str(v) for v in r) + ' |')
                    write_line(out, f'-- rows: {len(rows)}')
                else:
                    # run non-select statements
                    cur.executescript(cleaned)
                    conn.commit()
                    write_line(out, '-- OK')
            except Exception as e:
                write_line(out, f'-- ERROR: {e}')

            write_line(out, '')

    conn.close()
    print('Wrote combined output to', OUT_FILE)

if __name__ == '__main__':
    main()
