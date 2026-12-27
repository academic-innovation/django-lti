from collections.abc import Iterable, Sequence
from typing import Any

from django.apps import AppConfig
from django.conf import settings
from django.core import checks
from django.utils.module_loading import import_string

from .middleware import LtiLaunchMiddleware


def _contains_subclass(target_cls: type, candidate_paths: Iterable[str]) -> bool:
    """Return whether any dotted path resolves to target_cls or a subclass."""
    for path in candidate_paths:
        try:
            candidate = import_string(path)
        except ImportError:
            continue
        if isinstance(candidate, type) and issubclass(candidate, target_cls):
            return True
    return False


@checks.register("lti_tool")
def check_lti_launch_middleware(
    app_configs: Sequence[AppConfig] | None,
    **kwargs: Any,
) -> list[checks.CheckMessage]:
    """Check that LtiLaunchMiddleware is configured in MIDDLEWARE."""
    middleware = getattr(settings, "MIDDLEWARE", None) or ()
    if not _contains_subclass(LtiLaunchMiddleware, middleware):
        return [
            checks.Error(
                "'lti_tool.middleware.LtiLaunchMiddleware' must be in MIDDLEWARE "
                "in order to use lti_tool.",
                hint=(
                    "Add 'lti_tool.middleware.LtiLaunchMiddleware' to MIDDLEWARE "
                    "after 'django.contrib.sessions.middleware.SessionMiddleware'."
                ),
                id="lti_tool.E001",
            )
        ]
    return []
