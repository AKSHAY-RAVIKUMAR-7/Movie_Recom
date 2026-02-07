// API Base URL
const API_BASE = '';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    loadGenres();
    loadFeatureImportance();
    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    const recommendBtn = document.getElementById('recommendBtn');
    recommendBtn.addEventListener('click', getRecommendations);
    
    // Modal close
    const modal = document.getElementById('explanationModal');
    const closeBtn = document.querySelector('.close');
    closeBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });
    
    window.addEventListener('click', (event) => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
}

// Load genres
async function loadGenres() {
    try {
        const response = await fetch(`${API_BASE}/api/genres`);
        const data = await response.json();
        
        if (data.success) {
            const genreSelect = document.getElementById('genre');
            data.genres.forEach(genre => {
                const option = document.createElement('option');
                option.value = genre;
                option.textContent = genre;
                genreSelect.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Error loading genres:', error);
    }
}

// Load feature importance
async function loadFeatureImportance() {
    try {
        const response = await fetch(`${API_BASE}/api/feature-importance`);
        const data = await response.json();
        
        if (data.success) {
            displayFeatureImportance(data.feature_importance);
        }
    } catch (error) {
        console.error('Error loading feature importance:', error);
    }
}

// Display feature importance
function displayFeatureImportance(importance) {
    const container = document.getElementById('featureImportance');
    container.innerHTML = '';
    
    // Find max value for scaling
    const maxValue = Math.max(...Object.values(importance));
    
    Object.entries(importance).forEach(([feature, value]) => {
        const percentage = (value / maxValue) * 100;
        const percentageDisplay = (value * 100).toFixed(1);
        
        const barHTML = `
            <div class="feature-bar">
                <div class="feature-name">
                    <span>${feature}</span>
                    <span class="feature-value">${percentageDisplay}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${percentage}%">
                    </div>
                </div>
            </div>
        `;
        
        container.innerHTML += barHTML;
    });
}

// Get recommendations
async function getRecommendations() {
    const genre = document.getElementById('genre').value;
    const yearMin = document.getElementById('yearMin').value;
    const yearMax = document.getElementById('yearMax').value;
    const topN = document.getElementById('topN').value;
    
    // Show loading
    const resultsSection = document.getElementById('resultsSection');
    const recommendationsDiv = document.getElementById('recommendations');
    resultsSection.style.display = 'block';
    recommendationsDiv.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>Finding best movies for you...</p>
        </div>
    `;
    
    try {
        const response = await fetch(`${API_BASE}/api/recommend`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                genre: genre,
                year_min: yearMin,
                year_max: yearMax,
                top_n: topN
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayRecommendations(data.recommendations);
        } else {
            recommendationsDiv.innerHTML = `
                <div class="loading">
                    <p style="color: #f44336;">⚠️ ${data.message || 'No recommendations found'}</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error getting recommendations:', error);
        recommendationsDiv.innerHTML = `
            <div class="loading">
                <p style="color: #f44336;">⚠️ Error: ${error.message}</p>
            </div>
        `;
    }
}

// Display recommendations
function displayRecommendations(movies) {
    const container = document.getElementById('recommendations');
    container.innerHTML = '';
    
    movies.forEach(movie => {
        const card = document.createElement('div');
        card.className = 'movie-card';
        
        const rating = movie.predicted_rating ? movie.predicted_rating.toFixed(2) : movie.rating.toFixed(2);
        
        card.innerHTML = `
            <div class="movie-title">${movie.title}</div>
            <span class="rating-badge">⭐ ${rating}</span>
            <div class="movie-info">
                <div class="info-item">
                    <span class="info-label">Genre:</span> ${movie.genre}
                </div>
                <div class="info-item">
                    <span class="info-label">Year:</span> ${movie.year}
                </div>
                <div class="info-item">
                    <span class="info-label">Director:</span> ${movie.director}
                </div>
                <div class="info-item">
                    <span class="info-label">Duration:</span> ${movie.duration} min
                </div>
            </div>
            <button class="explain-btn" onclick="explainMovie(${movie.movie_id})">
                🔍 Explain Why Recommended
            </button>
        `;
        
        container.appendChild(card);
    });
}

// Explain movie recommendation
async function explainMovie(movieId) {
    const modal = document.getElementById('explanationModal');
    const modalBody = document.getElementById('modalBody');
    
    modal.style.display = 'block';
    modalBody.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>Generating explanation...</p>
        </div>
    `;
    
    try {
        const response = await fetch(`${API_BASE}/api/explain/${movieId}`);
        const data = await response.json();
        
        if (data.success) {
            displayExplanation(data.explanation);
        } else {
            modalBody.innerHTML = `<p style="color: #f44336;">Error: ${data.error}</p>`;
        }
    } catch (error) {
        console.error('Error explaining movie:', error);
        modalBody.innerHTML = `<p style="color: #f44336;">Error: ${error.message}</p>`;
    }
}

// Display explanation
function displayExplanation(explanation) {
    const modalTitle = document.getElementById('modalTitle');
    const modalBody = document.getElementById('modalBody');
    
    modalTitle.textContent = `🎬 ${explanation.title}`;
    
    // Sort SHAP values by absolute value
    const shapEntries = Object.entries(explanation.shap_values).sort((a, b) => 
        Math.abs(b[1]) - Math.abs(a[1])
    );
    
    let shapHTML = '';
    shapEntries.forEach(([feature, value]) => {
        const isPositive = value > 0;
        const className = isPositive ? 'shap-positive' : 'shap-negative';
        const valueClass = isPositive ? 'positive' : 'negative';
        const sign = isPositive ? '+' : '';
        
        shapHTML += `
            <div class="shap-item ${className}">
                <span class="shap-feature">${feature}</span>
                <span class="shap-value ${valueClass}">${sign}${value.toFixed(4)}</span>
            </div>
        `;
    });
    
    // Feature importance for this movie
    const importanceEntries = Object.entries(explanation.feature_importance).sort((a, b) => b[1] - a[1]);
    let importanceHTML = '';
    importanceEntries.forEach(([feature, value]) => {
        const percentage = (value * 100).toFixed(1);
        importanceHTML += `
            <div class="shap-item">
                <span class="shap-feature">${feature}</span>
                <span class="shap-value">${percentage}%</span>
            </div>
        `;
    });
    
    modalBody.innerHTML = `
        <div class="explanation-section">
            <h3>📊 Predicted Rating</h3>
            <p style="font-size: 1.3em; font-weight: 700; color: #667eea;">
                ⭐ ${explanation.predicted_rating.toFixed(2)} / 10
            </p>
            <p style="color: #666; margin-top: 10px;">
                <strong>Base value:</strong> ${explanation.base_value.toFixed(2)} 
                (average rating across all movies)
            </p>
        </div>
        
        <div class="explanation-section">
            <h3>🎯 SHAP Values - Why This Rating?</h3>
            <p style="color: #666; margin-bottom: 15px;">
                SHAP values show how each feature contributed to the predicted rating. 
                <span style="color: #4caf50; font-weight: 600;">Positive values</span> increase the rating, 
                <span style="color: #f44336; font-weight: 600;">negative values</span> decrease it.
            </p>
            ${shapHTML}
        </div>
        
        <div class="explanation-section">
            <h3>📈 Feature Importance</h3>
            <p style="color: #666; margin-bottom: 15px;">
                Overall importance of each feature in the model's predictions.
            </p>
            ${importanceHTML}
        </div>
        
        <div class="explanation-section">
            <h3>💡 Interpretation</h3>
            <p style="color: #666; line-height: 1.6;">
                The model started with a base prediction of <strong>${explanation.base_value.toFixed(2)}</strong> 
                and adjusted it based on this movie's features. The final predicted rating is 
                <strong>${explanation.predicted_rating.toFixed(2)}</strong>. The SHAP values above show 
                which features had the biggest impact on increasing or decreasing this prediction.
            </p>
        </div>
    `;
}

// Make explainMovie accessible globally
window.explainMovie = explainMovie;
