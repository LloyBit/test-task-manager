from sqlalchemy import create_engine, text
from sqlalchemy.exc import ProgrammingError

from app.config import settings
from app.db.models import TaskModel

def create_database_if_not_exists(db_name: str = settings.postgres_db_name):
    """Создает базу данных, если она не существует"""
    # Используем админскую БД для создания новой БД
    admin_engine = create_engine(settings.admin_postgres_db_url, isolation_level="AUTOCOMMIT")
    
    with admin_engine.connect() as conn:
        try:
            conn.execute(text(f'CREATE DATABASE "{db_name}"'))
            print(f"База данных '{db_name}' создана")
        except ProgrammingError:
            print(f"ℹБаза данных '{db_name}' уже существует")
        except Exception as e:
            print(f"Ошибка при создании базы данных: {e}")
            raise

def init_db(db_name: str = settings.postgres_db_name):
    """Инициализирует базу данных и таблицы"""
    try:      
        # Создаем базу данных если её нет
        create_database_if_not_exists(db_name)
        
        # Формируем URL для подключения к целевой БД
        if db_name:
            # Если передано кастомное название, формируем URL
            base_url = settings.postgres_db_url.rsplit('/', 1)[0]  # Убираем название БД из URL
            target_db_url = f"{base_url}/{db_name}"
        else:
            target_db_url = settings.postgres_db_url
        
        # Создаем таблицы
        engine = create_engine(target_db_url)
        TaskModel.__table__.create(bind=engine, checkfirst=True)
        print(f"Таблицы успешно созданы в базе данных '{db_name}'")
        
    except Exception as e:
        print(f"Ошибка инициализации БД: {e}")
        raise
