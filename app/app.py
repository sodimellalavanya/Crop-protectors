import streamlit as st
import sqlite3
import os
import sys
from PIL import Image
import numpy as np
import tensorflow as tf

# --------------------------------------------
# Ensure backend path is included
# --------------------------------------------
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.train_student import train_student_for_crop as train_student
from backend.disease_info import get_disease_info
from backend.translations import get_text, get_available_languages

# --------------------------------------------
# Paths
# --------------------------------------------
DB_PATH = "database.db"
DATASET_PATH = "../PlantVillage"
TEACHER_PATH = "../models/efficientnetb0_plantvillage_teacher.h5"

# --------------------------------------------
# Initialize SQLite DB
# --------------------------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS farmers (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT,
                        mobile TEXT,
                        email TEXT UNIQUE,
                        crop TEXT)""")
    conn.commit()
    conn.close()

def register_farmer(name, mobile, email, crop):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO farmers (name, mobile, email, crop) VALUES (?, ?, ?, ?)",
                   (name, mobile, email, crop))
    conn.commit()
    conn.close()

# --------------------------------------------
# Detect crops dynamically from dataset
# --------------------------------------------
def get_crops(dataset_path):
    train_dir = os.path.join(dataset_path, "train")
    crops = set()
    for folder in os.listdir(train_dir):
        if "___" in folder:
            crop, _ = folder.split("___")
            crops.add(crop)
    return list(crops)

# --------------------------------------------
# Load and use TFLite model
# --------------------------------------------
def load_tflite_model(model_path):
    interpreter = tf.lite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    return interpreter

def predict_image(image, interpreter, crop_classes):
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    img = image.resize((150, 150))  # Student input size
    img_array = np.expand_dims(np.array(img) / 255.0, axis=0).astype(np.float32)
    interpreter.set_tensor(input_details[0]['index'], img_array)
    interpreter.invoke()
    preds = interpreter.get_tensor(output_details[0]['index'])[0]
    class_idx = int(np.argmax(preds))
    confidence = float(np.max(preds))
    return crop_classes[class_idx], confidence

# --------------------------------------------
# Streamlit UI
# --------------------------------------------
st.set_page_config(page_title="🌿 Crop Disease Detector", layout="centered")

# Initialize DB
init_db()

# Maintain session state (model persistence and language)
if "model_path" not in st.session_state:
    st.session_state.model_path = None
if "selected_crop" not in st.session_state:
    st.session_state.selected_crop = None
if "language" not in st.session_state:
    st.session_state.language = "english"

# Language selector at the top
languages = get_available_languages()
language_display = {
    "english": "English",
    "hindi": "हिंदी (Hindi)",
    "telugu": "తెలుగు (Telugu)",
    "tamil": "தமிழ் (Tamil)",
    "kannada": "ಕನ್ನಡ (Kannada)"
}

selected_lang = st.selectbox(
    get_text(st.session_state.language, "select_language"),
    options=languages,
    format_func=lambda x: language_display.get(x, x),
    key="language_selector"
)

if selected_lang != st.session_state.language:
    st.session_state.language = selected_lang
    st.rerun()

st.title(get_text(st.session_state.language, "app_title"))
st.markdown("---")

crops = get_crops(DATASET_PATH)

# --------------------------------------------
# Registration form
# --------------------------------------------
with st.form("register_form"):
    st.markdown(f"### {get_text(st.session_state.language, 'registration_header')}")
    name = st.text_input(get_text(st.session_state.language, "full_name"))
    mobile = st.text_input(get_text(st.session_state.language, "mobile_number"))
    email = st.text_input(get_text(st.session_state.language, "email_id"))
    crop = st.selectbox(get_text(st.session_state.language, "select_crop"), crops)
    submitted = st.form_submit_button(get_text(st.session_state.language, "register_button"))

    if submitted:
        try:
            register_farmer(name, mobile, email, crop)
            st.success(f"{get_text(st.session_state.language, 'registered_success')} {crop}")

            # Path for student TFLite model
            model_path = os.path.join(os.path.dirname(__file__), f"{crop}_student_model.tflite")

            # Automatically get teacher classes
            all_teacher_classes = sorted(os.listdir(os.path.join(DATASET_PATH, "train")))

            # Train student model if not already saved
            if not os.path.exists(model_path):
                st.info(get_text(st.session_state.language, "training_model"))
                model_path = train_student(
                    crop_name=crop,
                    dataset_path=DATASET_PATH,
                    teacher_path=TEACHER_PATH,
                    all_teacher_classes=all_teacher_classes
                )

            st.session_state.model_path = model_path
            st.session_state.selected_crop = crop
            st.success(get_text(st.session_state.language, "model_ready"))

        except Exception as e:
            st.error(f"{get_text(st.session_state.language, 'registration_failed')} {e}")

# --------------------------------------------
# Download trained model
# --------------------------------------------
model_path = st.session_state.model_path
crop = st.session_state.selected_crop

if model_path and os.path.exists(model_path):
    with open(model_path, "rb") as f:
        st.download_button(
            label=f"{get_text(st.session_state.language, 'download_model')} {crop} {get_text(st.session_state.language, 'student_model')}",
            data=f,
            file_name=f"{crop}_student_model.tflite",
            mime="application/octet-stream"
        )

# --------------------------------------------
# Image upload / camera input
# --------------------------------------------
st.markdown("---")
st.markdown(f"### {get_text(st.session_state.language, 'upload_section')}")

uploaded_file = st.file_uploader(get_text(st.session_state.language, "upload_image"), type=["jpg", "png", "jpeg"])
camera_file = st.camera_input(get_text(st.session_state.language, "capture_camera"))

image = None
if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
elif camera_file:
    image = Image.open(camera_file).convert("RGB")

if image:
    st.image(image, caption=get_text(st.session_state.language, "selected_image"), use_column_width=True)

    if model_path and os.path.exists(model_path):
        crop_classes = sorted([
            cls.split("___")[1] for cls in os.listdir(os.path.join(DATASET_PATH, "train"))
            if cls.lower().startswith(crop.lower() + "___")
        ])
        interpreter = load_tflite_model(model_path)
        disease, confidence = predict_image(image, interpreter, crop_classes)
        
        # Display prediction
        st.success(f"{get_text(st.session_state.language, 'prediction')} **{disease}** ({get_text(st.session_state.language, 'confidence')} {confidence:.2f})")
        
        # Get and display disease information
        disease_info = get_disease_info(disease)
        
        st.markdown("---")
        st.markdown("### 📋 Disease Information / रोग की जानकारी / వ్యాధి సమాచారం / நோய் தகவல் / ರೋಗ ಮಾಹಿತಿ")
        
        # Disease Type
        st.markdown(f"**{get_text(st.session_state.language, 'disease_type')}** {disease_info['type']}")
        
        # Cause
        st.markdown(f"**{get_text(st.session_state.language, 'cause')}**")
        st.write(disease_info['cause'])
        
        # Symptoms
        st.markdown(f"**{get_text(st.session_state.language, 'symptoms')}**")
        st.write(disease_info['symptoms'])
        
        # Treatment
        st.markdown(f"**{get_text(st.session_state.language, 'treatment')}**")
        for i, treatment in enumerate(disease_info['treatment'], 1):
            st.write(f"{i}. {treatment}")
        
        # Prevention
        st.markdown(f"**{get_text(st.session_state.language, 'prevention')}**")
        for i, prevention in enumerate(disease_info['prevention'], 1):
            st.write(f"{i}. {prevention}")
    else:
        st.warning(get_text(st.session_state.language, "no_model_warning"))