class AppException(Exception):
    pass


class OAuthStateValidationError(AppException):
    pass