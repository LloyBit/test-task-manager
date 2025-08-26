from sqlalchemy import create_engine, text
from sqlalchemy.exc import ProgrammingError
from app.config import settings
from app.db.models import TaskModel

def create_database_if_not_exists():
    """Создает базу данных, если она не существует"""
    admin_engine = create_engine(settings.admin_postgres_db_url, isolation_level="AUTOCOMMIT")
    
    with admin_engine.connect() as conn:
        try:
            conn.execute(text(f'CREATE DATABASE "{settings.postgres_db_name}"'))
            print("База данных создана")
        except ProgrammingError:
            print("База данных уже существует")
        except Exception as e:
            print(f"Ошибка при создании базы данных: {e}")
            raise

def init_db():
    """Инициализирует базу данных и таблицы"""
    try:
        # Создаем базу данных если её нет
        create_database_if_not_exists()
        
        # Создаем таблицы
        engine = create_engine(settings.postgres_db_url)
        TaskModel.__table__.create(bind=engine, checkfirst=True)
        print("✅ Таблицы успешно созданы")
        
    except Exception as e:
        print(f"Ошибка инициализации БД: {e}")
        raise

if __name__ == "__main__":
    print("Инициализация PostgreSQL")
    init_db()
    print("Готово")

