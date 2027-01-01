"""Provider-neutral boundary for untrusted structured model output."""
from typing import Any, Mapping, Protocol


class ModelAdapterError(RuntimeError):
    """A model response could not be obtained or decoded safely."""


class JsonModel(Protocol):
    """Return a JSON object; callers must validate every field before use."""

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> Mapping[str, Any]:
        """Return one structured model response or raise ModelAdapterError."""
        ...
