import os
from langchain_community.document_loaders import PyPDFLoader


class PDFLoader:

    def __init__(self, data_folder):
        self.data_folder = data_folder

    def load(self):

        documents = []

        for file in os.listdir(self.data_folder):

            if file.endswith(".pdf"):

                pdf_path = os.path.join(self.data_folder, file)

                loader = PyPDFLoader(pdf_path)

                docs = loader.load()

                # Store source file name
                for doc in docs:
                    doc.metadata["source_file"] = file

                documents.extend(docs)

        return documents


if __name__ == "__main__":

    loader = PDFLoader("data")

    docs = loader.load()

    print(f"Total Pages Loaded : {len(docs)}")

    print(docs[0].metadata)