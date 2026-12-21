"""The tagger for the second try (iteration_log.md): its own copy.

Nothing here is used by the first try, and it uses nothing of the first try."""

import os
from pathlib import Path

import instructor
from dotenv import load_dotenv

from .schema import Listing

PROMPTS = Path(__file__).parent / "prompts"
# "fal/<model>" runs the model through fal's OpenAI-compatible OpenRouter endpoint,
# billed to FAL_KEY. Anything else goes to instructor.from_provider (e.g. "google/gemini-3.8-flash").
DEFAULT_MODEL = "fal/google/gemini-3.8-flash"
DEFAULT_PROMPT = "tagger_2_v19"  # what each version changed: iteration_log.md
# Low, so two runs of one prompt agree and a change in score comes from the prompt, not chance
# (the v11 rerun at 0.7 moved D1 16 -> 8). The judge still runs lower, at 0 (the brief: judge
# temperature below the generator's). 0.7 until tagger_2_v14's second pair of runs, 2026-12-20.
DEFAULT_TEMPERATURE = 0.2
FAL_OPENAI_URL = "https://fal.run/openrouter/router/openai/v1"


def load_prompt(name: str = DEFAULT_PROMPT) -> str:
    return (PROMPTS / f"{name}.txt").read_text()


def make_client(model: str = DEFAULT_MODEL):
    """Returns (client, model name to send)."""
    load_dotenv()
    if model.startswith("fal/"):
        from openai import OpenAI

        openai_client = OpenAI(
            base_url=FAL_OPENAI_URL,
            api_key="not-needed",  # fal reads the key from the Authorization header
            default_headers={"Authorization": f"Key {os.environ['FAL_KEY']}"},
            timeout=180,  # a stuck call fails and is retried instead of hanging (the default is 10 minutes)
        )
        return instructor.from_openai(openai_client, mode=instructor.Mode.JSON), model.removeprefix("fal/")
    return instructor.from_provider(model), None


def tag_image(
    client, image_path: Path, prompt: str, model: str | None = None, temperature: float = DEFAULT_TEMPERATURE, max_retries: int = 2
) -> tuple[Listing, str, dict]:
    """One model call. Instructor validates the answer against Listing and asks the
    model again (up to max_retries) when it breaks a rule, such as an empty category.

    Returns the listing, the model's raw response text and the token usage."""
    extra = {"model": model} if model else {}
    listing, completion = client.chat.completions.create_with_completion(
        **extra,
        response_model=Listing,
        max_retries=max_retries,
        temperature=temperature,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": ["Write the listing for this design.", instructor.Image.from_path(str(image_path))]},
        ],
    )
    raw, usage = "", {}
    try:
        raw = completion.choices[0].message.content or ""
        usage = completion.usage.model_dump() if completion.usage else {}
    except AttributeError:  # non-OpenAI-shaped providers
        raw = str(completion)
    return listing, raw, usage
