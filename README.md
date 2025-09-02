# 🌿 Bitkisel Takviye MCP Agent Sistemi

Modern MCP (Model Context Protocol) Agent mimarisi ile geliştirilmiş bitkisel takviye danışmanlık sistemi.

## ✨ Özellikler

- 🤖 **Google Gemini AI** entegrasyonu ile akıllı anahtar kelime çıkarma
- 🗄️ **PostgreSQL** veritabanı ile güvenli veri yönetimi
- 🔍 **Akıllı arama** - Bitki adları ve farmakolojik etkiler
- 🏗️ **Modüler MCP Agent** mimarisi
- 🔐 **Güvenli ortam değişkeni** yönetimi
- 📝 **Gelişmiş prompt engineering**

## 📋 Gereksinimler

- Python 3.8+
- PostgreSQL 12+
- Google AI Studio API Key

## 🚀 Hızlı Başlangıç

### 1. Projeyi Klonlayın
```bash
git clone <repo_url>
cd herbal_mcp_agent
```

### 2. Sanal Ortam Oluşturun
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate     # Windows
```

### 3. Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### 4. Veritabanını Hazırlayın
PostgreSQL'de `drugdb` veritabanını oluşturun:
```sql
CREATE DATABASE drugdb;
\c drugdb;

CREATE TABLE bitkisel_takviyeler (
    id SERIAL PRIMARY KEY,
    "Bitki Adı" VARCHAR(255),
    "Latince Adı" VARCHAR(255),
    "Etken Madde" TEXT,
    "Farmakolojik Etki" TEXT,
    "Ürün Adı" VARCHAR(255),
    "Firma" VARCHAR(255)
);
```

CSV verilerinizi tabloya yükleyin.

### 5. Ortam Değişkenlerini Ayarlayın
`.env` dosyasını oluşturun ve doldurun:
```env
GOOGLE_API_KEY=your_api_key_here
DB_HOST=localhost
DB_PORT=5432
DB_NAME=drugdb
DB_USER=postgres
DB_PASSWORD=password1
```

### 6. Uygulamayı Çalıştırın
```bash
python main.py
```

## 💻 Kullanım

### İnteraktif Mod
```bash
python main.py
```

### Tek Sorgu
```bash
python main.py "Sarımsak ve kekiğin faydaları nedir?"
```

### API Modu
```bash
python main.py --api "bağışıklık güçlendiren bitkiler"
```

## 📖 Örnek Sorgular

- "Sarımsak ve kekiğin faydaları nedir?"
- "Bağışıklık güçlendiren bitkiler nelerdir?"
- "Sindirim problemleri için doğal yöntemler"
- "Antioksidan etkili bitkiler"
- "Stres için hangi bitkiler kullanılır?"

## 🏗️ Mimari

```
herbal_mcp_agent/
├── agents/           # MCP Agent'ları
├── config/           # Yapılandırma
├── database/         # Veritabanı işlemleri
├── prompts/          # LLM prompt'ları
├── utils/            # Yardımcı fonksiyonlar
└── main.py          # Ana uygulama
```

## 🔧 Yapılandırma

### Ortam Değişkenleri
| Değişken | Açıklama | Varsayılan |
|----------|----------|------------|
| `GOOGLE_API_KEY` | Google AI API anahtarı | - |
| `DB_HOST` | PostgreSQL sunucu adresi | localhost |
| `DB_PORT` | PostgreSQL port | 5432 |
| `DB_NAME` | Veritabanı adı | drugdb |
| `DB_USER` | Kullanıcı adı | postgres |
| `DB_PASSWORD` | Şifre | - |
| `MAX_RESULTS` | Maksimum sonuç sayısı | 10 |
| `TEMPERATURE` | LLM yaratıcılık seviyesi | 0.7 |

## 🧪 Test

```bash
# Veritabanı bağlantısı testi
python -c "from database.connection import db; print(db.test_connection())"

# Sistem bilgisi
python -c "from main import HerbalMCPAgent; agent = HerbalMCPAgent(); print(agent.get_system_info())"
```

## 📝 Loglar

Uygulama logları `app.log` dosyasında saklanır. Debug modu için `.env` dosyasında:
```env
APP_DEBUG=True
```

## 🔒 Güvenlik

- API anahtarları ortam değişkenlerinde saklanır
- Veritabanı bağlantıları güvenli context manager'lar ile yönetilir
- SQL injection koruması
- Hata mesajlarında hassas bilgi gizleme

## 🤝 Katkıda Bulunma

1. Fork'layın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit'leyin (`git commit -m 'Add amazing feature'`)
4. Push'layın (`git push origin feature/amazing-feature`)
5. Pull Request açın

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## 🆘 Sorun Giderme

### Yaygın Problemler

**Veritabanı bağlantı hatası:**
- PostgreSQL servisinin çalıştığını kontrol edin
- `.env` dosyasındaki bağlantı bilgilerini doğrulayın

**API anahtarı hatası:**
- Google AI Studio'dan geçerli bir API anahtarı alın
- `.env` dosyasında `GOOGLE_API_KEY` değişkenini ayarlayın

**Modül bulunamadı hatası:**
- Sanal ortamın aktif olduğunu kontrol edin
- `pip install -r requirements.txt` komutunu çalıştırın

### Destek

Sorularınız için issue açın veya iletişime geçin.