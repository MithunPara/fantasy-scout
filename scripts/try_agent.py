import asyncio

from agent.graph import answer_question, build_graph
from agent.llm import get_llm
from agent.settings import settings

QUESTIONS = [
    "What week of the NFL season is it right now?",
    "Which Lions running backs are injured?",
    "Who are the most added players right now?",
]


async def main() -> None:
    graph = build_graph(get_llm(settings))
    for q in QUESTIONS:
        print(f"\nQ: {q}")
        print(await answer_question(graph, q, settings.AGENT_RECURSION_LIMIT))


asyncio.run(main())
