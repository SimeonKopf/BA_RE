"""OpenAI-API Wrapper mit Seed-Support und strukturiertem Logging.

Kein LangChain — direkte OpenAI-SDK-Nutzung (Designentscheidung, siehe Kapitel 4).
"""

import logging
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self, model: str, temperature: float, top_p: float,
                 max_tokens: int, seed: int):
        self.client = OpenAI()
        self.model = model
        self.temperature = temperature
        self.top_p = top_p
        self.max_tokens = max_tokens
        self.seed = seed

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        logger.debug(
            "LLM call: model=%s, temp=%.1f, seed=%s",
            self.model, self.temperature, self.seed
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=self.temperature,
            top_p=self.top_p,
            max_tokens=self.max_tokens,
            seed=self.seed,
        )

        content = response.choices[0].message.content.strip()
        logger.debug("LLM response: %s", content[:100])
        return content

    def with_seed(self, seed: int) -> "LLMClient":
        return LLMClient(
            model=self.model,
            temperature=self.temperature,
            top_p=self.top_p,
            max_tokens=self.max_tokens,
            seed=seed,
        )
