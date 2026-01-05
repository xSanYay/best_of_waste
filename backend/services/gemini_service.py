import google.generativeai as genai
from PIL import Image
import io
import os
import json
import re
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Material categories with their properties
MATERIAL_CATEGORIES = {
    "paper": ["newspaper", "magazine", "office paper", "mixed paper"],
    "cardboard": ["corrugated cardboard", "cardboard box", "packaging"],
    "plastic_pet": ["pet bottle", "water bottle", "soda bottle"],
    "plastic_hdpe": ["milk jug", "detergent bottle", "shampoo bottle"],
    "plastic_mixed": ["plastic bag", "mixed plastic", "plastic container"],
    "iron": ["iron scrap", "iron rod", "iron sheet", "rust iron"],
    "steel": ["steel scrap", "stainless steel", "steel utensil"],
    "aluminium": ["aluminium can", "aluminium foil", "aluminium scrap"],
    "copper": ["copper wire", "copper pipe", "copper scrap"],
    "brass": ["brass utensil", "brass scrap", "brass fitting"],
    "glass": ["glass bottle", "glass jar", "broken glass"],
    "e_waste": ["electronic waste", "mobile phone", "computer parts", "cables"]
}

ANALYSIS_PROMPT = """You are an expert scrap material analyst for the Indian recycling industry.
Analyze this image of scrap material and provide a detailed assessment.

Respond ONLY with a valid JSON object in this exact format (no markdown, no extra text):
{
    "material_type": "one of: paper, cardboard, plastic_pet, plastic_hdpe, plastic_mixed, iron, steel, aluminium, copper, brass, glass, e_waste, mixed",
    "material_name": "specific name like 'Mixed Cardboard' or 'Copper Wire'",
    "quality_grade": 1-10 integer (10 being highest quality),
    "confidence": 0.0-1.0 float,
    "description": "brief description of the material condition",
    "is_stock_photo": true/false,
    "is_suspicious": true/false,
    "suspicion_reason": "reason if suspicious, else null",
    "estimated_purity": "percentage if applicable, else null"
}

Quality grading criteria:
- 10: Clean, sorted, premium quality
- 7-9: Good quality, minor contamination
- 4-6: Average, some mixing/contamination
- 1-3: Poor quality, heavily mixed/contaminated

Be especially careful to detect:
1. Stock photos (too professional, watermarks)
2. AI-generated images
3. Misrepresented materials
"""

class GeminiService:
    def __init__(self):
        self.model = None
        if GEMINI_API_KEY:
            self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    async def analyze_scrap_image(self, image_data: bytes) -> Dict[str, Any]:
        """
        Analyze a scrap image using Gemini Pro Vision
        Returns material type, quality grade, and fraud detection results
        """
        if not self.model:
            # Return mock data if no API key
            return self._get_mock_analysis()
        
        try:
            # Load image from bytes
            image = Image.open(io.BytesIO(image_data))
            
            # Generate analysis
            response = self.model.generate_content([ANALYSIS_PROMPT, image])
            
            # Parse the JSON response
            result = self._parse_response(response.text)
            return result
            
        except Exception as e:
            print(f"Gemini analysis error: {e}")
            return self._get_mock_analysis()
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse and validate the Gemini response"""
        try:
            # Debug: Print raw response
            print(f"Gemini Raw Response: {response_text}")

            # Try to extract JSON from response
            # Sometimes Gemini wraps it in markdown code blocks
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(response_text)
            
            # Normalize material type (Handle case sensitivity and mapping)
            raw_type = result.get("material_type", "mixed").lower().strip()
            
            # Map common AI variations to Enum values
            type_mapping = {
                "pet": "plastic_pet",
                "hdpe": "plastic_hdpe",
                "plastic": "plastic_mixed",
                "paper": "paper",
                "cardboard": "cardboard",
                "iron": "iron",
                "steel": "steel",
                "aluminum": "aluminium", # Handle spelling
                "aluminium": "aluminium",
                "copper": "copper",
                "brass": "brass",
                "glass": "glass",
                "electronic": "e_waste",
                "ewaste": "e_waste",
                "e-waste": "e_waste"
            }
            
            material_type = type_mapping.get(raw_type, raw_type)
            
            # Validate against known keys if needed, or fallback to mixed
            if material_type not in type_mapping.values() and material_type not in ["mixed", "paper", "cardboard", "plastic_pet", "plastic_hdpe", "plastic_mixed", "iron", "steel", "aluminium", "copper", "brass", "glass", "e_waste"]:
                material_type = "mixed"

            # Validate and normalize
            return {
                "material_type": material_type,
                "material_name": result.get("material_name", "Unknown Material"),
                "quality_grade": max(1, min(10, int(result.get("quality_grade", 5)))),
                "confidence": max(0.0, min(1.0, float(result.get("confidence", 0.7)))),
                "description": result.get("description", ""),
                "is_stock_photo": result.get("is_stock_photo", False),
                "is_suspicious": result.get("is_suspicious", False),
                "suspicion_reason": result.get("suspicion_reason"),
                "estimated_purity": result.get("estimated_purity")
            }
        except (json.JSONDecodeError, ValueError) as e:
            print(f"Failed to parse Gemini response: {e}")
            return self._get_mock_analysis()
    
    def _get_mock_analysis(self) -> Dict[str, Any]:
        """Return mock analysis for testing without API key"""
        return {
            "material_type": "cardboard",
            "material_name": "Mixed Cardboard",
            "quality_grade": 7,
            "confidence": 0.85,
            "description": "Mixed cardboard packaging in good condition with minor contamination",
            "is_stock_photo": False,
            "is_suspicious": False,
            "suspicion_reason": None,
            "estimated_purity": "85%"
        }

# Singleton instance
gemini_service = GeminiService()
