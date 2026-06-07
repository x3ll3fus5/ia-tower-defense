from tower_defense_ai.env import TowerDefenseEnv
from tower_defense_ai.ai import TowerDefenseAI
from tower_defense_ai.advisor import TowerDefenseAdvisor
from tower_defense_ai.search import InternetSearchAgent

def chat_loop(env: TowerDefenseEnv, advisor: TowerDefenseAdvisor) -> None:
    print("=== Mode conversationnel ===")
    print("Tape une question en français, par exemple :\n - 'Que dois-je placer ?'\n - 'Quel est mon budget ?'\n - 'Parle-moi de la vague'\n - 'quitter' pour terminer.")
    print("---")
    while True:
        message = input("Toi> ").strip()
        if not message:
            continue
        if message.lower() in ("quitter", "exit", "stop", "bye"):
            print("Conseiller> À bientôt !")
            break
        response = advisor.answer(message)
        print(f"Conseiller> {response}")


def main() -> None:
    env = TowerDefenseEnv()
    ai = TowerDefenseAI()
    advisor = TowerDefenseAdvisor(env, ai)
    search = InternetSearchAgent()

    print("=== IA Tower Defense ===")
    print("Description: analyse les vagues, place des tours et te conseille en mode conversationnel.")
    print("---")

    env.reset()
    print(f"Vague initiale: budget={env.budget}, {len(env.enemies)} ennemis")
    chat_loop(env, advisor)

    query = "tower defense strategy"
    result = search.search(query)
    print("---")
    print(f"Recherche internet simulée pour '{query}':")
    print(result)

if __name__ == "__main__":
    main()
