"""
Veritabanı sorguları yapan agent
"""
import logging
from typing import List, Dict, Any
from database.queries import herbal_queries
from agents.keyword_extractor import keyword_extractor

logger = logging.getLogger(__name__)

class DatabaseAgent:
    """Veritabanı arama ve sorgulama agent'ı"""
    
    def __init__(self):
        self.queries = herbal_queries
        self.extractor = keyword_extractor
    
    def search_herbs(self, user_query: str) -> List[Dict[str, Any]]:
        """
        Kullanıcı sorgusuna göre bitkisel takviyeleri arar
        
        Args:
            user_query: Kullanıcının soru/isteği
            
        Returns:
            List[Dict]: Bulunan bitkisel takviye kayıtları
        """
        try:
            # 1. Anahtar kelimeleri çıkar
            logger.info(f"Kullanıcı sorgusu: {user_query}")
            keywords_data = self.extractor.extract_keywords(user_query)
            
            plant_names = keywords_data.get("plant_names", [])
            health_keywords = keywords_data.get("health_keywords", [])
            
            logger.info(f"Çıkarılan bitki adları: {plant_names}")
            logger.info(f"Çıkarılan sağlık anahtar kelimeleri: {health_keywords}")
            
            # 2. Veritabanında arama yap
            results = []
            
            if plant_names and health_keywords:
                # Her ikisi de varsa kombine arama
                results = self.queries.search_combined(plant_names, health_keywords)
            elif plant_names:
                # Sadece bitki adları varsa
                results = self.queries.search_by_plant_names(plant_names)
            elif health_keywords:
                # Sadece sağlık terimleri varsa
                results = self.queries.search_by_keywords(health_keywords)
            else:
                # Anahtar kelime bulunamadıysa basit metin araması
                results = self._fallback_search(user_query)
            
            logger.info(f"Veritabanından {len(results)} sonuç bulundu")
            return results
            
        except Exception as e:
            logger.error(f"Veritabanı arama hatası: {e}")
            return []
    
    def _fallback_search(self, user_query: str) -> List[Dict[str, Any]]:
        """
        Anahtar kelime çıkarma başarısız olursa alternatif arama
        """
        try:
            # Basit kelime parçalama
            words = user_query.lower().split()
            
            # Yaygın bitki adlarını kontrol et
            common_plants = [
                "sarımsak", "kekik", "zencefil", "kurkuma", "çay", "lavanta",
                "papatya", "nane", "melisa", "ıhlamur", "ginseng", "ekinezya"
            ]
            
            found_plants = []
            for plant in common_plants:
                if plant in user_query.lower():
                    found_plants.append(plant.capitalize())
            
            if found_plants:
                return self.queries.search_by_plant_names(found_plants)
            
            # Sağlık terimleri ile arama
            health_terms = [
                "bağışıklık", "sindirim", "stres", "uyku", "ağrı", 
                "antioksidan", "antiviral", "immun"
            ]
            
            found_terms = []
            for term in health_terms:
                if term in user_query.lower():
                    found_terms.append(term)
            
            if found_terms:
                return self.queries.search_by_keywords(found_terms)
            
            return []
            
        except Exception as e:
            logger.error(f"Fallback arama hatası: {e}")
            return []
    
    def get_context_for_llm(self, search_results: List[Dict[str, Any]]) -> str:
        """
        Arama sonuçlarını LLM için formatlar
        """
        if not search_results:
            return ""
        
        context_parts = []
        for result in search_results:
            context = f"""**{result.get('Bitki Adı', 'Bilinmeyen')}**
- Latince Adı: {result.get('Latince Adı', 'Belirtilmemiş')}
- Etken Madde: {result.get('Etken Madde', 'Belirtilmemiş')}
- Farmakolojik Etki: {result.get('Farmakolojik Etki', 'Belirtilmemiş')}
- Ürün Adı: {result.get('Ürün Adı', 'Belirtilmemiş')}
- Firma: {result.get('Firma', 'Belirtilmemiş')}

"""
            context_parts.append(context)
        
        return "\n".join(context_parts)

# Global database agent instance
database_agent = DatabaseAgent()