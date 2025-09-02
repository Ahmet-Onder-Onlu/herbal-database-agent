"""
Genel uygulama ayarları
"""
import os
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()

class Settings:
    """Uygulama ayarları"""
    
    # Google AI API
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    # Database Configuration
    DB_ENGINE = os.getenv("DB_ENGINE", "mysql").lower()  # postgres | mysql
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 5432))
    DB_NAME = os.getenv("DB_NAME", "drugdb")
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_TABLE = os.getenv("DB_TABLE", "bitkisel_takviyeler")
    DB_SCHEMA = os.getenv("DB_SCHEMA", "public")
    DB_SSL_MODE = os.getenv("DB_SSL_MODE", "disable")  # disable, prefer, require, verify-ca, verify-full
    
    # Application Settings
    APP_DEBUG = os.getenv("APP_DEBUG", "False").lower() == "true"
    MAX_RESULTS = int(os.getenv("MAX_RESULTS", 10))
    TEMPERATURE = float(os.getenv("TEMPERATURE", 0.7))
    
    # Database URL (bilgi amaçlı)
    if DB_ENGINE == "postgres":
        DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode={DB_SSL_MODE}"
    else:
        DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    @classmethod
    def validate(cls):
        """Gerekli ayarları kontrol et"""
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY ortam değişkeni tanımlanmamış!")
        
        if not cls.DB_PASSWORD:
            raise ValueError("DB_PASSWORD ortam değişkeni tanımlanmamış!")
        
        return True

# Global settings instance
settings = Settings()

# Ayarları doğrula
settings.validate()