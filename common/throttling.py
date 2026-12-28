from django.core.cache import caches
from redis.exceptions import ConnectionError, TimeoutError
from rest_framework.exceptions import APIException
from rest_framework.throttling import (
    AnonRateThrottle,
    ScopedRateThrottle,
    UserRateThrottle,
)
from sentry_sdk import capture_exception


class ThrottlingUnavailable(APIException):
    status_code = 503
    default_detail = "Service temporarily unavailable. Please try again."
    default_code = "throttling_unavailable"


class ThrottlingCache:
    def get(self, key, default):
        cache = caches["throttling"]
        try:
            return cache.get(key, default)
        except (ConnectionError, TimeoutError):
            # A fresh cache operation lets the pool reconnect before reading again.
            return cache.get(key, default)

    def set(self, key, value, timeout):
        # A lost reply can mean the write already succeeded.
        return caches["throttling"].set(key, value, timeout)


class ThrottlingCacheMixin:
    cache = ThrottlingCache()

    def allow_request(self, request, view):
        try:
            return super().allow_request(request, view)
        except (ConnectionError, TimeoutError) as error:
            capture_exception(error)
            raise ThrottlingUnavailable() from error


class CachedScopedRateThrottle(ThrottlingCacheMixin, ScopedRateThrottle):
    pass


class CachedAnonRateThrottle(ThrottlingCacheMixin, AnonRateThrottle):
    pass


class CachedUserRateThrottle(ThrottlingCacheMixin, UserRateThrottle):
    pass
