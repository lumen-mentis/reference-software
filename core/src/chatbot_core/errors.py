"""Neutral error types raised by the core library.

Messages are safe, generic strings. Provider-specific details are never placed
in an exception message so that host applications can log the type without
leaking upstream payloads.
"""


class ProfileError(Exception):
    """A static profile or its prompt files failed validation."""


class ContextError(ValueError):
    """An AI context does not satisfy the internal AIContext contract."""


class AIError(Exception):
    """Base class for AI generation failures."""

    kind = "api_error"


class AIProviderError(AIError):
    """The provider call failed or returned an unusable response."""

    kind = "api_error"


class AIRateLimitError(AIError):
    """The provider rejected the call because of usage limits."""

    kind = "rate_limit"


class AITimeoutError(AIError):
    """The provider did not answer within the configured time limit."""

    kind = "timeout"
