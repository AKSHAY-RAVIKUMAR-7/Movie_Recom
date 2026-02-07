from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import os
from model import MovieRecommendationModel
import traceback

app = Flask(__name__)
CORS(app)

# Initialize model
movie_model = MovieRecommendationModel()

# Load or train model on startup
if os.path.exists('movie_model.pkl'):
    print("Loading existing model...")
    movie_model.load_data()
    movie_model.load_model()
    print("Model loaded successfully!")
else:
    print("Training new model...")
    movie_model.load_data()
    movie_model.train_model()
    movie_model.save_model()
    print("Model trained and saved successfully!")

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/movies', methods=['GET'])
def get_movies():
    """Get all movies"""
    try:
        movies = movie_model.df.to_dict('records')
        return jsonify({
            'success': True,
            'movies': movies
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/genres', methods=['GET'])
def get_genres():
    """Get unique genres"""
    try:
        genres = ['All'] + sorted(movie_model.df['genre'].unique().tolist())
        return jsonify({
            'success': True,
            'genres': genres
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """Get movie recommendations based on user preferences"""
    try:
        data = request.json
        preferences = {
            'genre': data.get('genre', 'All'),
            'year_min': int(data.get('year_min', 1990)),
            'year_max': int(data.get('year_max', 2025)),
        }
        
        top_n = int(data.get('top_n', 5))
        
        recommendations = movie_model.get_recommendations(preferences, top_n)
        
        if recommendations.empty:
            return jsonify({
                'success': False,
                'message': 'No movies found matching your preferences'
            })
        
        return jsonify({
            'success': True,
            'recommendations': recommendations.to_dict('records')
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/explain/<int:movie_id>', methods=['GET'])
def explain(movie_id):
    """Get SHAP explanation for a specific movie"""
    try:
        explanation = movie_model.explain_recommendation(movie_id)
        return jsonify({
            'success': True,
            'explanation': explanation
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/feature-importance', methods=['GET'])
def feature_importance():
    """Get overall feature importance"""
    try:
        importance = movie_model.get_feature_importance_summary()
        return jsonify({
            'success': True,
            'feature_importance': importance
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Explainable Movie Recommendation System")
    print("="*50)
    print("\nServer starting at http://localhost:5000")
    print("Press Ctrl+C to stop the server\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
