import csv
import os
from datetime import datetime


class Logger:

    def __init__(self):

        os.makedirs("logs", exist_ok=True)

        self.file = "logs/interactions.csv"

        if not os.path.exists(self.file):

            with open(self.file, "w", newline="", encoding="utf-8") as f:

                writer = csv.writer(f)

                writer.writerow([
                    "Timestamp",
                    "Question",
                    "Answer",
                    "Retrieval Score",
                    "Retrieval Status",
                    "Verification",
                    "Hallucination Status",
                    "Grounding Score",
                    "Confidence",
                    "Cause",
                    "Hallucination Explanation",
                    "Response Time (sec)",
                    "Sources"
                ])

    def save(self, state, response_time):

        sources = []

        for doc in state["documents"]:

            source = doc.metadata.get("source_file", "Unknown")

            if source not in sources:
                sources.append(source)

        with open(self.file, "a", newline="", encoding="utf-8") as f:

            writer = csv.writer(f)

            writer.writerow([

                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),

                state["question"],

                state["answer"],

                round(state["retrieval_score"], 3),

                state["retrieval_status"],

                state["verification"],

                state["hallucination_report"]["status"],

                state["hallucination_report"]["grounding_score"],

                state["hallucination_report"]["confidence"],

                state["hallucination_report"]["cause"],

                state["hallucination_report"]["explanation"],

                round(response_time, 2),

                ", ".join(sources)

            ])