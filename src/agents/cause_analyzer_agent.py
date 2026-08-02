class CauseAnalyzerAgent:

    def __init__(self):
        pass

    def execute(self, state):

        report = state["hallucination_report"]

        status = report["status"]

        # ---------------------------------
        # INFORMATION NOT FOUND
        # ---------------------------------

        if status == "INFORMATION NOT FOUND":

            report["cause"] = "OUT_OF_DOMAIN_QUERY"

            report["reason"] = (
                "No relevant insurance documents were "
                "retrieved for this question."
            )

        # ---------------------------------
        # HALLUCINATED
        # ---------------------------------

        elif status == "HALLUCINATED":

            report["cause"] = "UNSUPPORTED_GENERATION"

            report["reason"] = (
                "The answer contains claims that are "
                "not supported by the retrieved context."
            )

        # ---------------------------------
        # PARTIALLY GROUNDED
        # ---------------------------------

        elif status == "PARTIALLY GROUNDED":

            report["cause"] = "INCOMPLETE_CONTEXT"

            report["reason"] = (
                "Some parts of the answer are supported, "
                "while others are missing or only partially "
                "supported by the retrieved documents."
            )

        # ---------------------------------
        # GROUNDED
        # ---------------------------------

        elif status == "GROUNDED":

            report["cause"] = "NONE"

            report["reason"] = (
                "The generated answer is fully supported "
                "by the retrieved insurance documents."
            )

        # ---------------------------------
        # ERROR
        # ---------------------------------

        else:

            report["cause"] = "UNKNOWN"

            report["reason"] = (
                "Unable to determine the cause."
            )

        state["hallucination_report"] = report

        return state