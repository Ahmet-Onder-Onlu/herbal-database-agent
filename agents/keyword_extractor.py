"""
LLM ile anahtar kelime çıkarma agent'ı
"""
import json
import logging
import re
import google.generativeai as genai
from typing import Dict, List
from config.settings import settings
from prompts.extraction_prompts import KEYWORD_EXTRACTION_PROMPT, VALIDATION_PROMPT

logger = logging.getLogger(__name__)

class KeywordExtractor:
    """Kullanıcı sorgusundan anahtar kelimeleri çıkaran agent"""
    
    def __init__(self):
        # Google AI'yi yapılandır
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def extract_keywords(self, user_query: str) -> Dict[str, List[str]]:
        """
        Kullanıcı sorgusundan bitki adları ve sağlık anahtar kelimeleri çıkarır
        
        Returns:
            Dict: {"plant_names": [], "health_keywords": []}
        """
        try:
            # Prompt'u hazırla
            prompt = KEYWORD_EXTRACTION_PROMPT.format(user_query=user_query)
            
            # LLM'den yanıt al
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=1000,
                )
            )
            
            # JSON çıktısını parse et
            raw_text = (getattr(response, 'text', None) or "").strip()
            
            # Kod bloklarını temizle
            if "```json" in raw_text:
                raw_text = raw_text.split("```json", 1)[1].split("```", 1)[0].strip()
            elif "```" in raw_text:
                raw_text = raw_text.split("```", 1)[1].strip()
            
            # Metin içindeki ilk JSON obje bloğunu yakala
            match = re.search(r"\{[\s\S]*\}", raw_text)
            json_text = match.group(0) if match else raw_text
            
            # JSON'u parse et
            result = json.loads(json_text)
            
            # Format doğrulaması
            if not isinstance(result, dict):
                raise ValueError("Yanıt dict formatında değil")
            
            if "plant_names" not in result:
                result["plant_names"] = []
            
            if "health_keywords" not in result:
                result["health_keywords"] = []
            
            # Bitki adlarını format et (İlk harf büyük)
            result["plant_names"] = [name.strip().capitalize() 
                                   for name in result["plant_names"] if name.strip()]
            
            # Anahtar kelimeleri temizle
            result["health_keywords"] = [keyword.strip().lower() 
                                       for keyword in result["health_keywords"] if keyword.strip()]
            
            logger.info(f"Çıkarılan anahtar kelimeler: {result}")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse hatası: {e}, Yanıt: {response.text}")
            return self._fallback_extraction(user_query)
            
        except Exception as e:
            logger.error(f"Anahtar kelime çıkarma hatası: {e}")
            return self._fallback_extraction(user_query)
    
    def _fallback_extraction(self, user_query: str) -> Dict[str, List[str]]:
        """
        LLM başarısız olduğunda basit kelime eşleştirmesi yapar
        """
        query_lower = user_query.lower()
        
        # Yaygın bitki adları
        common_plants = [
            "sarımsak", "kekik", "zencefil", "kurkuma", "çay ağacı", "lavanta",
            "papatya", "nane", "melisa", "ıhlamur", "yeşil çay", "ginkgo",
            "ginseng", "ekinezya", "aloe vera", "defne", "karanfil", "tarçın"
        ]
        
        # Sağlık anahtar kelimeleri
        health_terms = [
            "bağışıklık", "sindirim", "stres", "uyku", "ağrı", "enfeksiyon",
            "antioksidan", "antiviral", "antibakteriyel", "antiinflamatuar",
            "immun", "immune", "digestif", "analgesik", "sedatif"
        ]
        
        found_plants = []
        found_keywords = []
        
        # Bitki adlarını ara
        for plant in common_plants:
            if plant in query_lower:
                found_plants.append(plant.capitalize())
        
        # Sağlık terimlerini ara
        for term in health_terms:
            if term in query_lower:
                found_keywords.append(term.lower())
        
        return {
            "plant_names": found_plants,
            "health_keywords": found_keywords
        }

# Global extractor instance
keyword_extractor = KeywordExtractor()