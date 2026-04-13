# 🚀 Quick Start Guide

## Running the Application

### Option 1: Using the Batch File (Windows)
```bash
run_app.bat
```

### Option 2: Manual Start
```bash
cd app
streamlit run app.py
```

## First Time Setup

1. **Select Your Language** 🌍
   - At the top of the page, choose your preferred language:
     * English
     * हिंदी (Hindi)
     * తెలుగు (Telugu)
     * தமிழ் (Tamil)
     * ಕನ್ನಡ (Kannada)
   - The entire interface will update instantly

2. **Register**
   - Fill in your details (in your selected language)
   - Select a crop
   - Click "Register & Train Model"
   - Wait for model training (one-time process)
   - Download your model (optional)

3. **Make Your First Prediction**
   - Upload a leaf image or capture with camera
   - View prediction with confidence score
   - Read comprehensive disease information:
     * Disease type
     * Cause and spread
     * Symptoms
     * Treatment recommendations
     * Prevention measures

## Key Features

- ✅ **Multi-language support** (5 languages)
- ✅ **Comprehensive disease information** (30+ diseases)
- ✅ **Treatment recommendations** (step-by-step)
- ✅ **Prevention strategies** (proactive care)
- ✅ Automatic model training per crop
- ✅ Model download capability
- ✅ Mobile-friendly interface

## Understanding Disease Information

When a disease is detected, you'll see:

### 🦠 Disease Type
- Fungal, Bacterial, Viral, or Pest

### 🔬 Cause
- How the disease occurs
- How it spreads
- Favorable conditions

### 🌿 Symptoms
- What to look for
- Visual indicators
- Progression patterns

### 💊 Treatment
- Specific fungicides/pesticides
- Cultural practices
- Organic options
- Application methods

### 🛡️ Prevention
- Crop rotation schedules
- Sanitation practices
- Resistant varieties
- Environmental management

## Tips for Best Results

### Image Quality
- ✅ Use clear, well-lit images
- ✅ Focus on the affected area
- ✅ Avoid blurry images
- ✅ Ensure proper crop visibility

### Supported Formats
- JPG / JPEG
- PNG

### Model Training
- First-time registration requires model training
- Training time: 2-5 minutes (depends on system)
- Model is saved for future use
- Each crop has its own model

## Supported Crops

- 🍎 Apple
- 🍅 Tomato
- 🥔 Potato
- 🌶️ Pepper
- 🍇 Grape
- 🍊 Orange
- 🌽 Corn
- 🍓 Strawberry
- 🍑 Peach
- 🍒 Cherry
- And more!

## Troubleshooting

### Language Not Displaying Correctly
- Ensure browser supports Unicode
- Check system fonts for Indic scripts
- Try refreshing the page
- Update your browser to the latest version

### App Won't Start
```bash
# Check if Streamlit is installed
pip list | findstr streamlit

# Reinstall if needed
pip install --upgrade streamlit
```

### Database Errors
- Delete `backend/database.db` and restart
- Database will be recreated automatically

### Model Not Found
- Ensure you completed registration
- Check `app/models/` folder for your crop model
- Re-register if model is missing

### Prediction Errors
- Verify image format (JPG, PNG)
- Check image size (not too large)
- Ensure model is trained for your crop

### Disease Information Not Showing
- Verify backend/disease_info.py exists
- Check disease name matches database
- Ensure proper imports in app.py

## System Requirements

- **OS**: Windows 10/11, Linux, macOS
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB (8GB recommended)
- **Storage**: 2GB free space for models
- **Browser**: Chrome, Firefox, Edge, Safari

## Default Credentials (For Testing)

After registration, use your own credentials:
- Email: Your registered email
- Password: Your chosen password

## Support

If you encounter issues:
1. Check this guide
2. Review the main README.md
3. Check the About section in the app
4. Verify all prerequisites are met

## Next Steps

1. ✅ Select your preferred language
2. ✅ Complete registration
3. ✅ Make your first prediction
4. ✅ Read disease information thoroughly
5. ✅ Follow treatment recommendations

## What's New in Version 2.0

✨ **Multi-Language Support**: Interface available in 5 languages
✨ **Disease Information**: Comprehensive details for 30+ diseases
✨ **Treatment Guide**: Step-by-step remediation
✨ **Prevention Tips**: Proactive disease management
✨ **Cleaner Codebase**: Removed unnecessary files

---

**Happy Farming! 🌾**
**Supporting farmers in English, हिंदी, తెలుగు, தமிழ், and ಕನ್ನಡ**
