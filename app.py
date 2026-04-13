from agents.main_agent import run_agent
from utils.scratchpad import init_scratchpad, compress_scratchpad


def run_turn(n, scratchpad):
    query = input(f"\n🧑 Enter Query {n} (type 'exit' to stop): ").strip()

    if query.lower() == "exit":
        print("\n✅ Session ended.")
        return

    answer, new_sp = run_agent(query, scratchpad)
    updated_sp = compress_scratchpad(scratchpad, new_sp)

    print("\n🤖 Answer:")
    print(answer)

    print("\n🧠 Updated Scratchpad:")
    print(updated_sp)

    # ✅ Stop if complete
    if updated_sp.get("status") == "complete":
        print("\n🎉 Task Completed Successfully!")
        return

    # ✅ Safety guard
    if n >= 25:
        print("\n⚠️ Max turns reached. Stopping to prevent degradation.")
        return

    run_turn(n + 1, updated_sp)


def main():
    print("🚀 Stateless Multi-Turn Agent (Non-Degrading) Ready\n")

    scratchpad = init_scratchpad()
    run_turn(1, scratchpad)


if __name__ == "__main__":
    main()