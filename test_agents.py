import time

from src.logger import Logger
from src.agents.retriever_agent import RetrieverAgent
from src.agents.answer_agent import AnswerAgent
from src.agents.fact_checker_agent import FactCheckerAgent
from src.agents.hallucination_agent import HallucinationAgent
from src.agents.cause_analyzer_agent import CauseAnalyzerAgent


# ----------------------------------------------------
# Initialize Agents
# ----------------------------------------------------

retriever = RetrieverAgent()
answer_agent = AnswerAgent()
fact_checker = FactCheckerAgent()
hallucination_agent = HallucinationAgent()
cause_agent = CauseAnalyzerAgent()
logger = Logger()


# ----------------------------------------------------
# User Question
# ----------------------------------------------------

question = input("Ask Question: ")

start_time = time.time()


# ----------------------------------------------------
# Workflow
# ----------------------------------------------------

state = retriever.execute(question)

state = answer_agent.execute(state)

state = fact_checker.execute(state)

state = hallucination_agent.execute(state)

state = cause_agent.execute(state)


# ----------------------------------------------------
# Stop Timer
# ----------------------------------------------------

response_time = time.time() - start_time


# ----------------------------------------------------
# Save Log
# ----------------------------------------------------

logger.save(state, response_time)


# ----------------------------------------------------
# QUESTION
# ----------------------------------------------------

print("\n" + "=" * 70)
print("QUESTION")
print("=" * 70)

print(state["question"])


# ----------------------------------------------------
# RETRIEVAL
# ----------------------------------------------------

print("\n" + "=" * 70)
print("RETRIEVAL")
print("=" * 70)

print(f"Retrieval Score  : {state['retrieval_score']:.3f}")

status = state["retrieval_status"]

print(f"Confidence Level : {status}")

if status == "HIGH":

    print("Status           : Excellent Retrieval")

elif status == "MEDIUM":

    print("Status           : Moderate Retrieval")

    print("Warning          : Answer generated with moderate confidence.")

else:

    print("Status           : Low Retrieval")

    print("Warning          : Retrieved documents have low similarity.")


# ----------------------------------------------------
# ANSWER
# ----------------------------------------------------

print("\n" + "=" * 70)
print("ANSWER")
print("=" * 70)

print(state["answer"])


# ----------------------------------------------------
# FACT CHECK
# ----------------------------------------------------

print("\n" + "=" * 70)
print("FACT CHECK")
print("=" * 70)

print(f"Verification : {state['verification']}")

print(f"Explanation  : {state.get('fact_explanation', 'No explanation available.')}")


# ----------------------------------------------------
# HALLUCINATION REPORT
# ----------------------------------------------------

report = state["hallucination_report"]

print("\n" + "=" * 70)
print("HALLUCINATION REPORT")
print("=" * 70)

print(f"Status            : {report['status']}")
print(f"Grounding Score   : {report['grounding_score']}%")
print(f"Confidence        : {report['confidence']}")
print(f"Evidence Found    : {report['evidence_found']}")
print(f"Hallucination     : {report['hallucination']}")
print(f"Explanation       : {report['explanation']}")
print(f"Cause             : {report['cause']}")
print(f"Reason            : {report['reason']}")


# ----------------------------------------------------
# SYSTEM PERFORMANCE
# ----------------------------------------------------

print("\n" + "=" * 70)
print("SYSTEM PERFORMANCE")
print("=" * 70)

print(f"Response Time : {response_time:.2f} sec")


# ----------------------------------------------------
# SUPPORTING EVIDENCE
# ----------------------------------------------------

print("\n" + "=" * 70)
print("SUPPORTING EVIDENCE")
print("=" * 70)

if not state["documents"]:

    print("No supporting evidence found.")

else:

    for i, doc in enumerate(state["documents"], start=1):

        print(f"\nEvidence {i}")
        print("-" * 70)

        print(f"Source      : {doc.metadata.get('source_file', 'Unknown')}")
        print(f"Page        : {doc.metadata.get('page', 'Unknown')}")

        if "similarity" in doc.metadata:
         print(f"Similarity  : {doc.metadata.get('similarity')}")

        print("\nRelevant Text:\n")

        text = doc.page_content.strip()

        if len(text) > 350:
            text = text[:350] + "..."

        print(text)

        print("\n" + "=" * 70)


print("\nInteraction successfully logged to logs/interactions.csv")


# ----------------------------------------------------
# SUMMARY
# ----------------------------------------------------

print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)

documents = len(state["documents"])

policies = sorted({
    doc.metadata.get("source_file", "Unknown")
    for doc in state["documents"]
})

print(f"Documents Retrieved : {documents}")

print("\nPolicies Used:")

for policy in policies:

    print(f"  • {policy}")

print()

print(f"Final Decision      : {report['status']}")

print(f"Hallucination       : {'YES' if report['hallucination'] else 'NO'}")

print(f"Grounding Score     : {report['grounding_score']}%")

print(
    f"Retrieval Confidence : "
    f"{state['retrieval_score']*100:.1f}%"
)

print(f"Response Time       : {response_time:.2f} sec")

print("=" * 70)