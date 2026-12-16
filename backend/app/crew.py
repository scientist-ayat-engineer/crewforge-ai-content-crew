"""Crew assembly and execution (real CrewAI run or offline demo run)."""
import json
import re
import time
from collections.abc import Callable

from .config import settings
from .pipeline import PIPELINE

StartCb = Callable[[int], None]
DoneCb = Callable[[int, str], None]


def parse_seo(raw: str, topic: str) -> dict:
    """Parse the SEO agent output. Falls back to safe defaults if it is not valid JSON."""
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    data: dict = {}
    if match:
        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError:
            data = {}
    return {
        "title": str(data.get("title") or topic)[:70],
        "meta_description": str(data.get("meta_description") or "")[:170],
        "keywords": [str(k) for k in data.get("keywords", [])][:10],
        "headings": [str(h) for h in data.get("headings", [])][:8],
    }


def run_crew(topic: str, on_start: StartCb, on_done: DoneCb) -> None:
    """Run the real CrewAI pipeline. Imported lazily so tests and demo mode stay light."""
    from crewai import LLM, Crew, Process

    from .agents import build_agents
    from .tasks import build_tasks

    # Groq exposes an OpenAI-compatible API, so the native OpenAI provider of CrewAI is used.
    # This avoids the heavy optional LiteLLM dependency.
    model = settings.model.removeprefix("groq/")
    llm = LLM(
        model=f"openai/{model}",
        base_url=settings.llm_base_url,
        api_key=settings.groq_api_key,
        temperature=0.4,
    )
    tools = []
    if settings.serper_api_key:
        try:  # crewai-tools is optional to keep the serverless bundle small
            from crewai_tools import SerperDevTool

            tools.append(SerperDevTool())
        except ImportError:
            pass

    tasks = build_tasks(build_agents(llm, tools))
    counter = {"i": 0}

    def task_callback(output) -> None:
        i = counter["i"]
        on_done(i, str(getattr(output, "raw", output)))
        counter["i"] += 1
        if counter["i"] < len(PIPELINE):
            on_start(counter["i"])

    crew = Crew(
        agents=[t.agent for t in tasks],
        tasks=tasks,
        process=Process.sequential,
        task_callback=task_callback,
        verbose=False,
    )
    on_start(0)
    crew.kickoff(inputs={"topic": topic})


def run_demo(topic: str, on_start: StartCb, on_done: DoneCb) -> None:
    """Offline simulation with the same flow, used without an API key and in CI."""
    delay = settings.demo_step_delay
    outputs = [
        f"## Research brief: {topic}\n\n### Key Findings\n- {topic} is growing quickly.\n"
        "- Main benefits: speed, accuracy and lower cost.\n- Main risks: data quality, bias and privacy.",
        f"## Outline\n**Audience:** curious professionals\n\n1. Introduction\n2. Why {topic} matters\n"
        "3. Key opportunities\n4. Risks and limits\n5. What comes next",
        f"# {topic}: What You Need to Know\n\n{topic} is changing how organisations work. This demo "
        "article shows the layout the real crew produces.\n\n## Why it matters\nSet a GROQ_API_KEY "
        "to generate a real researched article.",
        f"# {topic}: What You Need to Know\n\nPolished version of the draft.\n\n"
        "## Fact-check notes\n- Claims checked against the research brief.\n- No unsupported claims found.",
        json.dumps(
            {
                "title": f"{topic}: Key Trends and Insights",
                "meta_description": f"A clear, fact-checked guide to {topic.lower()}.",
                "keywords": [w for w in topic.lower().split() if len(w) > 3][:4] + ["guide", "trends"],
                "headings": ["Overview", "Key findings", "Risks", "Outlook"],
            }
        ),
    ]
    for i, text in enumerate(outputs):
        on_start(i)
        time.sleep(delay)
        on_done(i, text)