#!/usr/bin/env python3
"""
Пример использования системы бронирования билетов на маршрутки
"""

import os
from dotenv import load_dotenv
from src.crew_atl.main import run

# Загружаем переменные из .env файла
load_dotenv()

def main():
    """
    Запуск примера системы бронирования
    """
    # Проверяем наличие API ключа
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ Ошибка: Не установлена переменная GEMINI_API_KEY в .env файле")
        print("Убедитесь, что в .env файле указаны:")
        print("MODEL=gemini-1.5-pro")
        print("GEMINI_API_KEY=your_api_key_here")
        return
    
    print("🚌 Запуск системы бронирования билетов на маршрутки...")
    print("=" * 60)
    
    try:
        # Запускаем систему
        result = run()
        
        print("\n✅ Система успешно завершила работу!")
        print("Результат:", result)
        
    except Exception as e:
        print(f"❌ Ошибка при запуске системы: {e}")

if __name__ == "__main__":
    main()
