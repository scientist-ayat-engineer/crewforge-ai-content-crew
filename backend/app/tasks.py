"""CrewAI task definitions. Each task receives the previous results as context."""
from crewai import Task


def build_tasks(agents: dict) -> list[Task]:
    research = Task(
        description="Research the topic: {topic}. List the key findings, important facts, "
        "current trends, benefits, risks and 3-5 real-world examples.",
        expected_output="A structured research brief in Markdown with a Key Findings section.",
        agent=agents["research"],
    )
    strategy = Task(
        description="Using the research, define the target audience for '{topic}' and create "
        "a detailed article outline with 5-7 sections.",
        expected_output="A Markdown outline: audience, goal and a list of sections with bullet points.",
        agent=agents["strategy"],
        context=[research],
    )
    writer = Task(
        description="Write a structured article of about 600-800 words on '{topic}' following "
        "the outline and using only facts from the research.",
        expected_output="A complete Markdown article with a title, introduction, sections and conclusion.",
        agent=agents["writer"],
        context=[research, strategy],
    )
    editor = Task(
        description="Edit the article for clarity, grammar and consistency. Check each factual "
        "claim against the research and remove or soften unsupported claims.",
        expected_output="The final polished article in Markdown, followed by a '## Fact-check notes' "
        "section listing what was verified or changed.",
        agent=agents["editor"],
        context=[research, writer],
    )
    seo = Task(
        description="Create SEO metadata for the final article on '{topic}'.",
        expected_output='Only valid JSON with keys: "title" (max 60 chars), "meta_description" '
        '(max 155 chars), "keywords" (list of 6-8 strings), "headings" (list of 4-6 strings).',
        agent=agents["seo"],
        context=[editor],
    )
    return [research, strategy, writer, editor, seo]
