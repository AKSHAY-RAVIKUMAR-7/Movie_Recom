# Quick Start Guide

## 🚀 How to Run

The application is already set up with a virtual environment and all dependencies installed!

### Option 1: Using the Batch File (Easiest)
Simply double-click `run.bat` in Windows Explorer

### Option 2: Using Terminal
```bash
.venv\Scripts\python.exe app.py
```

### Option 3: Using VS Code
Open the terminal in VS Code and run:
```bash
.venv\Scripts\python.exe app.py
```

## 🌐 Access the Application

Once the server starts, open your browser and go to:
- http://localhost:5000

## 🎯 What to Try

1. **Check Feature Importance**: See which movie features matter most at the top of the page
2. **Get Recommendations**: 
   - Select a genre (or leave as "All")
   - Choose year range
   - Click "Get Recommendations"
3. **Understand Why**: Click "Explain Why Recommended" on any movie to see:
   - SHAP values showing why that rating was predicted
   - Which features increased or decreased the rating
   - Overall feature importance

## 🛠️ Troubleshooting

If you need to reinstall packages:
```bash
.venv\Scripts\python.exe -m pip install flask flask-cors pandas numpy scikit-learn shap
```

To stop the server: Press `Ctrl+C` in the terminal

## 📚 Learn More

Check out `README.md` for full documentation about:
- How SHAP explainability works
- Feature selection process
- Technical architecture
- API endpoints
