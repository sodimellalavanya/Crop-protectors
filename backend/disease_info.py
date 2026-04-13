# Disease Information Database
# Contains causes, symptoms, and treatment suggestions for plant diseases

DISEASE_INFO = {
    # Apple Diseases
    "Apple_scab": {
        "type": "Fungal Disease",
        "cause": "Caused by the fungus Venturia inaequalis. Spreads through water splash and wind during wet, cool weather.",
        "symptoms": "Dark, olive-green to brown spots on leaves and fruit. Leaves may become distorted and fall prematurely.",
        "treatment": [
            "Remove and destroy infected leaves and fruit",
            "Apply fungicides like Captan or Myclobutanil during spring",
            "Prune trees to improve air circulation",
            "Plant resistant apple varieties",
            "Avoid overhead irrigation"
        ],
        "prevention": [
            "Keep the orchard floor clean",
            "Apply dormant oil sprays in early spring",
            "Maintain proper spacing between trees"
        ]
    },
    "Black_rot": {
        "type": "Fungal Disease",
        "cause": "Caused by Botryosphaeria obtusa fungus. Spreads through wounds and during warm, humid conditions.",
        "symptoms": "Brown circular spots on leaves, fruit rot with concentric rings, cankers on branches.",
        "treatment": [
            "Prune out infected branches and cankers",
            "Remove mummified fruits from trees",
            "Apply copper-based fungicides",
            "Use Captan or Thiophanate-methyl sprays",
            "Destroy all infected plant material"
        ],
        "prevention": [
            "Maintain tree vigor through proper fertilization",
            "Avoid tree injuries during pruning",
            "Remove dead wood regularly"
        ]
    },
    "Cedar_apple_rust": {
        "type": "Fungal Disease",
        "cause": "Caused by Gymnosporangium juniperi-virginianae. Requires both apple and cedar trees to complete its life cycle.",
        "symptoms": "Yellow-orange spots on upper leaf surface, tube-like structures on lower surface.",
        "treatment": [
            "Remove nearby cedar trees if possible",
            "Apply fungicides like Myclobutanil or Mancozeb",
            "Spray during spring when spores are released",
            "Remove galls from cedar trees in winter",
            "Use resistant apple varieties"
        ],
        "prevention": [
            "Plant apple trees away from cedar/juniper trees",
            "Choose resistant cultivars",
            "Monitor weather for infection periods"
        ]
    },
    "healthy": {
        "type": "Healthy Plant",
        "cause": "No disease detected. Plant appears healthy.",
        "symptoms": "Green, vibrant leaves with no spots or discoloration.",
        "treatment": [
            "Continue regular care and maintenance",
            "Monitor for any changes",
            "Maintain proper watering schedule",
            "Ensure adequate nutrition"
        ],
        "prevention": [
            "Regular inspection of plants",
            "Proper spacing for air circulation",
            "Balanced fertilization"
        ]
    },
    
    # Tomato Diseases
    "Bacterial_spot": {
        "type": "Bacterial Disease",
        "cause": "Caused by Xanthomonas bacteria. Spreads through water splash, contaminated tools, and infected seeds.",
        "symptoms": "Small, dark brown spots on leaves and fruit. Leaves may turn yellow and drop.",
        "treatment": [
            "Remove and destroy infected plants",
            "Apply copper-based bactericides",
            "Use streptomycin sprays (where permitted)",
            "Improve air circulation",
            "Avoid overhead watering"
        ],
        "prevention": [
            "Use disease-free seeds and transplants",
            "Practice crop rotation (3-4 years)",
            "Disinfect tools between plants",
            "Water at soil level"
        ]
    },
    "Early_blight": {
        "type": "Fungal Disease",
        "cause": "Caused by Alternaria solani fungus. Favored by warm temperatures and high humidity.",
        "symptoms": "Dark brown spots with concentric rings on older leaves. Yellowing and leaf drop.",
        "treatment": [
            "Remove infected lower leaves",
            "Apply fungicides containing Chlorothalonil or Mancozeb",
            "Mulch around plants to prevent soil splash",
            "Stake plants for better air flow",
            "Water at base of plants"
        ],
        "prevention": [
            "Rotate crops every 2-3 years",
            "Space plants properly",
            "Remove plant debris after harvest",
            "Use resistant varieties"
        ]
    },
    "Late_blight": {
        "type": "Fungal Disease",
        "cause": "Caused by Phytophthora infestans. Spreads rapidly in cool, wet conditions.",
        "symptoms": "Large, dark brown lesions on leaves and stems. White mold on undersides. Fruit rot.",
        "treatment": [
            "Remove and destroy infected plants immediately",
            "Apply fungicides like Chlorothalonil or Copper",
            "Use Mancozeb or Metalaxyl for severe cases",
            "Improve drainage",
            "Avoid working with wet plants"
        ],
        "prevention": [
            "Plant certified disease-free seeds",
            "Ensure good air circulation",
            "Avoid overhead irrigation",
            "Monitor weather for favorable conditions"
        ]
    },
    "Leaf_Mold": {
        "type": "Fungal Disease",
        "cause": "Caused by Passalora fulva fungus. Thrives in high humidity and poor air circulation.",
        "symptoms": "Pale green to yellow spots on upper leaf surface. Olive-green to brown mold on lower surface.",
        "treatment": [
            "Improve greenhouse ventilation",
            "Remove infected leaves",
            "Apply fungicides containing Chlorothalonil",
            "Reduce humidity levels",
            "Space plants adequately"
        ],
        "prevention": [
            "Use resistant varieties",
            "Maintain humidity below 85%",
            "Ensure proper air circulation",
            "Avoid overhead watering"
        ]
    },
    "Septoria_leaf_spot": {
        "type": "Fungal Disease",
        "cause": "Caused by Septoria lycopersici fungus. Spreads through water splash and infected debris.",
        "symptoms": "Small circular spots with gray centers and dark borders on leaves.",
        "treatment": [
            "Remove infected lower leaves",
            "Apply fungicides like Chlorothalonil or Copper",
            "Mulch to prevent soil splash",
            "Stake and prune for air circulation",
            "Destroy infected plant debris"
        ],
        "prevention": [
            "Rotate crops for 3 years",
            "Water at soil level",
            "Space plants properly",
            "Remove volunteers and weeds"
        ]
    },
    "Spider_mites Two-spotted_spider_mite": {
        "type": "Pest Infestation",
        "cause": "Caused by Tetranychus urticae mites. Thrive in hot, dry conditions.",
        "symptoms": "Yellow stippling on leaves, fine webbing, leaf bronzing and drop.",
        "treatment": [
            "Spray with strong water jets",
            "Apply insecticidal soap or neem oil",
            "Use miticides like Abamectin",
            "Introduce predatory mites",
            "Increase humidity around plants"
        ],
        "prevention": [
            "Regular monitoring of plants",
            "Avoid water stress",
            "Remove heavily infested leaves",
            "Encourage beneficial insects"
        ]
    },
    "Target_Spot": {
        "type": "Fungal Disease",
        "cause": "Caused by Corynespora cassiicola fungus. Favored by warm, humid conditions.",
        "symptoms": "Brown spots with concentric rings on leaves, stems, and fruit.",
        "treatment": [
            "Apply fungicides containing Chlorothalonil",
            "Remove infected plant parts",
            "Improve air circulation",
            "Reduce leaf wetness duration",
            "Use copper-based sprays"
        ],
        "prevention": [
            "Plant resistant varieties",
            "Maintain proper spacing",
            "Avoid overhead irrigation",
            "Practice crop rotation"
        ]
    },
    "Tomato_Yellow_Leaf_Curl_Virus": {
        "type": "Viral Disease",
        "cause": "Transmitted by whiteflies (Bemisia tabaci). Cannot be cured once infected.",
        "symptoms": "Upward curling of leaves, yellowing, stunted growth, reduced fruit production.",
        "treatment": [
            "Remove and destroy infected plants",
            "Control whitefly populations with insecticides",
            "Use yellow sticky traps",
            "Apply neem oil or insecticidal soap",
            "Use reflective mulches"
        ],
        "prevention": [
            "Use virus-resistant varieties",
            "Install insect-proof nets",
            "Control weeds that harbor whiteflies",
            "Plant early to avoid peak whitefly season"
        ]
    },
    "Tomato_mosaic_virus": {
        "type": "Viral Disease",
        "cause": "Highly contagious virus spread through contact, tools, and hands.",
        "symptoms": "Mottled light and dark green leaves, distorted growth, reduced yield.",
        "treatment": [
            "Remove and destroy infected plants",
            "Disinfect tools with 10% bleach solution",
            "Wash hands before handling plants",
            "No chemical cure available",
            "Control aphids that may spread virus"
        ],
        "prevention": [
            "Use certified disease-free seeds",
            "Avoid tobacco use near plants",
            "Sanitize tools regularly",
            "Plant resistant varieties"
        ]
    },
    
    # Potato Diseases
    "Early_blight": {
        "type": "Fungal Disease",
        "cause": "Caused by Alternaria solani. Favored by warm, humid conditions.",
        "symptoms": "Dark brown spots with concentric rings on leaves. Lower leaves affected first.",
        "treatment": [
            "Apply fungicides like Chlorothalonil or Mancozeb",
            "Remove infected leaves",
            "Ensure proper plant spacing",
            "Hill soil around plants",
            "Destroy crop residue after harvest"
        ],
        "prevention": [
            "Use certified disease-free seed potatoes",
            "Rotate crops for 3-4 years",
            "Maintain adequate soil fertility",
            "Avoid overhead irrigation"
        ]
    },
    "Late_blight": {
        "type": "Fungal Disease",
        "cause": "Caused by Phytophthora infestans. The same pathogen that caused the Irish Potato Famine.",
        "symptoms": "Large dark lesions on leaves, white mold on undersides, tuber rot.",
        "treatment": [
            "Apply fungicides immediately (Chlorothalonil, Copper)",
            "Destroy infected plants",
            "Hill soil to protect tubers",
            "Harvest before disease spreads to tubers",
            "Cure tubers properly before storage"
        ],
        "prevention": [
            "Plant certified seed potatoes",
            "Monitor weather for blight-favorable conditions",
            "Ensure good drainage",
            "Remove volunteer potatoes"
        ]
    },
    
    # Pepper Diseases
    "Bacterial_spot": {
        "type": "Bacterial Disease",
        "cause": "Caused by Xanthomonas bacteria. Spreads through water and contaminated equipment.",
        "symptoms": "Small, dark, water-soaked spots on leaves and fruit.",
        "treatment": [
            "Apply copper-based bactericides",
            "Remove severely infected plants",
            "Improve air circulation",
            "Avoid overhead watering",
            "Disinfect tools between uses"
        ],
        "prevention": [
            "Use disease-free seeds and transplants",
            "Practice 3-year crop rotation",
            "Water at soil level",
            "Remove crop debris"
        ]
    },
    
    # Grape Diseases
    "Black_rot": {
        "type": "Fungal Disease",
        "cause": "Caused by Guignardia bidwellii fungus. Favored by warm, humid weather.",
        "symptoms": "Circular tan spots on leaves, black rotted berries (mummies).",
        "treatment": [
            "Remove mummified berries and infected leaves",
            "Apply fungicides like Mancozeb or Myclobutanil",
            "Prune for better air circulation",
            "Destroy all infected material",
            "Apply dormant sprays"
        ],
        "prevention": [
            "Sanitation is critical - remove all mummies",
            "Prune vines properly",
            "Apply preventive fungicide sprays",
            "Maintain good canopy management"
        ]
    },
    "Esca_(Black_Measles)": {
        "type": "Fungal Disease Complex",
        "cause": "Caused by multiple fungi entering through pruning wounds. Progressive disease.",
        "symptoms": "Tiger-stripe pattern on leaves, berry spotting, vine dieback.",
        "treatment": [
            "Remove and destroy infected vines",
            "Prune during dry weather",
            "Apply wound protectants after pruning",
            "No effective chemical control",
            "Maintain vine vigor"
        ],
        "prevention": [
            "Use proper pruning techniques",
            "Protect pruning wounds",
            "Avoid large cuts",
            "Maintain healthy vines"
        ]
    },
    "Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "type": "Fungal Disease",
        "cause": "Caused by Pseudocercospora vitis fungus. Favored by humid conditions.",
        "symptoms": "Angular brown spots on leaves, premature defoliation.",
        "treatment": [
            "Apply fungicides containing Copper or Mancozeb",
            "Remove infected leaves",
            "Improve air circulation through pruning",
            "Reduce humidity in canopy",
            "Destroy fallen leaves"
        ],
        "prevention": [
            "Prune for good air flow",
            "Avoid overhead irrigation",
            "Remove leaf debris",
            "Apply preventive fungicides"
        ]
    },
    
    # Orange/Citrus Diseases
    "Haunglongbing_(Citrus_greening)": {
        "type": "Bacterial Disease",
        "cause": "Caused by Candidatus Liberibacter bacteria, spread by Asian citrus psyllid insects.",
        "symptoms": "Yellow shoots, blotchy mottled leaves, lopsided bitter fruit, tree decline.",
        "treatment": [
            "Remove and destroy infected trees",
            "Control psyllid vectors with insecticides",
            "Apply nutritional sprays to support tree health",
            "No cure available - prevention is critical",
            "Report to agricultural authorities"
        ],
        "prevention": [
            "Use certified disease-free nursery stock",
            "Control psyllid populations aggressively",
            "Inspect trees regularly",
            "Remove infected trees promptly",
            "Plant resistant rootstocks where available"
        ]
    },
    
    # Corn Diseases
    "Cercospora_leaf_spot Gray_leaf_spot": {
        "type": "Fungal Disease",
        "cause": "Caused by Cercospora zeae-maydis fungus. Favored by warm, humid conditions.",
        "symptoms": "Rectangular gray to tan lesions on leaves, parallel to leaf veins.",
        "treatment": [
            "Apply fungicides like Azoxystrobin or Pyraclostrobin",
            "Remove infected plant debris",
            "Ensure adequate plant spacing",
            "Improve air circulation",
            "Rotate crops"
        ],
        "prevention": [
            "Plant resistant hybrids",
            "Practice 2-3 year crop rotation",
            "Till under crop residue",
            "Avoid continuous corn planting"
        ]
    },
    "Common_rust": {
        "type": "Fungal Disease",
        "cause": "Caused by Puccinia sorghi fungus. Spreads through wind-borne spores.",
        "symptoms": "Small, circular to elongate brown pustules on both leaf surfaces.",
        "treatment": [
            "Apply fungicides if disease is severe",
            "Usually not economically damaging",
            "Plant resistant varieties",
            "Monitor disease progression",
            "Ensure adequate nutrition"
        ],
        "prevention": [
            "Use resistant hybrids",
            "Plant early to avoid peak infection",
            "Maintain plant vigor",
            "Scout fields regularly"
        ]
    },
    "Northern_Leaf_Blight": {
        "type": "Fungal Disease",
        "cause": "Caused by Exserohilum turcicum fungus. Favored by moderate temperatures and high humidity.",
        "symptoms": "Long, elliptical gray-green to tan lesions on leaves.",
        "treatment": [
            "Apply fungicides like Propiconazole or Azoxystrobin",
            "Remove and destroy infected residue",
            "Rotate crops",
            "Plant resistant hybrids",
            "Ensure proper plant nutrition"
        ],
        "prevention": [
            "Use resistant corn hybrids",
            "Practice crop rotation",
            "Till under crop debris",
            "Avoid susceptible varieties in high-risk areas"
        ]
    },
    
    # Strawberry Diseases
    "Leaf_scorch": {
        "type": "Fungal Disease",
        "cause": "Caused by Diplocarpon earlianum fungus. Spreads through water splash.",
        "symptoms": "Purple to brown spots on leaves, scorched appearance, reduced vigor.",
        "treatment": [
            "Remove and destroy infected leaves",
            "Apply fungicides like Captan or Copper",
            "Renovate beds after harvest",
            "Improve air circulation",
            "Avoid overhead irrigation"
        ],
        "prevention": [
            "Plant resistant varieties",
            "Space plants properly",
            "Remove old leaves in spring",
            "Use drip irrigation"
        ]
    },
    
    # Peach Diseases
    "Bacterial_spot": {
        "type": "Bacterial Disease",
        "cause": "Caused by Xanthomonas arboricola bacteria. Spreads through rain and wind.",
        "symptoms": "Small dark spots on leaves and fruit, fruit cracking, defoliation.",
        "treatment": [
            "Apply copper sprays during dormancy",
            "Use bactericides during growing season",
            "Prune for better air circulation",
            "Remove severely infected branches",
            "Avoid overhead irrigation"
        ],
        "prevention": [
            "Plant resistant varieties",
            "Apply preventive copper sprays",
            "Maintain tree vigor",
            "Avoid working with wet trees"
        ]
    },
    
    # Cherry Diseases
    "Powdery_mildew": {
        "type": "Fungal Disease",
        "cause": "Caused by Podosphaera clandestina fungus. Favored by moderate temperatures and shade.",
        "symptoms": "White powdery coating on leaves, shoots, and fruit. Leaf curling and distortion.",
        "treatment": [
            "Apply sulfur or potassium bicarbonate sprays",
            "Use fungicides like Myclobutanil",
            "Prune for better air circulation",
            "Remove infected shoots",
            "Apply horticultural oil"
        ],
        "prevention": [
            "Plant resistant varieties",
            "Ensure good air circulation",
            "Avoid excessive nitrogen fertilization",
            "Prune trees properly"
        ]
    },
    
    # Squash Diseases
    "Powdery_mildew": {
        "type": "Fungal Disease",
        "cause": "Caused by various fungi including Podosphaera and Erysiphe species.",
        "symptoms": "White powdery spots on leaves, yellowing, premature leaf death.",
        "treatment": [
            "Apply sulfur or potassium bicarbonate",
            "Use fungicides like Myclobutanil",
            "Remove heavily infected leaves",
            "Improve air circulation",
            "Apply neem oil"
        ],
        "prevention": [
            "Plant resistant varieties",
            "Space plants adequately",
            "Avoid overhead watering",
            "Remove plant debris"
        ]
    },
    
    # Raspberry Diseases
    "healthy": {
        "type": "Healthy Plant",
        "cause": "No disease detected. Plant appears healthy.",
        "symptoms": "Green, vibrant leaves and canes with no spots or discoloration.",
        "treatment": [
            "Continue regular care and maintenance",
            "Monitor for any changes",
            "Maintain proper watering and fertilization",
            "Prune according to variety type"
        ],
        "prevention": [
            "Regular inspection of plants",
            "Proper spacing for air circulation",
            "Remove old canes after fruiting",
            "Maintain good sanitation"
        ]
    },
    
    # Soybean Diseases
    "healthy": {
        "type": "Healthy Plant",
        "cause": "No disease detected. Plant appears healthy.",
        "symptoms": "Green, healthy leaves with normal growth.",
        "treatment": [
            "Continue regular care",
            "Monitor for pests and diseases",
            "Maintain proper fertility",
            "Ensure adequate moisture"
        ],
        "prevention": [
            "Scout fields regularly",
            "Practice crop rotation",
            "Use certified seeds",
            "Maintain field sanitation"
        ]
    }
}

def get_disease_info(disease_name):
    """
    Get disease information by name.
    Handles variations in disease naming.
    """
    # Clean up the disease name
    disease_name = disease_name.strip().replace(" ", "_")
    
    # Try direct match first
    if disease_name in DISEASE_INFO:
        return DISEASE_INFO[disease_name]
    
    # Try case-insensitive match
    for key in DISEASE_INFO.keys():
        if key.lower() == disease_name.lower():
            return DISEASE_INFO[key]
    
    # Return default info if not found
    return {
        "type": "Unknown",
        "cause": "Disease information not available in database.",
        "symptoms": "Please consult with an agricultural expert.",
        "treatment": ["Consult with local agricultural extension service"],
        "prevention": ["Regular monitoring and good agricultural practices"]
    }
