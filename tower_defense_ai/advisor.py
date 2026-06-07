from __future__ import annotations
from typing import List
from .env import TowerDefenseEnv
from .ai import TowerDefenseAI
from .search import InternetSearchAgent
from .llm import get_llm

class TowerDefenseAdvisor:
    def __init__(self, env: TowerDefenseEnv, ai: TowerDefenseAI) -> None:
        self.env = env
        self.ai = ai
        self.llm = get_llm()
        self.search_agent = InternetSearchAgent()

    def answer(self, message: str) -> str:
        normalized = message.lower()
        # Si la question implique une recherche ou une stratégie avancée,
        # déléguer au modèle local et fournir un contexte de recherche.
        if any(k in normalized for k in ["internet", "recherche", "strategie", "stratégie", "analyse"]):
            try:
                search_result = self.search_agent.search(message)
                prompt = (
                    f"Contexte de recherche:\n{search_result}\n---\n"
                    f"Environnement: budget={self.env.budget}, vagues={len(self.env.enemies)}\n"
                    f"Question: {message}\nRéponse (en français):"
                )
                return self.llm.generate(prompt)
            except Exception:
                return "Je ne peux pas effectuer de recherche pour le moment, mais je peux répondre localement."
        if any(keyword in normalized for keyword in ["bonjour", "salut", "hello"]):
            return self._greeting()
        if any(keyword in normalized for keyword in ["placement", "placer", "tour", "tours"]):
            return self._advise_towers()
        if any(keyword in normalized for keyword in ["budget", "argent"]):
            return self._advise_budget()
        if any(keyword in normalized for keyword in ["ennemi", "vague", "attaque"]):
            return self._describe_wave()
        if any(keyword in normalized for keyword in ["fort", "forte", "meilleur", "meilleure"]):
            return self._general_strategy()
        if "internet" in normalized or "recherche" in normalized:
            return "Je peux te donner des conseils, mais l'accès internet est limité dans cet environnement."
        return self._fallback()

    def _greeting(self) -> str:
        return (
            "Bonjour ! Je suis ton conseiller tower defense. "
            "Demande-moi un conseil sur les tours, le budget ou la vague actuelle."
        )

    def _advise_towers(self) -> str:
        placements = self.ai.plan_towers(self.env)
        if not placements:
            return "Je te conseille de conserver ton budget et de surveiller la prochaine vague avant de placer des tours."
        placement_lines = [f"{p['name']} à la position {p['position']}" for p in placements]
        return "Voici ma recommandation de tours : " + ", ".join(placement_lines) + "."

    def _advise_budget(self) -> str:
        if self.env.budget <= 0:
            return "Ton budget est épuisé. Attends la fin de la vague pour gagner de la monnaie."
        cheap_tower = min(self.env.tower_types, key=lambda t: t.cost)
        return (
            f"Tu as {self.env.budget} de budget. "
            f"Le meilleur choix pas cher est {cheap_tower.name} à {cheap_tower.cost}."
        )

    def _describe_wave(self) -> str:
        enemies = self.env.wave_info()
        if not enemies:
            return "Il n'y a pas d'ennemis actuellement."
        descriptions = [f"{e['name']} (PV {e['health']}, vitesse {e['speed']})" for e in enemies]
        return "Vague actuelle : " + "; ".join(descriptions) + "."

    def _general_strategy(self) -> str:
        return (
            "Concentre-toi sur des tours qui couvrent bien la piste. "
            "Une tour à longue portée aide à toucher plusieurs ennemis, "
            "mais un bon équilibre coût/dégâts est essentiel."
        )

    def _fallback(self) -> str:
        return (
            "Je ne comprends pas très bien ta question. "
            "Demande-moi par exemple : 'Que dois-je placer ?', 'Quel est mon budget ?', ou 'Parle-moi de la vague'."
        )
