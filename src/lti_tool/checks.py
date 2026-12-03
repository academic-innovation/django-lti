from django.conf import settings
from django.core.checks import Error, register
from django.utils.module_loading import import_string

from .middleware import LtiEmbedMiddleware, LtiLaunchMiddleware


@register
def check_launch_middleware(**kwargs):
    """Check that embedding middleware has its launch middleware dependency."""
    for path in settings.MIDDLEWARE:
        try:
            middleware = import_string(path)
        except ImportError:
            # Django's middleware loader reports invalid import paths.
            continue
        if not isinstance(middleware, type):
            continue
        if issubclass(middleware, LtiLaunchMiddleware):
            return []
        if issubclass(middleware, LtiEmbedMiddleware):
            return [
                Error(
                    "LtiEmbedMiddleware requires LtiLaunchMiddleware to be listed "
                    "before it in MIDDLEWARE.",
                    hint=(
                        "Place 'lti_tool.middleware.LtiLaunchMiddleware' before "
                        "LtiEmbedMiddleware in MIDDLEWARE."
                    ),
                    id="lti_tool.E001",
                ),
            ]
    return []
