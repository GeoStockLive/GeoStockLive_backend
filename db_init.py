import psycopg2
from datetime import datetime, timedelta
import json
from services.api_gateway.config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

def init_db():
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
    cur = conn.cursor()

    # Drop tables if they exist
    print("Dropping old tables...")
    cur.execute("DROP TABLE IF EXISTS events CASCADE;")
    cur.execute("DROP TABLE IF EXISTS risk_scores CASCADE;")
    cur.execute("DROP TABLE IF EXISTS trading_signals CASCADE;")

    print("Creating tables...")
    # 1. Events Table (Multi-source verified)
    cur.execute("""
    CREATE TABLE events (
        id VARCHAR(50) PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        content TEXT NOT NULL,
        event_type VARCHAR(100) NOT NULL,
        sentiment_score FLOAT NOT NULL,
        countries VARCHAR[] NOT NULL,
        source_count INT DEFAULT 1,
        assets VARCHAR[] NOT NULL,
        timestamp TIMESTAMP NOT NULL
    );
    """)

    # 2. Risk Scores Table (ML-driven)
    cur.execute("""
    CREATE TABLE risk_scores (
        country VARCHAR(100) PRIMARY KEY,
        risk_score FLOAT NOT NULL,
        last_updated TIMESTAMP NOT NULL
    );
    """)

    # 3. Trading Signals Table
    cur.execute("""
    CREATE TABLE trading_signals (
        id SERIAL PRIMARY KEY,
        asset VARCHAR(50) NOT NULL,
        action VARCHAR(10) NOT NULL,
        confidence FLOAT NOT NULL,
        reasoning TEXT,
        timestamp TIMESTAMP NOT NULL
    );
    """)

    print("Seeding data...")
    now = datetime.utcnow()

    # Seed Events
    events_data = [
        ("EV-001", "Eastern Europe Military Buildup", "Satellite imagery confirms significant armored mobilization near border zones, corroborating anomalous social media activity.", "military_escalation", -4.8, ['Ukraine', 'Russia'], 14, ['Gold', 'WTI Oil', 'EUR/USD'], now),
        ("EV-002", "Middle East Escalation", "Heightened kinetic strikes reported. Diplomatic channels frozen.", "military_escalation", -5.2, ['Israel', 'Iran', 'United States of America'], 28, ['WTI Oil', 'LMT', 'Gold'], now - timedelta(hours=1)),
        ("EV-003", "OPEC+ Unexpected Meeting", "Emergency meeting scheduled; insiders suggest potential production cuts exceeding previous quotas.", "economic_policy", -3.2, ['Saudi Arabia', 'Russia', 'United States of America'], 22, ['WTI Oil', 'Brent Crude', 'XOM'], now - timedelta(hours=5)),
        ("EV-004", "Tech Regulator Action", "New antitrust investigations launched into major AI computing providers.", "regulatory_action", -1.5, ['United States of America', 'European Union'], 31, ['NVDA', 'MSFT', 'GOOGL'], now - timedelta(minutes=45)),
        ("EV-005", "Asian Subcontinent Infrastructure Deal", "Massive modernization pact signed.", "economic_recovery", 4.1, ['India', 'Japan'], 9, ['INDY', 'INR/USD'], now - timedelta(days=1)),
    ]
    cur.executemany("""
        INSERT INTO events (id, title, content, event_type, sentiment_score, countries, source_count, assets, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, events_data)

    # Seed Risk Scores
    risk_data = [
        ('Ukraine', 0.88, now),
        ('Russia', 0.82, now),
        ('China', 0.65, now),
        ('Taiwan', 0.72, now),
        ('United States of America', 0.35, now), # Green / Low Risk
        ('Germany', 0.28, now),
        ('Saudi Arabia', 0.55, now),
        ('India', 0.35, now), # Green / Low Risk
        ('Israel', 0.90, now),
        ('Iran', 0.85, now),
    ]
    cur.executemany("INSERT INTO risk_scores (country, risk_score, last_updated) VALUES (%s, %s, %s)", risk_data)

    # Seed Trading Signals
    signals_data = [
        ('Gold', 'BUY', 0.92, "Flight to safety amid EV-001 military escalation.", now),
        ('WTI Oil', 'BUY', 0.88, "Anticipated supply shock from OPEC+ and Eastern Europe tensions.", now - timedelta(minutes=10)),
        ('EUR/USD', 'SELL', 0.75, "Deprecation risk linked to proximity of military buildup.", now - timedelta(minutes=15)),
        ('AAPL', 'SELL', 0.82, "Supply chain bottleneck in APAC region verified by 8 independent sources.", now - timedelta(hours=1)),
        ('NVDA', 'HOLD', 0.55, "Regulatory headwinds balancing AI growth momentum.", now - timedelta(hours=2)),
    ]
    cur.executemany("INSERT INTO trading_signals (asset, action, confidence, reasoning, timestamp) VALUES (%s, %s, %s, %s, %s)", signals_data)

    conn.commit()
    cur.close()
    conn.close()
    print("Database initialization and seeding complete.")

if __name__ == "__main__":
    init_db()
