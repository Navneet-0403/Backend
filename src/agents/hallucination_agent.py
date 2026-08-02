import json
import re

from src.answer_generator import AnswerGenerator
from src.utils.scoring import GroundingScore
from src.utils.confidence import ConfidenceLevel


class HallucinationAgent:

    def __init__(self):

        self.generator = AnswerGenerator()

    def execute(self, state):

        answer = state["answer"].strip().lower()

        # =========================================================
        # CASE 1 : Information Not Found
        # =========================================================

        if answer.startswith("i could not find this information"):

            state["hallucination_report"] = {

                "status": "INFORMATION NOT FOUND",

                "grounding_score": 0,

                "confidence": "HIGH",

                "hallucination": False,

                "evidence_found": False,

                "explanation":
                    "The requested information is not available in the retrieved insurance documents.",

                "cause": "OUT_OF_DOMAIN_QUERY",

                "reason":
                    "The user's question is outside the scope of the uploaded insurance policies."

            }

            return state

        # =========================================================
        # CASE 2 : Low Retrieval
        # =========================================================

        if state["retrieval_status"] == "LOW":

            score = GroundingScore.calculate(
                state["retrieval_status"],
                state["verification"]
            )

            state["hallucination_report"] = {

                "status": "INFORMATION NOT FOUND",

                "grounding_score": score,

                "confidence": ConfidenceLevel.calculate(score),

                "hallucination": False,

                "evidence_found": False,

                "explanation":
                    "No sufficiently relevant documents were retrieved.",

                "cause": "LOW_RETRIEVAL",

                "reason":
                    "The retrieved documents are not sufficiently relevant to answer the question."

            }

            return state

        # =========================================================
        # Ask Gemini ONLY for evidence detection
        # =========================================================

        prompt = f"""
You are an Evidence Verification Agent.

Determine ONLY whether the answer is supported by the retrieved context.

Return ONLY valid JSON.

{{
    "evidence_found": true
}}

CONTEXT
{state["context"]}

ANSWER
{state["answer"]}
"""

        response = self.generator.generate(prompt)

        try:

            cleaned = re.sub(
                r"```json|```",
                "",
                response
            ).strip()

            report = json.loads(cleaned)

        except Exception:

            report = {

                "evidence_found": False

            }

        # =========================================================
        # Final Decision
        # =========================================================

        verification = state["verification"]

        if verification == "SUPPORTED":

            status = "GROUNDED"

            hallucination = False

            explanation = (
                "The answer is completely supported by the retrieved insurance documents."
            )

            cause = "NONE"

            reason = (
                "The generated answer is fully supported by the retrieved insurance documents."
            )

        elif verification == "PARTIALLY SUPPORTED":

            status = "PARTIALLY GROUNDED"

            hallucination = True

            explanation = (
                "Some parts of the answer are supported while others are only partially supported."
            )

            cause = "INCOMPLETE_CONTEXT"

            reason = (
                "Some parts of the answer are supported, while others are only partially supported by the retrieved documents."
            )

        elif verification == "NOT SUPPORTED":

            status = "HALLUCINATED"

            hallucination = True

            explanation = (
                "One or more claims in the generated answer are not supported by the retrieved insurance documents."
            )

            cause = "UNSUPPORTED_GENERATION"

            reason = (
                "The answer contains claims that are not supported by the retrieved context."
            )

        else:

            status = "INFORMATION NOT FOUND"

            hallucination = False

            explanation = (
                "No relevant insurance information was retrieved."
            )

            cause = "OUT_OF_DOMAIN_QUERY"

            reason = (
                "The question is outside the scope of the available insurance policies."
            )

        # =========================================================
        # Calculate Grounding Score
        # =========================================================

        score = GroundingScore.calculate(

            state["retrieval_status"],

            verification

        )

        confidence = ConfidenceLevel.calculate(score)

        # =========================================================
        # Final Report
        # =========================================================

        state["hallucination_report"] = {

            "status": status,

            "grounding_score": score,

            "confidence": confidence,

            "hallucination": hallucination,

            "evidence_found": report.get(
                "evidence_found",
                False
            ),

            "explanation": explanation,

            "cause": cause,

            "reason": reason

        }

        return state