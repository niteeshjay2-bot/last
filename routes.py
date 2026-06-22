"""
INFY Nest AI - Routes Module
All HTTP request handlers for the application
"""

import json
import hashlib
import uuid
import os
from urllib.parse import parse_qs, urlparse, unquote
from models import get_db
from prediction import predict_property_price, predict_custom, get_prediction_stats
from recommendation import get_recommendations, save_recommendation, get_recommendation_stats


# Session storage (in-memory for simplicity)
sessions = {}


def get_session(cookies):
    """Get session from cookie"""
    if not cookies:
        return None
    for cookie in cookies.split(';'):
        cookie = cookie.strip()
        if cookie.startswith('session_id='):
            session_id = cookie.split('=', 1)[1]
            return sessions.get(session_id)
    return None


def create_session(user_id, username, role):
    """Create a new session"""
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        'user_id': user_id,
        'username': username,
        'role': role
    }
    return session_id


def destroy_session(cookies):
    """Destroy a session"""
    if not cookies:
        return
    for cookie in cookies.split(';'):
        cookie = cookie.strip()
        if cookie.startswith('session_id='):
            session_id = cookie.split('=', 1)[1]
            if session_id in sessions:
                del sessions[session_id]


# ============================================================
# PAGE HANDLERS
# ============================================================

def handle_home(template_engine):
    """Home page"""
    conn = get_db()
    cursor = conn.cursor()

    # Get stats
    cursor.execute('SELECT COUNT(*) as c FROM properties')
    total_properties = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM cities')
    total_cities = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM states')
    total_states = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM users')
    total_users = cursor.fetchone()['c']

    # Get featured properties (random selection)
    cursor.execute('''
        SELECT p.*, c.name as city_name, s.name as state_name
        FROM properties p
        JOIN cities c ON p.city_id = c.id
        JOIN states s ON p.state_id = s.id
        WHERE p.available_status = 'Available'
        ORDER BY RANDOM() LIMIT 8
    ''')
    featured = [dict(row) for row in cursor.fetchall()]

    # Get states for dropdown
    cursor.execute('SELECT * FROM states ORDER BY name')
    states = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return template_engine.render('home.html', {
        'total_properties': total_properties,
        'total_cities': total_cities,
        'total_states': total_states,
        'total_users': total_users,
        'featured_properties': featured,
        'states': states,
    })



def handle_properties(template_engine, query_params):
    """Properties listing page with filters"""
    conn = get_db()
    cursor = conn.cursor()

    # Build query with filters
    query = '''
        SELECT p.*, c.name as city_name, s.name as state_name
        FROM properties p
        JOIN cities c ON p.city_id = c.id
        JOIN states s ON p.state_id = s.id
        WHERE p.available_status = 'Available'
    '''
    params = []

    state = query_params.get('state', [''])[0]
    city = query_params.get('city', [''])[0]
    property_type = query_params.get('property_type', [''])[0]
    bedrooms = query_params.get('bedrooms', [''])[0]
    min_price = query_params.get('min_price', [''])[0]
    max_price = query_params.get('max_price', [''])[0]
    search = query_params.get('search', [''])[0]

    if state:
        query += ' AND s.name = ?'
        params.append(state)
    if city:
        query += ' AND c.name = ?'
        params.append(city)
    if property_type:
        query += ' AND p.property_type = ?'
        params.append(property_type)
    if bedrooms:
        query += ' AND p.bedrooms = ?'
        params.append(int(bedrooms))
    if min_price:
        query += ' AND p.price >= ?'
        params.append(float(min_price))
    if max_price:
        query += ' AND p.price <= ?'
        params.append(float(max_price))
    if search:
        query += ' AND (p.name LIKE ? OR p.locality LIKE ? OR p.area LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])

    # Pagination
    page = int(query_params.get('page', ['1'])[0])
    per_page = 24
    offset = (page - 1) * per_page

    # Get total count
    count_query = query.replace('SELECT p.*, c.name as city_name, s.name as state_name', 'SELECT COUNT(*) as c')
    cursor.execute(count_query, params)
    total = cursor.fetchone()['c']
    total_pages = max(1, (total + per_page - 1) // per_page)

    query += f' ORDER BY p.price DESC LIMIT {per_page} OFFSET {offset}'
    cursor.execute(query, params)
    properties = [dict(row) for row in cursor.fetchall()]

    # Get filter options
    cursor.execute('SELECT * FROM states ORDER BY name')
    states = [dict(row) for row in cursor.fetchall()]

    cursor.execute('SELECT DISTINCT name FROM cities ORDER BY name')
    cities = [row['name'] for row in cursor.fetchall()]

    conn.close()

    return template_engine.render('properties.html', {
        'properties': properties,
        'states': states,
        'cities': cities,
        'total': total,
        'page': page,
        'total_pages': total_pages,
        'filters': {
            'state': state,
            'city': city,
            'property_type': property_type,
            'bedrooms': bedrooms,
            'min_price': min_price,
            'max_price': max_price,
            'search': search,
        }
    })



def handle_property_detail(template_engine, property_id):
    """Property detail page"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT p.*, c.name as city_name, s.name as state_name
        FROM properties p
        JOIN cities c ON p.city_id = c.id
        JOIN states s ON p.state_id = s.id
        WHERE p.id = ?
    ''', (property_id,))
    prop = cursor.fetchone()

    if not prop:
        conn.close()
        return None

    prop = dict(prop)

    # Get amenities
    cursor.execute('SELECT * FROM amenities WHERE property_id = ?', (property_id,))
    amenities_row = cursor.fetchone()
    amenities = dict(amenities_row) if amenities_row else {}

    # Get images
    cursor.execute('SELECT * FROM property_images WHERE property_id = ?', (property_id,))
    images = [dict(row) for row in cursor.fetchall()]

    # Get similar properties
    cursor.execute('''
        SELECT p.*, c.name as city_name, s.name as state_name
        FROM properties p
        JOIN cities c ON p.city_id = c.id
        JOIN states s ON p.state_id = s.id
        WHERE p.city_id = ? AND p.property_type = ? AND p.id != ?
        LIMIT 4
    ''', (prop['city_id'], prop['property_type'], property_id))
    similar = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return template_engine.render('property_detail.html', {
        'property': prop,
        'amenities': amenities,
        'images': images,
        'similar_properties': similar,
    })


def handle_prediction_page(template_engine):
    """AI Prediction page"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM states ORDER BY name')
    states = [dict(row) for row in cursor.fetchall()]

    cursor.execute('SELECT DISTINCT name FROM cities ORDER BY name')
    cities = [row['name'] for row in cursor.fetchall()]

    conn.close()

    return template_engine.render('prediction.html', {
        'states': states,
        'cities': cities,
    })


def handle_prediction_result(template_engine, property_id):
    """AI Prediction result for a property"""
    result = predict_property_price(property_id)
    if not result:
        return None
    return template_engine.render('prediction_result.html', {'result': result})


def handle_custom_prediction(template_engine, form_data):
    """Handle custom prediction form submission"""
    result = predict_custom(form_data)
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM states ORDER BY name')
    states = [dict(row) for row in cursor.fetchall()]
    cursor.execute('SELECT DISTINCT name FROM cities ORDER BY name')
    cities = [row['name'] for row in cursor.fetchall()]
    conn.close()

    return template_engine.render('prediction.html', {
        'states': states,
        'cities': cities,
        'result': result,
        'form_data': form_data,
    })



def handle_recommendation_page(template_engine):
    """AI Recommendation page"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM states ORDER BY name')
    states = [dict(row) for row in cursor.fetchall()]

    cursor.execute('SELECT DISTINCT name FROM cities ORDER BY name')
    cities = [row['name'] for row in cursor.fetchall()]

    conn.close()

    return template_engine.render('recommendation.html', {
        'states': states,
        'cities': cities,
    })


def handle_recommendation_result(template_engine, form_data, session):
    """Handle recommendation form submission"""
    preferences = {
        'budget_min': form_data.get('budget_min', ''),
        'budget_max': form_data.get('budget_max', ''),
        'state': form_data.get('state', ''),
        'city': form_data.get('city', ''),
        'property_type': form_data.get('property_type', ''),
        'bedrooms': form_data.get('bedrooms', ''),
        'bathrooms': form_data.get('bathrooms', ''),
        'parking_required': form_data.get('parking_required', ''),
        'water_required': form_data.get('water_required', ''),
        'gym_required': form_data.get('gym_required', ''),
        'pool_required': form_data.get('pool_required', ''),
        'metro_nearby': form_data.get('metro_nearby', ''),
        'school_nearby': form_data.get('school_nearby', ''),
        'hospital_nearby': form_data.get('hospital_nearby', ''),
        'ready_to_move': form_data.get('ready_to_move', ''),
    }

    results = get_recommendations(preferences)

    # Save recommendation
    user_id = session.get('user_id') if session else None
    if results:
        save_recommendation(user_id, preferences, results)

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM states ORDER BY name')
    states = [dict(row) for row in cursor.fetchall()]
    cursor.execute('SELECT DISTINCT name FROM cities ORDER BY name')
    cities = [row['name'] for row in cursor.fetchall()]
    conn.close()

    return template_engine.render('recommendation.html', {
        'states': states,
        'cities': cities,
        'results': results,
        'preferences': preferences,
    })



# ============================================================
# AUTH HANDLERS
# ============================================================

def handle_login_page(template_engine, msg=''):
    """Login page"""
    context = {}
    if msg == 'logged_out':
        context['success'] = 'You have been successfully logged out.'
    elif msg == 'registered':
        context['success'] = 'Account created successfully! Please login.'
    elif msg == 'unauthorized':
        context['error'] = 'Please login to access that page.'
    return template_engine.render('login.html', context)


def handle_login(template_engine, form_data):
    """Process login"""
    username = form_data.get('username', '')
    password = form_data.get('password', '')

    if not username or not password:
        return template_engine.render('login.html', {'error': 'Please fill all fields'}), None

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ? AND password_hash = ?',
                  (username, password_hash))
    user = cursor.fetchone()
    conn.close()

    if user:
        session_id = create_session(user['id'], user['username'], user['role'])
        return None, session_id  # Redirect
    else:
        return template_engine.render('login.html', {'error': 'Invalid credentials'}), None


def handle_register_page(template_engine):
    """Register page"""
    return template_engine.render('register.html', {})


def handle_register(template_engine, form_data):
    """Process registration"""
    username = form_data.get('username', '')
    email = form_data.get('email', '')
    password = form_data.get('password', '')
    confirm_password = form_data.get('confirm_password', '')
    full_name = form_data.get('full_name', '')
    phone = form_data.get('phone', '')

    errors = []
    if not username or not email or not password:
        errors.append('Please fill all required fields')
    if password != confirm_password:
        errors.append('Passwords do not match')
    if len(password) < 6:
        errors.append('Password must be at least 6 characters')

    if errors:
        return template_engine.render('register.html', {'errors': errors, 'form': form_data}), None

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    conn = get_db()
    cursor = conn.cursor()

    # Check if user exists
    cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
    if cursor.fetchone():
        conn.close()
        return template_engine.render('register.html', {
            'errors': ['Username or email already exists'],
            'form': form_data
        }), None

    cursor.execute('''
        INSERT INTO users (username, email, password_hash, full_name, phone)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, email, password_hash, full_name, phone))
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    session_id = create_session(user_id, username, 'user')
    return None, session_id


def handle_logout(cookies):
    """Process logout"""
    destroy_session(cookies)



# ============================================================
# USER PROFILE HANDLERS
# ============================================================

def handle_profile(template_engine, session):
    """User profile page"""
    if not session:
        return None

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],))
    user = cursor.fetchone()

    # Get favorites
    cursor.execute('''
        SELECT p.*, c.name as city_name, s.name as state_name
        FROM favorites f
        JOIN properties p ON f.property_id = p.id
        JOIN cities c ON p.city_id = c.id
        JOIN states s ON p.state_id = s.id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC LIMIT 10
    ''', (session['user_id'],))
    favorites = [dict(row) for row in cursor.fetchall()]

    # Get search history
    cursor.execute('''
        SELECT * FROM search_history
        WHERE user_id = ?
        ORDER BY created_at DESC LIMIT 10
    ''', (session['user_id'],))
    history = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return template_engine.render('profile.html', {
        'user': dict(user) if user else {},
        'favorites': favorites,
        'search_history': history,
    })


def handle_add_favorite(session, property_id):
    """Add property to favorites"""
    if not session:
        return False

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT OR IGNORE INTO favorites (user_id, property_id) VALUES (?, ?)',
                      (session['user_id'], property_id))
        conn.commit()
        conn.close()
        return True
    except Exception:
        conn.close()
        return False


def handle_remove_favorite(session, property_id):
    """Remove property from favorites"""
    if not session:
        return False

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM favorites WHERE user_id = ? AND property_id = ?',
                  (session['user_id'], property_id))
    conn.commit()
    conn.close()
    return True



# ============================================================
# ADMIN HANDLERS
# ============================================================

def handle_admin_dashboard(template_engine, session):
    """Admin dashboard"""
    if not session or session.get('role') != 'admin':
        return None

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) as c FROM properties')
    total_properties = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM cities')
    total_cities = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM states')
    total_states = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM users')
    total_users = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM predictions')
    total_predictions = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM recommendations')
    total_recommendations = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM favorites')
    total_favorites = cursor.fetchone()['c']

    # Recent users
    cursor.execute('SELECT * FROM users ORDER BY created_at DESC LIMIT 10')
    recent_users = [dict(row) for row in cursor.fetchall()]

    # Property type distribution
    cursor.execute('SELECT property_type, COUNT(*) as count FROM properties GROUP BY property_type ORDER BY count DESC')
    type_dist = [dict(row) for row in cursor.fetchall()]

    # Top cities by property count
    cursor.execute('''
        SELECT c.name, COUNT(*) as count
        FROM properties p JOIN cities c ON p.city_id = c.id
        GROUP BY c.name ORDER BY count DESC LIMIT 10
    ''')
    top_cities = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return template_engine.render('admin.html', {
        'total_properties': total_properties,
        'total_cities': total_cities,
        'total_states': total_states,
        'total_users': total_users,
        'total_predictions': total_predictions,
        'total_recommendations': total_recommendations,
        'total_favorites': total_favorites,
        'recent_users': recent_users,
        'type_distribution': type_dist,
        'top_cities': top_cities,
    })


def handle_admin_users(template_engine, session):
    """Admin users management"""
    if not session or session.get('role') != 'admin':
        return None

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users ORDER BY created_at DESC')
    users = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return template_engine.render('admin_users.html', {'users': users})


def handle_admin_properties(template_engine, session, query_params):
    """Admin properties management"""
    if not session or session.get('role') != 'admin':
        return None

    conn = get_db()
    cursor = conn.cursor()

    page = int(query_params.get('page', ['1'])[0])
    per_page = 50
    offset = (page - 1) * per_page

    cursor.execute('SELECT COUNT(*) as c FROM properties')
    total = cursor.fetchone()['c']
    total_pages = max(1, (total + per_page - 1) // per_page)

    cursor.execute('''
        SELECT p.*, c.name as city_name, s.name as state_name
        FROM properties p
        JOIN cities c ON p.city_id = c.id
        JOIN states s ON p.state_id = s.id
        ORDER BY p.id DESC LIMIT ? OFFSET ?
    ''', (per_page, offset))
    properties = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return template_engine.render('admin_properties.html', {
        'properties': properties,
        'page': page,
        'total_pages': total_pages,
        'total': total,
    })



# ============================================================
# API HANDLERS
# ============================================================

def handle_api_cities(query_params):
    """API: Get cities for a state"""
    state = query_params.get('state', [''])[0]
    if not state:
        return json.dumps([])

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT c.name FROM cities c
        JOIN states s ON c.state_id = s.id
        WHERE s.name = ?
        ORDER BY c.name
    ''', (state,))
    cities = [row['name'] for row in cursor.fetchall()]
    conn.close()

    return json.dumps(cities)


def handle_api_search(query_params):
    """API: Search properties"""
    q = query_params.get('q', [''])[0]
    if not q or len(q) < 2:
        return json.dumps([])

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.id, p.name, p.property_type, c.name as city_name, p.price
        FROM properties p
        JOIN cities c ON p.city_id = c.id
        WHERE p.name LIKE ? OR c.name LIKE ? OR p.locality LIKE ?
        LIMIT 10
    ''', (f'%{q}%', f'%{q}%', f'%{q}%'))
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return json.dumps(results)


def handle_api_predict(query_params):
    """API: Get prediction for a property"""
    property_id = query_params.get('property_id', [''])[0]
    if not property_id:
        return json.dumps({'error': 'Property ID required'})

    result = predict_property_price(int(property_id))
    if not result:
        return json.dumps({'error': 'Property not found'})

    return json.dumps(result)


def handle_api_stats():
    """API: Get platform statistics"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) as c FROM properties')
    total_properties = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM cities')
    total_cities = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM states')
    total_states = cursor.fetchone()['c']
    cursor.execute('SELECT COUNT(*) as c FROM users')
    total_users = cursor.fetchone()['c']

    pred_stats = get_prediction_stats()
    rec_stats = get_recommendation_stats()

    conn.close()

    return json.dumps({
        'total_properties': total_properties,
        'total_cities': total_cities,
        'total_states': total_states,
        'total_users': total_users,
        'total_predictions': pred_stats['total_predictions'],
        'total_recommendations': rec_stats['total_recommendations'],
    })
