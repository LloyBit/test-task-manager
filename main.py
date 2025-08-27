from fastapi import FastAPI
import typer
import uvicorn

from app.api import router as tasks_router
from app.db.base import set_database_type

app = FastAPI(title="Task Manager", version="1.0.0")

# Подключаем эндпоинты к приложению
app.include_router(tasks_router)

def main(
    database: str = typer.Option(
        "redis",
        "--database", "-d",
        help="База данных: redis или postgres"
    ),
    host: str = typer.Option(
        "127.0.0.1",
        "--host", "-h"
    ),
    port: int = 8000
):
    """Запуск Task Manager сервера"""
    
    if database.lower() not in ["redis", "postgres"]:
        typer.echo(f"Ошибка: database должен быть 'redis' или 'postgres', текущий ввод: {database}")
        raise typer.Exit(1)
    
    # Настройка базы данных
    set_database_type(database.lower())
    
    # Запуск сервера
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    typer.run(main)