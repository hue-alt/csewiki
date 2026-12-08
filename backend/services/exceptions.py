class ServiceError(Exception):
    """base exception for database service operations"""


class NotFoundError(ServiceError):
    """raised when a required parent or referenced record does not exist or is deleted"""


class ForbiddenError(ServiceError):
    """raised when a user is not allowed to modify or delete a record"""


class ConflictError(ServiceError):
    """raised when a database constraint or resource state prevents modification"""
