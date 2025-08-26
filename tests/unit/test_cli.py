from typer.testing import CliRunner
from unittest.mock import patch
from main import main

runner = CliRunner()

class TestCLI:
    """Тесты для CLI функционала"""
    
    def test_default_database_redis(self):
        """Тест запуска с Redis по умолчанию"""
        with patch('main.set_database_type') as mock_set_db, \
             patch('main.uvicorn.run') as mock_run:
            
            result = runner.invoke(main, [])
            
            assert result.exit_code == 0
            mock_set_db.assert_called_once_with("redis")
            mock_run.assert_called_once()
    
    def test_postgres_database(self):
        """Тест запуска с PostgreSQL"""
        with patch('main.set_database_type') as mock_set_db, \
             patch('main.uvicorn.run') as mock_run:
            
            result = runner.invoke(main, ["-d", "postgres"])
            
            assert result.exit_code == 0
            mock_set_db.assert_called_once_with("postgres")
            mock_run.assert_called_once()
    
    def test_invalid_database(self):
        """Тест с неверной базой данных"""
        result = runner.invoke(main, ["-d", "invalid"])
        
        assert result.exit_code == 1
        assert "Ошибка: database должен быть 'redis' или 'postgres'" in result.stdout
    
    def test_help(self):
        """Тест справки"""
        result = runner.invoke(main, ["--help"])
        
        assert result.exit_code == 0
        assert "База данных: redis или postgres" in result.stdout
