import psycopg2
from datetime import datetime, timedelta
from services.api_gateway.config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
from services.country_standardization import standardize_country_name as standardize_country, standardize_country_list

def init_db():
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
    cur = conn.cursor()

    print("Clearing existing data (Silent Cleanup)...")
    tables = [
        "user_trades", "portfolios", "user_preferences", "users",
        "trading_signals", "risk_scores", "event_entities", "events", "news_sources"
    ]
    for table in tables:
        cur.execute(f"DROP TABLE IF EXISTS {table} CASCADE;")

    print("Creating tables (Industry Standard Schema)...")
    
    # --- USER & PORTFOLIO MANAGEMENT ---
    cur.execute("""
    CREATE TABLE users (
        id VARCHAR(255) PRIMARY KEY,
        email VARCHAR(255) UNIQUE NOT NULL,
        full_name VARCHAR(255),
        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cur.execute("""
    CREATE TABLE user_preferences (
        user_id VARCHAR(255) PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
        risk_tolerance VARCHAR(50) DEFAULT 'medium',
        preferred_sectors VARCHAR[] DEFAULT '{}',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cur.execute("""
    CREATE TABLE portfolios (
        id SERIAL PRIMARY KEY,
        user_id VARCHAR(255) REFERENCES users(id) ON DELETE CASCADE,
        name VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cur.execute("""
    CREATE TABLE user_trades (
        id SERIAL PRIMARY KEY,
        portfolio_id INT REFERENCES portfolios(id) ON DELETE CASCADE,
        asset VARCHAR(50) NOT NULL,
        action VARCHAR(10) NOT NULL, -- BUY, SELL
        quantity FLOAT NOT NULL,
        execution_price FLOAT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # --- REAL-TIME INTELLIGENCE & NEWS ---
    cur.execute("""
    CREATE TABLE news_sources (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) UNIQUE NOT NULL,
        credibility_score FLOAT NOT NULL DEFAULT 1.0
    );
    """)

    cur.execute("""
    CREATE TABLE events (
        id VARCHAR(50) PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        content TEXT NOT NULL,
        event_type VARCHAR(100) NOT NULL,
        sentiment_score FLOAT NOT NULL,
        source_id INT REFERENCES news_sources(id) ON DELETE SET NULL,
        timestamp TIMESTAMP NOT NULL
    );
    """)

    cur.execute("""
    CREATE TABLE event_entities (
        id SERIAL PRIMARY KEY,
        event_id VARCHAR(50) REFERENCES events(id) ON DELETE CASCADE,
        entity_type VARCHAR(50) NOT NULL, -- 'country', 'asset', 'region'
        entity_name VARCHAR(100) NOT NULL
    );
    """)

    # --- RISK ANALYTICS & SIGNALS ---
    cur.execute("""
    CREATE TABLE risk_scores (
        country VARCHAR(100) PRIMARY KEY,
        risk_score FLOAT NOT NULL,
        primary_event_id VARCHAR(50) REFERENCES events(id) ON DELETE SET NULL,
        last_updated TIMESTAMP NOT NULL
    );
    """)

    cur.execute("""
    CREATE TABLE trading_signals (
        id SERIAL PRIMARY KEY,
        asset VARCHAR(50) NOT NULL,
        action VARCHAR(10) NOT NULL,
        confidence FLOAT NOT NULL,
        reasoning TEXT,
        linked_event_id VARCHAR(50) REFERENCES events(id) ON DELETE SET NULL,
        timestamp TIMESTAMP NOT NULL
    );
    """)

    print("Seeding initial reference data...")
    
    # 1. Seed News Sources
    cur.execute("INSERT INTO news_sources (name, credibility_score) VALUES ('Reuters', 0.95), ('Bloomberg', 0.98), ('AP', 0.94) RETURNING id")
    sources = cur.fetchall()
    reuters_id = sources[0][0]
    
    # 2. Seed Users & Portfolios (Paper Trading Demo)
    cur.execute("INSERT INTO users (id, email, full_name) VALUES ('demo_user_1', 'demo@geostocklive.com', 'Demo User')")
    cur.execute("INSERT INTO user_preferences (user_id, risk_tolerance) VALUES ('demo_user_1', 'high')")
    cur.execute("INSERT INTO portfolios (user_id, name) VALUES ('demo_user_1', 'Global Macro Fund') RETURNING id")
    portfolio_id = cur.fetchone()[0]
    
    # Give the user some paper trades
    cur.execute("""
        INSERT INTO user_trades (portfolio_id, asset, action, quantity, execution_price) 
        VALUES 
        (%s, 'Gold', 'BUY', 10, 2350.50),
        (%s, 'Brent Crude', 'BUY', 100, 85.20)
    """, (portfolio_id, portfolio_id))

    # 3. Seed Events & Entities
    now = datetime.utcnow()
    events_raw = [
        ("EV-001", "Eastern Europe: Suwalki Gap Monitoring", "NATO intelligence reports anomalous electronic warfare signals near the Suwalki Gap, suggesting a test of regional GPS jamming capabilities.", "military_maneuver", -4.2, reuters_id, now),
        ("EV-002", "Red Sea: Maritime Transit Disruption", "Commercial shipping lanes report a 40% drop in traffic following a surge in kinetic drone activities near the Bab el-Mandeb strait.", "maritime_security", -5.5, reuters_id, now - timedelta(hours=2)),
        ("EV-003", "South China Sea: Second Thomas Shoal Standoff", "Coast guard vessels engaged in a high-intensity water cannon exchange.", "territorial_dispute", -3.8, reuters_id, now - timedelta(hours=8))
    ]
    
    cur.executemany("""
        INSERT INTO events (id, title, content, event_type, sentiment_score, source_id, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, events_raw)
    
    # Entities for EV-001
    entities = [
        ("EV-001", "country", "Poland"), ("EV-001", "country", "Lithuania"), ("EV-001", "asset", "Gold"),
        ("EV-002", "country", "Yemen"), ("EV-002", "asset", "Brent Crude"), ("EV-002", "asset", "Shipping Freight Index"),
        ("EV-003", "country", "Philippines"), ("EV-003", "country", "China"), ("EV-003", "asset", "TSMC")
    ]
    cur.executemany("INSERT INTO event_entities (event_id, entity_type, entity_name) VALUES (%s, %s, %s)", entities)

    # 4. Risk Scores
    risk_mapping = [
        ('Ukraine', 0.92), ('Russia', 0.88), ('Israel', 0.95), ('Yemen', 0.91), 
        ('Poland', 0.39), ('Lithuania', 0.45), ('Philippines', 0.51), ('China', 0.58),
        ('USA', 0.35)
    ]
    risk_data = [(standardize_country(c), score, now) for c, score in risk_mapping]
    cur.executemany("""
        INSERT INTO risk_scores (country, risk_score, last_updated) 
        VALUES (%s, %s, %s)
    """, risk_data)

    # 5. Trading Signals
    signals_data = [
        ('Gold', 'BUY', 0.94, "Hedge against Suwalki Gap and Sahel instability clusters.", "EV-001", now),
        ('Brent Crude', 'BUY', 0.89, "Supply-side shock confirmed following Red Sea transit disruption.", "EV-002", now - timedelta(minutes=15)),
        ('TSMC', 'CAUTION', 0.82, "Heightened volatility linked to Second Thomas Shoal maritime escalations.", "EV-003", now - timedelta(hours=3))
    ]
    cur.executemany("INSERT INTO trading_signals (asset, action, confidence, reasoning, linked_event_id, timestamp) VALUES (%s, %s, %s, %s, %s, %s)", signals_data)

    conn.commit()
    cur.close()
    conn.close()
    print("Database initialization complete (Relational Schema applied).")

if __name__ == "__main__":
    init_db()
