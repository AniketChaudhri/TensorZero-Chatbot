from support_bot.ui import build_ui


def main() -> None:
    build_ui().launch(server_port=7860)


if __name__ == "__main__":
    main()
