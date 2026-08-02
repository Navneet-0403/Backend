from src.answer_generator import AnswerGenerator


class AnswerAgent:

    def __init__(self):

        self.generator = AnswerGenerator()

    def execute(self, state):

        score = state["retrieval_score"]

        # ----------------------------------------------------
        # Retrieval Confidence
        # ----------------------------------------------------

        if score >= 0.65:

            state["retrieval_status"] = "HIGH"

        elif score >= 0.40:

            state["retrieval_status"] = "MEDIUM"

        else:

            state["retrieval_status"] = "LOW"

            state["answer"] = (
                "I could not find this information "
                "in the provided insurance policies."
            )

            return state

        # ----------------------------------------------------
        # Strict RAG Prompt
        # ----------------------------------------------------

        prompt = f"""
You are an AI Insurance Policy Assistant.

Your ONLY source of knowledge is the retrieved insurance policy context.

==================================================
STRICT RULES
==================================================

1. Answer ONLY using the retrieved context.

2. Never use outside knowledge.

3. Never guess.

4. Never infer missing information.

5. Never combine unrelated policy statements.

6. Never rewrite policy meanings.

7. If the answer is NOT explicitly present in the context,
reply EXACTLY:

"I could not find this information in the provided insurance policies."

8. If multiple insurance policies are used,
mention that the answer is based on multiple retrieved policies.

9. Use bullet points whenever possible.

10. Keep the answer concise and factual.

==================================================
QUESTION
==================================================

{state["question"]}

==================================================
RETRIEVED CONTEXT
==================================================

{state["context"]}

==================================================
ANSWER
==================================================
"""

        answer = self.generator.generate(prompt)

        state["answer"] = answer.strip()

        return state