import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'ecommerce.db')
print('DB path:', db_path)
conn = sqlite3.connect(db_path)
try:
    print('\nproduct_category_name_translation schema:')
    for row in conn.execute("PRAGMA table_info('product_category_name_translation')"):
        print(row)
    print('\nSample rows (limit 5):')
    try:
        for r in conn.execute('SELECT * FROM product_category_name_translation LIMIT 5'):
            print(r)
    except Exception as e:
        print('SELECT error:', e)
finally:
    conn.close()
