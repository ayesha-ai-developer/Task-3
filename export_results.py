import sqlite3
import os
import csv

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'ecommerce.db')
SQL_FILE = os.path.join(BASE, 'ecommerce_sql_queries.sql')
OUT_DIR = os.path.join(BASE, 'outputs')

os.makedirs(OUT_DIR, exist_ok=True)

def read_statements(sql_path):
    with open(sql_path, encoding='utf-8') as f:
        raw = f.read()
    parts = [p.strip() for p in raw.split(';') if p.strip()]
    return parts

def is_select(stmt):
    s = stmt.lstrip().upper()
    return s.startswith('SELECT') or s.startswith('WITH')

def write_csv(path, cols, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if cols:
            writer.writerow(cols)
        for r in rows:
            writer.writerow([None if v is None else str(v) for v in r])

def write_text(path, cols, rows):
    with open(path, 'w', encoding='utf-8') as f:
        if cols:
            f.write('| ' + ' | '.join(cols) + ' |\n')
        for r in rows:
            f.write('| ' + ' | '.join('NULL' if v is None else str(v) for v in r) + ' |\n')
        f.write('\n-- rows: %d\n' % len(rows))

def main():
    if not os.path.exists(DB):
        print('Database not found at', DB)
        return
    if not os.path.exists(SQL_FILE):
        print('SQL file not found at', SQL_FILE)
        return

    stmts = read_statements(SQL_FILE)
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    select_count = 0

    for i, stmt in enumerate(stmts, start=1):
        cleaned = '\n'.join(line for line in stmt.splitlines() if not line.strip().startswith('--')).strip()
        if not cleaned:
            continue
        if is_select(cleaned):
            select_count += 1
            try:
                cur.execute(cleaned)
                rows = cur.fetchall()
                cols = [d[0] for d in cur.description] if cur.description else []
                csv_path = os.path.join(OUT_DIR, f'select_{select_count}.csv')
                txt_path = os.path.join(OUT_DIR, f'select_{select_count}.txt')
                write_csv(csv_path, cols, rows)
                write_text(txt_path, cols, rows)
                print(f'Wrote {csv_path} ({len(rows)} rows)')
            except Exception as e:
                err_path = os.path.join(OUT_DIR, f'select_{select_count}_error.txt')
                with open(err_path, 'w', encoding='utf-8') as ef:
                    ef.write(str(e))
                print('Error executing SELECT, wrote', err_path)
        else:
            try:
                cur.executescript(cleaned)
                conn.commit()
            except Exception as e:
                print('Non-select execution error:', e)

    conn.close()
    print('Done. Outputs in', OUT_DIR)

if __name__ == '__main__':
    main()
