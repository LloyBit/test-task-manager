import typer
import uvicorn
from fastapi import FastAPI
from app.api import router as tasks_router
from app.db.base import set_database_type

app = FastAPI(title="Task Manager", version="1.0.0")

def main(
    database: str = typer.Option(
        "redis",
        "--database", "-d",
        help="База данных: redis или postgres"
    ),
    host: str = typer.Option(
        "127.0.0.1",
        "--host", "-h",
        help="Хост для запуска сервера"
    ),
    port: int = 8000
):
    """Запуск Task Manager сервера"""
    
    if database.lower() not in ["redis", "postgres"]:
        typer.echo(f"❌ Ошибка: database должен быть 'redis' или 'postgres', текущий ввод: {database}")
        raise typer.Exit(1)
    
    # Настройка базы данных
    set_database_type(database.lower())
    
    # Подключение роутера
    app.include_router(tasks_router)
    
    # Запуск сервера
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    typer.run(main)