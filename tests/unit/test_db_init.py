from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.exc import ProgrammingError

from app.config import settings
from app.db.init_postgres_db import create_database_if_not_exists, init_db


class TestDatabaseInitialization:
    """Тесты для инициализации базы данных"""
    
    def test_create_database_if_not_exists_success(self):
        """Тест успешного создания базы данных"""
        with patch('app.db.init_postgres_db.create_engine') as mock_create_engine:
            mock_engine = MagicMock()
            mock_conn = MagicMock()
            mock_engine.connect.return_value.__enter__.return_value = mock_conn
            mock_create_engine.return_value = mock_engine
            
            # Тестируем создание БД
            create_database_if_not_exists("test_db")
            
            # Проверяем что engine был создан с правильными параметрами
            mock_create_engine.assert_called_once_with(
                settings.admin_postgres_db_url, 
                isolation_level="AUTOCOMMIT"
            )
            
            # Проверяем что выполнился SQL запрос на создание БД
            called_args, _ = mock_conn.execute.call_args
            assert 'CREATE DATABASE "test_db"' in str(called_args[0])

    
    def test_create_database_if_not_exists_already_exists(self):
        """Тест создания БД которая уже существует"""
        with patch('app.db.init_postgres_db.create_engine') as mock_create_engine:
            mock_engine = MagicMock()
            mock_conn = MagicMock()
            mock_engine.connect.return_value.__enter__.return_value = mock_conn
            
            # Симулируем что БД уже существует
            mock_conn.execute.side_effect = ProgrammingError("database already exists", None, None)
            mock_create_engine.return_value = mock_engine
            
            # Тестируем создание БД которая уже существует
            create_database_if_not_exists("test_db")
            
            # Проверяем что выполнился SQL запрос
            called_args, _ = mock_conn.execute.call_args
            assert 'CREATE DATABASE "test_db"' in str(called_args[0])

    
    def test_create_database_if_not_exists_error(self):
        """Тест ошибки при создании БД"""
        with patch('app.db.init_postgres_db.create_engine') as mock_create_engine:
            mock_engine = MagicMock()
            mock_conn = MagicMock()
            mock_engine.connect.return_value.__enter__.return_value = mock_conn
            
            # Симулируем ошибку подключения
            mock_conn.execute.side_effect = Exception("Connection failed")
            mock_create_engine.return_value = mock_engine
            
            # Тестируем ошибку при создании БД
            with pytest.raises(Exception, match="Connection failed"):
                create_database_if_not_exists("test_db")
    
    def test_init_db_success(self):
        """Тест успешной инициализации БД"""
        with patch('app.db.init_postgres_db.create_database_if_not_exists') as mock_create_db, \
             patch('app.db.init_postgres_db.create_engine') as mock_create_engine:
            
            mock_engine = MagicMock()
            mock_create_engine.return_value = mock_engine
            
            # Тестируем инициализацию БД
            init_db("test_db")
            
            # Проверяем что создание БД было вызвано
            mock_create_db.assert_called_once_with("test_db")
            
            # Проверяем что engine был создан для создания таблиц
            mock_create_engine.assert_called_once()
    
    def test_init_db_with_default_name(self):
        """Тест инициализации БД с названием по умолчанию"""
        with patch('app.db.init_postgres_db.create_database_if_not_exists') as mock_create_db, \
             patch('app.db.init_postgres_db.create_engine') as mock_create_engine:
            
            mock_engine = MagicMock()
            mock_create_engine.return_value = mock_engine
            
            # Тестируем инициализацию БД с названием по умолчанию
            init_db()
            
            # Проверяем что создание БД было вызвано с названием по умолчанию
            mock_create_db.assert_called_once_with(settings.postgres_db_name)
