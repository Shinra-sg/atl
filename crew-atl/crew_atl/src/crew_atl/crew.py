from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
import yaml
from .agents import create_booking_agent, create_dialogue_analyzer, create_testing_agent
from .agents.booking_agent import create_auto_booking_agent
import os
from crewai.llm import LLM
import time
from datetime import datetime
import pathlib
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

def get_llm() -> LLM:
    """Создание LLM строго по шаблону пользователя."""
    raw_model = os.getenv('MODEL') or "gemini/gemini-2.0-flash"
    # Нормализуем название модели для LiteLLM/Google AI Studio
    model_name = raw_model.strip()
    if model_name.startswith("google/"):
        model_name = model_name.replace("google/", "gemini/", 1)
    # Разрешаем короткий формат без слеша
    if "/" not in model_name and model_name.startswith("gemini-"):
        model_name = f"gemini/{model_name}"
    # Убираем суффиксы, которые вызывают ошибки маршрутизации
    for bad_suffix in ("-lite", "-exp"):
        if model_name.endswith(bad_suffix):
            model_name = model_name[: -len(bad_suffix)]
    # Явно маппим 1.5-pro -> 1.5-pro-latest для v1beta generateContent
    if model_name.endswith("gemini-1.5-pro"):
        model_name = model_name.replace("gemini-1.5-pro", "gemini-1.5-pro-latest")
    # Базовое значение по умолчанию, если модель стала пустой
    if not model_name or model_name == "gemini/":
        model_name = "gemini/gemini-2.0-flash"
    llm = LLM(
        model=model_name,
        temperature=0.1,
        provider="google",
        api_key=os.getenv('GEMINI_API_KEY'),
        max_retries=2,
        request_timeout=60
    )
    # Глобальная пауза перед каждым вызовом модели, чтобы избежать 429 по квоте
    throttle_seconds = float(os.getenv('THROTTLE_SECONDS', '5'))
    original_call = llm.call

    def throttled_call(*args, **kwargs):
        if throttle_seconds > 0:
            time.sleep(throttle_seconds)
        return original_call(*args, **kwargs)

    llm.call = throttled_call  # type: ignore[assignment]
    return llm


@CrewBase
class CrewAtl():
    """CrewAtl crew"""

    agents: List[BaseAgent]
    tasks: List[Task]
    
    def __init__(self):
        # Подключаем LLM по рабочему паттерну
        self.llm = get_llm()
        # Гарантируем наличие контейнеров конфигов даже если декоратор не подставил
        if not hasattr(self, 'agents_config'):
            self.agents_config = {}
        if not hasattr(self, 'tasks_config'):
            self.tasks_config = {}
        # Гарантируем наличие директорий логов
        base = pathlib.Path(__file__).resolve().parent
        (base / "logs" / "dialogues").mkdir(parents=True, exist_ok=True)
        (base / "logs" / "analysis").mkdir(parents=True, exist_ok=True)
        # Загружаем конфиги агентов из отдельных файлов и объединяем
        config_dir = base / "config" / "agents"
        merged = {}
        for p in [config_dir / "booking_agent.yaml", config_dir / "dialogue_analyzer.yaml", config_dir / "testing_agent.yaml"]:
            if p.exists():
                with open(p, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {}
                    merged.update(data)
        # Подменяем self.agents_config, если удалось загрузить раздельные файлы
        try:
            self.agents_config.update(merged)  # type: ignore[attr-defined]
            print(f"DEBUG: Загружены агенты: {list(merged.keys())}")
        except Exception as e:
            print(f"DEBUG: Ошибка загрузки конфигурации: {e}")
            # продолжаем с пустыми конфигами
            self.agents_config = self.agents_config or {}

    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools
    @agent
    def booking_agent(self) -> Agent:
        return create_booking_agent(self.llm, self.agents_config['booking_agent']) # type: ignore[index]

    @agent
    def dialogue_analyzer(self) -> Agent:
        return create_dialogue_analyzer(self.llm, self.agents_config['dialogue_analyzer']) # type: ignore[index]

    @agent
    def testing_agent(self) -> Agent:
        # Загружаем конфигурацию агента тестирования напрямую
        base = pathlib.Path(__file__).resolve().parent
        config_path = base / "config" / "agents" / "testing_agent.yaml"
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        return create_testing_agent(self.llm, config['testing_agent']) # type: ignore[index]

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def booking_dialogue_task(self) -> Task:
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        # Сохраняем относительно корня проекта (где запускается test_booking.py)
        output_path = pathlib.Path("logs") / "dialogues" / f"dialogue_{ts}.md"
        return Task(
            config=self.tasks_config['booking_dialogue_task'], # type: ignore[index]
            output_file=str(output_path),
        )

    @task
    def testing_task(self) -> Task:
        return Task(
            config=self.tasks_config['testing_task'], # type: ignore[index]
        )

    @task
    def interactive_booking_task(self) -> Task:
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        # Сохраняем относительно корня проекта (где запускается test_booking.py)
        output_path = pathlib.Path("logs") / "dialogues" / f"dialogue_{ts}.md"
        return Task(
            config=self.tasks_config['interactive_booking_task'], # type: ignore[index]
            output_file=str(output_path),
        )

    # Отключено: анализ будет запускаться пакетно из main.run_batch_analysis()
    # @task
    # def dialogue_analysis_task(self) -> Task:
    #     ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    #     return Task(
    #         config=self.tasks_config['dialogue_analysis_task'], # type: ignore[index]
    #         context=[self.booking_dialogue_task()],
    #         output_file=f"logs/analysis/analysis_{ts}.md"
    #     )

    @crew
    def crew(self) -> Crew:
        """Creates the CrewAtl crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        # Запускаем только задачу бронирования (без немедленного анализа)
        return Crew(
            agents=[self.booking_agent()],
            tasks=[self.booking_dialogue_task()],
            process=Process.sequential,
            verbose=True,
        )

    def testing_crew(self) -> Crew:
        """Creates the CrewAtl crew for testing with the testing agent"""
        return Crew(
            agents=[self.testing_agent()],
            tasks=[self.testing_task()],
            process=Process.sequential,
            verbose=True,
        )

    def full_testing_crew(self) -> Crew:
        """Creates a crew that combines testing agent and booking agent for realistic testing"""
        # Используем автоматического агента бронирования для тестирования
        auto_booking_agent = create_auto_booking_agent(self.llm, self.agents_config['booking_agent']) # type: ignore[index]
        return Crew(
            agents=[auto_booking_agent],
            tasks=[self.interactive_booking_task()],
            process=Process.sequential,
            verbose=True,
        )
