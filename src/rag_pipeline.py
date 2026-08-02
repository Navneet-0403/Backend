from langchain_chroma import Chroma
from src.embeddings import EmbeddingModel


class RAGPipeline:

    def __init__(self):

        embedding = EmbeddingModel().get_embedding()

        self.db = Chroma(
            persist_directory="database",
            embedding_function=embedding
        )

    def retrieve(self, question, k=5):

        results = self.db.similarity_search_with_score(
            question,
            k=k
        )

        documents = []
        context = ""

        highest_similarity = 0.0

        for doc, distance in results:

            documents.append(doc)

            context += doc.page_content + "\n\n"

            # ---------------------------------------
            # Convert distance to normalized score
            # ---------------------------------------

            similarity = 1 / (1 + distance)

            similarity = round(similarity, 3)

            # Save both values for debugging/UI
            doc.metadata["distance"] = round(distance, 3)
            doc.metadata["similarity"] = similarity

            if similarity > highest_similarity:

                highest_similarity = similarity

        return {

            "documents": documents,

            "context": context,

            "highest_score": round(highest_similarity, 3)

        }