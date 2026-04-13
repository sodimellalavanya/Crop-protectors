import streamlit as st
import os
import sys
from PIL import Image
import numpy as np
import tensorflow as tf
from datetime import datetime
import hashlib

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.database import (
    init_db, add_farmer, verify_farmer, get_farmer_by_email,
    update_farmer, mark_model_trained, add_prediction, get_prediction_history
)
from backend.train_student import train_student_for_crop as train_student
from backend.image_validator import validate_image_for_prediction, ImageValidator
from backend.translations import get_text, get_available_languages
from backend.disease_info import get_disease_info
from backend.gradcam import create_gradcam_for_tflite, save_explanation_as_base64, get_explanation_html

# --------------------------------------------
# Configuration
# --------------------------------------------
DATASET_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "PlantVillage")
TEACHER_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "efficientnetb0_plantvillage_teacher.h5")
MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")

# Prediction thresholds
MIN_CONFIDENCE_THRESHOLD = 0.60  # Minimum confidence to accept prediction
VALIDATION_CONFIDENCE_THRESHOLD = 0.50  # Minimum confidence for image validation

# Note: If you're getting too many images with backgrounds passing validation,
# you can create a stricter validator in the prediction function.
# See backend/image_validator.py for adjustable parameters:
# - max_background_ratio: Lower this (e.g., 0.30) to be stricter about backgrounds
# - min_focus_score: Increase this (e.g., 150.0) to require sharper images
# - center_focus_ratio threshold: Currently 0.8, increase to 0.9 for stricter centering

# Ensure models directory exists
os.makedirs(MODELS_DIR, exist_ok=True)

# --------------------------------------------
# Helper Functions
# --------------------------------------------
def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def show_language_selector():
    """Display language selector in sidebar"""
    languages = get_available_languages()
    language_names = {
        'english': 'English',
        'hindi': 'हिन्दी',
        'telugu': 'తెలుగు',
        'tamil': 'தமிழ்',
        'kannada': 'ಕನ್ನಡ'
    }
    
    current_lang = st.session_state.language
    lang_options = [language_names.get(lang, lang) for lang in languages]
    lang_values = languages
    
    current_index = lang_values.index(current_lang) if current_lang in lang_values else 0
    
    selected_lang = st.selectbox(
        get_text(current_lang, "select_language"),
        options=lang_options,
        index=current_index,
        key="language_selector"
    )
    
    # Update session state if language changed
    selected_lang_code = lang_values[lang_options.index(selected_lang)]
    if selected_lang_code != current_lang:
        st.session_state.language = selected_lang_code
        st.rerun()

def get_crops(dataset_path):
    """Detect crops dynamically from dataset"""
    train_dir = os.path.join(dataset_path, "train")
    crops = set()
    if os.path.exists(train_dir):
        for folder in os.listdir(train_dir):
            if "___" in folder:
                crop, _ = folder.split("___", 1)
                crops.add(crop)
    return sorted(list(crops))

def load_tflite_model(model_path):
    """Load TFLite model"""
    interpreter = tf.lite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    return interpreter

def predict_image(image, interpreter, crop_classes):
    """Predict disease from image with uncertainty estimation"""
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    img = image.resize((150, 150))
    img_array = np.expand_dims(np.array(img) / 255.0, axis=0).astype(np.float32)
    interpreter.set_tensor(input_details[0]['index'], img_array)
    interpreter.invoke()
    preds = interpreter.get_tensor(output_details[0]['index'])[0]
    
    # Get top prediction
    class_idx = int(np.argmax(preds))
    confidence = float(np.max(preds))
    
    # Calculate prediction entropy (uncertainty measure)
    # Higher entropy = more uncertain prediction
    epsilon = 1e-10  # Avoid log(0)
    entropy = -np.sum(preds * np.log(preds + epsilon))
    max_entropy = np.log(len(preds))  # Maximum possible entropy
    normalized_entropy = entropy / max_entropy  # 0 (certain) to 1 (uncertain)
    
    # Get top 3 predictions for analysis
    top_3_indices = np.argsort(preds)[-3:][::-1]
    top_3_predictions = [(crop_classes[i], float(preds[i])) for i in top_3_indices]
    
    return {
        'disease': crop_classes[class_idx],
        'confidence': confidence,
        'entropy': normalized_entropy,
        'top_3': top_3_predictions,
        'all_probs': preds
    }

def get_crop_classes(dataset_path, crop):
    """Get disease classes for a specific crop"""
    train_dir = os.path.join(dataset_path, "train")
    crop_classes = []
    if os.path.exists(train_dir):
        # Get full folder names first, then extract disease names
        # This ensures we match the exact order used during training
        full_folders = [f for f in os.listdir(train_dir) if f.startswith(crop + "___")]
        full_folders = sorted(full_folders)  # Sort full names first
        for folder in full_folders:
            disease = folder.split("___", 1)[1]
            crop_classes.append(disease)
    return crop_classes  # Already sorted via full_folders

# --------------------------------------------
# Page Configuration
# --------------------------------------------
st.set_page_config(
    page_title="🌿 Crop Disease Detection System",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
init_db()

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "farmer_data" not in st.session_state:
    st.session_state.farmer_data = None
if "page" not in st.session_state:
    st.session_state.page = "login"
if "language" not in st.session_state:
    st.session_state.language = "english"

# --------------------------------------------
# Custom CSS
# --------------------------------------------
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #558B2F;
        text-align: center;
        margin-bottom: 2rem;
    }
    .card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 25px;
        border-radius: 15px;
        margin: 10px 0;
        box-shadow: 0 8px 16px rgba(0,0,0,0.2);
        color: white;
        transition: transform 0.3s ease;
    }
    .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 24px rgba(0,0,0,0.3);
    }
    .card h3 {
        color: white;
        font-size: 1.3rem;
        margin-top: 0;
        margin-bottom: 15px;
        font-weight: 600;
    }
    .card p {
        color: rgba(255, 255, 255, 0.95);
        font-size: 1rem;
        margin: 10px 0;
        line-height: 1.6;
    }
    .card strong {
        color: #FFD700;
        font-weight: 600;
    }
    .success-box {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #00C853;
        color: white;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .success-box h3 {
        color: white;
        margin-top: 0;
        font-weight: 600;
    }
    .success-box p {
        color: rgba(255, 255, 255, 0.95);
        margin: 8px 0;
    }
    .info-box {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #FF1744;
        color: white;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .info-box h3 {
        color: white;
        margin-top: 0;
        font-weight: 600;
    }
    .info-box p {
        color: rgba(255, 255, 255, 0.95);
        margin: 8px 0;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        border-radius: 10px;
        padding: 12px;
        border: none;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        box-shadow: 0 6px 16px rgba(102, 126, 234, 0.6);
        transform: translateY(-2px);
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------
# Navigation Functions
# --------------------------------------------
def show_login_page():
    """Display login page"""
    # Language selector in sidebar
    with st.sidebar:
        st.markdown("### 🌐 Language / भाषा")
        show_language_selector()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    lang = st.session_state.language
    
    with col2:
        st.markdown(f'<div class="main-header">{get_text(lang, "app_title")}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sub-header">{get_text(lang, "subtitle")}</div>', unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs([get_text(lang, "login_header"), get_text(lang, "signup_header")])
        
        # Login Tab
        with tab1:
            st.markdown(f"### {get_text(lang, 'welcome_back')}")
            with st.form("login_form"):
                email = st.text_input(get_text(lang, "email"), placeholder="Enter your email")
                password = st.text_input(get_text(lang, "password"), type="password", placeholder="Enter your password")
                login_btn = st.form_submit_button(get_text(lang, "login_button"))
                
                if login_btn:
                    if email and password:
                        hashed_pw = hash_password(password)
                        farmer = verify_farmer(email, hashed_pw)
                        
                        if farmer:
                            st.session_state.logged_in = True
                            st.session_state.farmer_data = {
                                "id": farmer[0],
                                "name": farmer[1],
                                "phone": farmer[2],
                                "email": farmer[3],
                                "crop": farmer[4],
                                "model_trained": farmer[6]
                            }
                            st.session_state.page = "dashboard"
                            st.rerun()
                        else:
                            st.error(get_text(lang, "invalid_credentials"))
                    else:
                        st.warning(get_text(lang, "fill_all_fields"))
        
        # Signup Tab
        with tab2:
            st.markdown(f"### {get_text(lang, 'create_account')}")
            with st.form("signup_form"):
                name = st.text_input(get_text(lang, "full_name"), placeholder="Enter your full name")
                phone = st.text_input(get_text(lang, "mobile_number"), placeholder="Enter your mobile number")
                email = st.text_input(get_text(lang, "email_id"), placeholder="Enter your email")
                password = st.text_input(get_text(lang, "password"), type="password", placeholder="Create a password")
                confirm_password = st.text_input(get_text(lang, "confirm_password"), type="password", placeholder="Confirm your password")
                
                crops = get_crops(DATASET_PATH)
                if crops:
                    crop = st.selectbox(get_text(lang, "select_crop"), crops)
                else:
                    st.error(get_text(lang, "no_crops_found"))
                    crop = None
                
                signup_btn = st.form_submit_button(get_text(lang, "register_button"))
                
                if signup_btn:
                    if name and phone and email and password and confirm_password and crop:
                        if password != confirm_password:
                            st.error(get_text(lang, "passwords_no_match"))
                        elif len(password) < 6:
                            st.error(get_text(lang, "password_too_short"))
                        else:
                            hashed_pw = hash_password(password)
                            farmer_id = add_farmer(name, phone, email, crop, hashed_pw)
                            
                            if farmer_id:
                                st.success(f"{get_text(lang, 'registration_successful')} {name}!")
                                
                                # Train student model
                                model_path = os.path.join(MODELS_DIR, f"{crop}_student_model.tflite")
                                
                                if not os.path.exists(model_path):
                                    with st.spinner(get_text(lang, "model_trained_success")):
                                        try:
                                            all_teacher_classes = sorted(os.listdir(os.path.join(DATASET_PATH, "train")))
                                            model_path = train_student(
                                                crop_name=crop,
                                                dataset_path=DATASET_PATH,
                                                teacher_path=TEACHER_PATH,
                                                all_teacher_classes=all_teacher_classes,
                                                output_dir=MODELS_DIR
                                            )
                                            mark_model_trained(farmer_id)
                                            st.success(get_text(lang, "model_trained_success"))
                                            st.info(get_text(lang, "please_login"))
                                        except Exception as e:
                                            st.error(f"{get_text(lang, 'registration_failed')}: {e}")
                                else:
                                    mark_model_trained(farmer_id)
                                    st.success(get_text(lang, "model_already_exists"))
                                    st.info(get_text(lang, "please_login"))
                            else:
                                st.error(get_text(lang, "email_already_registered"))
                    else:
                        st.warning(get_text(lang, "fill_all_fields"))

def show_dashboard():
    """Display farmer dashboard"""
    if not st.session_state.logged_in:
        st.session_state.page = "login"
        st.rerun()
    
    farmer = st.session_state.farmer_data
    lang = st.session_state.language
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### {get_text(lang, 'welcome')}, {farmer['name']}!")
        st.markdown(f"**📧 Email:** {farmer['email']}")
        st.markdown(f"**🌾 Crop:** {farmer['crop']}")
        st.markdown("---")
        
        # Language selector
        st.markdown(f"### 🌐 {get_text(lang, 'language')}")
        show_language_selector()
        st.markdown("---")
        
        menu = st.radio(
            get_text(lang, "navigation"),
            [
                get_text(lang, "dashboard_nav"), 
                get_text(lang, "predict_nav"), 
                get_text(lang, "history_nav"), 
                get_text(lang, "profile_nav"), 
                get_text(lang, "about_nav")
            ],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        if st.button(get_text(lang, "logout_button")):
            st.session_state.logged_in = False
            st.session_state.farmer_data = None
            st.session_state.page = "login"
            st.rerun()
    
    # Main content
    if menu == get_text(lang, "dashboard_nav"):
        show_dashboard_home(farmer)
    elif menu == get_text(lang, "predict_nav"):
        show_prediction_page(farmer)
    elif menu == get_text(lang, "history_nav"):
        show_history_page(farmer)
    elif menu == get_text(lang, "profile_nav"):
        show_profile_page(farmer)
    elif menu == get_text(lang, "about_nav"):
        show_about_page()

def show_dashboard_home(farmer):
    """Display dashboard home"""
    lang = st.session_state.language
    st.markdown(f'<div class="main-header">{get_text(lang, "dashboard_title")}</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="card">
            <h3>{get_text(lang, "profile")}</h3>
            <p><strong>Name:</strong> {farmer['name']}</p>
            <p><strong>Phone:</strong> {farmer['phone']}</p>
            <p><strong>Crop:</strong> {farmer['crop']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        history = get_prediction_history(farmer['id'])
        model_status = get_text(lang, "trained") if farmer['model_trained'] else get_text(lang, "pending")
        st.markdown(f"""
        <div class="card">
            <h3>{get_text(lang, "statistics")}</h3>
            <p><strong>{get_text(lang, "total_predictions")}:</strong> {len(history)}</p>
            <p><strong>{get_text(lang, "model_status")}:</strong> {model_status}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="card">
            <h3>{get_text(lang, "quick_actions")}</h3>
            <p>• {get_text(lang, "predict_nav").replace("🔮 ", "")}</p>
            <p>• {get_text(lang, "history_nav").replace("📜 ", "")}</p>
            <p>• {get_text(lang, "profile_nav").replace("👤 ", "")}</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Recent predictions
    st.markdown(f"### {get_text(lang, 'recent_predictions')}")
    history = get_prediction_history(farmer['id'])
    
    if history:
        for i, (crop, prediction, confidence, timestamp) in enumerate(history[:5]):
            col1, col2, col3, col4 = st.columns([2, 3, 2, 2])
            with col1:
                st.write(f"**{crop}**")
            with col2:
                st.write(prediction)
            with col3:
                st.write(f"{confidence:.2%}")
            with col4:
                st.write(timestamp)
    else:
        st.info(get_text(lang, "no_predictions"))

def show_prediction_page(farmer):
    """Display prediction page"""
    lang = st.session_state.language
    st.markdown(f'<div class="main-header">{get_text(lang, "prediction_header")}</div>', unsafe_allow_html=True)
    
    # Check if model is trained
    model_path = os.path.join(MODELS_DIR, f"{farmer['crop']}_student_model.tflite")
    
    if not os.path.exists(model_path):
        st.error(get_text(lang, "model_not_found"))
        return
    
    st.markdown("### 📸 Upload or Capture Crop Image")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader(get_text(lang, "upload_image"), type=["jpg", "jpeg", "png"], key="upload")
    
    with col2:
        camera_file = st.camera_input(get_text(lang, "capture_image"), key="camera")
    
    image = None
    if uploaded_file:
        image = Image.open(uploaded_file).convert("RGB")
    elif camera_file:
        image = Image.open(camera_file).convert("RGB")
    
    if image:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.image(image, caption=get_text(lang, "selected_image"), use_container_width=True)
        
        with col2:
            if st.button(get_text(lang, "analyze_image"), use_container_width=True):
                with st.spinner(get_text(lang, "analyzing")):
                    try:
                        # Step 1: Validate if image is a plant leaf
                        st.info(get_text(lang, "validating_image"))
                        
                        # Use stricter validator for better background detection
                        strict_validator = ImageValidator(
                            min_green_ratio=0.15,
                            max_skin_ratio=0.30,
                            min_edge_density=0.05,
                            max_edge_density=0.50,
                            min_focus_score=100.0,
                            max_background_ratio=0.35  # Stricter: max 35% background
                        )
                        is_valid, val_confidence, val_reason, debug_info = strict_validator.validate(image)
                        
                        # Apply minimum confidence threshold
                        if val_confidence < VALIDATION_CONFIDENCE_THRESHOLD:
                            is_valid = False
                            val_reason = f"Validation confidence too low ({val_confidence:.1%}). " + val_reason
                        
                        if not is_valid:
                            st.error(get_text(lang, "image_validation_failed"))
                            st.warning(val_reason)
                            st.markdown(f"""<div class="info-box">
                                <h3>{get_text(lang, "invalid_image_detected")}</h3>
                                <p>{get_text(lang, "image_not_plant_leaf")}</p>
                                <ul>
                                    <li>{get_text(lang, "ensure_plant_leaf")}</li>
                                    <li>{get_text(lang, "ensure_clear_image")}</li>
                                    <li>{get_text(lang, "ensure_leaf_frame")}</li>
                                    <li>{get_text(lang, "ensure_no_objects")}</li>
                                </ul>
                            </div>""", unsafe_allow_html=True)
                            
                            # Show debug info in expander
                            with st.expander(get_text(lang, "technical_details")):
                                st.write(f"**{get_text(lang, 'validation_metrics')}:**")
                                st.write(f"- {get_text(lang, 'green_content')}: {debug_info['green_ratio']:.1%}")
                                st.write(f"- {get_text(lang, 'skin_tone_content')}: {debug_info['skin_ratio']:.1%}")
                                st.write(f"- {get_text(lang, 'edge_density')}: {debug_info['edge_density']:.3f}")
                                st.write(f"- {get_text(lang, 'color_variance')}: {debug_info['color_variance']:.1f}")
                                st.write(f"- {get_text(lang, 'focus_score')}: {debug_info['focus_score']:.1f}")
                                st.write(f"- {get_text(lang, 'background_clutter')}: {debug_info['background_ratio']:.1%}")
                                st.write(f"- {get_text(lang, 'center_focus_ratio')}: {debug_info['center_focus_ratio']:.1%}")
                                st.write(f"- {get_text(lang, 'checks_passed')}: {debug_info['checks_passed']}/{debug_info['total_checks']}")
                                st.write(f"- {get_text(lang, 'overall_confidence')}: {val_confidence:.1%}")
                            return
                        
                        st.success(f"{get_text(lang, 'image_validated')} (confidence: {val_confidence:.1%})")
                        
                        # Step 2: Get crop classes
                        st.info(get_text(lang, "loading_database"))
                        crop_classes = get_crop_classes(DATASET_PATH, farmer['crop'])
                        
                        if not crop_classes:
                            st.error(get_text(lang, "no_disease_classes"))
                            return
                        
                        # Step 3: Load model and predict
                        st.info(get_text(lang, "running_prediction"))
                        interpreter = load_tflite_model(model_path)
                        result = predict_image(image, interpreter, crop_classes)
                        
                        disease = result['disease']
                        confidence = result['confidence']
                        entropy = result['entropy']
                        top_3 = result['top_3']
                        
                        # Check confidence threshold
                        if confidence < MIN_CONFIDENCE_THRESHOLD:
                            st.warning(get_text(lang, "low_confidence"))
                            st.markdown(f"""
                            <div class="info-box">
                                <h3>{get_text(lang, "uncertain_prediction")}</h3>
                                <p><strong>{get_text(lang, "top_prediction")}:</strong> {disease}</p>
                                <p><strong>{get_text(lang, "confidence_score")}:</strong> {confidence:.2%} (Below {MIN_CONFIDENCE_THRESHOLD:.0%} threshold)</p>
                                <p><strong>{get_text(lang, "uncertainty_score")}:</strong> {entropy:.2%}</p>
                                <p>The model is not confident about this prediction. This could mean:</p>
                                <ul>
                                    <li>• The image quality is poor</li>
                                    <li>• The disease is not in the training dataset</li>
                                    <li>• The leaf condition is ambiguous</li>
                                    <li>• The image shows multiple diseases</li>
                                </ul>
                                <p><strong>{get_text(lang, "recommendation")}:</strong> Please consult with an agricultural expert for accurate diagnosis.</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Show top 3 predictions
                            with st.expander(get_text(lang, "top_3_predictions")):
                                for i, (pred_disease, pred_conf) in enumerate(top_3, 1):
                                    st.write(f"{i}. **{pred_disease}** - {pred_conf:.2%}")
                            
                            # Don't save low confidence predictions
                            st.info("ℹ️ Low confidence predictions are not saved to history.")
                            return
                        
                        # High confidence prediction - save and display
                        add_prediction(farmer['id'], farmer['crop'], disease, confidence)
                        
                        # Display result
                        st.markdown(f"### {get_text(lang, 'prediction_result')}")
                        
                        if "healthy" in disease.lower():
                            st.markdown(f"""
                            <div class="success-box">
                                <h3>✅ {disease}</h3>
                                <p><strong>{get_text(lang, "confidence_score")}:</strong> {confidence:.2%}</p>
                                <p><strong>Certainty:</strong> {(1-entropy)*100:.1f}%</p>
                                <p>Your crop appears to be healthy! Keep up the good work.</p>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div class="info-box">
                                <h3>⚠️ {disease}</h3>
                                <p><strong>{get_text(lang, "confidence_score")}:</strong> {confidence:.2%}</p>
                                <p><strong>Certainty:</strong> {(1-entropy)*100:.1f}%</p>
                                <p>Disease detected. Please consult with an agricultural expert for treatment options.</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        # Show top 3 predictions for transparency
                        with st.expander(get_text(lang, "alternative_predictions")):
                            st.write(f"**{get_text(lang, 'top_3_predictions')}:**")
                            for i, (pred_disease, pred_conf) in enumerate(top_3, 1):
                                st.write(f"{i}. **{pred_disease}** - {pred_conf:.2%}")
                        
                        # Disease Information Section
                        st.markdown("---")
                        st.markdown("### 📋 Disease Information")
                        
                        disease_info = get_disease_info(disease)
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown(f"**{get_text(lang, 'disease_type')}:** {disease_info['type']}")
                            st.markdown(f"**{get_text(lang, 'cause')}:** {disease_info['cause']}")
                        
                        with col2:
                            st.markdown(f"**{get_text(lang, 'symptoms')}:** {disease_info['symptoms']}")
                        
                        # Treatment Recommendations
                        st.markdown("---")
                        st.markdown("### 💊 Treatment Recommendations")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown(f"#### {get_text(lang, 'organic_treatment')}")
                            organic_treatments = [t for t in disease_info['treatment'] if any(word in t.lower() for word in ['organic', 'neem', 'natural', 'biological', 'beneficial'])]
                            if organic_treatments:
                                for treatment in organic_treatments:
                                    st.write(f"• {treatment}")
                            else:
                                st.write("• Use organic fungicides like neem oil")
                                st.write("• Apply compost tea for soil health")
                                st.write("• Use beneficial insects for pest control")
                        
                        with col2:
                            st.markdown(f"#### {get_text(lang, 'chemical_treatment')}")
                            chemical_treatments = [t for t in disease_info['treatment'] if any(word in t.lower() for word in ['fungicide', 'bactericide', 'insecticide', 'copper', 'sulfur', 'captan', 'mancozeb'])]
                            if chemical_treatments:
                                for treatment in chemical_treatments:
                                    st.write(f"• {treatment}")
                            else:
                                st.write("• Apply appropriate fungicides")
                                st.write("• Use systemic treatments if needed")
                                st.write("• Follow manufacturer instructions")
                        
                        # Prevention Measures
                        st.markdown("---")
                        st.markdown(f"### 🛡️ {get_text(lang, 'prevention')}")
                        for prevention in disease_info['prevention']:
                            st.write(f"• {prevention}")
                        
                        # Visual Explanation (Grad-CAM)
                        st.markdown("---")
                        st.markdown(f"### {get_text(lang, 'visual_explanation')}")
                        
                        try:
                            # Generate Grad-CAM explanation
                            explanation = create_gradcam_for_tflite(model_path, image, class_idx=None)
                            explanation_b64 = save_explanation_as_base64(explanation)
                            explanation_html = get_explanation_html(explanation_b64, lang)
                            st.markdown(explanation_html, unsafe_allow_html=True)
                        except Exception as e:
                            st.warning(f"Visual explanation could not be generated: {e}")
                            st.info("This feature requires additional model information that may not be available for TFLite models.")
                        
                        st.success(get_text(lang, "prediction_saved"))
                        
                    except Exception as e:
                        st.error(f"{get_text(lang, 'prediction_failed')}: {e}")
                        import traceback
                        with st.expander("🔧 Error Details"):
                            st.code(traceback.format_exc())

def show_history_page(farmer):
    """Display prediction history"""
    lang = st.session_state.language
    st.markdown(f'<div class="main-header">{get_text(lang, "history_header")}</div>', unsafe_allow_html=True)
    
    history = get_prediction_history(farmer['id'])
    
    if history:
        st.markdown(f"### {get_text(lang, 'total_predictions_count')}: {len(history)}")
        
        # Create a table
        st.markdown("---")
        
        col1, col2, col3, col4 = st.columns([1, 2, 2, 2])
        with col1:
            st.markdown(f"**{get_text(lang, 'prediction_number')}**")
        with col2:
            st.markdown(f"**{get_text(lang, 'crop')}**")
        with col3:
            st.markdown(f"**{get_text(lang, 'prediction')}**")
        with col4:
            st.markdown(f"**{get_text(lang, 'confidence')}**")
        
        st.markdown("---")
        
        for i, (crop, prediction, confidence, timestamp) in enumerate(history, 1):
            col1, col2, col3, col4 = st.columns([1, 2, 2, 2])
            with col1:
                st.write(i)
            with col2:
                st.write(crop)
            with col3:
                if "healthy" in prediction.lower():
                    st.write(f"✅ {prediction}")
                else:
                    st.write(f"⚠️ {prediction}")
            with col4:
                st.write(f"{confidence:.2%}")
            
            with st.expander(f"{get_text(lang, 'details')} - {timestamp}"):
                st.write(f"**{get_text(lang, 'timestamp')}:** {timestamp}")
                st.write(f"**{get_text(lang, 'crop')}:** {crop}")
                st.write(f"**{get_text(lang, 'prediction')}:** {prediction}")
                st.write(f"**{get_text(lang, 'confidence_score_full')}:** {confidence:.4f}")
    else:
        st.info(get_text(lang, "no_history"))

def show_profile_page(farmer):
    """Display profile update page"""
    lang = st.session_state.language
    st.markdown(f'<div class="main-header">{get_text(lang, "profile_header")}</div>', unsafe_allow_html=True)
    
    st.markdown(f"### {get_text(lang, 'edit_information')}")
    
    with st.form("update_profile_form"):
        new_name = st.text_input(get_text(lang, "full_name"), value=farmer['name'])
        new_phone = st.text_input(get_text(lang, "mobile_number"), value=farmer['phone'])
        
        crops = get_crops(DATASET_PATH)
        current_crop_index = crops.index(farmer['crop']) if farmer['crop'] in crops else 0
        new_crop = st.selectbox(get_text(lang, "select_crop"), crops, index=current_crop_index)
        
        st.markdown("---")
        st.info(get_text(lang, "email_cannot_change"))
        
        update_btn = st.form_submit_button(get_text(lang, "update_profile"))
        
        if update_btn:
            if new_name and new_phone and new_crop:
                try:
                    update_farmer(farmer['email'], new_name, new_phone, new_crop)
                    
                    # Update session state
                    st.session_state.farmer_data['name'] = new_name
                    st.session_state.farmer_data['phone'] = new_phone
                    st.session_state.farmer_data['crop'] = new_crop
                    
                    st.success(get_text(lang, "profile_updated"))
                    
                    # Check if new crop needs model training
                    model_path = os.path.join(MODELS_DIR, f"{new_crop}_student_model.tflite")
                    if not os.path.exists(model_path):
                        st.warning(get_text(lang, "new_crop_warning"))
                    
                    st.rerun()
                except Exception as e:
                    st.error(f"{get_text(lang, 'update_failed')}: {e}")
            else:
                st.warning(get_text(lang, "fill_all_fields"))

def show_about_page():
    """Display about page"""
    lang = st.session_state.language
    st.markdown(f'<div class="main-header">{get_text(lang, "about_header")}</div>', unsafe_allow_html=True)
    
    st.markdown(f"""
    ### {get_text(lang, "about_system")}
    
    {get_text(lang, "system_description")}
    
    #### {get_text(lang, "key_features")}:
    
    - **{get_text(lang, "secure_auth")}**: Safe and secure farmer registration and login system
    - **{get_text(lang, "ai_detection")}**: Uses deep learning models trained on thousands of crop images
    - **{get_text(lang, "prediction_history")}**: Track all your previous predictions and results
    - **{get_text(lang, "profile_management")}**: Easy profile updates and crop selection
    - **{get_text(lang, "mobile_friendly")}**: Works on desktop, tablet, and mobile devices
    
    #### {get_text(lang, "how_it_works")}:
    
    1. **Registration**: Sign up with your details and select your crop
    2. **Model Training**: A personalized AI model is trained for your specific crop
    3. **Prediction**: Upload or capture images of your crops
    4. **Analysis**: The AI analyzes the image and detects diseases
    5. **Results**: Get instant results with confidence scores
    6. **History**: All predictions are saved for future reference
    
    #### {get_text(lang, "supported_crops")}:
    
    Our system supports multiple crops including:
    - Tomato
    - Potato
    - Pepper
    - And many more!
    
    #### {get_text(lang, "technology_stack")}:
    
    - **Frontend**: Streamlit
    - **Backend**: Python, TensorFlow
    - **Database**: SQLite
    - **AI Models**: EfficientNet-based teacher-student architecture
    
    #### {get_text(lang, "support")}:
    
    For any questions or issues, please contact our support team.
    
    ---
    
    <div style="text-align: center; color: #666;">
        <p>{get_text(lang, "copyright")}</p>
    </div>
    """, unsafe_allow_html=True)

# --------------------------------------------
# Main Application
# --------------------------------------------
def main():
    if st.session_state.page == "login":
        show_login_page()
    elif st.session_state.page == "dashboard":
        show_dashboard()

if __name__ == "__main__":
    main()