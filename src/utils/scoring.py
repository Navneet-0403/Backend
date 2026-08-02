class GroundingScore:

    @staticmethod
    def calculate(retrieval_status, verification):

        retrieval_scores = {
            "HIGH": 40,
            "MEDIUM": 25,
            "LOW": 0
        }

        fact_scores = {
            "SUPPORTED": 60,
            "PARTIALLY SUPPORTED": 40,
            "NOT SUPPORTED": 10,
            "NOT VERIFIED": 0
        }

        retrieval = retrieval_scores.get(
            retrieval_status,
            0
        )

        fact = fact_scores.get(
            verification,
            0
        )

        return retrieval + fact