"""
Image Validator Module
Detects out-of-distribution images and validates if input is a plant leaf
"""
import numpy as np
from PIL import Image
import cv2

class ImageValidator:
    """Validates if an image is likely a plant leaf"""
    
    def __init__(self, 
                 min_green_ratio=0.15,
                 max_skin_ratio=0.30,
                 min_edge_density=0.05,
                 max_edge_density=0.50,
                 min_focus_score=100.0,
                 max_background_ratio=0.40):
        """
        Initialize validator with thresholds
        
        Args:
            min_green_ratio: Minimum ratio of green pixels (plant leaves are green)
            max_skin_ratio: Maximum ratio of skin-colored pixels (reject humans)
            min_edge_density: Minimum edge density (leaves have texture)
            max_edge_density: Maximum edge density (reject very noisy images)
            min_focus_score: Minimum focus quality score (reject blurry images)
            max_background_ratio: Maximum background clutter ratio (reject busy backgrounds)
        """
        self.min_green_ratio = min_green_ratio
        self.max_skin_ratio = max_skin_ratio
        self.min_edge_density = min_edge_density
        self.max_edge_density = max_edge_density
        self.min_focus_score = min_focus_score
        self.max_background_ratio = max_background_ratio
    
    def calculate_green_ratio(self, image):
        """
        Calculate ratio of green pixels in image
        Plant leaves typically have high green content
        """
        img_array = np.array(image)
        
        # Convert to HSV for better color detection
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        
        # Define range for green color in HSV
        # Hue: 35-85 (green range), Saturation: 40-255, Value: 40-255
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])
        
        # Create mask for green pixels
        green_mask = cv2.inRange(hsv, lower_green, upper_green)
        
        # Calculate ratio
        green_pixels = np.sum(green_mask > 0)
        total_pixels = green_mask.size
        green_ratio = green_pixels / total_pixels
        
        return green_ratio
    
    def calculate_skin_ratio(self, image):
        """
        Calculate ratio of skin-colored pixels
        High skin ratio indicates human/animal images
        """
        img_array = np.array(image)
        
        # Convert to HSV
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        
        # Define range for skin color in HSV
        # Hue: 0-20 (red-orange), Saturation: 20-150, Value: 50-255
        lower_skin = np.array([0, 20, 50])
        upper_skin = np.array([20, 150, 255])
        
        # Create mask for skin pixels
        skin_mask = cv2.inRange(hsv, lower_skin, upper_skin)
        
        # Calculate ratio
        skin_pixels = np.sum(skin_mask > 0)
        total_pixels = skin_mask.size
        skin_ratio = skin_pixels / total_pixels
        
        return skin_ratio
    
    def calculate_edge_density(self, image):
        """
        Calculate edge density using Canny edge detection
        Leaves have characteristic texture patterns
        """
        img_array = np.array(image.convert('L'))  # Convert to grayscale
        
        # Apply Canny edge detection
        edges = cv2.Canny(img_array, 50, 150)
        
        # Calculate edge density
        edge_pixels = np.sum(edges > 0)
        total_pixels = edges.size
        edge_density = edge_pixels / total_pixels
        
        return edge_density
    
    def calculate_color_variance(self, image):
        """
        Calculate color variance
        Uniform images (like solid backgrounds) have low variance
        """
        img_array = np.array(image)
        
        # Calculate variance for each channel
        r_var = np.var(img_array[:, :, 0])
        g_var = np.var(img_array[:, :, 1])
        b_var = np.var(img_array[:, :, 2])
        
        # Average variance
        avg_variance = (r_var + g_var + b_var) / 3
        
        return avg_variance
    
    def calculate_focus_score(self, image):
        """
        Calculate focus quality using Laplacian variance
        Blurry images have low variance in the Laplacian
        """
        img_array = np.array(image.convert('L'))  # Convert to grayscale
        
        # Calculate Laplacian (detects edges/focus)
        laplacian = cv2.Laplacian(img_array, cv2.CV_64F)
        
        # Variance of Laplacian indicates focus quality
        focus_score = laplacian.var()
        
        return focus_score
    
    def calculate_background_ratio(self, image):
        """
        Estimate background clutter ratio
        Uses depth-of-field approximation and color clustering
        """
        img_array = np.array(image)
        h, w = img_array.shape[:2]
        
        # Convert to HSV for better segmentation
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        
        # Calculate blur map (background is usually more blurred)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        blur_map = cv2.Laplacian(gray, cv2.CV_64F)
        blur_map = np.abs(blur_map)
        
        # Normalize blur map
        if blur_map.max() > 0:
            blur_map = blur_map / blur_map.max()
        
        # Pixels with low blur (< 0.3) are likely background
        background_mask = blur_map < 0.3
        
        # Also check for out-of-focus regions using edge density
        edges = cv2.Canny(gray, 50, 150)
        edge_density_map = cv2.GaussianBlur(edges.astype(float), (15, 15), 0)
        
        # Normalize edge density
        if edge_density_map.max() > 0:
            edge_density_map = edge_density_map / edge_density_map.max()
        
        # Low edge density regions are likely background
        low_edge_mask = edge_density_map < 0.2
        
        # Combine masks
        combined_background = np.logical_or(background_mask, low_edge_mask)
        
        # Calculate ratio
        background_ratio = np.sum(combined_background) / (h * w)
        
        return background_ratio
    
    def calculate_center_focus_ratio(self, image):
        """
        Check if the center region has good focus (leaf should be centered)
        """
        img_array = np.array(image.convert('L'))
        h, w = img_array.shape
        
        # Define center region (middle 50%)
        center_h_start = h // 4
        center_h_end = 3 * h // 4
        center_w_start = w // 4
        center_w_end = 3 * w // 4
        
        center_region = img_array[center_h_start:center_h_end, center_w_start:center_w_end]
        
        # Calculate focus in center
        laplacian_center = cv2.Laplacian(center_region, cv2.CV_64F)
        center_focus = laplacian_center.var()
        
        # Calculate focus in full image
        laplacian_full = cv2.Laplacian(img_array, cv2.CV_64F)
        full_focus = laplacian_full.var()
        
        # Ratio of center focus to full focus
        if full_focus > 0:
            center_ratio = center_focus / full_focus
        else:
            center_ratio = 0
        
        return center_ratio
    
    def validate(self, image):
        """
        Validate if image is likely a plant leaf
        
        Returns:
            tuple: (is_valid, confidence, reason)
                - is_valid: Boolean indicating if image passes validation
                - confidence: Float 0-1 indicating confidence in validation
                - reason: String explaining validation result
        """
        # Resize for faster processing
        img_resized = image.resize((224, 224))
        
        # Calculate features
        green_ratio = self.calculate_green_ratio(img_resized)
        skin_ratio = self.calculate_skin_ratio(img_resized)
        edge_density = self.calculate_edge_density(img_resized)
        color_variance = self.calculate_color_variance(img_resized)
        focus_score = self.calculate_focus_score(img_resized)
        background_ratio = self.calculate_background_ratio(img_resized)
        center_focus_ratio = self.calculate_center_focus_ratio(img_resized)
        
        # Validation checks
        checks = []
        scores = []
        
        # Check 1: Green content (most important for leaves)
        if green_ratio >= self.min_green_ratio:
            checks.append(True)
            scores.append(min(green_ratio / 0.4, 1.0))  # Normalize to max at 40% green
        else:
            checks.append(False)
            scores.append(green_ratio / self.min_green_ratio)
        
        # Check 2: Skin content (reject humans/animals)
        if skin_ratio <= self.max_skin_ratio:
            checks.append(True)
            scores.append(1.0 - (skin_ratio / self.max_skin_ratio))
        else:
            checks.append(False)
            scores.append(0.0)
        
        # Check 3: Edge density (leaves have texture)
        if self.min_edge_density <= edge_density <= self.max_edge_density:
            checks.append(True)
            scores.append(1.0)
        else:
            checks.append(False)
            scores.append(0.5)
        
        # Check 4: Color variance (not a blank image)
        if color_variance > 100:  # Threshold for minimum variance
            checks.append(True)
            scores.append(min(color_variance / 1000, 1.0))
        else:
            checks.append(False)
            scores.append(color_variance / 100)
        
        # Check 5: Focus quality (reject blurry images)
        if focus_score >= self.min_focus_score:
            checks.append(True)
            scores.append(min(focus_score / 500, 1.0))  # Normalize
        else:
            checks.append(False)
            scores.append(focus_score / self.min_focus_score)
        
        # Check 6: Background clutter (reject images with too much background)
        if background_ratio <= self.max_background_ratio:
            checks.append(True)
            scores.append(1.0 - (background_ratio / self.max_background_ratio))
        else:
            checks.append(False)
            scores.append(0.0)
        
        # Check 7: Center focus (leaf should be in center and focused)
        if center_focus_ratio >= 0.8:  # Center should have at least 80% of full focus
            checks.append(True)
            scores.append(center_focus_ratio)
        else:
            checks.append(False)
            scores.append(center_focus_ratio * 0.5)
        
        # Calculate overall confidence
        confidence = np.mean(scores)
        
        # Determine if valid (at least 5 out of 7 checks pass, or high confidence)
        is_valid = sum(checks) >= 5 or confidence > 0.75
        
        # Generate reason
        if not is_valid:
            reasons = []
            if green_ratio < self.min_green_ratio:
                reasons.append(f"insufficient green content ({green_ratio:.1%})")
            if skin_ratio > self.max_skin_ratio:
                reasons.append(f"detected skin tones ({skin_ratio:.1%})")
            if edge_density < self.min_edge_density or edge_density > self.max_edge_density:
                reasons.append(f"unusual texture pattern")
            if color_variance < 100:
                reasons.append(f"low color variance")
            if focus_score < self.min_focus_score:
                reasons.append(f"image too blurry (focus: {focus_score:.1f})")
            if background_ratio > self.max_background_ratio:
                reasons.append(f"too much background clutter ({background_ratio:.1%})")
            if center_focus_ratio < 0.8:
                reasons.append(f"leaf not centered or out of focus")
            
            reason = "Image doesn't appear to be a valid crop leaf: " + ", ".join(reasons)
        else:
            reason = f"Image validated as plant leaf (confidence: {confidence:.1%})"
        
        # Debug info
        debug_info = {
            'green_ratio': green_ratio,
            'skin_ratio': skin_ratio,
            'edge_density': edge_density,
            'color_variance': color_variance,
            'focus_score': focus_score,
            'background_ratio': background_ratio,
            'center_focus_ratio': center_focus_ratio,
            'checks_passed': sum(checks),
            'total_checks': len(checks),
            'confidence': confidence
        }
        
        return is_valid, confidence, reason, debug_info


def validate_image_for_prediction(image, min_confidence=0.5):
    """
    Convenience function to validate an image before prediction
    
    Args:
        image: PIL Image object
        min_confidence: Minimum confidence threshold (0-1)
    
    Returns:
        tuple: (is_valid, confidence, reason, debug_info)
    """
    validator = ImageValidator()
    is_valid, confidence, reason, debug_info = validator.validate(image)
    
    # Apply minimum confidence threshold
    if confidence < min_confidence:
        is_valid = False
        reason = f"Validation confidence too low ({confidence:.1%}). " + reason
    
    return is_valid, confidence, reason, debug_info
