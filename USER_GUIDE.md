# 📚 User Guide - Crop Disease Detection System

## Table of Contents
1. [Getting Started](#getting-started)
2. [Registration Process](#registration-process)
3. [Login & Dashboard](#login--dashboard)
4. [Making Predictions](#making-predictions)
5. [Viewing History](#viewing-history)
6. [Updating Profile](#updating-profile)
7. [Tips & Best Practices](#tips--best-practices)
8. [Troubleshooting](#troubleshooting)

---

## Getting Started

### System Requirements
- **Operating System**: Windows 10/11, Linux, or macOS
- **Python**: Version 3.8 or higher
- **RAM**: Minimum 4GB (8GB recommended for faster training)
- **Storage**: At least 2GB free space
- **Internet**: Required for initial setup only

### First Time Setup

1. **Install Python Dependencies**:
   ```bash
   pip install streamlit tensorflow Pillow numpy
   ```

2. **Launch the Application**:
   - **Option A**: Double-click `run_app.bat` (Windows)
   - **Option B**: Run command:
     ```bash
     cd d:\Main_Project\app
     streamlit run main_app.py
     ```

3. **Access the Application**:
   - Open your browser to: `http://localhost:8501`
   - The app should load automatically

---

## Registration Process

### Step-by-Step Registration

#### 1. Navigate to Sign Up
- Open the application in your browser
- Click on the **"📝 Sign Up"** tab

#### 2. Fill in Your Details

| Field | Description | Requirements |
|-------|-------------|--------------|
| **Full Name** | Your complete name | Required, any text |
| **Contact Number** | Your mobile number | Required, 10 digits recommended |
| **Email** | Your email address | Required, must be unique |
| **Password** | Choose a secure password | Minimum 6 characters |
| **Confirm Password** | Re-enter password | Must match password |
| **Select Crop** | Choose your crop type | Select from dropdown |

#### 3. Submit Registration
- Click **"Register & Train Model"** button
- Wait for confirmation message

#### 4. Model Training
- **Automatic Process**: The system automatically trains a personalized AI model for your crop
- **Duration**: 2-5 minutes (varies by system performance)
- **Progress Indicator**: You'll see a spinner with status message
- **Completion**: Success message appears when training is complete

#### 5. Login
- After successful registration, switch to the **"🔑 Login"** tab
- Enter your email and password
- Click **"Login"** to access your dashboard

### Important Notes
- ✅ Each email can only be registered once
- ✅ Password is securely hashed and stored
- ✅ Model training happens only once per crop
- ✅ If model already exists, registration is instant

---

## Login & Dashboard

### Logging In

1. **Enter Credentials**:
   - Email: Your registered email
   - Password: Your chosen password

2. **Click Login**:
   - System verifies your credentials
   - Redirects to personalized dashboard

3. **Dashboard Overview**:
   - Welcome message with your name
   - Your profile information (email, crop)
   - Navigation menu in sidebar

### Dashboard Sections

#### 📊 Dashboard Home
**What You'll See**:
- **Profile Card**: Your name, phone, and selected crop
- **Statistics Card**: Total predictions and model status
- **Quick Actions Card**: Available features
- **Recent Predictions**: Last 5 predictions with details

**Use Cases**:
- Quick overview of your account
- Check prediction statistics
- View recent activity

#### 🔮 Predict Disease
**Purpose**: Analyze crop images for disease detection

**Features**:
- Upload image from device
- Capture image using camera
- Real-time AI analysis
- Confidence score display
- Automatic history saving

#### 📜 History
**Purpose**: View all previous predictions

**Features**:
- Complete prediction log
- Timestamps for each prediction
- Confidence scores
- Expandable details
- Sorted by most recent

#### 👤 Update Profile
**Purpose**: Modify your account information

**Editable Fields**:
- Full Name
- Contact Number
- Crop Selection

**Non-Editable**:
- Email (for security reasons)

#### ℹ️ About
**Purpose**: Learn about the system

**Information**:
- System features
- How it works
- Supported crops
- Technology stack
- Support information

---

## Making Predictions

### Detailed Prediction Process

#### Step 1: Navigate to Predict
- Click **"🔮 Predict Disease"** in the sidebar
- You'll see two upload options

#### Step 2: Choose Image Source

**Option A: Upload Image**
1. Click **"Browse files"** button
2. Select image from your device
3. Supported formats: JPG, JPEG, PNG
4. Image appears in preview

**Option B: Capture Image**
1. Click **"Capture Image"** button
2. Allow camera access if prompted
3. Position crop in frame
4. Click capture button
5. Image appears in preview

#### Step 3: Analyze Image
1. Review the preview image
2. Click **"🔍 Analyze Image"** button
3. Wait for AI analysis (few seconds)
4. View prediction results

#### Step 4: Understand Results

**Healthy Crop**:
- ✅ Green success box
- Disease name includes "Healthy"
- Confidence score percentage
- Positive message

**Diseased Crop**:
- ⚠️ Blue info box
- Specific disease name
- Confidence score percentage
- Recommendation to consult expert

**Result Information**:
- **Prediction**: Disease or health status
- **Confidence**: AI certainty (0-100%)
- **Automatic Save**: Added to your history

### Image Guidelines

#### Best Practices
✅ **DO**:
- Use clear, focused images
- Ensure good lighting
- Capture affected area closely
- Use high-resolution images
- Take photos in daylight

❌ **DON'T**:
- Use blurry images
- Take photos in low light
- Include multiple crops
- Use heavily filtered images
- Submit corrupted files

#### Image Specifications
- **Format**: JPG, JPEG, PNG
- **Size**: Any (auto-resized to 150x150)
- **Color**: RGB (color images)
- **Quality**: Higher is better

---

## Viewing History

### Accessing History
1. Click **"📜 History"** in sidebar
2. View complete prediction log

### History Display

**Table Columns**:
- **#**: Serial number
- **Crop**: Crop type
- **Prediction**: Disease name with icon
  - ✅ = Healthy
  - ⚠️ = Disease detected
- **Confidence**: Accuracy percentage

### Detailed View
- Click **"Details"** expander for any entry
- View complete information:
  - Exact timestamp
  - Crop name
  - Full prediction text
  - Precise confidence score (4 decimals)

### History Features
- **Automatic Sorting**: Most recent first
- **Unlimited Storage**: All predictions saved
- **Quick Reference**: Easy to scan
- **Detailed Information**: Expandable entries

---

## Updating Profile

### Profile Update Process

#### Step 1: Navigate
- Click **"👤 Update Profile"** in sidebar

#### Step 2: Edit Information
- **Full Name**: Update your name
- **Contact Number**: Change phone number
- **Crop**: Select different crop

#### Step 3: Save Changes
- Click **"💾 Update Profile"** button
- Confirmation message appears
- Dashboard updates automatically

### Important Notes
- 📧 **Email cannot be changed** (security measure)
- 🌾 **Changing crop** may require new model training
- ✅ **Changes are immediate** after saving
- 🔄 **Page refreshes** to show updates

### Crop Change Implications
If you change your crop:
1. System checks for existing model
2. If model exists: Ready to use immediately
3. If model missing: Training may be required
4. Previous predictions remain in history

---

## Tips & Best Practices

### For Accurate Predictions

#### Image Quality
1. **Lighting**: Natural daylight is best
2. **Focus**: Ensure image is sharp and clear
3. **Distance**: 6-12 inches from crop
4. **Angle**: Capture affected area directly
5. **Background**: Minimize distractions

#### Timing
1. **Early Detection**: Check crops regularly
2. **Multiple Images**: Take several angles
3. **Consistent Monitoring**: Weekly checks recommended
4. **Document Progress**: Track changes over time

### Account Management

#### Security
- ✅ Use strong passwords (8+ characters)
- ✅ Don't share your credentials
- ✅ Logout after each session
- ✅ Keep email access secure

#### Data Management
- 📊 Review history regularly
- 🗑️ Note: History cannot be deleted (for record-keeping)
- 📈 Use trends to identify patterns
- 📝 Keep external notes if needed

### System Performance

#### Faster Training
- Close unnecessary applications
- Ensure stable power supply
- Use wired internet (if applicable)
- Don't interrupt training process

#### Better Predictions
- Use high-quality images
- Ensure proper crop visibility
- Avoid extreme lighting conditions
- Capture multiple samples

---

## Troubleshooting

### Common Issues & Solutions

#### Registration Problems

**Issue**: "Email already registered"
- **Solution**: Use a different email or login with existing account

**Issue**: "Passwords do not match"
- **Solution**: Ensure both password fields are identical

**Issue**: Model training fails
- **Solution**: 
  - Check internet connection
  - Verify dataset is present
  - Ensure sufficient disk space
  - Restart application and try again

#### Login Problems

**Issue**: "Invalid email or password"
- **Solution**: 
  - Verify email spelling
  - Check password (case-sensitive)
  - Ensure you completed registration
  - Try password reset (if available)

**Issue**: Cannot access dashboard
- **Solution**: 
  - Clear browser cache
  - Try different browser
  - Restart application
  - Check browser console for errors

#### Prediction Errors

**Issue**: "Model not found"
- **Solution**: 
  - Complete registration process
  - Wait for model training
  - Check `app/models/` folder
  - Re-register if necessary

**Issue**: "Prediction failed"
- **Solution**: 
  - Verify image format (JPG, PNG)
  - Check image file size
  - Try different image
  - Ensure model is trained

**Issue**: Low confidence scores
- **Solution**: 
  - Use better quality images
  - Ensure proper lighting
  - Capture affected area clearly
  - Try multiple images

#### Application Issues

**Issue**: App won't start
- **Solution**: 
  ```bash
  # Reinstall dependencies
  pip install --upgrade streamlit tensorflow
  
  # Check Python version
  python --version  # Should be 3.8+
  
  # Try running directly
  cd d:\Main_Project\app
  streamlit run main_app.py
  ```

**Issue**: Slow performance
- **Solution**: 
  - Close other applications
  - Restart the application
  - Check system resources
  - Clear browser cache

**Issue**: Database errors
- **Solution**: 
  - Backup `backend/database.db`
  - Delete database file
  - Restart application (auto-recreates)
  - Re-register if needed

### Getting Help

#### Self-Help Resources
1. Check this User Guide
2. Review README.md
3. Read QUICK_START.md
4. Check About section in app

#### Technical Support
- Verify all prerequisites are met
- Note exact error messages
- Check system logs
- Document steps to reproduce issue

#### System Information
When reporting issues, provide:
- Operating system version
- Python version
- Error messages
- Steps taken before error
- Screenshots (if applicable)

---

## Appendix

### Keyboard Shortcuts
- **Ctrl + R**: Refresh page
- **Ctrl + Shift + R**: Hard refresh (clear cache)
- **F11**: Fullscreen mode
- **Ctrl + +/-**: Zoom in/out

### Browser Compatibility
| Browser | Status | Notes |
|---------|--------|-------|
| Chrome | ✅ Recommended | Best performance |
| Firefox | ✅ Supported | Good performance |
| Edge | ✅ Supported | Good performance |
| Safari | ✅ Supported | macOS only |
| Opera | ⚠️ Limited | May have issues |

### File Locations
- **Application**: `d:\Main_Project\app\main_app.py`
- **Database**: `d:\Main_Project\backend\database.db`
- **Models**: `d:\Main_Project\app\models\`
- **Dataset**: `d:\Main_Project\PlantVillage\`

### Supported Crops
The system supports all crops in the PlantVillage dataset, including:
- Apple
- Blueberry
- Cherry
- Corn
- Grape
- Orange
- Peach
- Pepper
- Potato
- Raspberry
- Soybean
- Squash
- Strawberry
- Tomato

---

**© 2024 Crop Disease Detection System**  
*Empowering Farmers with AI Technology* 🌾

For additional support, refer to the About section in the application.
