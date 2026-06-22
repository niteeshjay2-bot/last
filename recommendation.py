"""
INFY Nest AI - AI Recommendation Engine
Matches user preferences to properties using scoring algorithm
"""

from models import get_db
from ai_model import predictor, ensure_model_trained
import json


def get_recommendations(preferences):
    """
    Get top property recommendations based on user preferences
    Returns top 10 matching properties
    """
    conn = get_db()
    cursor = conn.cursor()

    # Build base query
    query = '''
        SELECT p.*, c.name as city_name, s.name as state_name,
               a.car_parking, a.covered_parking, a.swimming_pool,
               a.gym, a.security, a.water_facility, a.power_backup,
               a.lift, a.garden, a.club_house, a.children_play_area
        FROM properties p
        JOIN cities c ON p.city_id = c.id
        JOIN states s ON p.state_id = s.id
        LEFT JOIN amenities a ON a.property_id = p.id
        WHERE 1=1
    '''
    params = []

    # Apply hard filters
    budget_min = preferences.get('budget_min')
    budget_max = preferences.get('budget_max')

    if budget_min:
        query += ' AND p.price >= ?'
        params.append(float(budget_min))
    if budget_max:
        query += ' AND p.price <= ?'
        params.append(float(budget_max))

    if preferences.get('state'):
        query += ' AND s.name = ?'
        params.append(preferences['state'])

    if preferences.get('city'):
        query += ' AND c.name = ?'
        params.append(preferences['city'])

    if preferences.get('property_type'):
        query += ' AND p.property_type = ?'
        params.append(preferences['property_type'])

    if preferences.get('bedrooms'):
        bedrooms = int(preferences['bedrooms'])
        if bedrooms >= 5:
            query += ' AND p.bedrooms >= ?'
        else:
            query += ' AND p.bedrooms = ?'
        params.append(bedrooms)

    if preferences.get('bathrooms'):
        query += ' AND p.bathrooms >= ?'
        params.append(int(preferences['bathrooms']))

    query += ' LIMIT 200'

    cursor.execute(query, params)
    properties = cursor.fetchall()
    conn.close()

    if not properties:
        return []

    # Score each property
    scored_properties = []
    for prop in properties:
        score = calculate_match_score(prop, preferences)
        scored_properties.append({
            'property': dict(prop),
            'match_score': score
        })

    # Sort by match score
    scored_properties.sort(key=lambda x: x['match_score'], reverse=True)

    # Return top 10
    results = []
    for item in scored_properties[:10]:
        prop = item['property']
        results.append({
            'id': prop['id'],
            'property_id': prop['property_id'],
            'name': prop['name'],
            'city': prop['city_name'],
            'state': prop['state_name'],
            'property_type': prop['property_type'],
            'price': prop['price'],
            'bedrooms': prop['bedrooms'],
            'bathrooms': prop['bathrooms'],
            'built_up_area': prop['built_up_area'],
            'area': prop['area'],
            'locality': prop['locality'],
            'match_score': item['match_score'],
            'ready_to_move': prop['ready_to_move']
        })

    return results


def calculate_match_score(prop, preferences):
    """Calculate how well a property matches user preferences (0-100)"""
    score = 50  # Base score

    # Budget match (0-20 points)
    budget_max = preferences.get('budget_max')
    if budget_max:
        budget_max = float(budget_max)
        price = prop['price']
        if price <= budget_max * 0.7:
            score += 15
        elif price <= budget_max * 0.85:
            score += 20
        elif price <= budget_max:
            score += 18
        else:
            score -= 10

    # Parking preference
    if preferences.get('parking_required'):
        if prop['car_parking'] or prop['covered_parking']:
            score += 8
        else:
            score -= 5

    # Water facility
    if preferences.get('water_required'):
        if prop['water_facility']:
            score += 6
        else:
            score -= 3

    # Gym preference
    if preferences.get('gym_required'):
        if prop['gym']:
            score += 7
        else:
            score -= 3

    # Swimming pool
    if preferences.get('pool_required'):
        if prop['swimming_pool']:
            score += 7
        else:
            score -= 3

    # Ready to move preference
    if preferences.get('ready_to_move'):
        if prop['ready_to_move']:
            score += 10

    # Security
    if prop['security']:
        score += 3

    # Power backup
    if prop['power_backup']:
        score += 2

    # Lift availability
    if prop['lift']:
        score += 2

    # Property age bonus (newer is better)
    if prop['property_age'] <= 2:
        score += 5
    elif prop['property_age'] <= 5:
        score += 3

    # Amenity richness bonus
    amenity_count = sum([
        bool(prop['car_parking']), bool(prop['swimming_pool']),
        bool(prop['gym']), bool(prop['garden']),
        bool(prop['club_house']), bool(prop['children_play_area']),
        bool(prop['security']), bool(prop['power_backup'])
    ])
    score += amenity_count * 1.5

    # Normalize to 0-100
    score = max(10, min(99, score))
    return round(score, 1)


def save_recommendation(user_id, preferences, results):
    """Save recommendation to database"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO recommendations (
                user_id, budget_min, budget_max, preferred_state,
                preferred_city, property_type, bedrooms, bathrooms,
                parking_required, water_required, gym_required,
                pool_required, metro_nearby, school_nearby,
                hospital_nearby, results
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            preferences.get('budget_min'),
            preferences.get('budget_max'),
            preferences.get('state'),
            preferences.get('city'),
            preferences.get('property_type'),
            preferences.get('bedrooms'),
            preferences.get('bathrooms'),
            1 if preferences.get('parking_required') else 0,
            1 if preferences.get('water_required') else 0,
            1 if preferences.get('gym_required') else 0,
            1 if preferences.get('pool_required') else 0,
            1 if preferences.get('metro_nearby') else 0,
            1 if preferences.get('school_nearby') else 0,
            1 if preferences.get('hospital_nearby') else 0,
            json.dumps([r['property_id'] for r in results])
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error saving recommendation: {e}")


def get_recommendation_stats():
    """Get recommendation statistics"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) as count FROM recommendations')
    count = cursor.fetchone()['count']
    conn.close()
    return {'total_recommendations': count}
