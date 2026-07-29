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

        docs = self.db.similarity_search(
            question,
            k=k
        )

        context = ""

        for doc in docs:

            context += doc.page_content + "\n\n"

        return docs, context