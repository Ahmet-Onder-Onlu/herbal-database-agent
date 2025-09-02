"""
LLM ile final cevap üreten agent
"""
import logging
import google.generativeai as genai
from typing import List, Dict, Any
from config.settings import settings
from prompts.response_prompts import HERBAL_RESPONSE_PROMPT, NO_DATA_RESPONSE

logger = logging.getLogger(__name__)

class ResponseGenerator:
    """Veritabanı sonuçlarından final cevap üreten agent"""
    
    def __init__(self):
        # Google AI'yi yapılandır
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def generate_response(self, user_query: str, database_context: str) -> str:
        """
        Kullanıcı sorgusu ve veritabanı bilgilerinden cevap üretir
        
        Args:
            user_query: Kullanıcının orijinal sorusu
            database_context: Veritabanından gelen formatlanmış bilgiler
            
        Returns:
            str: LLM tarafından üretilen cevap
        """
        try:
            # Veri yoksa özel mesaj döndür
            if not database_context.strip():
                return NO_DATA_RESPONSE.format(user_query=user_query)
            
            # Ana prompt'u hazırla
            prompt = HERBAL_RESPONSE_PROMPT.format(
                database_context=database_context,
                user_query=user_query
            )
            
            # LLM'den yanıt al
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=settings.TEMPERATURE,
                    max_output_tokens=2000,
                )
            )
            
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Cevap üretme hatası: {e}")
            return f"""
Üzgünüm, cevabınızı hazırlarken bir hata oluştu. 

Lütfen daha sonra tekrar deneyin veya sorunuzu farklı kelimelerle sorun.

Hata detayları: {str(e)}
"""
    
    def generate_summary_response(self, user_query: str, search_results: List[Dict[str, Any]]) -> str:
        """
        Arama sonuçlarının özetini çıkarır
        
        Args:
            user_query: Kullanıcı sorgusu
            search_results: Veritabanı arama sonuçları
            
        Returns:
            str: Özet cevap
        """
        if not search_results:
            return NO_DATA_RESPONSE.format(user_query=user_query)
        
        try:
            # Basit istatistiksel bilgi
            plant_count = len(set(result.get('Bitki Adı', '') for result in search_results))
            company_count = len(set(result.get('Firma', '') for result in search_results))
            
            summary = f"""
🔍 **Arama Sonuçları Özeti**

Sorgunuz: "{user_query}"

 **İstatistikler:**
- Bulunan bitki türü: {plant_count}
- Farklı firma sayısı: {company_count}
- Toplam ürün: {len(search_results)}

 **Bulunan Bitkiler:**
{', '.join(set(result.get('Bitki Adı', 'Bilinmeyen') for result in search_results[:10]))}

 **Detaylı bilgi için lütfen spesifik bir bitki adı sorun.**
"""
            return summary
            
        except Exception as e:
            logger.error(f"Özet üretme hatası: {e}")
            return "Özet hazırlanırken hata oluştu."

# Global response generator instance
response_generator = ResponseGenerator()