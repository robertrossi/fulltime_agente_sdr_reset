from agents.flow_agent import LeadFlowAgent


def run_cli():

    print("\n🚀 SDR Lead Qualification Engine\n")

    agent = LeadFlowAgent()

    print("SDR:", agent.start())

    while True:

        user_input = input("Você: ")

        if user_input.lower() in ["sair", "exit", "quit"]:
            print("\nEncerrando sessão.\n")
            break

        resposta = agent.process(user_input)

        print("SDR:", resposta)

        # Se chegou no final, encerra automaticamente
        if "Obrigado por responder" in resposta:
            print("\nSessão finalizada.\n")
            break


if __name__ == "__main__":
    run_cli()
