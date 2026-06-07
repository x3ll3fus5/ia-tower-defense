from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
import random

TRACK_LENGTH = 20

@dataclass
class EnemyType:
    name: str
    health: int
    speed: float
    reward: int

@dataclass
class TowerType:
    name: str
    damage: int
    range: int
    cost: int
    rate: float

@dataclass
class Tower:
    type: TowerType
    position: int

@dataclass
class Enemy:
    type: EnemyType
    health: int
    position: float = 0.0

    def is_alive(self) -> bool:
        return self.health > 0

    def advance(self) -> None:
        self.position += self.type.speed

class TowerDefenseEnv:
    def __init__(self) -> None:
        self.enemy_types = [
            EnemyType("Gobelin", health=50, speed=1.5, reward=10),
            EnemyType("Orc", health=120, speed=1.0, reward=20),
            EnemyType("Dragon", health=220, speed=0.7, reward=40),
        ]
        self.tower_types = [
            TowerType("Canon", damage=40, range=5, cost=80, rate=1.0),
            TowerType("Flamme", damage=25, range=4, cost=60, rate=1.5),
            TowerType("Gel", damage=15, range=6, cost=45, rate=1.2),
        ]
        self.reset()

    def reset(self) -> None:
        self.budget = 200
        self.wave = 1
        self.enemies: List[Enemy] = []
        self.towers: List[Tower] = []
        self.score = 0
        self._spawn_wave(self.wave)

    def _spawn_wave(self, wave_number: int) -> None:
        self.enemies = []
        for i in range(3 + wave_number):
            enemy_type = random.choice(self.enemy_types)
            enemy = Enemy(type=enemy_type, health=enemy_type.health)
            self.enemies.append(enemy)

    def place_tower(self, tower_type_name: str, position: int) -> bool:
        tower_type = next((t for t in self.tower_types if t.name == tower_type_name), None)
        if tower_type is None:
            return False
        if position < 0 or position > TRACK_LENGTH:
            return False
        if self.budget < tower_type.cost:
            return False
        self.towers.append(Tower(type=tower_type, position=position))
        self.budget -= tower_type.cost
        return True

    def simulate(self) -> Tuple[bool, int]:
        reward = 0
        while any(enemy.is_alive() and enemy.position < TRACK_LENGTH for enemy in self.enemies):
            for tower in self.towers:
                targets = [e for e in self.enemies if e.is_alive() and abs(e.position - tower.position) <= tower.type.range]
                if targets:
                    enemy = min(targets, key=lambda e: e.health)
                    enemy.health -= tower.type.damage
            for enemy in self.enemies:
                if enemy.is_alive():
                    enemy.advance()
            for enemy in self.enemies:
                if enemy.is_alive() and enemy.position >= TRACK_LENGTH:
                    reward -= enemy.type.reward
                    enemy.health = 0
        for enemy in self.enemies:
            if enemy.health <= 0:
                reward += enemy.type.reward
        success = all(not (enemy.is_alive() and enemy.position >= TRACK_LENGTH) for enemy in self.enemies)
        self.score += reward
        return success, reward

    def wave_info(self) -> List[Dict[str, float]]:
        return [
            {
                "name": enemy.type.name,
                "health": enemy.type.health,
                "speed": enemy.type.speed,
                "reward": enemy.type.reward,
            }
            for enemy in self.enemies
        ]

    def summary(self) -> Dict[str, object]:
        return {
            "wave": self.wave,
            "budget": self.budget,
            "towers": [(tower.type.name, tower.position) for tower in self.towers],
            "score": self.score,
            "enemies": self.wave_info(),
        }
