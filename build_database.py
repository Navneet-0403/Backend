from src.pdf_loader import PDFLoader
from src.text_splitter import TextSplitter
from src.embeddings import EmbeddingModel
from src.vector_store import VectorStore


print("=" * 50)
print("Loading Insurance PDFs...")
print("=" * 50)

loader = PDFLoader("data")

documents = loader.load()

print(f"Pages Loaded : {len(documents)}")


print("\nSplitting Documents...")

splitter = TextSplitter()

chunks = splitter.split(documents)

print(f"Chunks Created : {len(chunks)}")


print("\nCreating Embeddings...")

embedding = EmbeddingModel().get_embedding()


print("\nBuilding Chroma Database...")

db = VectorStore(embedding).create(chunks)


print("\nDatabase Created Successfully!")
print("=" * 50)