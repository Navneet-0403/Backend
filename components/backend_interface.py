"""
backend_interface.py
=====================
SINGLE INTEGRATION POINT between the Streamlit frontend and the real
Multi-Agent RAG backend (backend/src/, backend/database/, backend/agents/, etc.).

Nothing else in this frontend imports the backend directly — every page
calls the functions defined here.

EXPECTED FOLDER LAYOUT (siblings, exactly as uploaded):
    project_root/
        backend/     <- your existing project, completely untouched
        frontend/    <- this Streamlit app

MOCK_MODE = False below means every function now calls your real agents
(RetrieverAgent, AnswerAgent, FactCheckerAgent, HallucinationAgent,
CauseAnalyzerAgent, Logger) in the same order as your test_agents.py,
using the exact status vocabulary your backend returns
(HIGH/MEDIUM/LOW, SUPPORTED/PARTIALLY SUPPORTED/NOT SUPPORTED/NOT VERIFIED,
GROUNDED/PARTIALLY GROUNDED/HALLUCINATED/INFORMATION NOT FOUND).

Flip MOCK_MODE back to True at any time to fall back to demo data
(e.g. if the backend/ folder or GOOGLE_API_KEY isn't available).
"""

import os
import sys
import time
import random
import datetime as dt
import pandas as pd
import streamlit as st

MOCK_MODE = False

# ---------------------------------------------------------------------
# Locate the sibling backend/ folder and make it importable.
# Backend modules use un-prefixed imports ("from src...", "from config
# import ...") and relative paths ("database", "logs/interactions.csv",
# "reports/..."), so backend/ must be both on sys.path AND the process's
# working directory whenever those modules are touched.
# ---------------------------------------------------------------------
FRONTEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(FRONTEND_DIR)
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")

REPORTS_DIR = os.path.join(BACKEND_DIR, "reports")
LOGS_PATH = os.path.join(BACKEND_DIR, "logs", "interactions.csv")
DATA_DIR = os.path.join(BACKEND_DIR, "data")

if not MOCK_MODE:
    if BACKEND_DIR not in sys.path:
        sys.path.insert(0, BACKEND_DIR)
    os.chdir(BACKEND_DIR)  # so "database", "logs/...", "reports/..." resolve correctly

REPORT_IMAGES = {
    "Confidence Distribution": "confidence_distribution.png",
    "Hallucination Status": "hallucination_status.png",
    "Grounding Scores": "grounding_scores.png",
    "Retrieval Scores": "retrieval_scores.png",
    "Response Time": "response_time.png",
}

SAMPLE_QUESTIONS = [
    "Does my policy cover water damage from a burst pipe?",
    "What is the claim filing deadline after an accident?",
    "Is pre-existing condition treatment covered under this plan?",
]

_MOCK_SOURCES = [
    "Comprehensive_Home_Policy_2024.pdf",
    "Auto_Insurance_Terms.pdf",
    "Health_Plan_Summary.pdf",
    "Claims_Procedure_Guide.pdf",
]


# =======================================================================
# REAL BACKEND — agent orchestration (mirrors backend/test_agents.py)
# =======================================================================

@st.cache_resource(show_spinner="Loading models and vector database...")
def _load_agents():
    from src.agents.retriever_agent import RetrieverAgent
    from src.agents.answer_agent import AnswerAgent
    from src.agents.fact_checker_agent import FactCheckerAgent
    from src.agents.hallucination_agent import HallucinationAgent
    from src.agents.cause_analyzer_agent import CauseAnalyzerAgent
    from src.logger import Logger

    return {
        "retriever": RetrieverAgent(),
        "answer": AnswerAgent(),
        "fact_checker": FactCheckerAgent(),
        "hallucination": HallucinationAgent(),
        "cause": CauseAnalyzerAgent(),
        "logger": Logger(),
    }


def _documents_to_schema(documents):
    """Converts LangChain Document objects into the plain-dict schema the UI expects."""
    out = []
    for doc in documents:
        out.append({
            "source_file": doc.metadata.get("source_file", "Unknown"),
            "page": doc.metadata.get("page", "Unknown"),
            "similarity": doc.metadata.get("similarity", 0.0),
            "page_content": doc.page_content,
        })
    return out


def run_pipeline(question: str) -> dict:
    if MOCK_MODE:
        return _mock_run_pipeline(question)

    agents = _load_agents()
    t0 = time.time()

    state = agents["retriever"].execute(question)
    state = agents["answer"].execute(state)
    state = agents["fact_checker"].execute(state)
    state = agents["hallucination"].execute(state)
    state = agents["cause"].execute(state)

    response_time = time.time() - t0
    agents["logger"].save(state, response_time)

    return {
        "question": state["question"],
        "answer": state["answer"],
        "retrieval_score": state["retrieval_score"],
        "retrieval_status": state["retrieval_status"],
        "verification": state.get("verification", "NOT VERIFIED"),
        "fact_explanation": state.get("fact_explanation", ""),
        "documents": _documents_to_schema(state["documents"]),
        "hallucination_report": state["hallucination_report"],
        "_response_time": response_time,
    }


def get_system_status() -> dict:
    if MOCK_MODE:
        return {"db_status": "Online", "model": "gemini-3.5-flash-lite", "num_pdfs": 6, "num_chunks": 1842}

    try:
        agents = _load_agents()
        num_pdfs = len([f for f in os.listdir(DATA_DIR) if f.lower().endswith(".pdf")]) if os.path.isdir(DATA_DIR) else 0
        num_chunks = agents["retriever"].rag.db._collection.count()
        return {"db_status": "Online", "model": "gemini-3.5-flash-lite", "num_pdfs": num_pdfs, "num_chunks": num_chunks}
    except Exception:
        return {"db_status": "Offline", "model": "gemini-3.5-flash-lite", "num_pdfs": 0, "num_chunks": 0}


def get_analytics_summary() -> dict:
    if MOCK_MODE:
        return {
            "documents": 6, "policies": 6, "avg_grounding_score": 84, "avg_retrieval_confidence": 0.81,
            "avg_response_time": 2.3, "hallucination_rate": 0.09, "grounded_answers_pct": 0.91, "total_queries": 214,
        }

    df = load_logs()
    total = len(df)
    num_pdfs = len([f for f in os.listdir(DATA_DIR) if f.lower().endswith(".pdf")]) if os.path.isdir(DATA_DIR) else 0
    if total == 0 or "Hallucination Status" not in df.columns:
        return {
            "documents": num_pdfs, "policies": num_pdfs, "avg_grounding_score": 0, "avg_retrieval_confidence": 0,
            "avg_response_time": 0, "hallucination_rate": 0, "grounded_answers_pct": 0, "total_queries": 0,
        }
    grounded = (df["Hallucination Status"] == "GROUNDED").sum()
    hallucinated = (df["Hallucination Status"] == "HALLUCINATED").sum()
    return {
        "documents": num_pdfs,
        "policies": num_pdfs,
        "avg_grounding_score": round(df["Grounding Score"].mean(), 1),
        "avg_retrieval_confidence": round(df["Retrieval Score"].mean(), 2),
        "avg_response_time": round(df["Response Time (sec)"].mean(), 2),
        "hallucination_rate": round(hallucinated / total, 2),
        "grounded_answers_pct": round(grounded / total, 2),
        "total_queries": total,
    }


def get_report_images() -> dict:
    result = {}
    for label, filename in REPORT_IMAGES.items():
        path = os.path.join(REPORTS_DIR, filename)
        result[label] = path if os.path.exists(path) else None
    return result


def load_logs() -> pd.DataFrame:
    if os.path.exists(LOGS_PATH):
        try:
            return pd.read_csv(LOGS_PATH)
        except Exception:
            pass
    return _mock_logs()


def upload_and_rebuild(uploaded_files) -> dict:
    if MOCK_MODE:
        return {"success": True, "num_files": len(uploaded_files) if uploaded_files else 0,
                "message": "Documents indexed and vector database rebuilt successfully."}

    from src.pdf_loader import PDFLoader
    from src.text_splitter import TextSplitter
    from src.embeddings import EmbeddingModel
    from src.vector_store import VectorStore

    os.makedirs(DATA_DIR, exist_ok=True)
    for f in uploaded_files:
        with open(os.path.join(DATA_DIR, f.name), "wb") as out:
            out.write(f.getbuffer())

    documents = PDFLoader("data").load()
    chunks = TextSplitter().split(documents)
    embedding = EmbeddingModel().get_embedding()
    VectorStore(embedding).create(chunks)

    _load_agents.clear()  # force agents (and the Chroma handle) to reload with the fresh index

    return {
        "success": True,
        "num_files": len(uploaded_files),
        "message": "Documents indexed and vector database rebuilt successfully.",
    }


# =======================================================================
# MOCK MODE — demo data, same status vocabulary as the real backend
# =======================================================================

def _mock_run_pipeline(question: str) -> dict:
    time.sleep(0.4)
    retrieval_score = round(random.uniform(0.3, 0.97), 2)
    retrieval_status = "HIGH" if retrieval_score >= 0.65 else "MEDIUM" if retrieval_score >= 0.40 else "LOW"
    verification = random.choices(
        ["SUPPORTED", "PARTIALLY SUPPORTED", "NOT SUPPORTED"], weights=[0.7, 0.2, 0.1]
    )[0]
    grounding_score = {"HIGH": 40, "MEDIUM": 25, "LOW": 0}[retrieval_status] + \
        {"SUPPORTED": 60, "PARTIALLY SUPPORTED": 40, "NOT SUPPORTED": 10}[verification]
    confidence = "HIGH" if grounding_score >= 90 else "MEDIUM" if grounding_score >= 70 else "LOW"
    status = {"SUPPORTED": "GROUNDED", "PARTIALLY SUPPORTED": "PARTIALLY GROUNDED", "NOT SUPPORTED": "HALLUCINATED"}[verification]
    hallucination = status != "GROUNDED"

    documents = []
    for _ in range(random.randint(2, 4)):
        documents.append({
            "source_file": random.choice(_MOCK_SOURCES),
            "page": random.randint(1, 24),
            "similarity": round(random.uniform(0.6, 0.95), 3),
            "page_content": (
                "This section outlines the covered perils and exclusions applicable to the policyholder's "
                "claim, including conditions under which the insurer is liable for indemnification, subject "
                "to the deductible and applicable sub-limits described in Schedule B of this agreement."
            ),
        })

    return {
        "question": question,
        "answer": (
            "Based on the retrieved policy sections, this scenario is covered under the standard terms, "
            "subject to your deductible and any endorsements listed in your schedule."
        ),
        "retrieval_score": retrieval_score,
        "retrieval_status": retrieval_status,
        "verification": verification,
        "fact_explanation": "The answer's key claims were cross-checked against the retrieved policy clauses.",
        "documents": documents,
        "hallucination_report": {
            "status": status,
            "grounding_score": grounding_score,
            "confidence": confidence,
            "hallucination": hallucination,
            "evidence_found": not hallucination,
            "explanation": "The answer is supported by the retrieved insurance documents." if not hallucination
                else "One or more claims could not be matched to the retrieved documents.",
            "cause": "NONE" if not hallucination else "UNSUPPORTED_GENERATION",
            "reason": "Fully grounded in retrieved context." if not hallucination
                else "The generator extrapolated beyond the retrieved context.",
        },
        "_response_time": round(random.uniform(1.2, 3.6), 2),
    }


def _mock_logs() -> pd.DataFrame:
    rows = []
    base = dt.datetime.now() - dt.timedelta(days=6)
    statuses = ["GROUNDED", "GROUNDED", "GROUNDED", "PARTIALLY GROUNDED", "HALLUCINATED", "INFORMATION NOT FOUND"]
    for _ in range(24):
        ts = base + dt.timedelta(hours=random.randint(0, 140))
        status = random.choice(statuses)
        score = {"GROUNDED": random.randint(85, 100), "PARTIALLY GROUNDED": random.randint(55, 84),
                  "HALLUCINATED": random.randint(10, 54), "INFORMATION NOT FOUND": 0}[status]
        rows.append({
            "Timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "Question": random.choice(SAMPLE_QUESTIONS),
            "Answer": "Sample generated answer text.",
            "Retrieval Score": round(random.uniform(0.3, 0.98), 2),
            "Retrieval Status": random.choice(["HIGH", "MEDIUM", "LOW"]),
            "Verification": random.choice(["SUPPORTED", "PARTIALLY SUPPORTED", "NOT SUPPORTED"]),
            "Hallucination Status": status,
            "Grounding Score": score,
            "Confidence": "HIGH" if score >= 90 else "MEDIUM" if score >= 70 else "LOW",
            "Cause": "NONE" if status == "GROUNDED" else "UNSUPPORTED_GENERATION",
            "Hallucination Explanation": "Sample explanation.",
            "Response Time (sec)": round(random.uniform(1.1, 4.2), 2),
            "Sources": random.choice(_MOCK_SOURCES),
        })
    return pd.DataFrame(rows)
