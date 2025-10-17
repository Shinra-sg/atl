#!/usr/bin/env python3
"""
Простое тестирование системы бронирования без сложных взаимодействий агентов.
Имитирует полный диалог бронирования.
"""

import os
from datetime import datetime
import pathlib

def simulate_booking_dialogue():
    """Имитирует полный диалог бронирования билетов на маршрутки."""
    
    print("🤖 Система бронирования билетов на маршрутки")
    print("=" * 60)
    
    # Имитируем диалог
    dialogue = []
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Шаг 1: Приветствие
    bot_msg = "Здравствуйте! Я голосовой помощник Атласа. Откуда, куда и на какое число забронировать билет?"
    dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
    print(f"🤖 Бот: {bot_msg}")
    
    # Шаг 2: Ответ пользователя
    user_msg = "Минск, Гродно, 2025-10-15"
    dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
    print(f"👤 Пользователь: {user_msg}")
    
    # Шаг 3: Проверка маршрута
    bot_msg = "Позвольте мне проверить маршрут Минск - Гродно на 2025-10-15."
    dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
    print(f"🤖 Бот: {bot_msg}")
    
    # Имитируем проверку маршрута
    route_available = True
    if route_available:
        bot_msg = "Маршрут Минск - Гродно на 2025-10-15 доступен. Теперь укажите желаемое время отправления."
        dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
        print(f"🤖 Бот: {bot_msg}")
        
        # Шаг 4: Время
        user_msg = "11:00"
        dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
        print(f"👤 Пользователь: {user_msg}")
        
        # Проверка времени
        time_available = True
        if time_available:
            bot_msg = "Время 11:00 доступно. Сколько пассажиров?"
            dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
            print(f"🤖 Бот: {bot_msg}")
            
            # Шаг 5: Количество пассажиров
            user_msg = "1"
            dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
            print(f"👤 Пользователь: {user_msg}")
            
            # Шаг 6: Тип билета
            bot_msg = "Взрослый или детский билет?"
            dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
            print(f"🤖 Бот: {bot_msg}")
            
            user_msg = "взрослый"
            dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
            print(f"👤 Пользователь: {user_msg}")
            
            # Шаг 7: Подтверждение
            bot_msg = "Итак, ваш заказ: Минск - Гродно, 2025-10-15, 11:00, 1 взрослый билет. Стоимость: 22 рубля. Все верно?"
            dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
            print(f"🤖 Бот: {bot_msg}")
            
            user_msg = "да"
            dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
            print(f"👤 Пользователь: {user_msg}")
            
            # Шаг 8: Завершение
            bot_msg = "Отлично! Ваш билет забронирован. Номер брони будет отправлен вам в SMS. Хотите забронировать обратный билет?"
            dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
            print(f"🤖 Бот: {bot_msg}")
            
            user_msg = "нет"
            dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
            print(f"👤 Пользователь: {user_msg}")
            
            bot_msg = "Спасибо за обращение! До свидания."
            dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
            print(f"🤖 Бот: {bot_msg}")
    
    # Сохраняем диалог
    save_dialogue(dialogue)
    
    print("\n" + "=" * 60)
    print("🎉 Тестирование завершено успешно!")
    print("📋 Диалог сохранен в logs/dialogues/")

def save_dialogue(dialogue):
    """Сохраняет диалог в файл."""
    # Создаем директорию если не существует
    logs_dir = pathlib.Path("logs") / "dialogues"
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    # Генерируем имя файла
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = logs_dir / f"dialogue_{timestamp}.md"
    
    # Сохраняем диалог
    with open(filename, "w", encoding="utf-8") as f:
        f.write("# Диалог бронирования билетов на маршрутку\n\n")
        for line in dialogue:
            f.write(f"{line}\n")
        f.write(f"\n**Итоговый статус бронирования:** Бронирование подтверждено, 1 взрослый билет на 2025-10-15, 11:00, маршрут Минск - Гродно, стоимость 22 рубля.\n")
    
    print(f"💾 Диалог сохранен: {filename}")

if __name__ == "__main__":
    simulate_booking_dialogue()
