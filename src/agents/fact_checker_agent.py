from src.answer_generator import AnswerGenerator


class FactCheckerAgent:

    def __init__(self):

        self.generator = AnswerGenerator()

    def execute(self, state):

        answer = state["answer"].strip().lower()

        # =====================================================
        # CASE 1 : Information Not Found
        # =====================================================

        if answer.startswith("i could not find this information"):

            state["verification"] = "NOT VERIFIED"

            state["fact_explanation"] = (
                "The user's question is outside the scope of the "
                "retrieved insurance policy documents."
            )

            return state

        # =====================================================
        # CASE 2 : Ask Gemini
        # =====================================================

        prompt = f"""
You are a Fact Verification Agent.

Verify whether the ANSWER is completely supported by the CONTEXT.

Return ONLY one of these values:

SUPPORTED

PARTIALLY SUPPORTED

NOT SUPPORTED

Then briefly explain why.

CONTEXT
{state["context"]}

QUESTION
{state["question"]}

ANSWER
{state["answer"]}
"""

        response = self.generator.generate(prompt)

        response = response.strip()

        upper = response.upper()

        if "PARTIALLY SUPPORTED" in upper:

            state["verification"] = "PARTIALLY SUPPORTED"

        elif "NOT SUPPORTED" in upper:

            state["verification"] = "NOT SUPPORTED"

        elif "SUPPORTED" in upper:

            state["verification"] = "SUPPORTED"

        else:

            state["verification"] = "NOT VERIFIED"

        # ---------------------------------------------
        # Remove first line (verification label)
        # ---------------------------------------------

        explanation = response.split("\n", 1)

        if len(explanation) > 1:

            state["fact_explanation"] = explanation[1].strip()

        else:

            state["fact_explanation"] = (
                "No explanation returned by the verification agent."
            )

        return state