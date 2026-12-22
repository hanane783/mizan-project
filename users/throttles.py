from rest_framework.throttling import AnonRateThrottle


class AuthRateThrottle(AnonRateThrottle):
    """حد أشدّ لمسارات الدخول والتسجيل وإعادة تعيين كلمة السر."""
    scope = 'auth'
