from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from agent.prompts import SYSTEM_PROMPT
from agent.state import AgentState
from tools import ALL_TOOLS


def build_graph(llm: BaseChatModel) -> CompiledStateGraph:
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    async def agent(state: AgentState) -> dict:
        # Unpack the existing list of messsages between the user and LLM
        messages = [SystemMessage(SYSTEM_PROMPT), *state["messages"]]
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    builder = StateGraph(AgentState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(ALL_TOOLS))

    builder.add_edge(START, "agent")
    # If LLM asks for a tool, go to the tools node otherwise finish
    builder.add_conditional_edges("agent", tools_condition)
    # Graph must always go back to LLM after using a tool
    builder.add_edge("tools", "agent")
    return builder.compile()


async def answer_question(
    graph: CompiledStateGraph, question: str, recursion_limit: int
) -> str:
    # Run a question through the graph and then return the LLM's final response message
    result = await graph.ainvoke(
        {"messages": [HumanMessage(question)]},
        config={"recursion_limit": recursion_limit},
    )
    return str(result["messages"][-1].content)
