"""
INFY Nest AI - Database Models
All database tables using sqlite3
"""

import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database', 'infynest.db')


def get_db():
    """Get database connection"""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Initialize all database tables"""
    conn = get_db()
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            phone TEXT,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    ''')

    # States table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS states (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            code TEXT UNIQUE NOT NULL
        )
    ''')

    # Cities table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            state_id INTEGER NOT NULL,
            tier TEXT DEFAULT 'Tier 2',
            FOREIGN KEY (state_id) REFERENCES states(id)
        )
    ''')

    # Properties table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            property_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            state_id INTEGER NOT NULL,
            city_id INTEGER NOT NULL,
            area TEXT,
            locality TEXT,
            landmark TEXT,
            pincode TEXT,
            property_type TEXT NOT NULL,
            price REAL NOT NULL,
            price_per_sqft REAL,
            built_up_area REAL,
            carpet_area REAL,
            bedrooms INTEGER DEFAULT 0,
            bathrooms INTEGER DEFAULT 0,
            balconies INTEGER DEFAULT 0,
            floor_number INTEGER DEFAULT 0,
            total_floors INTEGER DEFAULT 1,
            property_age INTEGER DEFAULT 0,
            facing_direction TEXT,
            ownership_type TEXT DEFAULT 'Freehold',
            available_status TEXT DEFAULT 'Available',
            ready_to_move INTEGER DEFAULT 1,
            latitude REAL,
            longitude REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (state_id) REFERENCES states(id),
            FOREIGN KEY (city_id) REFERENCES cities(id)
        )
    ''')

    # Amenities table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS amenities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            property_id INTEGER NOT NULL,
            car_parking INTEGER DEFAULT 0,
            covered_parking INTEGER DEFAULT 0,
            water_facility INTEGER DEFAULT 0,
            borewell_water INTEGER DEFAULT 0,
            corporation_water INTEGER DEFAULT 0,
            water_24x7 INTEGER DEFAULT 0,
            power_backup INTEGER DEFAULT 0,
            lift INTEGER DEFAULT 0,
            swimming_pool INTEGER DEFAULT 0,
            gym INTEGER DEFAULT 0,
            garden INTEGER DEFAULT 0,
            security INTEGER DEFAULT 0,
            cctv INTEGER DEFAULT 0,
            club_house INTEGER DEFAULT 0,
            children_play_area INTEGER DEFAULT 0,
            indoor_games INTEGER DEFAULT 0,
            jogging_track INTEGER DEFAULT 0,
            wifi INTEGER DEFAULT 0,
            solar_power INTEGER DEFAULT 0,
            rainwater_harvesting INTEGER DEFAULT 0,
            FOREIGN KEY (property_id) REFERENCES properties(id)
        )
    ''')

    # Property Images table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS property_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            property_id INTEGER NOT NULL,
            image_path TEXT NOT NULL,
            image_type TEXT DEFAULT 'exterior',
            caption TEXT,
            FOREIGN KEY (property_id) REFERENCES properties(id)
        )
    ''')

    # Predictions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            property_id INTEGER,
            predicted_price REAL,
            confidence REAL,
            market_value_score TEXT,
            investment_score REAL,
            investment_grade TEXT,
            appreciation_1yr REAL,
            appreciation_3yr REAL,
            appreciation_5yr REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (property_id) REFERENCES properties(id)
        )
    ''')

    # Recommendations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            budget_min REAL,
            budget_max REAL,
            preferred_state TEXT,
            preferred_city TEXT,
            property_type TEXT,
            bedrooms INTEGER,
            bathrooms INTEGER,
            parking_required INTEGER DEFAULT 0,
            water_required INTEGER DEFAULT 0,
            gym_required INTEGER DEFAULT 0,
            pool_required INTEGER DEFAULT 0,
            metro_nearby INTEGER DEFAULT 0,
            school_nearby INTEGER DEFAULT 0,
            hospital_nearby INTEGER DEFAULT 0,
            results TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # Favorites table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            property_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (property_id) REFERENCES properties(id),
            UNIQUE(user_id, property_id)
        )
    ''')

    # Search History table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            search_query TEXT,
            filters TEXT,
            results_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()
    print("Database initialized successfully!")


if __name__ == '__main__':
    init_db()
