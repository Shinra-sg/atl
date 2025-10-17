#!/usr/bin/env python
import sys
import warnings
import os
from dotenv import load_dotenv

from datetime import datetime

from .crew import CrewAtl
from crewai import Crew, Task, Process
from datetime import datetime
import glob
import os

# Загружаем переменные из .env файла
load_dotenv()

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Запуск системы бронирования билетов.
    """
    # Позволяем переопределять входы через переменные окружения в тестовом режиме
    user_message = os.getenv('CREW_TEST_MESSAGE') or 'Здравствуйте, хочу заказать билет на маршрутку'
    current_date = os.getenv('CREW_TEST_DATE') or datetime.now().strftime('%Y-%m-%d')
    inputs = {
        'user_message': user_message,
        'current_date': current_date,
    }
    
    try:
        # Мягкий ретрай на временные ошибки квоты/локации/пустых ответов (до 5 попыток)
        attempts = 0
        last_err = None
        result = None
        fallback_model = "gemini/gemini-1.5-pro"
        while attempts < 5:
            try:
                result = CrewAtl().crew().kickoff(inputs=inputs)
                break
            except Exception as e:
                msg = str(e)
                last_err = e
                if (
                    ("User location is not supported" in msg)
                    or ("RESOURCE_EXHAUSTED" in msg)
                    or ("RateLimitError" in msg)
                    or ("list index out of range" in msg)  # пустой/битый ответ от LLM
                ):
                    import time
                    # Для квот — подождать дольше; для остальных — короткая пауза
                    wait_s = 35 if ("RESOURCE_EXHAUSTED" in msg or "RateLimitError" in msg) else 4
                    print(f"⏳ Временная ошибка LLM ('{msg[:100]}...'), повтор через {wait_s}s")
                    time.sleep(wait_s)
                    # На второй попытке — попробуем резервную модель
                    if attempts == 1:
                        os.environ['MODEL'] = fallback_model
                        print(f"🔁 Переключаюсь на резервную модель: {fallback_model}")
                    attempts += 1
                    continue
                raise
        if result is None:
            raise last_err if last_err else Exception("Неизвестная ошибка запуска")
        print("Результат бронирования:")
        print(result)
        # После каждого диалога: если накопилось 20 диалогов, запустить пакетный анализ
        base_dir = os.path.dirname(__file__)
        dialogues_dir = os.path.join(base_dir, 'logs', 'dialogues')
        os.makedirs(dialogues_dir, exist_ok=True)
        files = sorted(glob.glob(os.path.join(dialogues_dir, 'dialogue_*.md')))
        # Исключаем возможные дублирующие файлы *_dup.md
        files = [p for p in files if not p.endswith('_dup.md')]
        if len(files) > 0 and len(files) % 20 == 0:
            print("🔎 Достигнут порог 20 диалогов — запускаю пакетный анализ...")
            try:
                run_batch_analysis(20)
            except Exception as _:
                # Не блокируем основной поток бронирования, просто логируем
                print("⚠️  Не удалось выполнить пакетный анализ сейчас. Вы можете запустить его вручную.")
        return result
    except Exception as e:
        raise Exception(f"Ошибка при запуске системы бронирования: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "topic": "AI LLMs",
        'current_year': str(datetime.now().year)
    }
    try:
        CrewAtl().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        CrewAtl().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "topic": "AI LLMs",
        "current_year": str(datetime.now().year)
    }
    
    try:
        CrewAtl().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")


def run_batch_analysis(n: int = 20):
    """Анализ последних n диалогов одним анализатором."""
    base_dir = os.path.dirname(__file__)
    dialogues_dir = os.path.join(base_dir, 'logs', 'dialogues')
    files = sorted(glob.glob(os.path.join(dialogues_dir, 'dialogue_*.md')))[-n:]
    if not files:
        print("Нет файлов диалогов для анализа.")
        return

    # Собираем содержимое
    parts = []
    for p in files:
        try:
            with open(p, 'r', encoding='utf-8') as f:
                parts.append(f"# {os.path.basename(p)}\n\n" + f.read())
        except Exception:
            continue
    payload = "\n\n".join(parts)

    crew_wrapper = CrewAtl()
    analyzer = crew_wrapper.dialogue_analyzer()
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    analysis_dir = os.path.join(base_dir, 'logs', 'analysis')
    os.makedirs(analysis_dir, exist_ok=True)
    batch_task = Task(
        description=(
            "Проанализируй следующие диалоги (до 20) на качество сбора данных, ошибки и упущенные шаги. "
            "Сформируй конкретные рекомендации по улучшению промпта агента бронирования БЕЗ автоматического изменения файлов.\n\n" + payload
        ),
        expected_output=(
            "Краткий отчёт с рекомендациями: список выявленных проблем, точечные предложения по улучшению промпта."
        ),
        agent=analyzer,
        output_file=os.path.join(analysis_dir, f'batch_analysis_{ts}.md')
    )

    crew = Crew(agents=[analyzer], tasks=[batch_task], process=Process.sequential, verbose=True)
    result = crew.kickoff()
    print("Результат пакетного анализа:")
    print(result)
    return result
