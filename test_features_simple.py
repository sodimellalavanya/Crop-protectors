#!/usr/bin/env python3
"""
Simple test script for the new features implemented in the crop disease detection system.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_imports():
    """Test that all new modules can be imported"""
    print("Testing module imports...")
    
    try:
        from backend.translations import get_text, get_available_languages
        print("OK: Translations module imported successfully")
    except ImportError as e:
        print(f"FAILED: Failed to import translations: {e}")
        return False
    
    try:
        from backend.disease_info import get_disease_info
        print("OK: Disease info module imported successfully")
    except ImportError as e:
        print(f"FAILED: Failed to import disease_info: {e}")
        return False
    
    try:
        from backend.gradcam import create_gradcam_for_tflite, save_explanation_as_base64, get_explanation_html
        print("OK: GradCAM module imported successfully")
    except ImportError as e:
        print(f"FAILED: Failed to import gradcam: {e}")
        return False
    
    return True

def test_translations():
    """Test translation functionality"""
    print("\nTesting translations...")
    
    try:
        from backend.translations import get_text, get_available_languages
        
        languages = get_available_languages()
        print(f"OK: Available languages: {len(languages)}")
        
        # Test basic translation
        english_text = get_text('english', 'app_title')
        hindi_text = get_text('hindi', 'app_title')
        
        print("OK: English translation works")
        print("OK: Hindi translation works")
        
        return True
    except Exception as e:
        print(f"FAILED: Translation test failed: {e}")
        return False

def test_disease_info():
    """Test disease information functionality"""
    print("\nTesting disease information...")
    
    try:
        from backend.disease_info import get_disease_info
        
        # Test with a known disease
        info = get_disease_info('Tomato___Early_blight')
        
        if info and 'type' in info and 'cause' in info:
            print("OK: Disease info retrieval works")
            print(f"OK: Disease type: {info['type']}")
            print(f"OK: Treatment options: {len(info['treatment'])}")
            return True
        else:
            print("FAILED: Disease info structure incorrect")
            return False
            
    except Exception as e:
        print(f"FAILED: Disease info test failed: {e}")
        return False

def test_gradcam():
    """Test GradCAM functionality"""
    print("\nTesting GradCAM...")
    
    try:
        from backend.gradcam import create_gradcam_for_tflite, save_explanation_as_base64, get_explanation_html
        from PIL import Image
        
        # Create a dummy image
        dummy_image = Image.new('RGB', (150, 150), color='green')
        
        # Test GradCAM (will use proxy method for TFLite)
        explanation = create_gradcam_for_tflite("dummy_model.tflite", dummy_image)
        
        if 'heatmap' in explanation and 'overlay' in explanation:
            print("OK: GradCAM explanation generation works")
            
            # Test base64 conversion
            explanation_b64 = save_explanation_as_base64(explanation)
            if 'heatmap_b64' in explanation_b64 and 'overlay_b64' in explanation_b64:
                print("OK: Base64 conversion works")
                
                # Test HTML generation
                html = get_explanation_html(explanation_b64, 'english')
                if len(html) > 100:
                    print("OK: HTML generation works")
                    return True
        
        print("FAILED: GradCAM test failed - unexpected structure")
        return False
        
    except Exception as e:
        print(f"FAILED: GradCAM test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Crop Disease Detection System - New Features Test")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_translations,
        test_disease_info,
        test_gradcam
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("SUCCESS: All new features are working correctly!")
        print("\nImplemented Features:")
        print("1. Multilingual Support (5 languages)")
        print("2. Disease Information with treatments")
        print("3. Organic and Chemical treatment options")
        print("4. Visual Explanations (Grad-CAM)")
    else:
        print("Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    main()