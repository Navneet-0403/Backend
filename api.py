from fastapi import FastAPI
from pydantic import BaseModel
import time

from src.agents.retriever_agent import RetrieverAgent
from src.agents.answer_agent import AnswerAgent
from src.agents.fact_checker_agent import FactCheckerAgent
from src.agents.hallucination_agent import HallucinationAgent
from src.agents.cause_analyzer_agent import CauseAnalyzerAgent
from src.logger import Logger

app = FastAPI(
    title="AI Insurance Policy Decision System API",
    version="1.0"
)

retriever = RetrieverAgent()
answer_agent = AnswerAgent()
fact_checker = FactCheckerAgent()
hallucination_agent = HallucinationAgent()
cause_agent = CauseAnalyzerAgent()
logger = Logger()


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "AI Insurance Policy Decision System API is Running"
    }


@app.post("/ask")
def ask(request: QuestionRequest):

    start = time.time()

    state = retriever.execute(request.question)

    state = answer_agent.execute(state)

    state = fact_checker.execute(state)

    state = hallucination_agent.execute(state)

    state = cause_agent.execute(state)

    response_time = round(time.time() - start, 2)

    logger.save(state, response_time)

    documents = []

    for doc in state["documents"]:

        documents.append({
            "source_file": doc.metadata.get("source_file"),
            "page": doc.metadata.get("page"),
            "similarity": doc.metadata.get("similarity"),
            "text": doc.page_content
        })

    return {

        "question": state["question"],

        "answer": state["answer"],

        "retrieval_score": state["retrieval_score"],

        "retrieval_status": state["retrieval_status"],

        "verification": state["verification"],

        "fact_explanation": state.get("fact_explanation"),

        "hallucination_report": state["hallucination_report"],

        "documents": documents,

        "response_time": response_time
    }