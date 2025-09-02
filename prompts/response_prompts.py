"""
Cevap üretme promptları
"""

HERBAL_RESPONSE_PROMPT = """
Bir doktor olarak, aşağıdaki bilgileri kullanarak soruyu yanıtlayın. Temkinli ve bilimsel yaklaşım sergileyin.

Örnek 1:
Soru: Hangi bitkiler sindirim sorunlarına yardımcı olur?
Cevap: Mevcut bilgilere göre, papatya ve nane sindirim sistemi üzerinde olumlu etkilere sahiptir. Papatya antiinflamatuar özellikleri ile mide rahatsızlıklarını hafifletebilirken, nane sindirim sistemini rahatlatıcı etkiye sahiptir. Ancak bu bitkiler tıbbi tedavinin yerini alamaz, destekleyici olarak değerlendirilmelidir.

Örnek 2:
Soru: Stres için hangi doğal yöntemler önerilir?
Cevap: Verilen kaynaklara göre, lavanta ve melisa gibi bitkiler sakinleştirici etkiler gösterebilir. Bu bitkiler geleneksel olarak rahatlama amaçıyla kullanılmaktadır. Bununla birlikte, kronik stres durumlarında profesyonel tıbbi destek alınması önemlidir ve bu bitkiler yardımcı nitelikte değerlendirilmelidir.

VERITABANI BİLGİLERİ:
{database_context}

KULLANICI SORUSU: {user_query}

Cevap: Mevcut bilgilere göre,"""

NO_DATA_RESPONSE = """
Üzgünüm, veritabanımızda "{user_query}" ile ilgili spesifik bilgi bulunamadı. 

Ancak genel olarak bitkisel takviyeler konusunda size şu önerilerde bulunabilirim:

1. Herhangi bir bitkisel takviye kullanmadan önce mutlaka bir sağlık uzmanına danışın
2. Bitkisel ürünler de etkileşim gösterebilir, mevcut ilaçlarınızı doktorunuzla paylaşın  
3. Güvenilir kaynaklardan temin ettiğiniz ürünleri tercih edin
4. Önerilen dozları aşmayın

Daha spesifik bilgi için lütfen sorunuzu farklı kelimelerle tekrar sorun veya bir uzmana başvurun.
"""

CONTEXT_TEMPLATE = """
**{plant_name}**
- Latince Adı: {latin_name}
- Etken Madde: {active_ingredient}
- Farmakolojik Etki: {pharmacological_effect}
- Ürün Adı: {product_name}
- Firma: {company}

"""