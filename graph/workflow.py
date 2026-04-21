from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from agents.decision_agent import decision_agent
from agents.interview_question_agent import interview_question_generator_agent
from agents.jd_matching_agent import jd_matching_agent
from agents.resume_parser_agent import resume_parser_agent
from agents.skill_evaluation_agent import skill_evaluation_agent
from graph.state import HiringState


def build_hiring_graph():
    """
    Build strict multi-agent pipeline:
    Resume Parser -> JD Matching -> Skill Evaluation -> Interview Questions -> Decision.
    """
    graph = StateGraph(HiringState)

    graph.add_node("resume_parser", resume_parser_agent)
    graph.add_node("jd_matching", jd_matching_agent)
    graph.add_node("skill_evaluation", skill_evaluation_agent)
    graph.add_node("question_generator", interview_question_generator_agent)
    graph.add_node("decision", decision_agent)

    graph.add_edge(START, "resume_parser")
    graph.add_edge("resume_parser", "jd_matching")
    graph.add_edge("jd_matching", "skill_evaluation")
    graph.add_edge("skill_evaluation", "question_generator")
    graph.add_edge("question_generator", "decision")
    graph.add_edge("decision", END)

    return graph.compile()
