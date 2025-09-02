"""
Yardımcı fonksiyonlar
"""
import logging
import sys
from typing import Any, Dict, List

def setup_logging(debug: bool = False) -> None:
    """Logging yapılandırması"""
    level = logging.DEBUG if debug else logging.INFO
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('app.log', encoding='utf-8')
        ]
    )

def format_plant_name(name: str) -> str:
    """Bitki adını formatlar (İlk harf büyük)"""
    return name.strip().capitalize() if name else ""

def clean_text(text: str) -> str:
    """Metni temizler"""
    if not text:
        return ""
    return text.strip().replace('\n', ' ').replace('\r', '')

def validate_search_results(results: List[Dict[str, Any]]) -> bool:
    """Arama sonuçlarını doğrular"""
    if not isinstance(results, list):
        return False
    
    required_fields = ['Bitki Adı', 'Latince Adı', 'Etken Madde', 'Farmakolojik Etki']
    
    for result in results:
        if not isinstance(result, dict):
            return False
        
        # En az bitki adı olmalı
        if not result.get('Bitki Adı'):
            return False
    
    return True

def truncate_text(text: str, max_length: int = 500) -> str:
    """Metni belirtilen uzunlukta keser"""
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."

def extract_unique_values(results: List[Dict[str, Any]], field: str) -> List[str]:
    """Belirli bir alandaki benzersiz değerleri çıkarır"""
    values = set()
    for result in results:
        value = result.get(field, '').strip()
        if value:
            values.add(value)
    
    return sorted(list(values))

def count_results_by_field(results: List[Dict[str, Any]], field: str) -> Dict[str, int]:
    """Belirli bir alana göre sonuçları sayar"""
    counts = {}
    for result in results:
        value = result.get(field, 'Bilinmeyen').strip()
        counts[value] = counts.get(value, 0) + 1
    
    return dict(sorted(counts.items(), key=lambda x: x[1], reverse=True))

def format_database_error(error: Exception) -> str:
    """Veritabanı hatalarını kullanıcı dostu formata çevirir"""
    error_msg = str(error).lower()
    
    if "connection" in error_msg or "connect" in error_msg:
        return "Veritabanı bağlantısında sorun yaşanıyor. Lütfen daha sonra tekrar deneyin."
    
    elif "timeout" in error_msg:
        return "İstek zaman aşımına uğradı. Lütfen tekrar deneyin."
    
    elif "syntax" in error_msg:
        return "Sorgu formatında hata var. Lütfen farklı kelimelerle deneyin."
    
    else:
        return "Beklenmeyen bir hata oluştu. Teknik destek ile iletişime geçin."

def create_response_metadata(results: List[Dict[str, Any]], query: str) -> Dict[str, Any]:
    """Cevap metadata'sını oluşturur"""
    if not results:
        return {
            "query": query,
            "result_count": 0,
            "plant_count": 0,
            "companies": [],
            "status": "no_results"
        }
    
    return {
        "query": query,
        "result_count": len(results),
        "plant_count": len(extract_unique_values(results, 'Bitki Adı')),
        "companies": extract_unique_values(results, 'Firma')[:5],  # İlk 5 firma
        "status": "success"
    }