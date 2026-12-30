import argparse
from google import genai
from chat_cli.config import FAST_MODEL, load_config, resolve_model


def main() -> None:
    _, env_default_model = load_config()

    parser = argparse.ArgumentParser(prog="chat-cli")
    parser.add_argument(
        "--model",
        default=None,
        help="Override GEMINI_MODEL for this session",
    )
    args = parser.parse_args()

    current_model = resolve_model(args.model, env_default_model)
    client = genai.Client()
    chat = client.chats.create(model=current_model)

    print(f"chat-cli ready (model: {current_model}). Commands: /model <id>, /fast, exit")

    while True:
        try:
            user_input = input("\nyou> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nBye.")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            print("Bye.")
            break

        if user_input == "/fast":
            user_input = f"/model {FAST_MODEL}"

        if user_input.startswith("/model "):
            target_model = user_input.split(maxsplit=1)[1].strip()
            if not target_model:
                print("Usage: /model <model-id>")
                continue
            history = chat.get_history()
            chat = client.chats.create(model=target_model, history=history)
            current_model = target_model
            print(f"Switched to {current_model} (kept {len(history)} history items).")
            continue

        response = chat.send_message(user_input)
        print(f"\ngemini> {response.text}")


if __name__ == "__main__":
    main()