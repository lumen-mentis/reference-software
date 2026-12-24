"""Domain-independent chatbot core library.

The package knows nothing about HTTP frameworks, databases, user accounts or a
particular service topic. A host application supplies a validated static
profile, a provider and the conversation history; the core assembles the
contract ``AIContext`` and produces a single answer string.
"""

from chatbot_core.context import QAPair, build_context, validate_context
from chatbot_core.engine import ChatEngine
from chatbot_core.errors import (
    AIError,
    AIProviderError,
    AIRateLimitError,
    AITimeoutError,
    ContextError,
    ProfileError,
)
from chatbot_core.profile import ProfilePolicy, PublicProfile, load_profile
from chatbot_core.providers.base import AIProvider

__all__ = [
    "AIError",
    "AIProvider",
    "AIProviderError",
    "AIRateLimitError",
    "AITimeoutError",
    "ChatEngine",
    "ContextError",
    "ProfileError",
    "ProfilePolicy",
    "PublicProfile",
    "QAPair",
    "build_context",
    "load_profile",
    "validate_context",
]
