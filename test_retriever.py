from src.rag_pipeline import RAGPipeline

rag = RAGPipeline()

question = input("Ask a Question: ")

results = rag.retrieve(question)

print("\n" + "=" * 60)
print("Retrieved Documents")
print("=" * 60)

for i, doc in enumerate(results, start=1):

    print(f"\nResult {i}")

    print(f"Source : {doc.metadata.get('source_file')}")

    print(f"Page   : {doc.metadata.get('page')}")

    print("-" * 60)

    print(doc.page_content[:400])

    print("-" * 60)