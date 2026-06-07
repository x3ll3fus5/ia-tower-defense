from __future__ import annotations
from typing import Optional
import os

try:
    from transformers import pipeline, AutoModelForCausalLM, AutoTokenizer
    HAS_TRANSFORMERS = True
except Exception:
    HAS_TRANSFORMERS = False

try:
    import openai
    HAS_OPENAI = True
except Exception:
    HAS_OPENAI = False


class LocalLLM:
    """Wrapper minimal pour un modèle local via `transformers`.

    Si `transformers` n'est pas installé ou que le modèle ne peut pas
    être chargé, on retourne une réponse de secours simple.
    """

    def __init__(self, model_name: Optional[str] = None) -> None:
        self.model_name = model_name or os.environ.get("LOCAL_LLM", "distilgpt2")
        self.generator = None
        if HAS_TRANSFORMERS:
            try:
                tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                model = AutoModelForCausalLM.from_pretrained(self.model_name)
                device = 0 if os.environ.get("USE_CUDA") else -1
                self.generator = pipeline("text-generation", model=model, tokenizer=tokenizer, device=device)
            except Exception:
                self.generator = None

    def generate(self, prompt: str, max_length: int = 150) -> str:
        if self.generator:
            try:
                out = self.generator(prompt, max_length=max_length, do_sample=True, top_k=50, top_p=0.95, num_return_sequences=1)
                text = out[0]["generated_text"]
                # Retourner le texte généré (enlever le prompt si répété)
                if text.startswith(prompt):
                    return text[len(prompt):].strip()
                return text.strip()
            except Exception:
                return self._simple_reply(prompt)
        return self._simple_reply(prompt)

    def _simple_reply(self, prompt: str) -> str:
        p = prompt.lower()
        if "budget" in p:
            return "Ton budget actuel est disponible dans l'environnement de jeu."
        if "placer" in p or "placement" in p or "tour" in p:
            return "Place des tours près des sections où les ennemis ralentissent ou se regroupent."
        if "vague" in p or "ennemi" in p:
            return "Analyse basique : plusieurs ennemis, favorise les tours à zone ou à portée."
        return "Désolé — le modèle local n'est pas disponible, essaie d'installer `transformers` ou d'utiliser une API." 


_GLOBAL_LLM: Optional[LocalLLM] = None


def get_llm() -> LocalLLM:
    global _GLOBAL_LLM
    if _GLOBAL_LLM is None:
        # Si une clé API est fournie et que le package openai est installé,
        # utiliser l'API distante via OpenAIClient. Sinon, utiliser le local.
        if os.environ.get("OPENAI_API_KEY") and HAS_OPENAI:
            _GLOBAL_LLM = OpenAIClient(api_key=os.environ.get("OPENAI_API_KEY"))
        else:
            _GLOBAL_LLM = LocalLLM()
    return _GLOBAL_LLM


class OpenAIClient:
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo") -> None:
        self.api_key = api_key
        self.model = model
        openai.api_key = api_key

    def generate(self, prompt: str, max_length: int = 150) -> str:
        try:
            # Utilise ChatCompletion si disponible
            if hasattr(openai, "ChatCompletion"):
                resp = openai.ChatCompletion.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens= max_length // 2,
                    temperature=0.7,
                )
                return resp.choices[0].message.content.strip()
            else:
                resp = openai.Completion.create(
                    model=self.model,
                    prompt=prompt,
                    max_tokens=max_length // 2,
                    temperature=0.7,
                )
                return resp.choices[0].text.strip()
        except Exception:
            return "Erreur lors de l'appel à l'API OpenAI."
