# ФАЙЛ: app/domain/exceptions.py
class DomainException(Exception): pass
class TaskNotFoundError(DomainException): pass
class AccessDeniedError(DomainException): pass
class InvalidFileSignatureError(DomainException): pass
class FileTooLargeError(DomainException): pass
class UserAlreadyExistsError(DomainException): pass
class InvalidCredentialsError(DomainException): pass