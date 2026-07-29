from langchain_chroma import Chroma
from src.embeddings import EmbeddingModel

embedding = EmbeddingModel().get_embedding()

db = Chroma(
    persist_directory="database",
    embedding_function=embedding
)

print("Total Documents in Database:", db._collection.count())