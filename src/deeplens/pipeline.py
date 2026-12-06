from typing import TypedDict
import logging
import re
import time
import functools

from langgraph.graph import StateGraph, START, END

from deeplens.agents import writer_chain, critic_chain
from deeplens.tools import web_search, scrape_url

logger = logging.getLogger(__name__)


def logged(fn):
    @functools.wraps(fn)
    def wrapper(state):
        logger.info(">> %s started", fn.__name__)
        t = time.time()
        out = fn(state)
        logger.info("<< %s finished in %.1fs", fn.__name__, time.time() - t)
        return out
    return wrapper


PASS_SCORE = 6      # critic score needed to accept the report
MAX_DRAFTS = 1      # total drafts allowed (1 = no revision loop, critic only scores)


class ResearchState(TypedDict):
    topic: str
    search_results: str
    scraped_content: str
    report: str
    feedback: str       # critic feedback as text, fed back into the writer
    score: int
    revisions: int      # how many drafts have been written so far


@logged
def search_node(state: ResearchState):
    results = web_search.invoke({"query": state["topic"]})
    return {"search_results": results}


@logged
def reader_node(state: ResearchState):
    urls = re.findall(r"URL: (\S+)", state["search_results"])
    for url in urls[:3]:
        content = scrape_url.invoke({"url": url})
        if not content.startswith("Could not"):
            return {"scraped_content": content}
    return {"scraped_content": "No page could be scraped. Use the search snippets only."}


@logged
def writer_node(state: ResearchState):
    research = (
        f"SEARCH RESULTS:\n{state['search_results']}\n\n"
        f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
    )
    report = writer_chain.invoke({
        "topic": state["topic"],
        "research": research,
        "previous_report": state.get("report", "None"),
        "feedback": state.get("feedback", "None"),
    })
    return {"report": report, "revisions": state.get("revisions", 0) + 1}


@logged
def critic_node(state: ResearchState):
    verdict = critic_chain.invoke({"report": state["report"]})
    feedback = (
        f"Score: {verdict.score}/10\n"
        "Strengths:\n" + "\n".join(f"- {s}" for s in verdict.strengths) + "\n"
        "Areas to improve:\n" + "\n".join(f"- {i}" for i in verdict.improvements) + "\n"
        f"Verdict: {verdict.verdict}"
    )
    return {"score": verdict.score, "feedback": feedback}


def route_after_critic(state: ResearchState) -> str:
    if state["score"] >= PASS_SCORE:
        return "done"
    if state["revisions"] >= MAX_DRAFTS:
        return "done"
    return "revise"


def build_graph():
    g = StateGraph(ResearchState)

    g.add_node("search", search_node)
    g.add_node("reader", reader_node)
    g.add_node("writer", writer_node)
    g.add_node("critic", critic_node)

    g.add_edge(START, "search")
    g.add_edge("search", "reader")
    g.add_edge("reader", "writer")
    g.add_edge("writer", "critic")
    g.add_conditional_edges("critic", route_after_critic, {"revise": "writer", "done": END})

    return g.compile()


STEP_TITLES = {
    "search": "Step 1 - Web search",
    "reader": "Step 2 - Reading top source",
    "writer": "Step 3 - Writer",
    "critic": "Step 4 - Critic",
}


def run_research_pipeline(topic: str) -> dict:
    app = build_graph()
    final_state = {"topic": topic, "revisions": 0}

    for update in app.stream(final_state, stream_mode="updates"):
        for node_name, changes in update.items():
            logger.info("\n%s\n%s", "=" * 60, STEP_TITLES[node_name])

            if node_name == "search":
                logger.debug(changes["search_results"])
            elif node_name == "reader":
                logger.debug(changes["scraped_content"])
            elif node_name == "writer":
                logger.info("Draft #%d", changes["revisions"])
                logger.debug(changes["report"])
            elif node_name == "critic":
                logger.info("Critic feedback: %s", changes["feedback"])
                if changes["score"] < PASS_SCORE and final_state.get("revisions", 0) < MAX_DRAFTS:
                    logger.info("Score below target, revising...")

            final_state.update(changes)

    print("\n" + "=" * 60)
    print(f"Done after {final_state['revisions']} draft(s), final score {final_state['score']}/10")
    print("=" * 60)
    print(final_state["report"])
    return final_state


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    topic = input("\nEnter a research topic: ")
    run_research_pipeline(topic)