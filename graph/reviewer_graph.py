from langgraph.graph import StateGraph, START, END
from graph.states import AgentState
from nodes.fetch_diff import fetch_diff_node
from nodes.chunk_code import chunk_code_node
from nodes.analyse import analyse_node
from nodes.post import post_node


def reviewer_graph():
    graph = StateGraph(AgentState)

    graph.add_node("fetch_diff", fetch_diff_node)
    graph.add_node("chunk_code", chunk_code_node)
    graph.add_node("analyze", analyse_node)
    graph.add_node("post", post_node)

    graph.add_edge(START, "fetch_diff")
    graph.add_edge("fetch_diff", "chunk_code")
    graph.add_edge("chunk_code", "analyze")
    graph.add_edge("analyze", "post")
    graph.add_edge("post", END)

    return graph.compile()


# For backwards compatibility with test imports
graph = reviewer_graph()