# support-bot

A customer support chatbot whose prompt, model routing and feedback live in a TensorZero gateway.

## Setup

```
cp .env.example .env    # add your API keys
uv sync
```

## Run

Start the gateway stack, then the app:

```
docker compose up -d --wait
uv run support-bot
```

| URL | Service |
|---|---|
| http://localhost:7860 | Chatbot |
| http://localhost:3000 | TensorZero gateway |
| http://localhost:4000 | TensorZero UI |

Stop the stack with `docker compose down` (add `-v` to also delete stored data).

## Configuration

- `config/support_system.minijinja`: the system prompt
- `config/tensorzero.toml`: variants, routing weights and the feedback metric

After editing either file, run `docker compose restart gateway`.

## Layout

```
src/support_bot/
├── settings.py   gateway URL and routing choices
├── chat.py       inference and feedback calls
├── ui.py         Gradio interface
└── __main__.py   entry point
```
