"""Optional structured HTTP adapter returning strict JSON objects."""
import json
import math
import os
from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from .model_protocol import ModelAdapterError

MAX_RESPONSE_BYTES = 1_000_000


class Transport(Protocol):
    def __call__(self, request: Request, timeout: float) -> bytes:
        """Execute one HTTP request and return its response body."""
        ...


def _urllib_transport(request: Request, timeout: float) -> bytes:
    with urlopen(request, timeout=timeout) as response:
        return response.read(MAX_RESPONSE_BYTES + 1)


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ModelAdapterError(f"duplicate model JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ModelAdapterError(f"non-finite model number {value!r} is not allowed")


def _decode_object(text: str, label: str) -> Mapping[str, Any]:
    try:
        value = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as error:
        raise ModelAdapterError(f"{label} is not valid JSON") from error
    if not isinstance(value, dict):
        raise ModelAdapterError(f"{label} must be a JSON object")
    return value


@dataclass(frozen=True)
class HttpJsonModel:
    endpoint: str
    model: str
    api_key: str | None = field(default=None, repr=False)
    timeout: float = 30.0
    transport: Transport = _urllib_transport

    def __post_init__(self) -> None:
        parsed = urlsplit(self.endpoint)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.netloc
            or parsed.query
            or parsed.fragment
            or parsed.username
            or parsed.password
        ):
            raise ModelAdapterError("endpoint must be a plain HTTP(S) URL")
        if not self.model.strip():
            raise ModelAdapterError("model name must not be empty")
        if not math.isfinite(self.timeout) or self.timeout <= 0:
            raise ModelAdapterError("timeout must be positive and finite")

    @classmethod
    def from_environment(
        cls,
        environment: Mapping[str, str] | None = None,
    ) -> "HttpJsonModel":
        values = os.environ if environment is None else environment
        try:
            endpoint = values["HACKORBIT_LLM_ENDPOINT"]
            model = values["HACKORBIT_LLM_MODEL"]
        except KeyError as error:
            raise ModelAdapterError(
                "HACKORBIT_LLM_ENDPOINT and HACKORBIT_LLM_MODEL are required"
            ) from error
        return cls(endpoint, model, values.get("HACKORBIT_LLM_API_KEY"))

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> Mapping[str, Any]:
        body = json.dumps({
            "model": self.model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }).encode("utf-8")
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = Request(
            self.endpoint,
            data=body,
            headers=headers,
            method="POST",
        )
        try:
            raw = self.transport(request, self.timeout)
        except ModelAdapterError:
            raise
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            raise ModelAdapterError(f"model request failed: {error}") from error
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ModelAdapterError("model response exceeds the size limit")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as error:
            raise ModelAdapterError("model response must be UTF-8") from error
        payload = _decode_object(text, "model response")
        try:
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise ModelAdapterError("model response has no message content") from error
        if not isinstance(content, str):
            raise ModelAdapterError("model message content must be a string")
        return _decode_object(content, "model message content")
