import gradio as gr

from support_bot.chat import Reply, send_feedback, send_message
from support_bot.settings import ROUTING_CHOICES

MODEL_LABELS = {"gemini_variant": "Gemini 3.6 Flash", "groq_variant": "Groq Llama-3.3-70B"}
EMPTY_INFO = "Start a new conversation."


def message_text(message: dict) -> str:
    content = message["content"]
    if isinstance(content, str):
        return content
    return "".join(part.get("text", "") for part in content)


def format_info(reply: Reply, turns: int) -> str:
    return (
        f"Model:        {MODEL_LABELS.get(reply.variant, reply.variant)}\n"
        f"Variant:      {reply.variant}\n"
        f"Episode ID:   {reply.episode_id}\n"
        f"Inference ID: {reply.inference_id}\n"
        f"Turns:        {turns}"
    )


def on_send(user_message, history, episode_id, routing):
    if not user_message.strip():
        return gr.skip(), gr.skip(), gr.skip(), "", gr.skip()

    messages = [{"role": m["role"], "content": message_text(m)} for m in history]
    messages.append({"role": "user", "content": user_message})

    try:
        reply = send_message(messages, episode_id, ROUTING_CHOICES[routing])
    except Exception as error:
        raise gr.Error(f"Gateway request failed: {error}")

    messages.append({"role": "assistant", "content": reply.text})
    info = format_info(reply, len(messages) // 2)
    return messages, reply.episode_id, reply.inference_id, "", info


def on_feedback(inference_id, satisfied: bool) -> str:
    if inference_id is None:
        return "No response to rate yet."
    try:
        feedback_id = send_feedback(inference_id, satisfied)
    except Exception as error:
        raise gr.Error(f"Feedback failed: {error}")
    rating = "Good" if satisfied else "Bad"
    return f"{rating} rating saved ({feedback_id})"


def on_new_conversation():
    return [], None, None, EMPTY_INFO, ""


def build_ui() -> gr.Blocks:
    with gr.Blocks(title="Support Bot") as demo:
        gr.Markdown("# Support Bot\nPowered by a TensorZero gateway.")

        episode_id = gr.State(None)
        inference_id = gr.State(None)

        with gr.Row():
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(label="Maya", height=450)
                with gr.Row():
                    message = gr.Textbox(
                        placeholder="Ask about courses, technical issues, billing...",
                        show_label=False,
                        scale=4,
                    )
                    send = gr.Button("Send", variant="primary", scale=1)
                new_conversation = gr.Button("New conversation", size="sm")

            with gr.Column(scale=2):
                info = gr.Textbox(EMPTY_INFO, label="Gateway info", lines=6, interactive=False)
                routing = gr.Dropdown(
                    list(ROUTING_CHOICES),
                    value=next(iter(ROUTING_CHOICES)),
                    label="Model routing",
                )
                with gr.Row():
                    good = gr.Button("Good response", variant="primary")
                    bad = gr.Button("Bad response", variant="stop")
                feedback_status = gr.Textbox(label="Feedback", interactive=False)
                gr.Markdown("[Open TensorZero UI](http://localhost:4000)")

        gr.on(
            triggers=[send.click, message.submit],
            fn=on_send,
            inputs=[message, chatbot, episode_id, routing],
            outputs=[chatbot, episode_id, inference_id, message, info],
        )
        good.click(lambda i: on_feedback(i, True), inputs=inference_id, outputs=feedback_status)
        bad.click(lambda i: on_feedback(i, False), inputs=inference_id, outputs=feedback_status)
        new_conversation.click(
            on_new_conversation,
            outputs=[chatbot, episode_id, inference_id, info, feedback_status],
        )

    return demo
