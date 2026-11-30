"""Provider and role→model routing.

Credentials are read from an explicit source (environment or the user's existing
credential store) and handed to the worker process through an environment
variable only. They are never written to a request, evidence file, audit log, or
commit, and never printed.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

from .errors import Blocked, Rejected

API_KEY_ENV = "OPENSPEC_MODEL_API_KEY"


@dataclass
class ProviderConfig:
    provider: str
    model: str
    base_url: str | None = None
    api_key: str | None = None
    source: str = ""

    def safe(self) -> dict:
        return {
            "provider": self.provider, "model": self.model,
            "base_url": self.base_url, "source": self.source,
            "credential": "env" if self.api_key else "none",
        }

    def child_env(self, base: dict | None = None) -> dict:
        env = dict(base if base is not None else os.environ)
        if self.api_key:
            env[API_KEY_ENV] = self.api_key
        else:
            env.pop(API_KEY_ENV, None)
        return env

    def override(self, **kwargs) -> "ProviderConfig":
        return ProviderConfig(
            provider=kwargs.get("provider") or self.provider,
            model=kwargs.get("model") or self.model,
            base_url=kwargs.get("base_url") or self.base_url,
            api_key=kwargs.get("api_key") or self.api_key,
            source=self.source,
        )


def _from_env() -> ProviderConfig | None:
    provider = os.environ.get("OPENSPEC_MODEL_PROVIDER")
    model = os.environ.get("OPENSPEC_MODEL_ID")
    if not provider or not model:
        return None
    return ProviderConfig(
        provider=provider, model=model,
        base_url=os.environ.get("OPENSPEC_MODEL_BASE_URL") or None,
        api_key=os.environ.get(API_KEY_ENV) or None,
        source="environment",
    )


def _from_file(path: Path) -> ProviderConfig:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    key = data.get("apiKey")
    key_env = data.get("apiKeyEnv")
    if not key and key_env:
        key = os.environ.get(key_env)
    if not data.get("provider") or not data.get("model"):
        raise Rejected(f"provider config missing provider/model: {path}")
    return ProviderConfig(
        provider=data["provider"], model=data["model"],
        base_url=data.get("baseUrl") or data.get("baseURL") or None,
        api_key=key or None,
        source=f"file:{path}",
    )


def _from_zcode(name: str) -> ProviderConfig:
    """Read the user's existing ZCode provider entry (credential store)."""
    path = Path.home() / ".zcode" / "v2" / "config.json"
    if not path.exists():
        raise Blocked(f"credential store not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    entry = next((v for v in data.get("provider", {}).values() if v.get("name") == name), None)
    if not entry:
        raise Blocked(f"provider {name!r} not configured in the credential store")
    options = entry.get("options", {})
    models = list((entry.get("models") or {}).keys())
    if not models:
        raise Blocked(f"provider {name!r} has no configured model id")
    return ProviderConfig(
        provider="anthropic",
        model=models[0],
        base_url=options.get("baseURL") or None,
        api_key=options.get("apiKey") or None,
        source=f"zcode:{name}",
    )


def resolve(*, provider_config: str | None = None, from_zcode: str | None = None,
            provider: str | None = None, model: str | None = None,
            base_url: str | None = None) -> ProviderConfig:
    if provider_config:
        config = _from_file(Path(provider_config))
    elif from_zcode:
        config = _from_zcode(from_zcode)
    else:
        config = _from_env()
    if config is None:
        if not provider or not model:
            raise Blocked("no model provider configured; supply --provider-config/--from-zcode or env vars")
        config = ProviderConfig(provider=provider, model=model, base_url=base_url, source="cli")
    return config.override(provider=provider, model=model, base_url=base_url)


# Default routing: a single model for every role unless the operator supplies an
# explicit map. We never invent model ids; unknown roles fall back to default.
DEFAULT_ROUTE = {"default": None, "roles": {}}


class RoleRouter:
    def __init__(self, default: ProviderConfig, mapping: dict | None = None):
        self.default = default
        self.mapping = mapping or DEFAULT_ROUTE

    @classmethod
    def load(cls, default: ProviderConfig, path: str | None = None) -> "RoleRouter":
        if not path:
            return cls(default)
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        roles = data.get("roles", {})
        for role, spec in roles.items():
            if not isinstance(spec, dict) or not spec.get("model"):
                raise Rejected(f"role route for {role!r} must declare a model")
        return cls(default, {"roles": roles})

    def for_role(self, role: str) -> ProviderConfig:
        spec = self.mapping.get("roles", {}).get(role)
        if not spec:
            return self.default
        return self.default.override(
            provider=spec.get("provider"), model=spec["model"], base_url=spec.get("baseUrl"),
        )

    def describe(self) -> dict:
        return {
            "default": self.default.safe(),
            "roles": {r: {"model": s["model"], "provider": s.get("provider") or self.default.provider}
                      for r, s in self.mapping.get("roles", {}).items()},
        }
