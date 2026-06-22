"""
INFY Nest AI - AI Price Prediction & Valuation Models
Implements Random Forest and Gradient Boosting from scratch using Python stdlib
"""

import random
import math
import pickle
import os
import json
from collections import Counter

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ml_models')


# ============================================================
# DECISION TREE IMPLEMENTATION
# ============================================================

class DecisionTreeRegressor:
    """Decision Tree Regressor built from scratch"""

    def __init__(self, max_depth=10, min_samples_split=5, min_samples_leaf=2, max_features=None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_samples_leaf = min_samples_leaf
        self.max_features = max_features
        self.tree = None

    def _mean(self, values):
        if not values:
            return 0
        return sum(values) / len(values)

    def _variance(self, values):
        if len(values) < 2:
            return 0
        m = self._mean(values)
        return sum((v - m) ** 2 for v in values) / len(values)

    def _best_split(self, X, y, feature_indices):
        best_gain = -1
        best_feature = None
        best_threshold = None

        current_var = self._variance(y)
        n = len(y)

        for feature_idx in feature_indices:
            values = sorted(set(row[feature_idx] for row in X))
            if len(values) <= 1:
                continue

            # Sample thresholds for efficiency
            if len(values) > 20:
                step = len(values) // 20
                thresholds = values[::step]
            else:
                thresholds = [(values[i] + values[i+1]) / 2 for i in range(len(values)-1)]

            for threshold in thresholds:
                left_y = [y[i] for i in range(n) if X[i][feature_idx] <= threshold]
                right_y = [y[i] for i in range(n) if X[i][feature_idx] > threshold]

                if len(left_y) < self.min_samples_leaf or len(right_y) < self.min_samples_leaf:
                    continue

                left_var = self._variance(left_y)
                right_var = self._variance(right_y)

                weighted_var = (len(left_y) * left_var + len(right_y) * right_var) / n
                gain = current_var - weighted_var

                if gain > best_gain:
                    best_gain = gain
                    best_feature = feature_idx
                    best_threshold = threshold

        return best_feature, best_threshold, best_gain

    def _build_tree(self, X, y, depth):
        if depth >= self.max_depth or len(y) < self.min_samples_split:
            return {'value': self._mean(y), 'samples': len(y)}

        n_features = len(X[0]) if X else 0
        if self.max_features:
            max_f = min(self.max_features, n_features)
            feature_indices = random.sample(range(n_features), max_f)
        else:
            feature_indices = list(range(n_features))

        feature, threshold, gain = self._best_split(X, y, feature_indices)

        if feature is None or gain <= 0:
            return {'value': self._mean(y), 'samples': len(y)}

        left_X, left_y, right_X, right_y = [], [], [], []
        for i in range(len(X)):
            if X[i][feature] <= threshold:
                left_X.append(X[i])
                left_y.append(y[i])
            else:
                right_X.append(X[i])
                right_y.append(y[i])

        return {
            'feature': feature,
            'threshold': threshold,
            'left': self._build_tree(left_X, left_y, depth + 1),
            'right': self._build_tree(right_X, right_y, depth + 1)
        }

    def fit(self, X, y):
        self.tree = self._build_tree(X, y, 0)
        return self

    def _predict_one(self, x, node):
        if 'value' in node and 'feature' not in node:
            return node['value']
        if x[node['feature']] <= node['threshold']:
            return self._predict_one(x, node['left'])
        else:
            return self._predict_one(x, node['right'])

    def predict(self, X):
        return [self._predict_one(x, self.tree) for x in X]


# ============================================================
# RANDOM FOREST IMPLEMENTATION
# ============================================================

class RandomForestRegressor:
    """Random Forest Regressor - ensemble of decision trees"""

    def __init__(self, n_estimators=20, max_depth=12, min_samples_split=5,
                 max_features='sqrt', random_state=42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.max_features_param = max_features
        self.random_state = random_state
        self.trees = []
        self.feature_importances_ = None

    def _get_max_features(self, n_features):
        if self.max_features_param == 'sqrt':
            return int(math.sqrt(n_features))
        elif self.max_features_param == 'log2':
            return int(math.log2(n_features))
        elif isinstance(self.max_features_param, int):
            return self.max_features_param
        else:
            return n_features

    def fit(self, X, y):
        random.seed(self.random_state)
        n_samples = len(X)
        n_features = len(X[0]) if X else 0
        max_features = self._get_max_features(n_features)

        self.trees = []
        for i in range(self.n_estimators):
            # Bootstrap sampling
            indices = [random.randint(0, n_samples - 1) for _ in range(n_samples)]
            X_boot = [X[idx] for idx in indices]
            y_boot = [y[idx] for idx in indices]

            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                max_features=max_features
            )
            tree.fit(X_boot, y_boot)
            self.trees.append(tree)

        return self

    def predict(self, X):
        predictions = []
        for x in X:
            tree_preds = [tree._predict_one(x, tree.tree) for tree in self.trees]
            predictions.append(sum(tree_preds) / len(tree_preds))
        return predictions

    def score(self, X, y):
        predictions = self.predict(X)
        y_mean = sum(y) / len(y)
        ss_tot = sum((yi - y_mean) ** 2 for yi in y)
        ss_res = sum((yi - pi) ** 2 for yi, pi in zip(y, predictions))
        if ss_tot == 0:
            return 1.0
        return 1.0 - (ss_res / ss_tot)


# ============================================================
# GRADIENT BOOSTING IMPLEMENTATION
# ============================================================

class GradientBoostingRegressor:
    """Gradient Boosting Regressor - sequential ensemble"""

    def __init__(self, n_estimators=50, max_depth=5, learning_rate=0.1,
                 min_samples_split=5, random_state=42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.learning_rate = learning_rate
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.trees = []
        self.initial_prediction = 0

    def fit(self, X, y):
        random.seed(self.random_state)
        self.initial_prediction = sum(y) / len(y)
        current_predictions = [self.initial_prediction] * len(y)
        self.trees = []

        for i in range(self.n_estimators):
            # Compute residuals
            residuals = [y[j] - current_predictions[j] for j in range(len(y))]

            # Fit tree to residuals
            tree = DecisionTreeRegressor(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split
            )
            tree.fit(X, residuals)
            self.trees.append(tree)

            # Update predictions
            tree_preds = tree.predict(X)
            current_predictions = [
                current_predictions[j] + self.learning_rate * tree_preds[j]
                for j in range(len(y))
            ]

        return self

    def predict(self, X):
        predictions = [self.initial_prediction] * len(X)
        for tree in self.trees:
            tree_preds = tree.predict(X)
            predictions = [
                predictions[j] + self.learning_rate * tree_preds[j]
                for j in range(len(X))
            ]
        return predictions

    def score(self, X, y):
        predictions = self.predict(X)
        y_mean = sum(y) / len(y)
        ss_tot = sum((yi - y_mean) ** 2 for yi in y)
        ss_res = sum((yi - pi) ** 2 for yi, pi in zip(y, predictions))
        if ss_tot == 0:
            return 1.0
        return 1.0 - (ss_res / ss_tot)


# ============================================================
# FEATURE ENCODING
# ============================================================

# City tier price multipliers
CITY_MULTIPLIERS = {
    'Mumbai': 3.5, 'Delhi': 3.0, 'Bengaluru': 2.8, 'Hyderabad': 2.5,
    'Chennai': 2.3, 'Pune': 2.2, 'Kolkata': 2.0, 'Ahmedabad': 1.8,
    'Gurgaon': 3.0, 'Noida': 2.5, 'Ghaziabad': 1.8, 'Thane': 2.5,
    'Navi Mumbai': 2.5, 'Kochi': 1.9, 'Jaipur': 1.7, 'Lucknow': 1.5,
    'Chandigarh': 2.0, 'Coimbatore': 1.6, 'Visakhapatnam': 1.5,
    'Indore': 1.4, 'Nagpur': 1.4, 'Vadodara': 1.5, 'Surat': 1.6,
    'Mysore': 1.5, 'Trivandrum': 1.6, 'Bhopal': 1.3, 'Patna': 1.2,
    'Dehradun': 1.5, 'Mangalore': 1.5, 'Vijayawada': 1.4,
}

PROPERTY_TYPE_ENCODING = {
    'Apartment': 1, 'Villa': 2, 'Independent House': 3, 'Plot': 4,
    'Commercial Building': 5, 'Office Space': 6, 'Retail Shop': 7,
    'Farm House': 8, 'Penthouse': 9, 'Duplex House': 10
}

FACING_ENCODING = {
    'North': 1, 'South': 2, 'East': 3, 'West': 4,
    'North-East': 5, 'North-West': 6, 'South-East': 7, 'South-West': 8
}


def encode_features(property_data):
    """Encode property features for ML model"""
    city = property_data.get('city', '')
    city_mult = CITY_MULTIPLIERS.get(city, 1.0)

    prop_type = PROPERTY_TYPE_ENCODING.get(property_data.get('property_type', 'Apartment'), 1)
    facing = FACING_ENCODING.get(property_data.get('facing_direction', 'East'), 3)

    features = [
        city_mult,
        prop_type,
        property_data.get('bedrooms', 2),
        property_data.get('bathrooms', 1),
        property_data.get('built_up_area', 1000),
        property_data.get('carpet_area', 800),
        property_data.get('floor_number', 1),
        property_data.get('total_floors', 5),
        property_data.get('property_age', 2),
        facing,
        property_data.get('balconies', 1),
        # Amenity scores
        property_data.get('parking_score', 0),
        property_data.get('water_score', 0),
        property_data.get('luxury_score', 0),
        property_data.get('security_score', 0),
    ]
    return features


# ============================================================
# MODEL TRAINING & PREDICTION
# ============================================================

class PricePredictor:
    """Main price prediction class combining multiple models"""

    def __init__(self):
        self.rf_model = None
        self.gb_model = None
        self.is_trained = False

    def generate_training_data(self, n_samples=5000):
        """Generate synthetic training data based on Indian real estate patterns"""
        random.seed(42)
        X = []
        y = []

        cities = list(CITY_MULTIPLIERS.keys())
        prop_types = list(PROPERTY_TYPE_ENCODING.keys())

        for _ in range(n_samples):
            city = random.choice(cities)
            city_mult = CITY_MULTIPLIERS[city]
            prop_type = random.choice(prop_types)
            prop_type_enc = PROPERTY_TYPE_ENCODING[prop_type]

            bedrooms = random.randint(1, 5)
            bathrooms = random.randint(1, max(1, bedrooms))
            built_up_area = random.randint(500, 5000)
            carpet_area = int(built_up_area * random.uniform(0.7, 0.85))
            floor_number = random.randint(0, 25)
            total_floors = max(floor_number + 1, random.randint(3, 30))
            property_age = random.randint(0, 20)
            facing = random.randint(1, 8)
            balconies = random.randint(0, 3)
            parking_score = random.randint(0, 2)
            water_score = random.randint(0, 3)
            luxury_score = random.randint(0, 5)
            security_score = random.randint(0, 3)

            features = [
                city_mult, prop_type_enc, bedrooms, bathrooms,
                built_up_area, carpet_area, floor_number, total_floors,
                property_age, facing, balconies,
                parking_score, water_score, luxury_score, security_score
            ]

            # Calculate realistic price
            base_price = built_up_area * 4500  # Base price per sqft
            price = base_price * city_mult

            # Adjustments
            if prop_type in ['Villa', 'Penthouse', 'Duplex House']:
                price *= random.uniform(1.3, 1.8)
            elif prop_type in ['Commercial Building', 'Office Space']:
                price *= random.uniform(1.2, 1.5)
            elif prop_type == 'Plot':
                price *= random.uniform(0.6, 0.9)
            elif prop_type == 'Farm House':
                price *= random.uniform(0.8, 1.2)

            # Age depreciation
            price *= max(0.6, 1 - (property_age * 0.02))

            # Floor premium
            if floor_number > 10:
                price *= 1.05
            elif floor_number > 20:
                price *= 1.1

            # Amenity premium
            price *= (1 + luxury_score * 0.03)
            price *= (1 + security_score * 0.02)

            # Add noise
            price *= random.uniform(0.85, 1.15)

            X.append(features)
            y.append(price)

        return X, y

    def train(self):
        """Train the prediction models"""
        print("Generating training data...")
        X, y = self.generate_training_data(3000)

        print("Training Random Forest model...")
        self.rf_model = RandomForestRegressor(
            n_estimators=15,
            max_depth=10,
            min_samples_split=5,
            random_state=42
        )
        self.rf_model.fit(X, y)

        print("Training Gradient Boosting model...")
        self.gb_model = GradientBoostingRegressor(
            n_estimators=30,
            max_depth=5,
            learning_rate=0.1,
            random_state=42
        )
        self.gb_model.fit(X, y)

        self.is_trained = True

        # Save models
        self.save_models()

        # Evaluate
        rf_score = self.rf_model.score(X[:500], y[:500])
        gb_score = self.gb_model.score(X[:500], y[:500])
        print(f"Random Forest R² Score: {rf_score:.4f}")
        print(f"Gradient Boosting R² Score: {gb_score:.4f}")

        return rf_score, gb_score

    def save_models(self):
        """Save trained models to disk"""
        os.makedirs(MODEL_PATH, exist_ok=True)
        with open(os.path.join(MODEL_PATH, 'rf_model.pkl'), 'wb') as f:
            pickle.dump(self.rf_model, f)
        with open(os.path.join(MODEL_PATH, 'gb_model.pkl'), 'wb') as f:
            pickle.dump(self.gb_model, f)
        print("Models saved successfully!")

    def load_models(self):
        """Load trained models from disk"""
        rf_path = os.path.join(MODEL_PATH, 'rf_model.pkl')
        gb_path = os.path.join(MODEL_PATH, 'gb_model.pkl')

        if os.path.exists(rf_path) and os.path.exists(gb_path):
            with open(rf_path, 'rb') as f:
                self.rf_model = pickle.load(f)
            with open(gb_path, 'rb') as f:
                self.gb_model = pickle.load(f)
            self.is_trained = True
            return True
        return False

    def predict_price(self, property_data):
        """Predict property price using ensemble"""
        if not self.is_trained:
            if not self.load_models():
                self.train()

        features = encode_features(property_data)

        rf_pred = self.rf_model.predict([features])[0]
        gb_pred = self.gb_model.predict([features])[0]

        # Ensemble prediction (weighted average)
        predicted_price = 0.6 * rf_pred + 0.4 * gb_pred

        # Calculate confidence based on model agreement
        diff_pct = abs(rf_pred - gb_pred) / max(predicted_price, 1) * 100
        confidence = max(60, min(95, 95 - diff_pct))

        return {
            'predicted_price': round(predicted_price, 0),
            'rf_prediction': round(rf_pred, 0),
            'gb_prediction': round(gb_pred, 0),
            'confidence': round(confidence, 1)
        }

    def get_valuation(self, actual_price, predicted_price):
        """Get market valuation assessment"""
        ratio = actual_price / max(predicted_price, 1)

        if ratio < 0.85:
            return 'Undervalued', 'Great Deal'
        elif ratio < 0.95:
            return 'Slightly Undervalued', 'Good Value'
        elif ratio <= 1.05:
            return 'Fair Value', 'Market Price'
        elif ratio <= 1.15:
            return 'Slightly Overvalued', 'Above Market'
        else:
            return 'Overvalued', 'Expensive'

    def get_investment_score(self, property_data):
        """Calculate investment score (0-100)"""
        score = 50  # Base score

        city = property_data.get('city', '')
        city_mult = CITY_MULTIPLIERS.get(city, 1.0)

        # Location factor (0-25)
        location_score = min(25, city_mult * 8)
        score += location_score - 12

        # Property type factor
        prop_type = property_data.get('property_type', 'Apartment')
        if prop_type in ['Apartment', 'Villa', 'Penthouse']:
            score += 5
        elif prop_type in ['Commercial Building', 'Office Space']:
            score += 8
        elif prop_type == 'Plot':
            score += 10

        # Age factor
        age = property_data.get('property_age', 5)
        if age <= 2:
            score += 8
        elif age <= 5:
            score += 5
        elif age <= 10:
            score += 2
        else:
            score -= 3

        # Amenity factor
        amenity_count = sum([
            property_data.get('parking_score', 0) > 0,
            property_data.get('water_score', 0) > 0,
            property_data.get('luxury_score', 0) > 2,
            property_data.get('security_score', 0) > 1,
        ])
        score += amenity_count * 3

        # Size factor
        area = property_data.get('built_up_area', 1000)
        if 800 <= area <= 2000:
            score += 5
        elif area > 2000:
            score += 3

        # Normalize
        score = max(20, min(98, score))

        # Grade
        if score >= 85:
            grade = 'A+'
        elif score >= 75:
            grade = 'A'
        elif score >= 65:
            grade = 'B+'
        elif score >= 50:
            grade = 'B'
        else:
            grade = 'C'

        return {'score': score, 'grade': grade}

    def get_appreciation(self, predicted_price, city, property_type):
        """Calculate expected appreciation"""
        city_mult = CITY_MULTIPLIERS.get(city, 1.0)

        # Base appreciation rates
        base_rate = 0.06  # 6% annual base

        # City adjustment
        if city_mult >= 2.5:
            base_rate += 0.03
        elif city_mult >= 2.0:
            base_rate += 0.02
        elif city_mult >= 1.5:
            base_rate += 0.01

        # Property type adjustment
        if property_type in ['Plot', 'Villa']:
            base_rate += 0.02
        elif property_type in ['Commercial Building', 'Office Space']:
            base_rate += 0.015

        year_1 = predicted_price * (1 + base_rate)
        year_3 = predicted_price * ((1 + base_rate) ** 3)
        year_5 = predicted_price * ((1 + base_rate) ** 5)

        return {
            'rate': round(base_rate * 100, 1),
            'year_1': round(year_1, 0),
            'year_3': round(year_3, 0),
            'year_5': round(year_5, 0)
        }


# Global predictor instance
predictor = PricePredictor()


def ensure_model_trained():
    """Ensure the model is trained and ready"""
    if not predictor.is_trained:
        if not predictor.load_models():
            predictor.train()


if __name__ == '__main__':
    print("Training INFY Nest AI Price Prediction Models...")
    predictor.train()
    print("\nTesting prediction...")
    test_data = {
        'city': 'Bengaluru',
        'property_type': 'Apartment',
        'bedrooms': 3,
        'bathrooms': 2,
        'built_up_area': 1500,
        'carpet_area': 1200,
        'floor_number': 5,
        'total_floors': 15,
        'property_age': 2,
        'facing_direction': 'East',
        'balconies': 2,
        'parking_score': 1,
        'water_score': 2,
        'luxury_score': 3,
        'security_score': 2
    }
    result = predictor.predict_price(test_data)
    print(f"Predicted Price: ₹{result['predicted_price']:,.0f}")
    print(f"Confidence: {result['confidence']}%")

    inv = predictor.get_investment_score(test_data)
    print(f"Investment Score: {inv['score']}/100 (Grade: {inv['grade']})")
