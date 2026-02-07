# 🎬 Explainable Movie Recommendation System

An AI-powered movie recommendation system with **SHAP (SHapley Additive exPlanations)** explainability that shows why movies are recommended and explains the importance of feature selection.

## 🌟 Features

- **Personalized Recommendations**: Get movie suggestions based on genre, year range, and more
- **SHAP Explainability**: Understand exactly why each movie was recommended
- **Feature Importance Visualization**: See which features matter most in predictions
- **Interactive Frontend**: Beautiful, responsive web interface
- **Easy to Run**: Simple setup with minimal dependencies

## 🔍 What Makes This Project Special?

### 1. Explainable AI with SHAP
- Uses SHAP (SHapley Additive exPlanations) to explain each recommendation
- Shows how each feature (genre, director, year, etc.) contributes to the rating
- Visualizes positive and negative impacts on predictions

### 2. Feature Selection & Importance
The model uses 7 carefully selected features:
- **Genre**: Movie category (Action, Drama, Sci-Fi, etc.)
- **Release Year**: When the movie was released
- **Director**: Who directed the movie
- **Duration**: Movie length in minutes
- **Language**: Original language
- **Budget**: Production budget in millions
- **Popularity**: Popularity score (0-100)

The system shows the importance of each feature in making predictions!

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation & Running

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Run the application**:
```bash
python app.py
```

3. **Open your browser**:
Navigate to `http://localhost:5000`

That's it! The model will be trained automatically on first run.

## 📊 How It Works

### 1. Machine Learning Model
- Uses **Random Forest Regressor** to predict movie ratings
- Trained on 30 popular movies with various features
- Achieves good prediction accuracy (R² score displayed on training)

### 2. SHAP Explainability
- Calculates SHAP values for each prediction
- Shows feature contributions: positive values increase rating, negative decrease it
- Provides transparency into model decisions

### 3. Feature Importance
- Shows which features are most important overall
- Helps understand what makes a good movie according to the model
- Visualized with interactive bar charts

## 🎯 Using the Application

1. **View Feature Importance**: See which movie attributes matter most
2. **Set Your Preferences**: Choose genre, year range, and number of recommendations
3. **Get Recommendations**: Click "Get Recommendations" to see suggested movies
4. **Understand Why**: Click "Explain Why Recommended" on any movie to see:
   - Predicted rating
   - SHAP values (why this rating?)
   - Feature importance
   - Detailed interpretation

## 📁 Project Structure

```
puni-vani/
├── app.py                 # Flask backend server
├── model.py              # ML model with SHAP explainability
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── data/
│   └── movies.csv       # Movie dataset
├── static/
│   ├── css/
│   │   └── style.css    # Styling
│   └── js/
│       └── script.js    # Frontend logic
└── templates/
    └── index.html       # Main page
```

## 🔧 Technical Details

### Technologies Used
- **Backend**: Flask (Python web framework)
- **ML**: scikit-learn (Random Forest)
- **Explainability**: SHAP
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Data**: Pandas, NumPy

### API Endpoints
- `GET /` - Main page
- `GET /api/movies` - Get all movies
- `GET /api/genres` - Get available genres
- `POST /api/recommend` - Get recommendations
- `GET /api/explain/<movie_id>` - Get SHAP explanation
- `GET /api/feature-importance` - Get feature importance

## 🎓 Learning Points

This project demonstrates:
1. **Explainable AI**: Why model transparency matters
2. **Feature Engineering**: Selecting and encoding relevant features
3. **SHAP Values**: Understanding individual predictions
4. **Feature Importance**: Understanding model behavior globally
5. **Full-Stack ML**: Connecting ML models to web applications

## 🤝 Contributing

Feel free to fork, modify, and use this project for learning!

## 📝 License

MIT License - Feel free to use for educational purposes

## 🙏 Acknowledgments

- SHAP library for explainability
- Movie data inspired by popular films
- Built with love for transparent AI

---

**Enjoy exploring explainable AI! 🎬✨**
