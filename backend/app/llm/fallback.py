# Client de secours sans cle API : permet de faire tourner le backend meme hors-ligne
# On branchera la vraie API Gemini sur la branche feat/llm
class FallbackLLMClient:
    def format_question(
        self, code_snippet: str, raw_prompt: str, computed_answer: str
    ) -> dict:
        # On construit 4 choix uniques en gardant toujours la bonne reponse calculee
        candidates = [computed_answer, "None", "0", "ValueError", "TypeError", "[]"]
        choices: list[str] = []
        for item in candidates:
            if item not in choices:
                choices.append(item)
            if len(choices) == 4:
                break
        return {
            "text": raw_prompt,
            "choices": choices,
            "correct_answer": computed_answer,
        }

    def generate_explanation(self, report_facts: dict) -> str:
        scores = report_facts["scores"]
        return (
            f"Rapport généré (tests : {scores['tests']}, "
            f"questions : {scores['questions']}, défi : {scores['challenge']}). "
            "L'explication détaillée sera enrichie sur la branche feat/llm."
        )
