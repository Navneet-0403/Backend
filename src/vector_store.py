from langchain_chroma import Chroma


class VectorStore:

    def __init__(self, embedding):

        self.embedding = embedding

    def create(self, chunks):

        db = Chroma.from_documents(
            documents=chunks,
            embedding=self.embedding,
            persist_directory="database"
        )

        return db