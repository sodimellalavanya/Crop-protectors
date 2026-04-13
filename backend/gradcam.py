"""
Grad-CAM implementation for explainable AI in plant disease detection.
This module provides visual explanations showing which parts of the image
influenced the model's decision.
"""

import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input
import cv2
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import io
import base64

class GradCAM:
    """
    Gradient-weighted Class Activation Mapping (Grad-CAM) implementation
    for visualizing which parts of an image influenced the model's prediction.
    """
    
    def __init__(self, model, layer_name=None):
        """
        Initialize GradCAM with a trained model.
        
        Args:
            model: Trained Keras model
            layer_name: Name of the layer to compute gradients for.
                       If None, uses the last convolutional layer.
        """
        self.model = model
        self.layer_name = layer_name
        
        # Find the target layer
        if self.layer_name is None:
            # Find the last convolutional layer
            for layer in reversed(self.model.layers):
                if len(layer.output_shape) == 4:  # Convolutional layer
                    self.layer_name = layer.name
                    break
        
        if self.layer_name is None:
            raise ValueError("No convolutional layer found in the model")
        
        # Create a model that outputs the target layer and final predictions
        self.grad_model = Model(
            inputs=[self.model.inputs],
            outputs=[self.model.get_layer(self.layer_name).output, self.model.output]
        )
    
    def compute_heatmap(self, image, class_idx=None, eps=1e-8):
        """
        Compute Grad-CAM heatmap for the given image.
        
        Args:
            image: Preprocessed image array (batch_size=1, height, width, channels)
            class_idx: Index of the class to compute gradients for.
                      If None, uses the predicted class.
            eps: Small value to avoid division by zero.
        
        Returns:
            heatmap: Normalized heatmap array
        """
        # Record operations for gradient computation
        with tf.GradientTape() as tape:
            # Get the activations and predictions
            conv_outputs, predictions = self.grad_model(image)
            
            if class_idx is None:
                class_idx = tf.argmax(predictions[0])
            
            # Get the score for the target class
            class_output = predictions[:, class_idx]
        
        # Compute gradients
        grads = tape.gradient(class_output, conv_outputs)
        
        # Global average pooling of gradients
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        
        # Weight the feature maps by the gradients
        conv_outputs = conv_outputs[0]
        heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)
        
        # Normalize the heatmap
        heatmap = tf.maximum(heatmap, 0) / tf.math.reduce_max(heatmap)
        
        return heatmap.numpy()
    
    def overlay_heatmap(self, image, heatmap, alpha=0.4):
        """
        Overlay heatmap on the original image.
        
        Args:
            image: Original image array (height, width, channels)
            heatmap: Grad-CAM heatmap
            alpha: Transparency factor for overlay
        
        Returns:
            overlayed_image: Image with heatmap overlay
        """
        # Resize heatmap to match image dimensions
        heatmap = cv2.resize(heatmap, (image.shape[1], image.shape[0]))
        
        # Convert heatmap to RGB
        heatmap = np.uint8(255 * heatmap)
        heatmap = cm.jet(heatmap)[:, :, :3]  # Remove alpha channel
        
        # Convert image to float and normalize
        image = image.astype(np.float32) / 255.0
        
        # Overlay heatmap on image
        overlayed = alpha * heatmap + (1 - alpha) * image
        
        return np.clip(overlayed, 0, 1)
    
    def generate_explanation(self, image, class_idx=None, alpha=0.4):
        """
        Generate complete Grad-CAM explanation with heatmap and overlay.
        
        Args:
            image: Original PIL Image
            class_idx: Index of the class to explain
            alpha: Transparency factor for overlay
        
        Returns:
            dict: Contains heatmap, overlay, and metadata
        """
        # Convert PIL image to array
        img_array = np.array(image)
        
        # Preprocess image for model (resize to 150x150 and normalize)
        img_resized = cv2.resize(img_array, (150, 150))
        img_preprocessed = np.expand_dims(img_resized.astype(np.float32) / 255.0, axis=0)
        
        # Compute heatmap
        heatmap = self.compute_heatmap(img_preprocessed, class_idx)
        
        # Create overlay
        overlay = self.overlay_heatmap(img_resized, heatmap, alpha)
        
        return {
            'heatmap': heatmap,
            'overlay': overlay,
            'original_image': img_resized,
            'class_idx': class_idx
        }

def create_gradcam_for_tflite(model_path, image, class_idx=None):
    """
    Create Grad-CAM explanation for TFLite model.
    Note: This is a simplified version since TFLite doesn't support gradients directly.
    We'll use a different approach for TFLite models.
    
    Args:
        model_path: Path to TFLite model
        image: PIL Image
        class_idx: Class index to explain
    
    Returns:
        dict: Explanation results
    """
    # For TFLite models, we'll use a different approach
    # This is a placeholder implementation
    # In practice, you might need to convert TFLite back to Keras or use other methods
    
    # Convert image to array
    img_array = np.array(image)
    img_resized = cv2.resize(img_array, (150, 150))
    
    # Create a simple attention map based on image features
    # This is a simplified version - in practice, you'd need the original Keras model
    gray = cv2.cvtColor(img_resized, cv2.COLOR_RGB2GRAY)
    
    # Use edge detection as a proxy for important regions
    edges = cv2.Canny(gray, 50, 150)
    
    # Create a heatmap from edges
    heatmap = cv2.GaussianBlur(edges, (21, 21), 0)
    heatmap = heatmap.astype(np.float32)
    heatmap = heatmap / np.max(heatmap)
    
    # Create overlay
    overlay = 0.4 * cm.jet(heatmap)[:, :, :3] + 0.6 * (img_resized.astype(np.float32) / 255.0)
    overlay = np.clip(overlay, 0, 1)
    
    return {
        'heatmap': heatmap,
        'overlay': overlay,
        'original_image': img_resized,
        'class_idx': class_idx,
        'method': 'edge_based_proxy'  # Indicate this is a proxy method
    }

def save_explanation_as_base64(explanation, format='png'):
    """
    Save explanation images as base64 encoded strings for web display.
    
    Args:
        explanation: Dictionary containing heatmap and overlay
        format: Image format ('png' or 'jpeg')
    
    Returns:
        dict: Base64 encoded images
    """
    results = {}
    
    # Save heatmap
    fig, ax = plt.subplots(1, 1, figsize=(6, 6))
    ax.imshow(explanation['heatmap'], cmap='jet')
    ax.axis('off')
    ax.set_title('Grad-CAM Heatmap')
    
    buffer = io.BytesIO()
    plt.savefig(buffer, format=format, bbox_inches='tight', pad_inches=0)
    buffer.seek(0)
    results['heatmap_b64'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close(fig)
    
    # Save overlay
    fig, ax = plt.subplots(1, 1, figsize=(6, 6))
    ax.imshow(explanation['overlay'])
    ax.axis('off')
    ax.set_title('Grad-CAM Overlay')
    
    buffer = io.BytesIO()
    plt.savefig(buffer, format=format, bbox_inches='tight', pad_inches=0)
    buffer.seek(0)
    results['overlay_b64'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close(fig)
    
    # Save original image
    fig, ax = plt.subplots(1, 1, figsize=(6, 6))
    ax.imshow(explanation['original_image'])
    ax.axis('off')
    ax.set_title('Original Image')
    
    buffer = io.BytesIO()
    plt.savefig(buffer, format=format, bbox_inches='tight', pad_inches=0)
    buffer.seek(0)
    results['original_b64'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close(fig)
    
    return results

def get_explanation_html(explanation_b64, language='english'):
    """
    Generate HTML for displaying Grad-CAM explanations.
    
    Args:
        explanation_b64: Dictionary containing base64 encoded images
        language: Language for the explanation text
    
    Returns:
        str: HTML content
    """
    # Translation for explanation text
    explanations = {
        'english': {
            'title': 'Visual Explanation (Grad-CAM)',
            'heatmap_desc': 'Heatmap showing which parts of the image influenced the prediction',
            'overlay_desc': 'Overlay showing important regions highlighted on the original image',
            'original_desc': 'Original image for comparison'
        },
        'hindi': {
            'title': 'दृश्य स्पष्टीकरण (Grad-CAM)',
            'heatmap_desc': 'हीटमैप दिखा रहा है कि छवि के कौन से हिस्से ने भविष्यवाणी को प्रभावित किया',
            'overlay_desc': 'ओवरले मूल छवि पर महत्वपूर्ण क्षेत्रों को उजागर करता है',
            'original_desc': 'तुलना के लिए मूल छवि'
        },
        'telugu': {
            'title': 'దృశ్య వివరణ (Grad-CAM)',
            'heatmap_desc': 'చిత్రంలో ఏ భాగాలు అంచనాను ప్రభావితం చేశాయో చూపించే హీట్‌మ్యాప్',
            'overlay_desc': 'అసలు చిత్రంపై ముఖ్యమైన ప్రాంతాలను హైలైట్ చేసే ఓవర్లే',
            'original_desc': 'పోలిక కోసం అసలు చిత్రం'
        },
        'tamil': {
            'title': 'காட்சி விளக்கம் (Grad-CAM)',
            'heatmap_desc': 'படத்தின் எந்த பகுதிகள் கணிப்பை பாதித்தன என்பதைக் காட்டும் வெப்ப வரைபடம்',
            'overlay_desc': 'அசல் படத்தில் முக்கியமான பகுதிகளை முன்னிலைப்படுத்தும் ஓவர்லே',
            'original_desc': 'ஒப்பிடுவதற்கு அசல் படம்'
        },
        'kannada': {
            'title': 'ದೃಶ್ಯ ವಿವರಣೆ (Grad-CAM)',
            'heatmap_desc': 'ಚಿತ್ರದ ಯಾವ ಭಾಗಗಳು ಮುನ್ಸೂಚನೆಯನ್ನು ಪ್ರಭಾವಿಸಿದವು ಎಂಬುದನ್ನು ತೋರಿಸುವ ಹೀಟ್‌ಮ್ಯಾಪ್',
            'overlay_desc': 'ಮೂಲ ಚಿತ್ರದಲ್ಲಿ ಮುಖ್ಯ ಪ್ರದೇಶಗಳನ್ನು ಹೈಲೈಟ್ ಮಾಡುವ ಓವರ್ಲೇ',
            'original_desc': 'ಹೋಲಿಕೆಗಾಗಿ ಮೂಲ ಚಿತ್ರ'
        }
    }
    
    text = explanations.get(language, explanations['english'])
    
    html = f"""
    <div style="margin: 20px 0; padding: 20px; border: 1px solid #ddd; border-radius: 10px; background: #f9f9f9;">
        <h3 style="color: #2E7D32; margin-bottom: 15px;">🔍 {text['title']}</h3>
        
        <div style="display: flex; flex-wrap: wrap; gap: 20px; justify-content: center;">
            <div style="text-align: center;">
                <h4 style="color: #558B2F; margin-bottom: 10px;">Heatmap</h4>
                <img src="data:image/png;base64,{explanation_b64['heatmap_b64']}" 
                     style="max-width: 200px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
                <p style="font-size: 12px; color: #666; margin-top: 5px;">{text['heatmap_desc']}</p>
            </div>
            
            <div style="text-align: center;">
                <h4 style="color: #558B2F; margin-bottom: 10px;">Overlay</h4>
                <img src="data:image/png;base64,{explanation_b64['overlay_b64']}" 
                     style="max-width: 200px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
                <p style="font-size: 12px; color: #666; margin-top: 5px;">{text['overlay_desc']}</p>
            </div>
            
            <div style="text-align: center;">
                <h4 style="color: #558B2F; margin-bottom: 10px;">Original</h4>
                <img src="data:image/png;base64,{explanation_b64['original_b64']}" 
                     style="max-width: 200px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
                <p style="font-size: 12px; color: #666; margin-top: 5px;">{text['original_desc']}</p>
            </div>
        </div>
        
        <div style="margin-top: 15px; padding: 10px; background: #e8f5e8; border-radius: 5px;">
            <p style="margin: 0; font-size: 14px; color: #2E7D32;">
                <strong>💡 How to interpret:</strong> Red/yellow areas indicate regions that most influenced the model's decision. 
                Darker colors represent higher importance in the prediction.
            </p>
        </div>
    </div>
    """
    
    return html
