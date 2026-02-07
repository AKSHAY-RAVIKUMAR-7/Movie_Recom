import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import shap
import pickle
import os

class MovieRecommendationModel:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        self.df = None
        self.explainer = None
        self.feature_importance = None
        
    def load_data(self, file_path='data/movies.csv'):
        """Load movie dataset"""
        self.df = pd.read_csv(file_path)
        return self.df
    
    def preprocess_data(self):
        """Preprocess data and encode categorical variables"""
        df_processed = self.df.copy()
        
        # Categorical columns to encode
        categorical_cols = ['genre', 'director', 'language']
        
        # Encode categorical variables
        for col in categorical_cols:
            le = LabelEncoder()
            df_processed[f'{col}_encoded'] = le.fit_transform(df_processed[col])
            self.label_encoders[col] = le
        
        # Select features for training
        self.feature_names = ['genre_encoded', 'year', 'director_encoded', 
                              'duration', 'language_encoded', 'budget', 'popularity']
        
        X = df_processed[self.feature_names]
        y = df_processed['rating']
        
        return X, y
    
    def train_model(self):
        """Train the recommendation model"""
        X, y = self.preprocess_data()
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest model
        self.model = RandomForestRegressor(
            n_estimators=100, 
            max_depth=10,
            random_state=42
        )
        self.model.fit(X_train_scaled, y_train)
        
        # Calculate feature importance from the model
        self.feature_importance = dict(zip(
            self.feature_names, 
            self.model.feature_importances_
        ))
        
        # Initialize SHAP explainer
        self.explainer = shap.TreeExplainer(self.model)
        
        # Calculate SHAP values for training data (sample for efficiency)
        sample_size = min(100, len(X_train_scaled))
        sample_indices = np.random.choice(len(X_train_scaled), sample_size, replace=False)
        self.shap_values = self.explainer.shap_values(X_train_scaled[sample_indices])
        
        score = self.model.score(X_test_scaled, y_test)
        print(f"Model R² Score: {score:.4f}")
        
        return score
    
    def get_recommendations(self, user_preferences, top_n=5):
        """
        Get movie recommendations based on user preferences
        user_preferences: dict with keys like 'genre', 'year_min', 'year_max', etc.
        """
        df_filtered = self.df.copy()
        
        # Filter based on preferences
        if 'genre' in user_preferences and user_preferences['genre'] != 'All':
            df_filtered = df_filtered[df_filtered['genre'] == user_preferences['genre']]
        
        if 'year_min' in user_preferences:
            df_filtered = df_filtered[df_filtered['year'] >= user_preferences['year_min']]
        
        if 'year_max' in user_preferences:
            df_filtered = df_filtered[df_filtered['year'] <= user_preferences['year_max']]
        
        if df_filtered.empty:
            return []
        
        # Prepare features for prediction
        X_pred = df_filtered.copy()
        for col in ['genre', 'director', 'language']:
            X_pred[f'{col}_encoded'] = self.label_encoders[col].transform(X_pred[col])
        
        X_features = X_pred[self.feature_names]
        X_scaled = self.scaler.transform(X_features)
        
        # Predict ratings
        predictions = self.model.predict(X_scaled)
        df_filtered['predicted_rating'] = predictions
        
        # Sort by predicted rating
        recommendations = df_filtered.nlargest(top_n, 'predicted_rating')
        
        return recommendations
    
    def explain_recommendation(self, movie_id):
        """Generate SHAP explanation for a specific movie recommendation"""
        movie = self.df[self.df['movie_id'] == movie_id].iloc[0]
        
        # Prepare features
        features = {}
        for col in ['genre', 'director', 'language']:
            features[f'{col}_encoded'] = self.label_encoders[col].transform([movie[col]])[0]
        
        features['year'] = movie['year']
        features['duration'] = movie['duration']
        features['budget'] = movie['budget']
        features['popularity'] = movie['popularity']
        
        X_movie = pd.DataFrame([features])[self.feature_names]
        X_scaled = self.scaler.transform(X_movie)
        
        # Calculate SHAP values
        shap_values = self.explainer.shap_values(X_scaled)
        
        # Get base value (expected value)
        base_value = self.explainer.expected_value
        predicted_rating = self.model.predict(X_scaled)[0]
        
        # Create explanation dictionary
        explanation = {
            'movie_id': movie_id,
            'title': movie['title'],
            'predicted_rating': float(predicted_rating),
            'base_value': float(base_value),
            'shap_values': {},
            'feature_values': {},
            'feature_importance': {}
        }
        
        # Map feature names to readable names
        feature_display_names = {
            'genre_encoded': f'Genre ({movie["genre"]})',
            'year': 'Release Year',
            'director_encoded': f'Director ({movie["director"]})',
            'duration': 'Duration (minutes)',
            'language_encoded': f'Language ({movie["language"]})',
            'budget': 'Budget (millions)',
            'popularity': 'Popularity Score'
        }
        
        for i, feature in enumerate(self.feature_names):
            display_name = feature_display_names.get(feature, feature)
            explanation['shap_values'][display_name] = float(shap_values[0][i])
            explanation['feature_values'][display_name] = float(X_movie.iloc[0][i])
            explanation['feature_importance'][display_name] = float(self.feature_importance[feature])
        
        return explanation
    
    def get_feature_importance_summary(self):
        """Get overall feature importance summary"""
        feature_display_names = {
            'genre_encoded': 'Genre',
            'year': 'Release Year',
            'director_encoded': 'Director',
            'duration': 'Duration',
            'language_encoded': 'Language',
            'budget': 'Budget',
            'popularity': 'Popularity'
        }
        
        importance_summary = {
            feature_display_names.get(k, k): float(v) 
            for k, v in sorted(self.feature_importance.items(), 
                              key=lambda x: x[1], reverse=True)
        }
        
        return importance_summary
    
    def save_model(self, path='movie_model.pkl'):
        """Save trained model"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names,
            'feature_importance': self.feature_importance,
            'explainer': self.explainer
        }
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, path='movie_model.pkl'):
        """Load trained model"""
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.label_encoders = model_data['label_encoders']
        self.feature_names = model_data['feature_names']
        self.feature_importance = model_data['feature_importance']
        self.explainer = model_data['explainer']

# Train and save model if run directly
if __name__ == "__main__":
    print("Training Movie Recommendation Model...")
    model = MovieRecommendationModel()
    model.load_data()
    score = model.train_model()
    print(f"Model trained successfully with R² score: {score:.4f}")
    
    print("\nFeature Importance:")
    importance = model.get_feature_importance_summary()
    for feature, importance_value in importance.items():
        print(f"  {feature}: {importance_value:.4f}")
    
    model.save_model()
    print("\nModel saved to movie_model.pkl")
