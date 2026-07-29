from src.rag_pipeline import RAGPipeline
from src.prompt_template import PromptTemplate
from src.answer_generator import AnswerGenerator


rag = RAGPipeline()

generator = AnswerGenerator()

question = input("Ask Question: ")

documents, context = rag.retrieve(question)

prompt = PromptTemplate.build(
    context=context,
    question=question
)

answer = generator.generate(prompt)

print("\n" + "=" * 60)
print("ANSWER")
print("=" * 60)

print(answer)

print("\n" + "=" * 60)
print("SOURCES")
print("=" * 60)

for doc in documents:

    print(
        f"{doc.metadata.get('source_file')} "
        f"(Page {doc.metadata.get('page')})"
    )