from pydantic import BaseModel, Field

class UserLogin(BaseModel):
    email: str = Field(min_length=1, max_length=255)
    password: str

class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=1, max_length=255)
    password: str
    full_name: str | None = Field(default=None, max_length=150)
    profile_image: str | None = Field(default=None, max_length=500)
    bio: str | None = Field(default=None, max_length=65535)

class UserUpdate(BaseModel):
    username: str | None = Field(default=None, max_length=50)
    email: str | None = Field(default=None, max_length=255)
    password: str | None = None
    full_name: str | None = Field(default=None, max_length=150)
    profile_image: str | None = Field(default=None, max_length=500)
    bio: str | None = Field(default=None, max_length=65535)

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str | None = None
    profile_image: str | None = None
    bio: str | None = None
    is_verified: bool
    is_active: bool

class MessageResponse(BaseModel):
    message: str

class UserResultResponse(BaseModel):
    message: str
    user: UserResponse

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    refresh_expires_in: int
    user: UserResponse
    is_admin: bool
