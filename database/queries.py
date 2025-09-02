"""
Veritabanı sorguları (PostgreSQL ve MySQL)
"""
import logging
from typing import List, Dict, Any
from database.connection import db
from config.settings import settings

logger = logging.getLogger(__name__)

class HerbalQueries:
    """Bitkisel takviye veritabanı sorguları"""
    
    def __init__(self):
        # Yapılandırmadan tablo ve şemayı al, mevcut tabloyu saptamaya çalış
        configured_schema = getattr(settings, 'DB_SCHEMA', 'public')
        configured_table = getattr(settings, 'DB_TABLE', 'bitkisel_takviyeler')
        qualified = f"{configured_schema}.{configured_table}" if configured_schema else configured_table
        unqualified = configured_table
        chosen = None
        # Önce şemasız tablo var mı bak
        if db.test_table_exists(unqualified):
            chosen = unqualified
        # Yoksa şemalı tabloya bak
        elif db.test_table_exists(qualified):
            chosen = qualified
        # Hiçbiri yoksa şemasız isme düş ve uyarı ver
        else:
            chosen = unqualified
            logger.error(
                f"Tablo bulunamadı: '{qualified}' veya '{unqualified}'. Lütfen tabloyu oluşturun veya .env ayarlarını güncelleyin.")
        self.table_name = chosen
        logger.info(f"Kullanılacak tablo: {self.table_name}")
        # Dialect ayarları
        self.is_postgres = getattr(settings, 'DB_ENGINE', 'postgres') == 'postgres'
        self.like_op = 'ILIKE' if self.is_postgres else 'LIKE'
        # MySQL'de ILIKE yok; case-insensitive için COLLATE veya LOWER kullanımı gerekir.
        # Basitlik için LIKE kullanıyoruz; veriyi uygun collate ile oluşturduğunuzdan emin olun.
    
    def search_by_plant_names(self, plant_names: List[str]) -> List[Dict[str, Any]]:
        """
        Bitki adlarına göre arama yapar
        İlk harf büyük, diğerleri küçük format kontrolü yapar
        """
        if not plant_names:
            return []
        
        # Bitki adlarını format et (İlk harf büyük, diğerleri küçük)
        formatted_names = [name.strip().capitalize() for name in plant_names]
        
        # Kimlik alıntılama işareti (Postgres: ", MySQL: `)
        q = '"' if self.is_postgres else '`'
        cols = [f"{q}Bitki Adı{q}", f"{q}Latince Adı{q}", f"{q}Etken Madde{q}", f"{q}Farmakolojik Etki{q}", f"{q}Ürün Adı{q}", f"{q}Firma{q}"]
        
        if self.is_postgres:
            query = f"""
            SELECT {', '.join(cols)}
            FROM {self.table_name}
            WHERE {q}Bitki Adı{q} = ANY(%s)
               OR {q}Bitki Adı{q} {self.like_op} ANY(%s)
            ORDER BY {q}Bitki Adı{q};
            """
        else:
            # MySQL: IN ve çoklu LIKE
            in_placeholders = ', '.join(['%s' for _ in formatted_names])
            like_conditions = ' OR '.join([f"{q}Bitki Adı{q} {self.like_op} %s" for _ in formatted_names])
            query = f"""
            SELECT {', '.join(cols)}
            FROM {self.table_name}
            WHERE ({q}Bitki Adı{q} IN ({in_placeholders}) OR {like_conditions})
            ORDER BY {q}Bitki Adı{q};
            """

        
        try:
            with db.get_cursor() as cursor:
                # Tam eşleşme ve benzer eşleşme için arama terimleri
                exact_names = formatted_names
                like_names = [f"%{name}%" for name in formatted_names]
                if self.is_postgres:
                    cursor.execute(query, (exact_names, like_names))
                else:
                    params = exact_names + [f"%{name}%" for name in formatted_names]
                    cursor.execute(query, params)
                results = cursor.fetchall()
                
                # Dict'leri listeye çevir
                return [dict(row) for row in results]
                
        except Exception as e:
            logger.error(f"Bitki adı arama hatası: {e}")
            return []
    
    def search_by_keywords(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Anahtar kelimeler ile Farmakolojik Etki sütununda arama yapar
        """
        if not keywords:
            return []
        
        # Keywords için LIKE/ILIKE koşulları oluştur
        conditions = []
        params = []
        
        for keyword in keywords:
            conditions.append(f'"Farmakolojik Etki" {self.like_op} %s')
            params.append(f"%{keyword.strip()}%")
        
        query = f"""
        SELECT DISTINCT
            "Bitki Adı",
            "Latince Adı", 
            "Etken Madde",
            "Farmakolojik Etki",
            "Ürün Adı",
            "Firma"
        FROM {self.table_name}
        WHERE {' OR '.join(conditions)}
        ORDER BY "Bitki Adı";
        """
        
        try:
            with db.get_cursor() as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]
                
        except Exception as e:
            logger.error(f"Anahtar kelime arama hatası: {e}")
            return []
    
    def search_combined(self, plant_names: List[str], keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Hem bitki adları hem de anahtar kelimeler ile arama yapar
        """
        if not plant_names and not keywords:
            return []
        
        conditions = []
        params = []
        
        # Bitki adları koşulları
        if plant_names:
            formatted_names = [name.strip().capitalize() for name in plant_names]
            if self.is_postgres:
                conditions.append('"Bitki Adı" = ANY(%s)')
                conditions.append(f'"Bitki Adı" {self.like_op} ANY(%s)')
                params.append(formatted_names)
                params.append([f"%{name}%" for name in formatted_names])
            else:
                # MySQL IN ve çoklu LIKE
                conditions.append('( ' + ' OR '.join(['"Bitki Adı" LIKE %s' for _ in formatted_names]) + ' OR "Bitki Adı" IN (' + ', '.join(['%s' for _ in formatted_names]) + ') )')
                params.extend([f"%{name}%" for name in formatted_names])
                params.extend(formatted_names)
        
        # Anahtar kelime koşulları
        if keywords:
            for keyword in keywords:
                conditions.append('"Farmakolojik Etki" ILIKE %s')
                params.append(f"%{keyword.strip()}%")
        
        query = f"""
        SELECT DISTINCT
            "Bitki Adı",
            "Latince Adı", 
            "Etken Madde",
            "Farmakolojik Etki",
            "Ürün Adı",
            "Firma"
        FROM {self.table_name}
        WHERE {' OR '.join(conditions)}
        ORDER BY "Bitki Adı"
        {('LIMIT %s' if True else '')};
        """
        
        params.append(settings.MAX_RESULTS)
        
        try:
            with db.get_cursor() as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]
                
        except Exception as e:
            logger.error(f"Kombine arama hatası: {e}")
            return []
    
    def get_all_plant_names(self) -> List[str]:
        """Tüm bitki adlarını getirir"""
        query = f'SELECT DISTINCT "Bitki Adı" FROM {self.table_name} ORDER BY "Bitki Adı";'
        
        try:
            with db.get_cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                return [row['Bitki Adı'] for row in results]
                
        except Exception as e:
            logger.error(f"Bitki adları listeleme hatası: {e}")
            return []

# Global queries instance
herbal_queries = HerbalQueries()