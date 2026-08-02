class ConfidenceLevel:

    @staticmethod
    def calculate(score):

        if score >= 90:
            return "HIGH"

        elif score >= 70:
            return "MEDIUM"

        else:
            return "LOW"