"""
INFY Nest AI - Prediction Module
Handles price prediction requests and valuation reports
"""

from ai_model import predictor, ensure_model_trained, CITY_MULTIPLIERS
from models import get_db
import json


def predict_property_price(property_id):
    """Get AI price prediction for a specific property"""
    ensure_model_trained()

    conn = get_db()
    cursor = conn.cursor()

    # Get property details
    cursor.execute('''
        SELECT p.*, c.name as city_name, s.name as state_name,
               a.car_parking, a.covered_parking, a.water_facility,
               a.borewell_water, a.corporation_water, a.water_24x7,
               a.power_backup, a.lift, a.swimming_pool, a.gym,
               a.garden, a.security, a.cctv, a.club_house,
               a.children_play_area, a.indoor_games, a.jogging_track,
               a.wifi, a.solar_power, a.rainwater_harvesting
        FROM properties p
        JOIN cities c ON p.city_id = c.id
        JOIN states s ON p.state_id = s.id
        LEFT JOIN amenities a ON a.property_id = p.id
        WHERE p.id = ?
    ''', (property_id,))

    prop = cursor.fetchone()
    conn.close()

    if not prop:
        return None

    # Calculate amenity scores
    parking_score = (prop['car_parking'] or 0) + (prop['covered_parking'] or 0)
    water_score = ((prop['water_facility'] or 0) + (prop['borewell_water'] or 0) +
                   (prop['corporation_water'] or 0) + (prop['water_24x7'] or 0))
    luxury_score = ((prop['swimming_pool'] or 0) + (prop['gym'] or 0) +
                    (prop['club_house'] or 0) + (prop['indoor_games'] or 0) +
                    (prop['jogging_track'] or 0))
    security_score = ((prop['security'] or 0) + (prop['cctv'] or 0) +
                      (prop['power_backup'] or 0))

    property_data = {
        'city': prop['city_name'],
        'property_type': prop['property_type'],
        'bedrooms': prop['bedrooms'],
        'bathrooms': prop['bathrooms'],
        'built_up_area': prop['built_up_area'],
        'carpet_area': prop['carpet_area'],
        'floor_number': prop['floor_number'],
        'total_floors': prop['total_floors'],
        'property_age': prop['property_age'],
        'facing_direction': prop['facing_direction'],
        'balconies': prop['balconies'],
        'parking_score': parking_score,
        'water_score': water_score,
        'luxury_score': luxury_score,
        'security_score': security_score
    }

    # Get predictions
    price_result = predictor.predict_price(property_data)
    investment = predictor.get_investment_score(property_data)
    valuation, valuation_desc = predictor.get_valuation(
        prop['price'], price_result['predicted_price']
    )
    appreciation = predictor.get_appreciation(
        price_result['predicted_price'], prop['city_name'], prop['property_type']
    )

    result = {
        'property_id': property_id,
        'property_name': prop['name'],
        'actual_price': prop['price'],
        'predicted_price': price_result['predicted_price'],
        'rf_prediction': price_result['rf_prediction'],
        'gb_prediction': price_result['gb_prediction'],
        'confidence': price_result['confidence'],
        'valuation': valuation,
        'valuation_desc': valuation_desc,
        'investment_score': investment['score'],
        'investment_grade': investment['grade'],
        'appreciation_rate': appreciation['rate'],
        'value_1yr': appreciation['year_1'],
        'value_3yr': appreciation['year_3'],
        'value_5yr': appreciation['year_5'],
        'city': prop['city_name'],
        'state': prop['state_name'],
        'property_type': prop['property_type'],
        'bedrooms': prop['bedrooms'],
        'built_up_area': prop['built_up_area']
    }

    # Save prediction to database
    save_prediction(result)

    return result


def predict_custom(data):
    """Get AI prediction for custom input data"""
    ensure_model_trained()

    property_data = {
        'city': data.get('city', 'Bengaluru'),
        'property_type': data.get('property_type', 'Apartment'),
        'bedrooms': int(data.get('bedrooms', 2)),
        'bathrooms': int(data.get('bathrooms', 1)),
        'built_up_area': float(data.get('built_up_area', 1000)),
        'carpet_area': float(data.get('carpet_area', 800)),
        'floor_number': int(data.get('floor_number', 1)),
        'total_floors': int(data.get('total_floors', 5)),
        'property_age': int(data.get('property_age', 2)),
        'facing_direction': data.get('facing_direction', 'East'),
        'balconies': int(data.get('balconies', 1)),
        'parking_score': int(data.get('parking', 1)),
        'water_score': int(data.get('water', 1)),
        'luxury_score': int(data.get('luxury', 2)),
        'security_score': int(data.get('security', 1))
    }

    price_result = predictor.predict_price(property_data)
    investment = predictor.get_investment_score(property_data)
    appreciation = predictor.get_appreciation(
        price_result['predicted_price'],
        property_data['city'],
        property_data['property_type']
    )

    return {
        'predicted_price': price_result['predicted_price'],
        'rf_prediction': price_result['rf_prediction'],
        'gb_prediction': price_result['gb_prediction'],
        'confidence': price_result['confidence'],
        'investment_score': investment['score'],
        'investment_grade': investment['grade'],
        'appreciation_rate': appreciation['rate'],
        'value_1yr': appreciation['year_1'],
        'value_3yr': appreciation['year_3'],
        'value_5yr': appreciation['year_5']
    }


def save_prediction(result):
    """Save prediction result to database"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO predictions (
                property_id, predicted_price, confidence,
                market_value_score, investment_score, investment_grade,
                appreciation_1yr, appreciation_3yr, appreciation_5yr
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            result['property_id'],
            result['predicted_price'],
            result['confidence'],
            result['valuation'],
            result['investment_score'],
            result['investment_grade'],
            result['value_1yr'],
            result['value_3yr'],
            result['value_5yr']
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error saving prediction: {e}")


def get_prediction_stats():
    """Get prediction statistics for dashboard"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) as count FROM predictions')
    count = cursor.fetchone()['count']
    cursor.execute('SELECT AVG(confidence) as avg_conf FROM predictions')
    avg_conf = cursor.fetchone()['avg_conf'] or 0
    conn.close()
    return {'total_predictions': count, 'avg_confidence': round(avg_conf, 1)}
