import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'ecommerce.db')
conn = sqlite3.connect(db_path)
try:
    try:
        conn.execute('CREATE INDEX IF NOT EXISTS idx_translation_category ON product_category_name_translation (_product_category_name, product_category_name_english)')
        conn.commit()
        print('Created idx_translation_category on product_category_name_translation')
    except Exception as e:
        print('Error creating index:', e)
finally:
    conn.close()
