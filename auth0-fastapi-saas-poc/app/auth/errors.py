from fastapi import HTTPException


class AuthError(HTTPException):
    def __init__(self, message: str, status_code: int = 401):
        super().__init__(status_code=status_code, detail=message)
