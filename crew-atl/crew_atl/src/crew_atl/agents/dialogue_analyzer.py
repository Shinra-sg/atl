from crewai import Agent
from typing import Any, Dict


def create_dialogue_analyzer(llm, config: Dict[str, Any]) -> Agent:
    return Agent(
        config=config,  # type: ignore[arg-type]
        tools=[],  # оцениваем только и выдаём рекомендации в лог, без авто-правок
        llm=llm,
        verbose=True,
    )


