#!/usr/bin/env python3
"""
Тестовый скрипт для системы бронирования билетов с автоматическими ответами агента
"""

import os
import sys
from dotenv import load_dotenv
import io
import contextlib

# Добавляем путь к модулям
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Загружаем переменные из .env файла
load_dotenv()

class AutoUserInput:
    """Класс для автоматического ввода ответов пользователя"""
    
    def __init__(self):
        self.current_index = 0
    
    def get_response(self, prompt):
        """Возвращает автоматический ответ на основе текста вопроса."""
        p = (prompt or "").lower()
        if ("город отправления" in p) or ("откуда" in p):
            response = "Минск"
        elif ("город прибытия" in p) or ("куда" in p):
            response = "Гродно"
        elif ("дата" in p) and ("время" not in p):
            response = "2025-10-15"
        elif "время" in p:
            response = "11:00"
        elif ("количество" in p) or ("сколько" in p):
            response = "1"
        elif ("взрослый" in p) or ("детский" in p) or ("тариф" in p):
            response = "взрослый"
        elif ("подтверждаете" in p) or ("верно" in p) or ("оформлю" in p):
            response = "да"
        elif "обратный" in p:
            response = "нет"
        elif "выберите" in p and "время" in p:
            response = "11:00"
        else:
            # запасной ответ
            response = "да"
        print(f"🤖 Авто-ответ: {response}")
        return response
    
    def input(self, prompt=""):
        """Перехватывает input() и возвращает автоматический ответ"""
        return self.get_response(prompt)

def test_booking_system_with_agent():
    """
    Тестирование системы бронирования с автоматическими ответами агента
    """
    print("🚌 Тестирование системы бронирования с агентом-пользователем...")
    print("=" * 60)
    
    # Проверяем переменные окружения
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ Ошибка: Не установлена переменная GEMINI_API_KEY")
        print("Создайте .env файл с:")
        print("MODEL=google/gemini-2.0-flash-lite")
        print("GEMINI_API_KEY=your_api_key_here")
        return
    
    if not os.getenv("MODEL"):
        print("⚠️  Предупреждение: Переменная MODEL не установлена, используется значение по умолчанию")
    
    try:
        # Создаем объект для автоматических ответов
        auto_user = AutoUserInput()
        
        # Перехватываем input() функцию
        import builtins
        original_input = builtins.input
        builtins.input = auto_user.input
        
        from src.crew_atl.main import run
        
        print("✅ Система готова к работе!")
        print("🤖 Запуск агентов бронирования...")
        print("🤖 Агент-пользователь готов к автоматическим ответам...")
        
        # Запускаем систему
        result = run()
        
        print("\n🎉 Система успешно завершила работу!")
        print("📋 Результат:", result)
        
        # Восстанавливаем оригинальную функцию input
        builtins.input = original_input
        
    except Exception as e:
        print(f"❌ Ошибка при запуске системы: {e}")
        import traceback
        traceback.print_exc()
        
        # Восстанавливаем оригинальную функцию input в случае ошибки
        if 'original_input' in locals():
            builtins.input = original_input


def test_booking_batch(n: int = 20, delay_seconds: float = 5.0):
    """
    Запускает n последовательных автотестов бронирования.
    Каждый прогон использует автоответы и сохраняет диалоги в логи.
    """
    from time import sleep
    successes = 0
    failures = 0
    results: list[str] = []

    print(f"🧪 Пакетное тестирование: {n} запусков подряд\n" + "=" * 60)
    for i in range(1, n + 1):
        print(f"\n➡️  Запуск {i}/{n}")
        try:
            # Новый автоответчик на каждый прогон
            auto_user = AutoUserInput()
            import builtins
            original_input = builtins.input
            builtins.input = auto_user.input

            from src.crew_atl.main import run
            res = run()
            results.append(str(res))
            successes += 1
        except Exception as e:
            print(f"❌ Прогон {i} завершился ошибкой: {e}")
            failures += 1
        finally:
            # Восстановим input
            try:
                builtins.input = original_input  # type: ignore[name-defined]
            except Exception:
                pass
        if i < n and delay_seconds > 0:
            sleep(delay_seconds)

    print("\n✅ Готово. Результаты:")
    print(f"Успешно: {successes} | Ошибок: {failures}")
    return {"successes": successes, "failures": failures}

if __name__ == "__main__":
    # Режимы запуска:
    # 1) Обычный одиночный тест:           python3 booking_test2.py
    # 2) Пакет из N автотестов подряд:     python3 booking_test2.py batch 20
    if len(sys.argv) > 1 and sys.argv[1] == "batch":
        try:
            n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        except Exception:
            n = 20
        test_booking_batch(n=n)
    else:
        test_booking_system_with_agent()
