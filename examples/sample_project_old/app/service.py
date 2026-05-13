import logging

logger = logging.getLogger(__name__)


class LLMClient:
    def complete(self, prompt: str) -> str:
        logger.info("Generating response")
        return prompt.upper()


def generate_response(user_prompt: str) -> str:
    client = LLMClient()
    return client.complete(user_prompt)
