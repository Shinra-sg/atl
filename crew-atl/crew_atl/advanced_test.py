#!/usr/bin/env python3
"""
Продвинутое тестирование системы бронирования с несколькими сценариями.
"""

import os
from datetime import datetime
import pathlib
import random

def simulate_multiple_scenarios():
    """Имитирует несколько сценариев бронирования."""
    
    print("🤖 Продвинутое тестирование системы бронирования")
    print("=" * 60)
    
    scenarios = [
        {
            "name": "Успешное бронирование",
            "user_inputs": ["Минск", "Гродно", "2025-10-15", "11:00", "1", "взрослый", "да", "нет"],
            "expected_result": "success"
        },
        {
            "name": "Недоступный маршрут",
            "user_inputs": ["Москва", "Санкт-Петербург", "2025-10-15", "11:00", "1", "взрослый", "да", "нет"],
            "expected_result": "route_unavailable"
        },
        {
            "name": "Недоступное время",
            "user_inputs": ["Минск", "Гродно", "2025-10-15", "23:00", "12:00", "1", "взрослый", "да", "нет"],
            "expected_result": "time_unavailable"
        },
        {
            "name": "Детский билет",
            "user_inputs": ["Лида", "Кореличи", "2025-10-15", "14:00", "1", "детский", "да", "нет"],
            "expected_result": "success"
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📋 Сценарий {i}: {scenario['name']}")
        print("-" * 40)
        
        dialogue = simulate_scenario(scenario)
        save_dialogue(dialogue, f"scenario_{i}_{scenario['name'].replace(' ', '_').lower()}")
        
        print(f"✅ Сценарий {i} завершен")
    
    print("\n" + "=" * 60)
    print("🎉 Все сценарии тестирования завершены!")
    print("📋 Диалоги сохранены в logs/dialogues/")

def simulate_scenario(scenario):
    """Имитирует один сценарий бронирования."""
    dialogue = []
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    user_inputs = scenario["user_inputs"]
    input_index = 0
    
    # Шаг 1: Приветствие
    bot_msg = "Здравствуйте! Я голосовой помощник Атласа. Откуда, куда и на какое число забронировать билет?"
    dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
    print(f"🤖 Бот: {bot_msg}")
    
    # Шаг 2: Получение информации о маршруте
    if input_index < len(user_inputs):
        user_msg = f"{user_inputs[input_index]}, {user_inputs[input_index + 1]}, {user_inputs[input_index + 2]}"
        dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
        print(f"👤 Пользователь: {user_msg}")
        input_index += 3
    
    # Шаг 3: Проверка маршрута
    departure = user_inputs[0]
    arrival = user_inputs[1]
    date = user_inputs[2]
    
    bot_msg = f"Позвольте мне проверить маршрут {departure} - {arrival} на {date}."
    dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
    print(f"🤖 Бот: {bot_msg}")
    
    # Имитируем проверку маршрута
    valid_cities = ["Минск", "Гродно", "Лида", "Кореличи", "Витебск", "Гомель"]
    route_available = departure in valid_cities and arrival in valid_cities
    
    if not route_available:
        bot_msg = f"К сожалению, маршрут {departure} - {arrival} не найден. Доступные города: {', '.join(valid_cities)}."
        dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
        print(f"🤖 Бот: {bot_msg}")
        return dialogue
    
    bot_msg = f"Маршрут {departure} - {arrival} на {date} доступен. Теперь укажите желаемое время отправления."
    dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
    print(f"🤖 Бот: {bot_msg}")
    
    # Шаг 4: Время
    if input_index < len(user_inputs):
        user_msg = user_inputs[input_index]
        dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
        print(f"👤 Пользователь: {user_msg}")
        input_index += 1
        
        # Проверка времени
        time_available = user_msg in ["11:00", "14:00", "17:00", "20:00"]
        
        if not time_available:
            bot_msg = f"К сожалению, время {user_msg} недоступно. Ближайшее доступное время: 12:00. Также есть рейсы в 15:00, 18:00. Какой вариант вам подходит?"
            dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
            print(f"🤖 Бот: {bot_msg}")
            
            if input_index < len(user_inputs):
                user_msg = user_inputs[input_index]
                dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
                print(f"👤 Пользователь: {user_msg}")
                input_index += 1
        
        bot_msg = f"Время {user_msg} доступно. Сколько пассажиров?"
        dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
        print(f"🤖 Бот: {bot_msg}")
        
        # Шаг 5: Количество пассажиров
        if input_index < len(user_inputs):
            user_msg = user_inputs[input_index]
            dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
            print(f"👤 Пользователь: {user_msg}")
            input_index += 1
            
            # Шаг 6: Тип билета
            bot_msg = "Взрослый или детский билет?"
            dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
            print(f"🤖 Бот: {bot_msg}")
            
            if input_index < len(user_inputs):
                user_msg = user_inputs[input_index]
                dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
                print(f"👤 Пользователь: {user_msg}")
                input_index += 1
                
                # Шаг 7: Подтверждение
                price = 22 if user_msg == "взрослый" else 11
                bot_msg = f"Итак, ваш заказ: {departure} - {arrival}, {date}, {user_inputs[input_index-2]}, {user_inputs[input_index-1]} {user_msg} билет. Стоимость: {price} рубля. Все верно?"
                dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
                print(f"🤖 Бот: {bot_msg}")
                
                if input_index < len(user_inputs):
                    user_msg = user_inputs[input_index]
                    dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
                    print(f"👤 Пользователь: {user_msg}")
                    input_index += 1
                    
                    # Шаг 8: Завершение
                    if user_msg.lower() == "да":
                        bot_msg = "Отлично! Ваш билет забронирован. Номер брони будет отправлен вам в SMS. Хотите забронировать обратный билет?"
                        dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
                        print(f"🤖 Бот: {bot_msg}")
                        
                        if input_index < len(user_inputs):
                            user_msg = user_inputs[input_index]
                            dialogue.append(f"**{timestamp}** Пользователь: {user_msg}")
                            print(f"👤 Пользователь: {user_msg}")
                            
                            if user_msg.lower() == "нет":
                                bot_msg = "Спасибо за обращение! До свидания."
                                dialogue.append(f"**{timestamp}** Бот: {bot_msg}")
                                print(f"🤖 Бот: {bot_msg}")
    
    return dialogue

def save_dialogue(dialogue, scenario_name):
    """Сохраняет диалог в файл."""
    # Создаем директорию если не существует
    logs_dir = pathlib.Path("logs") / "dialogues"
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    # Генерируем имя файла
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = logs_dir / f"{scenario_name}_{timestamp}.md"
    
    # Сохраняем диалог
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Диалог бронирования: {scenario_name}\n\n")
        for line in dialogue:
            f.write(f"{line}\n")
        f.write(f"\n**Итоговый статус бронирования:** Тестирование сценария '{scenario_name}' завершено.\n")
    
    print(f"💾 Диалог сохранен: {filename}")

if __name__ == "__main__":
    simulate_multiple_scenarios()
