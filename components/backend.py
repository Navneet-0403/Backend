import time

from src.agents.retriever_agent import RetrieverAgent
from src.agents.answer_agent import AnswerAgent
from src.agents.fact_checker_agent import FactCheckerAgent
from src.agents.hallucination_agent import HallucinationAgent
from src.agents.cause_analyzer_agent import CauseAnalyzerAgent

from src.logger import Logger

retriever = RetrieverAgent()
answer_agent = AnswerAgent()
fact_checker = FactCheckerAgent()
hallucination = HallucinationAgent()
cause = CauseAnalyzerAgent()

logger = Logger()


def ask_question(question):

    start = time.time()

    state = retriever.execute(question)

    state = answer_agent.execute(state)

    state = fact_checker.execute(state)

    state = hallucination.execute(state)

    state = cause.execute(state)

    response_time = round(time.time() - start, 2)

    logger.save(state, response_time)

    state["response_time"] = response_time

    return state