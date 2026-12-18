from dataclasses import dataclass
from functools import cache
from uuid import UUID

from tensorzero import TensorZeroGateway, Text

from support_bot.settings import FEEDBACK_METRIC, FUNCTION_NAME, GATEWAY_URL


@dataclass
class Reply:
    text: str
    variant: str
    episode_id: UUID
    inference_id: UUID


@cache
def client() -> TensorZeroGateway:
    return TensorZeroGateway.build_http(gateway_url=GATEWAY_URL)


def send_message(
    messages: list[dict],
    episode_id: UUID | None = None,
    variant: str | None = None,
) -> Reply:
    result = client().inference(
        function_name=FUNCTION_NAME,
        input={"messages": messages},
        episode_id=episode_id,
        variant_name=variant,
    )
    text = "".join(block.text for block in result.content if isinstance(block, Text))
    return Reply(
        text=text,
        variant=result.variant_name,
        episode_id=result.episode_id,
        inference_id=result.inference_id,
    )


def send_feedback(inference_id: UUID, satisfied: bool) -> UUID:
    response = client().feedback(
        metric_name=FEEDBACK_METRIC,
        value=satisfied,
        inference_id=inference_id,
    )
    return response.feedback_id
