"""CrewAI agent definitions."""
from crewai import Agent


def build_agents(llm, tools: list | None = None) -> dict[str, Agent]:
    tools = tools or []
    common = {"llm": llm, "verbose": False, "allow_delegation": False}
    return {
        "research": Agent(
            role="Senior Research Analyst",
            goal="Collect accurate, relevant information about {topic} and identify the key findings",
            backstory="You are a meticulous analyst who gathers facts, statistics and examples "
            "and clearly separates well-established facts from uncertain claims.",
            tools=tools,
            **common,
        ),
        "strategy": Agent(
            role="Content Strategist",
            goal="Turn research on {topic} into a clear outline for a defined target audience",
            backstory="You plan content that readers actually finish: a strong structure, "
            "a clear audience and logically ordered sections.",
            **common,
        ),
        "writer": Agent(
            role="Article Writer",
            goal="Write a well-structured, engaging article on {topic} from the research and outline",
            backstory="You are a professional writer who explains complex subjects in "
            "plain language and never invents facts that are not in the research.",
            **common,
        ),
        "editor": Agent(
            role="Editor and Fact-Checker",
            goal="Improve clarity, grammar and consistency, and verify claims against the research",
            backstory="You are a strict editor. You fix weak writing, remove unsupported claims "
            "and add a short list of fact-check notes.",
            **common,
        ),
        "seo": Agent(
            role="SEO Specialist",
            goal="Create an SEO title, meta description, keywords and suggested headings",
            backstory="You optimise content for search without keyword stuffing.",
            **common,
        ),
    }
