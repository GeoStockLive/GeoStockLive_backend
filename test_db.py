import sys
import os
import psycopg2
sys.path.append(os.getcwd())

try:
    from services.api_gateway.config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
    print('DB Connection: SUCCESS')
    cur = conn.cursor()
    
    # Check tables
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
    tables = [r[0] for r in cur.fetchall()]
    print('Tables:', tables)
    
    # Check events data
    if 'events' in tables:
        cur.execute("SELECT COUNT(*) FROM events")
        print('Events count:', cur.fetchone()[0])
        cur.execute("SELECT id, event_type, title, source_count FROM events LIMIT 1")
        print('Sample Event:', cur.fetchone())
    else:
        print('Table events DOES NOT EXIST')
        
    # Check risk_scores data
    if 'risk_scores' in tables:
        cur.execute("SELECT COUNT(*) FROM risk_scores")
        print('Risk scores count:', cur.fetchone()[0])
    
    conn.close()
except Exception as e:
    print('DB Connection FAILED:', str(e))
