from typing import Any

from langgraph.graph import StateGraph, END

from app.graph.nodes import (
    receive_input_node,
    update_profile_node,
    escalation_detection_node,
    sop_answering_node,
    lead_qualification_node,
    human_handoff_node,
    summary_node,
)


def route_after_input(state: dict[str, Any]) -> str:
    if state.get("is_summary_request"):
        return "summary"

    return "update_profile"


def route_after_escalation_detection(state: dict[str, Any]) -> str:
    if state.get("escalation_required"):
        return "human_handoff"

    return "sop_answering"


def route_after_sop_answering(state: dict[str, Any]) -> str:
    if state.get("escalation_required"):
        return "human_handoff"

    return "lead_qualification"


def build_support_workflow():
    graph = StateGraph(dict)

    graph.add_node("receive_input", receive_input_node)
    graph.add_node("update_profile", update_profile_node)
    graph.add_node("escalation_detection", escalation_detection_node)
    graph.add_node("sop_answering", sop_answering_node)
    graph.add_node("lead_qualification", lead_qualification_node)
    graph.add_node("human_handoff", human_handoff_node)
    graph.add_node("summary", summary_node)

    graph.set_entry_point("receive_input")

    graph.add_conditional_edges(
        "receive_input",
        route_after_input,
        {
            "summary": "summary",
            "update_profile": "update_profile",
        },
    )

    graph.add_edge("update_profile", "escalation_detection")

    graph.add_conditional_edges(
        "escalation_detection",
        route_after_escalation_detection,
        {
            "human_handoff": "human_handoff",
            "sop_answering": "sop_answering",
        },
    )

    graph.add_conditional_edges(
        "sop_answering",
        route_after_sop_answering,
        {
            "human_handoff": "human_handoff",
            "lead_qualification": "lead_qualification",
        },
    )

    graph.add_edge("lead_qualification", END)
    graph.add_edge("human_handoff", END)
    graph.add_edge("summary", END)

    return graph.compile()