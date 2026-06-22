"""
INFY Nest AI - Database Seeder
Generates comprehensive property data for all Indian states and cities
"""

import sqlite3
import os
import random
import hashlib
import json
from models import get_db, init_db, DATABASE_PATH

random.seed(42)


# ============================================================
# ALL INDIAN STATES AND UNION TERRITORIES WITH CITIES
# ============================================================

INDIA_DATA = {
    'Andhra Pradesh': {
        'code': 'AP',
        'cities': ['Visakhapatnam', 'Vijayawada', 'Tirupati', 'Kakinada', 'Guntur', 'Rajahmundry', 'Nellore', 'Kurnool', 'Anantapur', 'Eluru']
    },
    'Arunachal Pradesh': {
        'code': 'AR',
        'cities': ['Itanagar', 'Naharlagun', 'Pasighat', 'Tawang', 'Ziro', 'Bomdila']
    },
    'Assam': {
        'code': 'AS',
        'cities': ['Guwahati', 'Silchar', 'Dibrugarh', 'Jorhat', 'Nagaon', 'Tinsukia', 'Tezpur']
    },
    'Bihar': {
        'code': 'BR',
        'cities': ['Patna', 'Gaya', 'Muzaffarpur', 'Bhagalpur', 'Darbhanga', 'Purnia', 'Arrah', 'Begusarai']
    },
    'Chhattisgarh': {
        'code': 'CG',
        'cities': ['Raipur', 'Bhilai', 'Bilaspur', 'Korba', 'Durg', 'Rajnandgaon', 'Jagdalpur']
    },
    'Goa': {
        'code': 'GA',
        'cities': ['Panaji', 'Margao', 'Vasco da Gama', 'Mapusa', 'Ponda', 'Bicholim']
    },
    'Gujarat': {
        'code': 'GJ',
        'cities': ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 'Jamnagar', 'Gandhinagar', 'Junagadh', 'Anand', 'Navsari']
    },
    'Haryana': {
        'code': 'HR',
        'cities': ['Gurgaon', 'Faridabad', 'Panipat', 'Ambala', 'Karnal', 'Hisar', 'Rohtak', 'Sonipat']
    },
    'Himachal Pradesh': {
        'code': 'HP',
        'cities': ['Shimla', 'Manali', 'Dharamshala', 'Solan', 'Mandi', 'Kullu', 'Bilaspur']
    },

    'Jharkhand': {
        'code': 'JH',
        'cities': ['Ranchi', 'Jamshedpur', 'Dhanbad', 'Bokaro', 'Deoghar', 'Hazaribagh', 'Giridih']
    },
    'Karnataka': {
        'code': 'KA',
        'cities': ['Bengaluru', 'Mysore', 'Mangalore', 'Hubli', 'Belgaum', 'Davangere', 'Shimoga', 'Tumkur', 'Udupi', 'Hassan']
    },
    'Kerala': {
        'code': 'KL',
        'cities': ['Kochi', 'Trivandrum', 'Kozhikode', 'Thrissur', 'Kollam', 'Palakkad', 'Alappuzha', 'Kannur', 'Kottayam']
    },
    'Madhya Pradesh': {
        'code': 'MP',
        'cities': ['Bhopal', 'Indore', 'Jabalpur', 'Gwalior', 'Ujjain', 'Sagar', 'Dewas', 'Satna', 'Ratlam']
    },
    'Maharashtra': {
        'code': 'MH',
        'cities': ['Mumbai', 'Pune', 'Nagpur', 'Nashik', 'Thane', 'Navi Mumbai', 'Aurangabad', 'Solapur', 'Kolhapur', 'Sangli']
    },
    'Manipur': {
        'code': 'MN',
        'cities': ['Imphal', 'Thoubal', 'Bishnupur', 'Churachandpur', 'Kakching']
    },
    'Meghalaya': {
        'code': 'ML',
        'cities': ['Shillong', 'Tura', 'Jowai', 'Nongstoin', 'Williamnagar']
    },
    'Mizoram': {
        'code': 'MZ',
        'cities': ['Aizawl', 'Lunglei', 'Champhai', 'Serchhip', 'Kolasib']
    },
    'Nagaland': {
        'code': 'NL',
        'cities': ['Kohima', 'Dimapur', 'Mokokchung', 'Tuensang', 'Wokha']
    },
    'Odisha': {
        'code': 'OR',
        'cities': ['Bhubaneswar', 'Cuttack', 'Rourkela', 'Berhampur', 'Sambalpur', 'Puri', 'Balasore']
    },
    'Punjab': {
        'code': 'PB',
        'cities': ['Chandigarh', 'Ludhiana', 'Amritsar', 'Jalandhar', 'Patiala', 'Bathinda', 'Mohali', 'Hoshiarpur']
    },

    'Rajasthan': {
        'code': 'RJ',
        'cities': ['Jaipur', 'Jodhpur', 'Udaipur', 'Kota', 'Ajmer', 'Bikaner', 'Alwar', 'Bhilwara', 'Sikar']
    },
    'Sikkim': {
        'code': 'SK',
        'cities': ['Gangtok', 'Namchi', 'Gyalshing', 'Mangan', 'Rangpo']
    },
    'Tamil Nadu': {
        'code': 'TN',
        'cities': ['Chennai', 'Coimbatore', 'Madurai', 'Trichy', 'Salem', 'Erode', 'Tirunelveli', 'Vellore', 'Thoothukudi', 'Thanjavur']
    },
    'Telangana': {
        'code': 'TS',
        'cities': ['Hyderabad', 'Warangal', 'Karimnagar', 'Nizamabad', 'Khammam', 'Mahbubnagar', 'Ramagundam']
    },
    'Tripura': {
        'code': 'TR',
        'cities': ['Agartala', 'Udaipur', 'Dharmanagar', 'Kailasahar', 'Ambassa']
    },
    'Uttar Pradesh': {
        'code': 'UP',
        'cities': ['Lucknow', 'Noida', 'Ghaziabad', 'Kanpur', 'Agra', 'Varanasi', 'Meerut', 'Allahabad', 'Bareilly', 'Aligarh']
    },
    'Uttarakhand': {
        'code': 'UK',
        'cities': ['Dehradun', 'Haridwar', 'Rishikesh', 'Haldwani', 'Roorkee', 'Kashipur', 'Rudrapur']
    },
    'West Bengal': {
        'code': 'WB',
        'cities': ['Kolkata', 'Howrah', 'Durgapur', 'Asansol', 'Siliguri', 'Bardhaman', 'Kharagpur']
    },
    # Union Territories
    'Delhi': {
        'code': 'DL',
        'cities': ['New Delhi', 'Dwarka', 'Rohini', 'Saket', 'Vasant Kunj', 'Janakpuri', 'Lajpat Nagar']
    },
    'Jammu and Kashmir': {
        'code': 'JK',
        'cities': ['Srinagar', 'Jammu', 'Anantnag', 'Baramulla', 'Kathua', 'Udhampur']
    },
    'Ladakh': {
        'code': 'LA',
        'cities': ['Leh', 'Kargil', 'Diskit', 'Padum']
    },
    'Puducherry': {
        'code': 'PY',
        'cities': ['Puducherry', 'Karaikal', 'Mahe', 'Yanam']
    },
    'Chandigarh': {
        'code': 'CH',
        'cities': ['Chandigarh', 'Manimajra', 'Mohali']
    },
    'Andaman and Nicobar Islands': {
        'code': 'AN',
        'cities': ['Port Blair', 'Diglipur', 'Rangat']
    },
    'Dadra Nagar Haveli and Daman Diu': {
        'code': 'DN',
        'cities': ['Silvassa', 'Daman', 'Diu']
    },
    'Lakshadweep': {
        'code': 'LD',
        'cities': ['Kavaratti', 'Agatti', 'Minicoy']
    },
}


# ============================================================
# CITY PRICE DATA (Base price per sqft in INR)
# ============================================================

CITY_BASE_PRICES = {
    'Mumbai': 18000, 'Pune': 8500, 'Nagpur': 4500, 'Nashik': 4000,
    'Thane': 12000, 'Navi Mumbai': 10000, 'Aurangabad': 3800,
    'Solapur': 3200, 'Kolhapur': 3500, 'Sangli': 3000,
    'Bengaluru': 9500, 'Mysore': 5000, 'Mangalore': 5500,
    'Hubli': 3500, 'Belgaum': 3200, 'Davangere': 2800,
    'Shimoga': 2800, 'Tumkur': 3000, 'Udupi': 4000, 'Hassan': 2800,
    'Chennai': 8500, 'Coimbatore': 5500, 'Madurai': 4000,
    'Trichy': 3800, 'Salem': 3500, 'Erode': 3200,
    'Tirunelveli': 3000, 'Vellore': 3500, 'Thoothukudi': 3000, 'Thanjavur': 3200,
    'Hyderabad': 8000, 'Warangal': 3500, 'Karimnagar': 3000,
    'Nizamabad': 2800, 'Khammam': 2600, 'Mahbubnagar': 2500, 'Ramagundam': 2800,
    'New Delhi': 15000, 'Dwarka': 12000, 'Rohini': 9000,
    'Saket': 14000, 'Vasant Kunj': 13000, 'Janakpuri': 10000, 'Lajpat Nagar': 12000,
    'Kochi': 7000, 'Trivandrum': 6500, 'Kozhikode': 5500,
    'Thrissur': 4500, 'Kollam': 4000, 'Palakkad': 3500,
    'Alappuzha': 4000, 'Kannur': 4500, 'Kottayam': 4000,
    'Ahmedabad': 6500, 'Surat': 5500, 'Vadodara': 5000,
    'Rajkot': 4000, 'Bhavnagar': 3200, 'Jamnagar': 3500,
    'Gandhinagar': 5500, 'Junagadh': 3000, 'Anand': 3500, 'Navsari': 3000,
    'Gurgaon': 12000, 'Faridabad': 6000, 'Panipat': 3500,
    'Ambala': 3800, 'Karnal': 3500, 'Hisar': 3200, 'Rohtak': 3500, 'Sonipat': 4000,
    'Jaipur': 5500, 'Jodhpur': 4000, 'Udaipur': 4500,
    'Kota': 3500, 'Ajmer': 3200, 'Bikaner': 2800, 'Alwar': 3000,
    'Bhilwara': 2500, 'Sikar': 2500,
    'Lucknow': 5000, 'Noida': 8000, 'Ghaziabad': 5500,
    'Kanpur': 3500, 'Agra': 3800, 'Varanasi': 3500,
    'Meerut': 3500, 'Allahabad': 3200, 'Bareilly': 2800, 'Aligarh': 2800,
    'Kolkata': 7000, 'Howrah': 5000, 'Durgapur': 3000,
    'Asansol': 2800, 'Siliguri': 3500, 'Bardhaman': 2800, 'Kharagpur': 2500,
}


# Additional cities with default prices
CITY_BASE_PRICES.update({
    'Visakhapatnam': 5000, 'Vijayawada': 4500, 'Tirupati': 4000,
    'Kakinada': 3200, 'Guntur': 3500, 'Rajahmundry': 3200,
    'Nellore': 2800, 'Kurnool': 2500, 'Anantapur': 2300, 'Eluru': 2500,
    'Itanagar': 3000, 'Naharlagun': 2800, 'Pasighat': 2500,
    'Tawang': 3000, 'Ziro': 2500, 'Bomdila': 2500,
    'Guwahati': 5000, 'Silchar': 3000, 'Dibrugarh': 3000,
    'Jorhat': 2800, 'Nagaon': 2500, 'Tinsukia': 2500, 'Tezpur': 2800,
    'Patna': 4500, 'Gaya': 2800, 'Muzaffarpur': 2500,
    'Bhagalpur': 2500, 'Darbhanga': 2300, 'Purnia': 2200, 'Arrah': 2200, 'Begusarai': 2200,
    'Raipur': 4000, 'Bhilai': 3500, 'Bilaspur': 3000,
    'Korba': 2500, 'Durg': 3000, 'Rajnandgaon': 2500, 'Jagdalpur': 2200,
    'Panaji': 8000, 'Margao': 7000, 'Vasco da Gama': 6500,
    'Mapusa': 6000, 'Ponda': 5500, 'Bicholim': 5000,
    'Shimla': 6000, 'Manali': 7000, 'Dharamshala': 5500,
    'Solan': 4500, 'Mandi': 3500, 'Kullu': 5000, 'Bilaspur': 3000,
    'Ranchi': 4000, 'Jamshedpur': 4500, 'Dhanbad': 3500,
    'Bokaro': 3000, 'Deoghar': 2500, 'Hazaribagh': 2500, 'Giridih': 2200,
    'Imphal': 3500, 'Thoubal': 2500, 'Bishnupur': 2500,
    'Churachandpur': 2200, 'Kakching': 2200,
    'Shillong': 5000, 'Tura': 3000, 'Jowai': 2500,
    'Nongstoin': 2200, 'Williamnagar': 2200,
    'Aizawl': 4000, 'Lunglei': 2500, 'Champhai': 2200,
    'Serchhip': 2000, 'Kolasib': 2000,
    'Kohima': 4000, 'Dimapur': 3500, 'Mokokchung': 2500,
    'Tuensang': 2200, 'Wokha': 2200,
    'Bhubaneswar': 5000, 'Cuttack': 4000, 'Rourkela': 3500,
    'Berhampur': 3000, 'Sambalpur': 2800, 'Puri': 4500, 'Balasore': 2500,
    'Chandigarh': 8000, 'Ludhiana': 5000, 'Amritsar': 4500,
    'Jalandhar': 4000, 'Patiala': 3800, 'Bathinda': 3000, 'Mohali': 6500, 'Hoshiarpur': 3000,
    'Gangtok': 5500, 'Namchi': 3500, 'Gyalshing': 3000, 'Mangan': 3000, 'Rangpo': 3000,
    'Agartala': 3500, 'Dharmanagar': 2200, 'Kailasahar': 2000, 'Ambassa': 2000,
    'Dehradun': 6000, 'Haridwar': 5000, 'Rishikesh': 5500,
    'Haldwani': 3500, 'Roorkee': 3500, 'Kashipur': 3000, 'Rudrapur': 3000,
    'Bhopal': 4500, 'Indore': 5500, 'Jabalpur': 3500,
    'Gwalior': 3500, 'Ujjain': 3000, 'Sagar': 2500, 'Dewas': 2800, 'Satna': 2500, 'Ratlam': 2500,
    'Srinagar': 5500, 'Jammu': 5000, 'Anantnag': 3500,
    'Baramulla': 3500, 'Kathua': 3000, 'Udhampur': 3000,
    'Leh': 6000, 'Kargil': 4000, 'Diskit': 3500, 'Padum': 3000,
    'Puducherry': 5000, 'Karaikal': 3000, 'Mahe': 4000, 'Yanam': 2800,
    'Manimajra': 6500,
    'Port Blair': 5500, 'Diglipur': 3000, 'Rangat': 2800,
    'Silvassa': 4000, 'Daman': 4500, 'Diu': 4000,
    'Kavaratti': 4000, 'Agatti': 3500, 'Minicoy': 3500,
})


# ============================================================
# PROPERTY GENERATION DATA
# ============================================================

PROPERTY_TYPES = [
    'Apartment', 'Villa', 'Independent House', 'Plot',
    'Commercial Building', 'Office Space', 'Retail Shop',
    'Farm House', 'Penthouse', 'Duplex House'
]

FACING_DIRECTIONS = ['North', 'South', 'East', 'West', 'North-East', 'North-West', 'South-East', 'South-West']

OWNERSHIP_TYPES = ['Freehold', 'Leasehold', 'Co-operative Society', 'Power of Attorney']

LOCALITIES = {
    'Mumbai': ['Andheri', 'Bandra', 'Worli', 'Powai', 'Goregaon', 'Malad', 'Borivali', 'Juhu', 'Dadar', 'Lower Parel'],
    'Pune': ['Hinjewadi', 'Kharadi', 'Wakad', 'Baner', 'Viman Nagar', 'Koregaon Park', 'Hadapsar', 'Magarpatta', 'Aundh', 'Kothrud'],
    'Bengaluru': ['Whitefield', 'Electronic City', 'Koramangala', 'HSR Layout', 'Indiranagar', 'Marathahalli', 'Sarjapur Road', 'Hebbal', 'JP Nagar', 'Yelahanka'],
    'Hyderabad': ['Gachibowli', 'HITEC City', 'Kondapur', 'Madhapur', 'Banjara Hills', 'Jubilee Hills', 'Kukatpally', 'Miyapur', 'Secunderabad', 'Begumpet'],
    'Chennai': ['OMR', 'Anna Nagar', 'T Nagar', 'Adyar', 'Velachery', 'Porur', 'Tambaram', 'Sholinganallur', 'Perambur', 'Guindy'],
    'New Delhi': ['Connaught Place', 'Karol Bagh', 'Greater Kailash', 'Hauz Khas', 'Defence Colony', 'Pitampura', 'Mayur Vihar', 'Green Park', 'Malviya Nagar', 'Nehru Place'],
    'Kolkata': ['Salt Lake', 'New Town', 'Park Street', 'Ballygunge', 'Rajarhat', 'Alipore', 'Jadavpur', 'Tollygunge', 'Behala', 'Lake Town'],
    'Ahmedabad': ['SG Highway', 'Prahlad Nagar', 'Satellite', 'Bodakdev', 'Vastrapur', 'Navrangpura', 'Thaltej', 'Bopal', 'Gota', 'Chandkheda'],
    'Gurgaon': ['Golf Course Road', 'Sohna Road', 'MG Road', 'Sector 49', 'Sector 56', 'DLF Phase 1', 'DLF Phase 3', 'Sector 82', 'Sector 67', 'Dwarka Expressway'],
    'Noida': ['Sector 62', 'Sector 128', 'Sector 150', 'Sector 75', 'Sector 137', 'Greater Noida West', 'Sector 44', 'Sector 50', 'Sector 168', 'Expressway'],
}

AREA_NAMES = ['Nagar', 'Colony', 'Enclave', 'Extension', 'Layout', 'Heights', 'Residency', 'Park', 'Garden', 'View']

LANDMARKS = ['Near Metro Station', 'Near Railway Station', 'Near Bus Stand', 'Near Hospital', 'Near School',
             'Near Market', 'Near Mall', 'Near Park', 'Near Highway', 'Near IT Park',
             'Near Temple', 'Near Lake', 'Near Airport', 'Near University', 'Near Stadium']


PROPERTY_NAME_PREFIXES = [
    'Royal', 'Grand', 'Premium', 'Elite', 'Luxury', 'Golden', 'Silver', 'Diamond',
    'Emerald', 'Sapphire', 'Ruby', 'Crystal', 'Platinum', 'Imperial', 'Regal',
    'Supreme', 'Prestige', 'Heritage', 'Classic', 'Modern', 'Prime', 'Paradise',
    'Sunrise', 'Sunset', 'Green', 'Blue', 'White', 'Palm', 'Cedar', 'Oak',
    'Maple', 'Lotus', 'Orchid', 'Rose', 'Jasmine', 'Lily', 'Tulip', 'Iris'
]

PROPERTY_NAME_SUFFIXES = {
    'Apartment': ['Towers', 'Residency', 'Apartments', 'Heights', 'Enclave', 'Complex', 'Homes', 'Plaza'],
    'Villa': ['Villas', 'Villa Park', 'Villa Estate', 'Gardens', 'Green Villas', 'Villa Township'],
    'Independent House': ['House', 'Bungalow', 'Residence', 'Manor', 'Estate', 'Dwelling'],
    'Plot': ['Plots', 'Layout', 'Township', 'Land', 'Acres', 'Sites'],
    'Commercial Building': ['Business Park', 'Commercial Hub', 'Trade Center', 'Commerce Tower', 'Business Center'],
    'Office Space': ['Office Park', 'Tech Park', 'Corporate Tower', 'Business Suite', 'Work Space'],
    'Retail Shop': ['Mall', 'Market', 'Shopping Complex', 'Retail Hub', 'Commercial Plaza'],
    'Farm House': ['Farm Estate', 'Country Home', 'Farmland', 'Rural Retreat', 'Agri Estate'],
    'Penthouse': ['Penthouse', 'Sky Villa', 'Cloud Nine', 'Sky Lounge', 'Crown Suite'],
    'Duplex House': ['Duplex', 'Twin Villa', 'Duplex Homes', 'Double Story', 'Duplex Estate'],
}


def generate_property_name(property_type, city):
    """Generate a realistic property name"""
    prefix = random.choice(PROPERTY_NAME_PREFIXES)
    suffix = random.choice(PROPERTY_NAME_SUFFIXES.get(property_type, ['Homes']))
    return f"{prefix} {suffix}"


def generate_description(property_type, bedrooms, city, locality, amenities_list):
    """Generate a realistic property description"""
    descriptions = {
        'Apartment': f"Beautiful {bedrooms} BHK apartment in the heart of {locality}, {city}. "
                     f"This well-designed apartment offers modern amenities and spacious living. "
                     f"Located in a prime area with excellent connectivity and infrastructure.",
        'Villa': f"Luxurious {bedrooms} BHK villa in {locality}, {city}. "
                 f"Spread across a sprawling area with private garden and premium finishes. "
                 f"Perfect for families seeking privacy and comfort.",
        'Independent House': f"Spacious {bedrooms} BHK independent house in {locality}, {city}. "
                            f"Enjoy the freedom of an independent home with modern design. "
                            f"Well-connected location with all essential services nearby.",
        'Plot': f"Prime residential plot in {locality}, {city}. "
                f"DTCP approved layout with clear title. "
                f"Excellent investment opportunity in a rapidly developing area.",
        'Commercial Building': f"Commercial building in prime location of {locality}, {city}. "
                              f"Suitable for offices, showrooms, and business establishments. "
                              f"High visibility area with good footfall.",
        'Office Space': f"Modern office space in {locality}, {city}. "
                       f"Fully furnished with AC, power backup, and parking. "
                       f"IT park location with excellent connectivity.",
        'Retail Shop': f"Retail shop in busy commercial area of {locality}, {city}. "
                      f"Ground floor with good frontage and visibility. "
                      f"Ideal for retail business or showroom.",
        'Farm House': f"Serene farmhouse on the outskirts of {city}. "
                     f"Surrounded by greenery with fresh air and peaceful environment. "
                     f"Perfect weekend getaway with modern amenities.",
        'Penthouse': f"Stunning {bedrooms} BHK penthouse in {locality}, {city}. "
                    f"Panoramic views, private terrace, and ultra-luxury finishes. "
                    f"The pinnacle of luxury living with world-class amenities.",
        'Duplex House': f"Elegant {bedrooms} BHK duplex in {locality}, {city}. "
                       f"Two-level living with separate family and guest areas. "
                       f"Modern architecture with premium construction quality.",
    }
    base = descriptions.get(property_type, f"Property in {locality}, {city}.")
    if amenities_list:
        base += f" Features include {', '.join(amenities_list[:5])}."
    return base


def generate_pincode(state_code):
    """Generate realistic pincode based on state"""
    state_pin_prefixes = {
        'AP': '5', 'AR': '79', 'AS': '78', 'BR': '80', 'CG': '49',
        'GA': '40', 'GJ': '38', 'HR': '12', 'HP': '17', 'JH': '83',
        'KA': '56', 'KL': '67', 'MP': '46', 'MH': '4', 'MN': '79',
        'ML': '79', 'MZ': '79', 'NL': '79', 'OR': '75', 'PB': '14',
        'RJ': '30', 'SK': '73', 'TN': '6', 'TS': '5', 'TR': '79',
        'UP': '2', 'UK': '24', 'WB': '7', 'DL': '11', 'JK': '18',
        'LA': '19', 'PY': '60', 'CH': '16', 'AN': '74', 'DN': '39',
        'LD': '68',
    }
    prefix = state_pin_prefixes.get(state_code, '5')
    remaining = 6 - len(prefix)
    suffix = ''.join([str(random.randint(0, 9)) for _ in range(remaining)])
    return prefix + suffix


def get_localities_for_city(city):
    """Get or generate localities for a city"""
    if city in LOCALITIES:
        return LOCALITIES[city]
    # Generate generic localities
    base_names = ['Sector', 'Phase', 'Block', 'Ward', 'Zone']
    suffixes = ['A', 'B', 'C', '1', '2', '3', '4', '5']
    localities = []
    for _ in range(10):
        name_type = random.choice(['sector', 'name'])
        if name_type == 'sector':
            localities.append(f"{random.choice(base_names)} {random.randint(1, 50)}")
        else:
            adj = random.choice(['Green', 'New', 'Old', 'Central', 'South', 'North', 'East', 'West', 'Model', 'Civil'])
            noun = random.choice(AREA_NAMES)
            localities.append(f"{adj} {noun}")
    return localities


def generate_properties_for_city(city_name, city_id, state_id, state_code, count=50):
    """Generate properties for a single city"""
    properties = []
    base_price = CITY_BASE_PRICES.get(city_name, 3000)
    localities = get_localities_for_city(city_name)

    for i in range(count):
        property_type = random.choice(PROPERTY_TYPES)

        # Determine bedrooms based on property type
        if property_type in ['Plot', 'Commercial Building', 'Retail Shop']:
            bedrooms = 0
            bathrooms = 0 if property_type == 'Plot' else random.randint(1, 3)
        elif property_type in ['Penthouse', 'Villa', 'Farm House']:
            bedrooms = random.randint(3, 6)
            bathrooms = random.randint(2, bedrooms)
        elif property_type == 'Office Space':
            bedrooms = 0
            bathrooms = random.randint(1, 4)
        else:
            bedrooms = random.randint(1, 4)
            bathrooms = random.randint(1, max(1, bedrooms))

        # Area calculations
        if property_type == 'Plot':
            built_up_area = random.randint(1000, 5000)
            carpet_area = built_up_area
        elif property_type in ['Villa', 'Farm House', 'Penthouse']:
            built_up_area = random.randint(1500, 5000)
            carpet_area = int(built_up_area * random.uniform(0.78, 0.88))
        elif property_type in ['Commercial Building', 'Office Space']:
            built_up_area = random.randint(500, 3000)
            carpet_area = int(built_up_area * random.uniform(0.70, 0.82))
        else:
            built_up_area = random.randint(600, 2500)
            carpet_area = int(built_up_area * random.uniform(0.72, 0.85))

        # Price calculation
        type_multiplier = {
            'Apartment': 1.0, 'Villa': 1.6, 'Independent House': 1.2,
            'Plot': 0.7, 'Commercial Building': 1.4, 'Office Space': 1.3,
            'Retail Shop': 1.5, 'Farm House': 1.1, 'Penthouse': 2.0, 'Duplex House': 1.4
        }
        price_per_sqft = base_price * type_multiplier.get(property_type, 1.0)
        price_per_sqft *= random.uniform(0.8, 1.3)
        price = built_up_area * price_per_sqft

        locality = random.choice(localities)
        balconies = random.randint(0, 3) if bedrooms > 0 else 0
        floor_number = random.randint(0, 25) if property_type not in ['Villa', 'Independent House', 'Plot', 'Farm House'] else 0
        total_floors = max(floor_number + 1, random.randint(1, 30)) if property_type not in ['Villa', 'Independent House', 'Plot', 'Farm House'] else random.randint(1, 3)
        property_age = random.randint(0, 15)

        prop = {
            'property_id': f"INFY-{state_code}-{city_id:03d}-{i+1:04d}",
            'name': generate_property_name(property_type, city_name),
            'state_id': state_id,
            'city_id': city_id,
            'area': f"{locality} Area",
            'locality': locality,
            'landmark': random.choice(LANDMARKS),
            'pincode': generate_pincode(state_code),
            'property_type': property_type,
            'price': round(price, 0),
            'price_per_sqft': round(price_per_sqft, 0),
            'built_up_area': built_up_area,
            'carpet_area': carpet_area,
            'bedrooms': bedrooms,
            'bathrooms': bathrooms,
            'balconies': balconies,
            'floor_number': floor_number,
            'total_floors': total_floors,
            'property_age': property_age,
            'facing_direction': random.choice(FACING_DIRECTIONS),
            'ownership_type': random.choice(OWNERSHIP_TYPES),
            'available_status': random.choice(['Available', 'Available', 'Available', 'Sold', 'Reserved']),
            'ready_to_move': random.choice([1, 1, 1, 0]),
        }

        # Generate amenities
        amenities = {
            'car_parking': random.choice([0, 1, 1, 1]),
            'covered_parking': random.choice([0, 0, 1, 1]),
            'water_facility': random.choice([0, 1, 1, 1]),
            'borewell_water': random.choice([0, 0, 1, 1]),
            'corporation_water': random.choice([0, 1, 1, 1]),
            'water_24x7': random.choice([0, 0, 1, 1]),
            'power_backup': random.choice([0, 1, 1, 1]),
            'lift': random.choice([0, 0, 1, 1]) if property_type == 'Apartment' else 0,
            'swimming_pool': random.choice([0, 0, 0, 1]),
            'gym': random.choice([0, 0, 1, 1]),
            'garden': random.choice([0, 1, 1, 1]),
            'security': random.choice([0, 1, 1, 1]),
            'cctv': random.choice([0, 0, 1, 1]),
            'club_house': random.choice([0, 0, 0, 1]),
            'children_play_area': random.choice([0, 0, 1, 1]),
            'indoor_games': random.choice([0, 0, 0, 1]),
            'jogging_track': random.choice([0, 0, 0, 1]),
            'wifi': random.choice([0, 0, 1, 1]),
            'solar_power': random.choice([0, 0, 0, 1]),
            'rainwater_harvesting': random.choice([0, 0, 1, 1]),
        }

        # Generate description
        amenity_names = [k.replace('_', ' ').title() for k, v in amenities.items() if v]
        prop['description'] = generate_description(property_type, bedrooms, city_name, locality, amenity_names)
        prop['amenities'] = amenities

        properties.append(prop)

    return properties


# ============================================================
# IMAGE GENERATION
# ============================================================

def generate_property_image(filepath, image_type, property_type, width=800, height=600):
    """
    Generate a property image using pure Python (PPM format converted concept).
    Creates colored placeholder images with property info.
    We'll create simple colored SVG-like HTML placeholders stored as .svg files.
    """
    # Color schemes based on image type
    colors = {
        'front': ('#2C3E50', '#3498DB', 'Front View'),
        'living': ('#1A5276', '#2ECC71', 'Living Room'),
        'bedroom': ('#4A235A', '#9B59B6', 'Bedroom'),
        'kitchen': ('#784212', '#F39C12', 'Kitchen'),
        'bathroom': ('#0E6655', '#1ABC9C', 'Bathroom'),
    }

    bg_color, accent_color, label = colors.get(image_type, ('#2C3E50', '#3498DB', 'Property'))

    # Create SVG image
    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{bg_color};stop-opacity:1" />
      <stop offset="100%" style="stop-color:{accent_color};stop-opacity:0.8" />
    </linearGradient>
  </defs>
  <rect width="{width}" height="{height}" fill="url(#bg)"/>
  <rect x="40" y="40" width="{width-80}" height="{height-80}" fill="none" stroke="rgba(255,255,255,0.3)" stroke-width="2" rx="10"/>
  <text x="{width//2}" y="{height//2 - 40}" font-family="Arial, sans-serif" font-size="32" fill="white" text-anchor="middle" font-weight="bold">{property_type}</text>
  <text x="{width//2}" y="{height//2 + 10}" font-family="Arial, sans-serif" font-size="24" fill="rgba(255,255,255,0.8)" text-anchor="middle">{label}</text>
  <text x="{width//2}" y="{height//2 + 50}" font-family="Arial, sans-serif" font-size="16" fill="rgba(255,255,255,0.6)" text-anchor="middle">INFY Nest AI</text>
  <rect x="0" y="{height-4}" width="{width}" height="4" fill="{accent_color}"/>
</svg>'''

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(svg_content)


def generate_images_for_property(property_id_str):
    """Generate all 5 images for a property"""
    base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           'static', 'images', 'properties', property_id_str)
    os.makedirs(base_dir, exist_ok=True)

    image_types = ['front', 'living', 'bedroom', 'kitchen', 'bathroom']
    paths = []

    for img_type in image_types:
        filepath = os.path.join(base_dir, f'{img_type}.svg')
        paths.append(f'static/images/properties/{property_id_str}/{img_type}.svg')

    return paths


# ============================================================
# MAIN SEEDER FUNCTION
# ============================================================

def seed_database():
    """Main function to seed the entire database"""

    # Remove existing database
    if os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)
        print("Removed existing database.")

    # Initialize tables
    init_db()

    conn = get_db()
    cursor = conn.cursor()

    # Create admin user
    admin_password = hashlib.sha256('admin123'.encode()).hexdigest()
    cursor.execute('''
        INSERT INTO users (username, email, password_hash, full_name, phone, role)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', ('admin', 'admin@infynest.ai', admin_password, 'Admin User', '9876543210', 'admin'))

    # Create sample user
    user_password = hashlib.sha256('user123'.encode()).hexdigest()
    cursor.execute('''
        INSERT INTO users (username, email, password_hash, full_name, phone, role)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', ('demo', 'demo@infynest.ai', user_password, 'Demo User', '9876543211', 'user'))

    print("Created admin and demo users.")
    print("  Admin: admin / admin123")
    print("  Demo:  demo / user123")

    # Insert states and cities
    state_id_map = {}
    city_id_map = {}
    city_count = 0

    print("\nInserting states and cities...")
    for state_name, state_data in INDIA_DATA.items():
        cursor.execute('INSERT INTO states (name, code) VALUES (?, ?)',
                      (state_name, state_data['code']))
        state_id = cursor.lastrowid
        state_id_map[state_name] = state_id

        for city_name in state_data['cities']:
            tier = 'Tier 1' if city_name in ['Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune', 'Ahmedabad'] else 'Tier 2'
            cursor.execute('INSERT INTO cities (name, state_id, tier) VALUES (?, ?, ?)',
                          (city_name, state_id, tier))
            city_id = cursor.lastrowid
            city_id_map[city_name] = city_id
            city_count += 1

    print(f"  Inserted {len(state_id_map)} states and {city_count} cities.")
    conn.commit()

    # Generate properties for each city
    total_properties = 0
    total_images = 0

    print("\nGenerating properties...")
    for state_name, state_data in INDIA_DATA.items():
        state_id = state_id_map[state_name]
        state_code = state_data['code']

        for city_name in state_data['cities']:
            city_id = city_id_map[city_name]

            # Generate 50 properties per city
            properties = generate_properties_for_city(
                city_name, city_id, state_id, state_code, count=50
            )

            for prop in properties:
                amenities = prop.pop('amenities')

                cursor.execute('''
                    INSERT INTO properties (
                        property_id, name, description, state_id, city_id,
                        area, locality, landmark, pincode, property_type,
                        price, price_per_sqft, built_up_area, carpet_area,
                        bedrooms, bathrooms, balconies, floor_number,
                        total_floors, property_age, facing_direction,
                        ownership_type, available_status, ready_to_move
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    prop['property_id'], prop['name'], prop['description'],
                    prop['state_id'], prop['city_id'], prop['area'],
                    prop['locality'], prop['landmark'], prop['pincode'],
                    prop['property_type'], prop['price'], prop['price_per_sqft'],
                    prop['built_up_area'], prop['carpet_area'], prop['bedrooms'],
                    prop['bathrooms'], prop['balconies'], prop['floor_number'],
                    prop['total_floors'], prop['property_age'],
                    prop['facing_direction'], prop['ownership_type'],
                    prop['available_status'], prop['ready_to_move']
                ))

                property_db_id = cursor.lastrowid

                # Insert amenities
                cursor.execute('''
                    INSERT INTO amenities (
                        property_id, car_parking, covered_parking, water_facility,
                        borewell_water, corporation_water, water_24x7, power_backup,
                        lift, swimming_pool, gym, garden, security, cctv,
                        club_house, children_play_area, indoor_games, jogging_track,
                        wifi, solar_power, rainwater_harvesting
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    property_db_id,
                    amenities['car_parking'], amenities['covered_parking'],
                    amenities['water_facility'], amenities['borewell_water'],
                    amenities['corporation_water'], amenities['water_24x7'],
                    amenities['power_backup'], amenities['lift'],
                    amenities['swimming_pool'], amenities['gym'],
                    amenities['garden'], amenities['security'],
                    amenities['cctv'], amenities['club_house'],
                    amenities['children_play_area'], amenities['indoor_games'],
                    amenities['jogging_track'], amenities['wifi'],
                    amenities['solar_power'], amenities['rainwater_harvesting']
                ))

                # Generate and save image paths
                image_paths = generate_images_for_property(prop['property_id'])
                image_types = ['exterior', 'living_room', 'bedroom', 'kitchen', 'bathroom']
                captions = ['Front View', 'Living Room', 'Bedroom', 'Kitchen', 'Bathroom']

                for img_path, img_type, caption in zip(image_paths, image_types, captions):
                    cursor.execute('''
                        INSERT INTO property_images (property_id, image_path, image_type, caption)
                        VALUES (?, ?, ?, ?)
                    ''', (property_db_id, img_path, img_type, caption))
                    total_images += 1

                total_properties += 1

            # Commit per city to avoid memory issues
            conn.commit()
            print(f"  {state_name} > {city_name}: 50 properties generated")

    conn.close()

    print(f"\n{'='*60}")
    print(f"DATABASE SEEDING COMPLETE!")
    print(f"{'='*60}")
    print(f"Total States: {len(state_id_map)}")
    print(f"Total Cities: {city_count}")
    print(f"Total Properties: {total_properties}")
    print(f"Total Image Records: {total_images}")
    print(f"Database Location: {DATABASE_PATH}")
    print(f"{'='*60}")


if __name__ == '__main__':
    print("="*60)
    print("INFY Nest AI - Database Seeder")
    print("="*60)
    seed_database()
