import os

from strands.models.bedrock import BedrockModel

# Override with MODEL_ID if the default isn't enabled in your account or region.
DEFAULT_MODEL_ID = "us.amazon.nova-2-lite-v1:0"


def load_model() -> BedrockModel:
    """Get Bedrock model client using IAM credentials.

    Set GUARDRAIL_ID (and GUARDRAIL_VERSION, default DRAFT) to put an Amazon Bedrock Guardrail in front of the
    model, so what the Bee hears and what the ghosts say are filtered. See docs/agent-skeleton.md.
    """
    config = {"model_id": os.getenv("MODEL_ID", DEFAULT_MODEL_ID)}
    guardrail_id = os.getenv("GUARDRAIL_ID")
    if guardrail_id:
        config["guardrail_id"] = guardrail_id
        config["guardrail_version"] = os.getenv("GUARDRAIL_VERSION", "DRAFT")
    return BedrockModel(**config)
