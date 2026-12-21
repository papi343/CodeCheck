from typing import Protocol


# Interface commune pour le LLM (Gemini, Groq ou Fallback sans cle API)
class LLMClient(Protocol):
    def format_question(
        self, code_snippet: str, raw_prompt: str, computed_answer: str
    ) -> dict: ...

    def generate_explanation(self, report_facts: dict) -> str: ...
