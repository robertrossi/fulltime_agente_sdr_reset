from orchestrator import ConversationOrchestrator


def main():
    orchestrator = ConversationOrchestrator()

    # Primeira pergunta
    print(orchestrator.start())

    while True:
        user_input = input("> ")

        response = orchestrator.handle_message(user_input)
        print(response)

        # 🔚 Encerra após decisão final
        if orchestrator.index >= len(orchestrator.questions):
            break


if __name__ == "__main__":
    main()
