import time
import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted, GoogleAPIError
from app.config import get_settings

settings = get_settings()

genai.configure(api_key=settings.gemini_api_key)

MODEL_NAME = "gemini-flash-latest"


class LLMService:
    """Generates answers using Google Gemini."""

    def __init__(self):
        self.model_name = MODEL_NAME

    def generate_answer(
        self,
        question: str,
        context_chunks: list[dict],
        task_type: str = "qa",
    ) -> str:
        context_parts = []
        for i, chunk in enumerate(context_chunks, 1):
            source = chunk.get("document_filename", "Unknown")
            score = chunk.get("similarity_score", 0)
            context_parts.append(
                f"[Source {i}: {source} (relevance: {score:.2f})]:\n{chunk['content']}"
            )
        context_string = "\n\n---\n\n".join(context_parts)

        user_message = f"""Here is the relevant context retrieved from client documents:

<context>
{context_string}
</context>

Based ONLY on the above context, please answer the following:

{question}

Important:
- Only use information from the provided context
- If the context doesn't contain enough information, say so clearly
- Cite which source(s) you're drawing from
"""
        model = genai.GenerativeModel(
            model_name=MODEL_NAME,
            system_instruction=self._get_system_prompt(task_type),
        )

        # Retry once on rate limit with a short backoff
        for attempt in range(2):
            try:
                response = model.generate_content(user_message)
                return response.text
            except ResourceExhausted as e:
                if attempt == 0:
                    time.sleep(15)
                    continue
                raise RuntimeError(
                    "Gemini API rate limit reached. You are on the free tier — "
                    "please wait a minute and try again, or upgrade to a paid API key."
                ) from e
            except GoogleAPIError as e:
                raise RuntimeError(f"Gemini API error: {str(e)}") from e

    def _get_system_prompt(self, task_type: str) -> str:
        prompts = {
            "qa": "You are an AI assistant for financial advisors. Answer questions accurately and concisely. ONLY use information from the provided context. Always cite your sources. Never make up financial data.",
            "summary": "You are an AI assistant that creates concise portfolio summaries. Summarize key holdings, allocations, and performance. Keep it under 300 words. Only use the provided context.",
            "risk_note": "You are an AI assistant that generates risk assessment notes. Identify risks, categorize them, and provide supporting data. Use professional language. Only use the provided context.",
            "client_email": "You are an AI assistant that helps draft client communications. Write in a professional but warm tone. Reference specific portfolio details. Only use the provided context.",
        }
        return prompts.get(task_type, prompts["qa"])
