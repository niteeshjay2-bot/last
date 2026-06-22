# INFY Nest AI

## India's Smartest AI Powered Real Estate Platform

A complete production-ready AI-powered real estate platform built entirely with Python.

---

## Features

- **12,100+ Properties** across 242 cities in all 36 Indian States & Union Territories
- **AI Price Prediction** using Random Forest & Gradient Boosting (R² > 0.91)
- **AI Investment Scoring** (0-100 scale with A+/A/B+/B/C grades)
- **AI Recommendations** - Smart property matching based on preferences
- **Market Valuation** - Undervalued/Fair/Overvalued assessment
- **Future Value Projections** - 1, 3, and 5 year appreciation forecasts
- **User System** - Register, Login, Profile, Wishlist
- **Admin Panel** - Full dashboard with analytics
- **60,500 Property Images** (SVG-based)
- **Advanced Filters** - State, City, Type, Budget, Bedrooms, Amenities

---

## Quick Start

```bash
python app.py
```

Open: http://localhost:5000

### Login Credentials

| Role  | Username | Password |
|-------|----------|----------|
| Admin | admin    | admin123 |
| User  | demo     | user123  |

---

## Tech Stack

- **Backend:** Python 3.11 (stdlib only - no external dependencies required)
- **Web Server:** http.server (built-in)
- **Database:** SQLite3
- **ML Models:** Custom Random Forest & Gradient Boosting (from scratch)
- **Templates:** Custom Jinja2-like engine
- **Frontend:** HTML5 + CSS3 (responsive luxury design)

---

## Project Structure

```
├── app.py                  # Main application server
├── models.py               # Database models & schema
├── routes.py               # All HTTP route handlers
├── template_engine.py      # Custom template engine
├── ai_model.py             # ML models (RF + GB from scratch)
├── prediction.py           # Price prediction module
├── recommendation.py       # AI recommendation engine
├── seed_database.py        # Database seeder (12,100 properties)
├── generate_images.py      # Property image generator
├── requirements.txt        # Dependencies list
├── database/
│   └── infynest.db         # SQLite database
├── ml_models/
│   ├── rf_model.pkl        # Trained Random Forest
│   └── gb_model.pkl        # Trained Gradient Boosting
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── properties.html
│   ├── property_detail.html
│   ├── prediction.html
│   ├── prediction_result.html
│   ├── recommendation.html
│   ├── login.html
│   ├── register.html
│   ├── profile.html
│   ├── admin.html
│   ├── admin_users.html
│   └── admin_properties.html
└── static/
    ├── css/
    │   └── style.css
    └── images/
        └── properties/     # 60,500 SVG images
```

---

## Pages

| Page | URL | Description |
|------|-----|-------------|
| Home | / | Hero, stats, featured properties |
| Properties | /properties | Browse & filter all properties |
| Detail | /property/{id} | Full property details + amenities |
| AI Predict | /predict | Custom price prediction |
| Predict Property | /predict/{id} | AI valuation for specific property |
| AI Recommend | /recommend | Smart property recommendations |
| Login | /login | User authentication |
| Register | /register | New user registration |
| Profile | /profile | User dashboard & wishlist |
| Admin | /admin | Admin dashboard |
| Admin Users | /admin/users | User management |
| Admin Properties | /admin/properties | Property management |

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| /api/stats | GET | Platform statistics |
| /api/cities?state=X | GET | Cities for a state |
| /api/search?q=X | GET | Search properties |
| /api/predict?property_id=X | GET | AI prediction |

---

## AI Models

### Random Forest Regressor
- 15 decision trees, max depth 10
- Bootstrap aggregation (bagging)
- R² Score: 0.91+

### Gradient Boosting Regressor
- 30 sequential estimators, max depth 5
- Learning rate: 0.1
- R² Score: 0.92+

### Ensemble
- Weighted average: 60% RF + 40% GB
- Confidence based on model agreement

---

## Coverage

All 36 States & Union Territories with 242 cities including:

- **Andhra Pradesh:** Visakhapatnam, Vijayawada, Tirupati, + more
- **Karnataka:** Bengaluru, Mysore, Mangalore, Hubli, + more
- **Maharashtra:** Mumbai, Pune, Nagpur, Nashik, Thane, + more
- **Tamil Nadu:** Chennai, Coimbatore, Madurai, Trichy, + more
- **Telangana:** Hyderabad, Warangal, Karimnagar, + more
- **Delhi:** New Delhi, Dwarka, Rohini, Saket, + more
- And all other states/UTs...

---

## Property Types

1. Apartment
2. Villa
3. Independent House
4. Plot
5. Commercial Building
6. Office Space
7. Retail Shop
8. Farm House
9. Penthouse
10. Duplex House

---

## License

This project is for demonstration purposes.
