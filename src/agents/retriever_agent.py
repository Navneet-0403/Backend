from src.rag_pipeline import RAGPipeline


class RetrieverAgent:

    def __init__(self):

        self.rag = RAGPipeline()

    def execute(self, question):

        result = self.rag.retrieve(question)

        state = {

            "question": question,

            "documents": result["documents"],

            "context": result["context"],

            "retrieval_score": result["highest_score"],

            "retrieval_status": "",

            "documents_retrieved": len(result["documents"])

        }

        return state