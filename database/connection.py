"""
Veritabanı bağlantı yöneticisi (PostgreSQL ve MySQL destekli)
"""
import logging
from contextlib import contextmanager
from config.settings import settings

# Sürücüleri koşullu yükle
psycopg2 = None
psycopg2_DictCursor = None
pymysql = None
pymysql_DictCursor = None

if settings.DB_ENGINE == 'postgres':
    import psycopg2  # type: ignore
    from psycopg2.extras import DictCursor as psycopg2_DictCursor  # type: ignore
else:
    import pymysql  # type: ignore
    from pymysql.cursors import DictCursor as pymysql_DictCursor  # type: ignore

logger = logging.getLogger(__name__)

class DatabaseConnection:
    def test_table_exists(self, table_name):
        """Tablonun varlığını test et"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute(f"SELECT 1 FROM {table_name} LIMIT 1;")
                logger.info(f"Tabloya erişim başarılı: {table_name}")
                return True
        except Exception as e:
            logger.error(f"Tabloya erişim hatası: {table_name} - {e}")
            return False
    """PostgreSQL bağlantı yöneticisi"""
    
    def __init__(self):
        if settings.DB_ENGINE == 'postgres':
            self.connection_params = {
                'host': settings.DB_HOST,
                'port': settings.DB_PORT,
                'database': settings.DB_NAME,
                'user': settings.DB_USER,
                'password': settings.DB_PASSWORD,
                'sslmode': getattr(settings, 'DB_SSL_MODE', 'disable')
            }
        else:
            self.connection_params = {
                'host': settings.DB_HOST,
                'port': settings.DB_PORT,
                'db': settings.DB_NAME,
                'user': settings.DB_USER,
                'password': settings.DB_PASSWORD,
                'cursorclass': pymysql_DictCursor
            }
        # Bilgilendirici uyarılar
        try:
            port_int = int(settings.DB_PORT)
            if settings.DB_ENGINE == 'postgres' and port_int == 3306:
                logger.warning("PostgreSQL için 5432 önerilir; mevcut port 3306 görünüyor.")
            if settings.DB_ENGINE == 'mysql' and port_int == 5432:
                logger.warning("MySQL için 3306 önerilir; mevcut port 5432 görünüyor.")
        except Exception:
            pass
    
    @contextmanager
    def get_connection(self):
        """Bağlantı context manager"""
        conn = None
        try:
            if settings.DB_ENGINE == 'postgres':
                conn = psycopg2.connect(**self.connection_params)
            else:
                conn = pymysql.connect(**self.connection_params)
            yield conn
        except Exception as e:
            logger.error(f"Veritabanı bağlantı hatası: {e}")
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass
            raise
        finally:
            if conn:
                conn.close()
    
    @contextmanager
    def get_cursor(self, dict_cursor=True):
        """Cursor context manager"""
        with self.get_connection() as conn:
            if settings.DB_ENGINE == 'postgres':
                cursor_class = psycopg2_DictCursor if dict_cursor else None
                cursor = conn.cursor(cursor_factory=cursor_class)
            else:
                cursor = conn.cursor()
            try:
                yield cursor
                conn.commit()
            except Exception as e:
                logger.error(f"Veritabanı sorgu hatası: {e}")
                conn.rollback()
                raise
            finally:
                cursor.close()
    
    def test_connection(self):
        """Bağlantıyı test et"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("SELECT 1;")
                result = cursor.fetchone()
                logger.info("Veritabanı bağlantısı başarılı")
                return True
        except Exception as e:
            logger.error(f"Bağlantı testi başarısız: {e}")
            return False

# Global database instance
db = DatabaseConnection()