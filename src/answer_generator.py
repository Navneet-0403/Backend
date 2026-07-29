from langchain_google_genai import ChatGoogleGenerativeAI
from config import GOOGLE_API_KEY


class AnswerGenerator:

    def __init__(self):

        self.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            google_api_key=GOOGLE_API_KEY,
            temperature=0
        )

    def generate(self, prompt):

        response = self.llm.invoke(prompt)

        # If Gemini returns plain text
        if isinstance(response.content, str):
            return response.content

        # If Gemini returns a list of content blocks
        if isinstance(response.content, list):

            text = ""

            for item in response.content:

                # Dictionary block
                if isinstance(item, dict):
                    text += item.get("text", "")

                # LangChain content object
                elif hasattr(item, "text"):
                    text += item.text

            return text.strip()

        # Fallback
        return str(response.content)

