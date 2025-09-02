"""
MCP Agent Bitkisel Takviye Sistemi - Ana Uygulama
"""
import logging
import sys
from typing import Dict, Any

# Local imports
from config.settings import settings
from database.connection import db
from agents.database_agent import database_agent
from agents.response_generator import response_generator
from utils.helpers import setup_logging, create_response_metadata, validate_search_results

# Logging yapılandır
setup_logging(settings.APP_DEBUG)
logger = logging.getLogger(__name__)

class HerbalMCPAgent:
    """Ana MCP Agent sınıfı"""
    
    def __init__(self):
        self.db_agent = database_agent
        self.response_gen = response_generator
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Kullanıcı sorgusunu işler ve cevap üretir
        
        Args:
            user_query: Kullanıcının sorusu
            
        Returns:
            Dict: Cevap ve metadata bilgileri
        """
        try:
            logger.info(f"Yeni sorgu işleniyor: {user_query}")
            
            # 1. Veritabanında arama yap
            search_results = self.db_agent.search_herbs(user_query)
            
            # 2. Sonuçları doğrula
            if not validate_search_results(search_results):
                logger.warning("Geçersiz arama sonuçları alındı")
                search_results = []
            
            # 3. LLM için context hazırla
            database_context = self.db_agent.get_context_for_llm(search_results)
            
            # 4. LLM ile cevap üret
            response = self.response_gen.generate_response(user_query, database_context)
            
            # 5. Metadata oluştur
            metadata = create_response_metadata(search_results, user_query)
            
            return {
                "query": user_query,
                "response": response,
                "metadata": metadata,
                "raw_results": search_results[:5],  # İlk 5 sonuç
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Sorgu işleme hatası: {e}")
            return {
                "query": user_query,
                "response": f"Üzgünüm, sorgunuzu işlerken bir hata oluştu: {str(e)}",
                "metadata": {"status": "error", "error": str(e)},
                "raw_results": [],
                "success": False
            }
    
    def get_system_info(self) -> Dict[str, Any]:
        """Sistem bilgilerini döndürür"""
        try:
            # Veritabanı bağlantısını test et
            db_status = db.test_connection()
            
            return {
                "system_name": "Herbal MCP Agent",
                "version": "1.0.0",
                "database_status": "connected" if db_status else "disconnected",
                "ai_model": "Google Gemini 1.5 Flash",
                "max_results": settings.MAX_RESULTS,
                "status": "operational" if db_status else "database_error"
            }
            
        except Exception as e:
            logger.error(f"Sistem bilgisi alma hatası: {e}")
            return {
                "system_name": "Herbal MCP Agent",
                "status": "error",
                "error": str(e)
            }

def interactive_mode():
    """İnteraktif mod - Terminal üzerinden soru-cevap"""
    agent = HerbalMCPAgent()
    
    print("🌿 Bitkisel Takviye MCP Agent Sistemi")
    print("=" * 50)
    
    # Sistem durumunu kontrol et
    system_info = agent.get_system_info()
    print(f"Sistem Durumu: {system_info['status']}")
    
    if system_info['status'] != 'operational':
        print("⚠️ Sistem sorunları var. Lütfen ayarları kontrol edin.")
        return
    
    print("\n💡 Örnek sorular:")
    print("- Sarımsak ve kekiğin faydaları nedir?")
    print("- Bağışıklık güçlendiren bitkiler nelerdir?")
    print("- Sindirim problemleri için doğal yöntemler")
    print("\n('quit' yazarak çıkabilirsiniz)\n")
    
    while True:
        try:
            # Kullanıcı girdisi al
            user_input = input("🔍 Soru: ").strip()
            
            if user_input.lower() in ['quit', 'çıkış', 'exit', 'q']:
                print("👋 Görüşmek üzere!")
                break
            
            if not user_input:
                continue
            
            print("\n⏳ İşleniyor...")
            
            # Sorguyu işle
            result = agent.process_query(user_input)
            
            # Sonuçları göster
            print("\n" + "=" * 60)
            print("📋 CEVAP:")
            print(result['response'])
            
            if result['success'] and result['raw_results']:
                print(f"\n📊 İstatistik: {len(result['raw_results'])} sonuç bulundu")
                print(f"🌱 Bitki sayısı: {result['metadata']['plant_count']}")
            
            print("=" * 60 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 Programdan çıkılıyor...")
            break
        except Exception as e:
            print(f"\n❌ Hata: {e}\n")

def api_mode():
    """API modu - Tek sorgu işleme"""
    if len(sys.argv) < 2:
        print("Kullanım: python main.py 'sorgu metni'")
        return
    
    # --api bayrağını ve tırnak yerleşimlerini güvenle işle
    args = [a for a in sys.argv[1:] if a != '--api']
    query = " ".join(args).strip()
    
    agent = HerbalMCPAgent()
    result = agent.process_query(query)
    
    # JSON formatında çıktı
    import json
    print(json.dumps(result, ensure_ascii=False, indent=2))

def main():
    """Ana fonksiyon"""
    try:
        # Ayarları doğrula
        settings.validate()
        
        # Mod seçimi
        if '--api' in sys.argv[1:]:
            api_mode()
        elif len(sys.argv) > 1:
            # Doğrudan sorgu varsa
            query = " ".join([a for a in sys.argv[1:] if a != '--api']).strip()
            agent = HerbalMCPAgent()
            result = agent.process_query(query)
            print(result['response'])
        else:
            # İnteraktif mod
            interactive_mode()
            
    except ValueError as e:
        logger.error(f"Yapılandırma hatası: {e}")
        print(f"❌ Yapılandırma hatası: {e}")
        print("Lütfen .env dosyasını kontrol edin.")
        
    except Exception as e:
        logger.error(f"Beklenmeyen hata: {e}")
        print(f"❌ Beklenmeyen hata: {e}")

if __name__ == "__main__":
    main()