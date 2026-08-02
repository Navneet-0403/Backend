import os
from datetime import datetime

import pandas as pd
import matplotlib.pyplot as plt


class Evaluation:

    def __init__(self):

        self.file = "logs/interactions.csv"

        self.df = pd.read_csv(self.file)

        os.makedirs("reports", exist_ok=True)

    def generate_report(self):

        total = len(self.df)

        grounded = len(
            self.df[self.df["Hallucination Status"] == "GROUNDED"]
        )

        hallucinated = len(
            self.df[self.df["Hallucination Status"] == "HALLUCINATED"]
        )

        info_not_found = len(
            self.df[
                self.df["Hallucination Status"] == "INFORMATION NOT FOUND"
            ]
        )

        grounded_rate = grounded / total * 100 if total else 0

        hallucination_rate = hallucinated / total * 100 if total else 0

        avg_retrieval = self.df["Retrieval Score"].mean()

        avg_grounding = self.df["Grounding Score"].mean()

        avg_time = self.df["Response Time (sec)"].mean()

        confidence = self.df["Confidence"].value_counts()

        causes = self.df["Cause"].value_counts()

        print("=" * 70)
        print("PROJECT EVALUATION REPORT")
        print("=" * 70)

        print(f"Total Questions          : {total}")
        print(f"Grounded Answers         : {grounded}")
        print(f"Hallucinated Answers     : {hallucinated}")
        print(f"Information Not Found    : {info_not_found}")

        print()

        print(f"Grounded Rate            : {grounded_rate:.2f}%")
        print(f"Hallucination Rate       : {hallucination_rate:.2f}%")

        print()

        print(f"Average Retrieval Score  : {avg_retrieval:.2f}")
        print(f"Average Grounding Score  : {avg_grounding:.2f}%")
        print(f"Average Response Time    : {avg_time:.2f} sec")

        report = "reports/evaluation_report.txt"

        with open(report, "w", encoding="utf-8") as f:

            f.write("=" * 70 + "\n")
            f.write("PROJECT EVALUATION REPORT\n")
            f.write("=" * 70 + "\n\n")

            f.write(f"Generated : {datetime.now()}\n\n")

            f.write(f"Total Questions : {total}\n")
            f.write(f"Grounded Answers : {grounded}\n")
            f.write(f"Hallucinated Answers : {hallucinated}\n")
            f.write(f"Information Not Found : {info_not_found}\n\n")

            f.write(f"Grounded Rate : {grounded_rate:.2f}%\n")
            f.write(f"Hallucination Rate : {hallucination_rate:.2f}%\n\n")

            f.write(f"Average Retrieval Score : {avg_retrieval:.2f}\n")
            f.write(f"Average Grounding Score : {avg_grounding:.2f}%\n")
            f.write(f"Average Response Time : {avg_time:.2f} sec\n")

        self.create_charts()

        print("\nAnalytics saved inside reports/")

    def create_charts(self):

        # -------------------------------
        # Hallucination Status
        # -------------------------------

        plt.figure(figsize=(6,4))

        self.df["Hallucination Status"].value_counts().plot(kind="bar")

        plt.title("Hallucination Status")

        plt.tight_layout()

        plt.savefig("reports/hallucination_status.png")

        plt.close()

        # -------------------------------
        # Confidence
        # -------------------------------

        plt.figure(figsize=(6,4))

        self.df["Confidence"].value_counts().plot(kind="bar")

        plt.title("Confidence Distribution")

        plt.tight_layout()

        plt.savefig("reports/confidence_distribution.png")

        plt.close()

        # -------------------------------
        # Retrieval Score
        # -------------------------------

        plt.figure(figsize=(8,4))

        plt.plot(
            self.df["Retrieval Score"],
            marker="o"
        )

        plt.title("Retrieval Scores")

        plt.xlabel("Question")

        plt.ylabel("Similarity")

        plt.grid(True)

        plt.tight_layout()

        plt.savefig("reports/retrieval_scores.png")

        plt.close()

        # -------------------------------
        # Grounding Score
        # -------------------------------

        plt.figure(figsize=(8,4))

        plt.plot(
            self.df["Grounding Score"],
            marker="o"
        )

        plt.title("Grounding Scores")

        plt.xlabel("Question")

        plt.ylabel("Grounding")

        plt.grid(True)

        plt.tight_layout()

        plt.savefig("reports/grounding_scores.png")

        plt.close()

        # -------------------------------
        # Response Time
        # -------------------------------

        plt.figure(figsize=(8,4))

        plt.plot(
            self.df["Response Time (sec)"],
            marker="o"
        )

        plt.title("Response Time")

        plt.xlabel("Question")

        plt.ylabel("Seconds")

        plt.grid(True)

        plt.tight_layout()

        plt.savefig("reports/response_time.png")

        plt.close()