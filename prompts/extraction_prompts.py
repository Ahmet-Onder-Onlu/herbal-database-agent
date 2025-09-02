"""
Anahtar kelime çıkarma promptları
"""

KEYWORD_EXTRACTION_PROMPT = """
Sen bir tıbbi bilgi uzmanısın. Kullanıcının sorusundan bitkisel takviye arama için gerekli anahtar kelimeleri çıkar.

Görevin:
1. Kullanıcı sorusundaki bitki adlarını tespit et
2. Sağlık/tıbbi etkilerle ilgili anahtar kelimeleri çıkar
3. Sonuçları JSON formatında döndür

Örnek 1:
Soru: "Sarımsak ve kekiğin faydaları nedir?"
Yanıt:
{
  "plant_names": ["Sarımsak", "Kekik"],
  "health_keywords": ["fayda", "etki", "yarar"]
}

Örnek 2:
Soru: "Bağışıklık güçlendiren bitkiler nelerdir?"
Yanıt:
{
  "plant_names": [],
  "health_keywords": ["bağışıklık", "immun", "güçlendirme", "immune"]
}

Örnek 3:
Soru: "Sindirim problemleri için hangi doğal yöntemler önerilir?"
Yanıt:
{
  "plant_names": [],
  "health_keywords": ["sindirim", "mide", "karın", "digestif", "gastrointestinal"]
}

Önemli kurallar:
- Bitki adları ilk harfi büyük olacak şekilde format et
- Türkçe ve İngilizce terimleri dahil et
- Eşanlamlı terimleri de ekle
- Sadece JSON formatında cevap ver, açıklama yapma

Kullanıcı sorusu: "{user_query}"

JSON formatında yanıt:"""

VALIDATION_PROMPT = """
Aşağıdaki JSON çıktısı doğru formatta mı? Hata varsa düzelt:

{json_output}

Düzeltilmiş JSON:"""