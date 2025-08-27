import pytest
from unittest.mock import patch
import typer


class TestCLI:
    """Тесты для CLI"""
    
    def test_redis_database(self):
        """Тест запуска с Redis"""
        with patch('main.set_database_type') as mock_set_db, \
             patch('main.uvicorn.run') as mock_run:
            
            mock_run.return_value = None
            from main import main
            main(database="redis")
            
            mock_set_db.assert_called_once_with("redis")
            mock_run.assert_called_once()
    
    def test_invalid_database(self):
        """Тест с неверной базой данных"""
        from main import main
        
        with pytest.raises(typer.Exit) as exc_info:
            main(database="invalid")
        
        assert exc_info.value.exit_code == 1
    