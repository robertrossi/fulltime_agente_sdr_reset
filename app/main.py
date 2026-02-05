from dotenv import load_dotenv
load_dotenv()


from orchestrator import ConversationOrchestrator


def main():
    orq = ConversationOrchestrator()

    print("Agente:", orq.start())

    while True:
        user = input("Lead: ")
        reply = orq.handle_message(user)
        print("Agente:", reply)

        if orq.state.stage != "qualificando":
            break


if __name__ == "__main__":
    main()
