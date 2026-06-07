from __future__ import annotations
from typing import List, Dict
from .env import TowerDefenseEnv, TowerType

class TowerDefenseAI:
    def __init__(self) -> None:
        self.weights = {
            "health": 1.0,
            "speed": 1.0,
            "reward": 1.0,
        }
        self.learning_rate = 0.05

    def _score_enemy(self, enemy: Dict[str, float]) -> float:
        return (
            enemy["health"] * self.weights["health"]
            + enemy["speed"] * self.weights["speed"]
            + enemy["reward"] * self.weights["reward"]
        )

    def plan_towers(self, env: TowerDefenseEnv) -> List[Dict[str, int]]:
        enemy_scores = [self._score_enemy(enemy) for enemy in env.wave_info()]
        average_score = sum(enemy_scores) / max(1, len(enemy_scores))
        placements = []
        budget = env.budget
        sorted_towers = sorted(env.tower_types, key=lambda t: t.cost)
        for i, enemy in enumerate(env.wave_info()):
            if budget < sorted_towers[0].cost:
                break
            target_score = self._score_enemy(enemy)
            tower_type = self._choose_tower_for_strength(target_score, env.tower_types)
            position = min(max(int((i + 1) * 4), 0), 20)
            if budget >= tower_type.cost:
                placements.append({"name": tower_type.name, "position": position})
                budget -= tower_type.cost
        if not placements and budget >= sorted_towers[0].cost:
            placements.append({"name": sorted_towers[0].name, "position": 10})
        return placements

    def _choose_tower_for_strength(self, score: float, tower_types: List[TowerType]) -> TowerType:
        if score > 200:
            return max(tower_types, key=lambda t: t.damage)
        if score > 120:
            return max(tower_types, key=lambda t: t.range)
        return min(tower_types, key=lambda t: t.cost)

    def learn(self, success: bool, reward: int, env: TowerDefenseEnv) -> None:
        if success:
            self.weights["health"] += self.learning_rate * 0.5
            self.weights["reward"] += self.learning_rate * 0.5
        else:
            self.weights["speed"] += self.learning_rate * 0.5
        self.weights["health"] = max(0.1, self.weights["health"])
        self.weights["speed"] = max(0.1, self.weights["speed"])
        self.weights["reward"] = max(0.1, self.weights["reward"])
        scaling = 1.0 / (1.0 + abs(reward))
        self.weights = {k: max(0.1, v * scaling) for k, v in self.weights.items()}

    def analyze(self, env: TowerDefenseEnv) -> str:
        diag = [enemy["name"] for enemy in env.wave_info()]
        return f"Analyse: vagues avec {len(diag)} ennemis [{', '.join(diag)}], poids={self.weights}" 
