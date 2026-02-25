# app/services/llm_service.py
# Using Ollama (free local LLM) — no API key needed

import requests as http_requests


class LLMService:
    """Generates answers using a local LLM via Ollama."""

    def __init__(self):
        self.model = "llama3.2"
        self.model_name = "llama3.2"
        self.base_url = "http://localhost:11434"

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
                f"[Source {i}: {source} (relevance: {score})]:\n{chunk['content']}"
            )
        context_string = "\n\n---\n\n".join(context_parts)

        system_prompt = self._get_system_prompt(task_type)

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

        response = http_requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": user_message,
                "system": system_prompt,
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()
        return response.json()["response"]

    def _get_system_prompt(self, task_type: str) -> str:
        prompts = {
            "qa": "You are an AI assistant for financial advisors. Answer questions accurately and concisely. ONLY use information from the provided context. Always cite your sources. Never make up financial data.",
            "summary": "You are an AI assistant that creates concise portfolio summaries. Summarize key holdings, allocations, and performance. Keep it under 300 words. Only use the provided context.",
            "risk_note": "You are an AI assistant that generates risk assessment notes. Identify risks, categorize them, and provide supporting data. Use professional language. Only use the provided context.",
            "client_email": "You are an AI assistant that helps draft client communications. Write in a professional but warm tone. Reference specific portfolio details. Only use the provided context.",
        }
        return prompts.get(task_type, prompts["qa"])