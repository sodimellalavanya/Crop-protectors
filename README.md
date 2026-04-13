# 🌱 Crop Disease Detection System

A comprehensive farmer registration and crop disease prediction system powered by AI with multi-language support and detailed disease information.

## 🎯 Features

### 1. **Multi-Language Support** 🌍
- **5 Languages**: English, Hindi (हिंदी), Telugu (తెలుగు), Tamil (தமிழ்), Kannada (ಕನ್ನಡ)
- Real-time language switching
- Complete UI translation
- Language-specific disease information display

### 2. **Comprehensive Disease Information** 📚
- **Disease Type**: Fungal, Bacterial, Viral, or Pest
- **Cause**: Detailed explanation of how the disease occurs
- **Symptoms**: Clear description of disease indicators
- **Treatment**: Step-by-step remediation recommendations
- **Prevention**: Proactive measures to avoid disease
- Covers 30+ plant diseases across multiple crops

### 3. **Farmer Registration**
- Simple registration with personal details
- Crop selection from available dataset
- Automatic student model training for selected crop
- Model download capability

### 4. **Prediction Functionality**
- Upload crop images or capture with camera
- Real-time disease prediction using trained student model
- Confidence score display
- Instant disease information retrieval

### 5. **User-Friendly Interface**
- Modern, responsive design
- Easy navigation
- Visual feedback for all actions
- Mobile-friendly layout

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- PlantVillage dataset in the project directory
- Pre-trained teacher model (EfficientNetB0)

### Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Verify directory structure**:
```
Main_Project/
├── app/
│   ├── main_app.py          # Main application
│   └── models/              # Trained student models
├── backend/
│   ├── database.py          # Database functions
│   ├── train_student.py     # Model training
│   └── database.db          # SQLite database
├── PlantVillage/            # Dataset
│   ├── train/
│   └── val/
├── models/
│   └── efficientnetb0_plantvillage_teacher.h5
└── requirements.txt
```

### Running the Application

1. **Navigate to the app directory**:
```bash
cd d:\Main_Project\app
```

2. **Run the Streamlit app**:
```bash
streamlit run main_app.py
```

3. **Access the application**:
   - Open your browser to `http://localhost:8501`

## 📖 User Guide

### Step 1: Select Your Language
1. At the top of the page, use the language dropdown
2. Choose from: English, Hindi, Telugu, Tamil, or Kannada
3. The entire interface will update to your selected language

### Step 2: Register
1. Fill in your details:
   - Full Name
   - Mobile Number
   - Email (must be unique)
   - Select your crop
2. Click **"Register & Train Model"**
3. Wait for model training to complete (first time only)
4. Download your trained model (optional)

### Step 3: Predict Disease
1. Upload a leaf image or capture using your camera
2. The system will automatically:
   - Identify the disease
   - Show confidence score
   - Display comprehensive disease information:
     * Disease type (Fungal/Bacterial/Viral/Pest)
     * Cause and how it spreads
     * Symptoms to look for
     * Treatment recommendations
     * Prevention measures

### Understanding Disease Information

#### Disease Types
- **Fungal**: Caused by fungi, spreads through spores
- **Bacterial**: Caused by bacteria, spreads through water/contact
- **Viral**: Caused by viruses, often spread by insects
- **Pest**: Caused by insects or mites

#### Treatment Section
- Lists specific fungicides, bactericides, or pesticides
- Includes cultural practices (pruning, spacing, etc.)
- Provides organic and chemical options

#### Prevention Section
- Crop rotation recommendations
- Sanitation practices
- Resistant variety suggestions
- Environmental management tips

## 🔐 Security Features

- Password hashing using SHA256
- Secure authentication system
- Email uniqueness validation
- Session management

## 🗄️ Database Schema

### Farmers Table
- `id`: Primary key
- `name`: Farmer's full name
- `phone`: Contact number
- `email`: Unique email address
- `crop`: Selected crop
- `password`: Hashed password
- `model_trained`: Training status flag

### Predictions Table
- `id`: Primary key
- `farmer_id`: Foreign key to farmers
- `crop`: Crop name
- `prediction`: Disease prediction
- `confidence`: Confidence score
- `image_path`: Path to image (optional)
- `timestamp`: Prediction timestamp

## 🤖 AI Model Architecture

- **Teacher Model**: EfficientNetB0 trained on full PlantVillage dataset
- **Student Model**: Lightweight model trained using knowledge distillation
- **Input Size**: 150x150 pixels
- **Output**: Disease classification with confidence scores

## 📱 Supported Crops & Diseases

The system supports multiple crops with comprehensive disease information:

### Crops
- **Apple**: Scab, Black rot, Cedar apple rust
- **Tomato**: Bacterial spot, Early blight, Late blight, Leaf mold, Septoria leaf spot, Spider mites, Target spot, Yellow leaf curl virus, Mosaic virus
- **Potato**: Early blight, Late blight
- **Pepper**: Bacterial spot
- **Grape**: Black rot, Esca (Black Measles), Leaf blight
- **Orange/Citrus**: Huanglongbing (Citrus greening)
- **Corn**: Cercospora leaf spot, Common rust, Northern leaf blight
- **Strawberry**: Leaf scorch
- **Peach**: Bacterial spot
- **Cherry**: Powdery mildew
- **Squash**: Powdery mildew
- **Raspberry, Soybean**: Healthy plant detection

### Disease Information Database
- 30+ diseases with detailed information
- Cause and transmission methods
- Symptoms and identification
- Treatment protocols
- Prevention strategies

## 🛠️ Troubleshooting

### Model Training Issues
- Ensure PlantVillage dataset is properly structured
- Verify teacher model exists at specified path
- Check sufficient disk space for model storage

### Language Display Issues
- If characters don't display correctly, ensure your browser supports Unicode
- Try refreshing the page
- Check system font support for Indic languages

### Prediction Errors
- Ensure model is trained for selected crop
- Verify image format (JPG, JPEG, PNG)
- Check image quality and clarity
- Ensure good lighting in captured images

### Disease Information Not Showing
- Verify disease name matches database entries
- Check backend/disease_info.py is present
- Ensure proper imports in app.py

## 📞 Support

For issues or questions:
1. Check the About section in the app
2. Review this README
3. Contact system administrator

## 🔄 Updates and Maintenance

- Models are saved in `app/models/` directory
- Database is stored in `backend/database.db`
- Prediction history is automatically maintained
- Regular backups recommended

## 📄 License

This project is designed for educational and agricultural purposes.

## 🌟 What's New

### Version 2.0
- ✅ Multi-language support (5 languages)
- ✅ Comprehensive disease information system
- ✅ Detailed treatment and prevention recommendations
- ✅ Cleaned up unnecessary files
- ✅ Improved user experience

---

**© 2024 Crop Disease Detection System | Empowering Farmers with AI** 🌾
**Supporting farmers in English, हिंदी, తెలుగు, தமிழ், and ಕನ್ನಡ**
