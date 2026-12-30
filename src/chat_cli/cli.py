import argparse
from google import genai
from chat_cli.config import FAST_MODEL, load_config, resolve_model


def _print_help(current_model: str) -> None:
    print(f"Active model: {current_model}")
    print("Commands:")
    print("  /help         Show this help message")
    print("  /model        Show the active model")
    print("  /model <id>   Switch model while keeping chat history")
    print(f"  /fast         Switch to {FAST_MODEL}")
    print("  exit / quit   Leave the chat")


def main() -> None:
    api_key, env_default_model = load_config()

    parser = argparse.ArgumentParser(prog="chat-cli")
    parser.add_argument(
        "--model",
        default=None,
        help="Override GEMINI_MODEL for this session",
    )
    args = parser.parse_args()

    current_model = resolve_model(args.model, env_default_model)
    client = genai.Client(api_key=api_key)

    try:
        chat = client.chats.create(model=current_model)
    except Exception as exc:
        raise RuntimeError(f"Failed to initialize chat with model '{current_model}': {exc}") from exc

    print(f"chat-cli ready (model: {current_model}). Commands: /help, /model <id>, /fast, exit")

    while True:
        try:
            user_input = input(f"\n{current_model}> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nBye.")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            print("Bye.")
            break
        if user_input == "/help":
            _print_help(current_model)
            continue
        if user_input == "/model":
            print(f"Current model: {current_model} (usage: /model <model-id>)")
            continue

        if user_input == "/fast":
            user_input = f"/model {FAST_MODEL}"

        if user_input.startswith("/model "):
            target_model = user_input.split(maxsplit=1)[1].strip()
            if not target_model:
                print("Usage: /model <model-id>")
                continue
            try:
                history = chat.get_history()
                new_chat = client.chats.create(model=target_model, history=history)
            except Exception as exc:
                print(f"Failed to switch to '{target_model}': {exc}")
                continue

            chat = new_chat
            current_model = target_model
            print(f"Switched to {current_model} (kept {len(history)} history items).")
            continue

        try:
            response = chat.send_message(user_input)
        except Exception as exc:
            print(f"Request failed: {exc}")
            continue

        print(f"\ngemini> {response.text}")


if __name__ == "__main__":
    main()