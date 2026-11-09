from pydantic import BaseModel, Field
from app.schemas.users import UserResponse

class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1)

class LogoutRequest(BaseModel):
    refresh_token: str = Field(min_length=1)

class ForgotPasswordRequest(BaseModel):
    email: str = Field(min_length=1, max_length=255)

class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=1)
    new_password: str = Field(min_length=1)

class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=1)

class VerifyEmailConfirmRequest(BaseModel):
    token: str = Field(min_length=1)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    refresh_expires_in: int
    user: UserResponse
    is_admin: bool

class VerifyEmailRequestResponse(BaseModel):
    message: str
    verification_token: str | None = None

class ForgotPasswordResponse(BaseModel):
    message: str
    reset_token: str | None = None
