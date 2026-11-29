import os

from strands.models.bedrock import BedrockModel

# Override with MODEL_ID if the default isn't enabled in your account or region.
DEFAULT_MODEL_ID = "us.amazon.nova-2-lite-v1:0"


def load_model() -> BedrockModel:
    """Get Bedrock model client using IAM credentials."""
    return BedrockModel(model_id=os.getenv("MODEL_ID", DEFAULT_MODEL_ID))
