"""What the shared steps need: the model client and the git state saved with each result."""

import os
import subprocess

import instructor
from dotenv import load_dotenv

FAL_OPENAI_URL = "https://fal.run/openrouter/router/openai/v1"


def make_client(model: str):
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


def git_state() -> dict:
    def git(*args: str) -> str:
        try:
            return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return ""

    return {"commit": git("rev-parse", "--short", "HEAD"), "uncommitted_changes": bool(git("status", "--porcelain"))}
