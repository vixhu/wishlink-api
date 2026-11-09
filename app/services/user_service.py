import logging
from fastapi import Depends, HTTPException
from pwdlib import PasswordHash
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.users import User
from app.services.token_service import get_token_service
from app.services.validation_service import get_validation_service
from app.utils.text import strip_and_lower, strip_text

password_hasher = PasswordHash.recommended()

class UserService:
    def __init__(self, db, token_service, validation_service):
        self.db = db
        self.token_service = token_service
        self.validation_service = validation_service

    def create_user(self, user_create):
        try:
            username = strip_and_lower(user_create.username)
            email = strip_and_lower(user_create.email)
            password = user_create.password
            full_name = strip_text(getattr(user_create, "full_name", None)) or None
            profile_image = strip_text(getattr(user_create, "profile_image", None)) or None
            bio = getattr(user_create, "bio", None)

            if not username:
                raise HTTPException(status_code=400, detail="Username is required")
            if not email:
                raise HTTPException(status_code=400, detail="Email is required")
            if not password:
                raise HTTPException(status_code=400, detail="Password is required")

            self.check_if_email_exists(email)
            self.check_if_username_exists(username)

            new_user = User(
                username=username,
                email=email,
                password_hash=password_hasher.hash(password),
                full_name=full_name,
                profile_image=profile_image,
                bio=bio,
                is_verified=False,
                is_active=True,
                is_admin=False,
            )
            self.db.add(new_user)
            self.db.commit()
            self.db.refresh(new_user)
            return new_user
        except HTTPException:
            self.db.rollback()
            raise
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Username or email already exists")
        except Exception:
            self.db.rollback()
            logging.exception("Create user failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def update_user(self, token: str, user_data):
        try:
            if getattr(user_data, "username", None) is not None:
                user_data.username = self.validation_service.check_username(user_data.username)
            if getattr(user_data, "email", None) is not None:
                user_data.email = self.validation_service.check_email_validity(user_data.email)
            if getattr(user_data, "full_name", None) is not None:
                user_data.full_name = self.validation_service.check_full_name_validity(user_data.full_name)
            if getattr(user_data, "profile_image", None) is not None:
                user_data.profile_image = self.validation_service.check_profile_image(user_data.profile_image)
            if getattr(user_data, "bio", None) is not None:
                user_data.bio = self.validation_service.check_bio(user_data.bio)
            if getattr(user_data, "password", None):
                self.validation_service.check_password_validity(user_data.password)

            user = self.get_user_from_token(token)

            username = strip_and_lower(getattr(user_data, "username", None))
            if username and username != user.username:
                self.check_if_username_exists(username)
                user.username = username

            email = strip_and_lower(getattr(user_data, "email", None))
            if email and email != user.email:
                self.check_if_email_exists(email)
                user.email = email

            if getattr(user_data, "full_name", None) is not None:
                user.full_name = strip_text(user_data.full_name) or None

            if getattr(user_data, "bio", None) is not None:
                user.bio = user_data.bio

            if getattr(user_data, "profile_image", None) is not None:
                user.profile_image = strip_text(user_data.profile_image) or None

            password = getattr(user_data, "password", None)
            if password:
                user.password_hash = password_hasher.hash(password)

            self.db.commit()
            self.db.refresh(user)
            return {
                "message": "User updated successfully",
                "user": self._serialize_user(user),
            }
        except HTTPException:
            self.db.rollback()
            raise
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Username or email already exists")
        except Exception:
            self.db.rollback()
            logging.exception("Update user failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def delete_user(self, token: str):
        try:
            user = self.get_user_from_token(token)
            user.is_active = False
            self.db.commit()
            return {"message": "User deleted successfully"}
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Delete user failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def get_user(self, token: str):
        try:
            return self._serialize_user(self.get_user_from_token(token))
        except HTTPException:
            raise
        except Exception:
            logging.exception("Get signed-in user failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def get_user_from_username(self, username: str):
        try:
            user = self.find_user_by_username(username)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            return self._serialize_user(user)
        except HTTPException:
            raise
        except Exception:
            logging.exception("Get user from username failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def get_user_from_token(self, token) -> User:
        try:
            user_id = self.token_service.verify_access_token(token)
            try:
                user_id = int(user_id)
            except (TypeError, ValueError):
                raise HTTPException(status_code=401, detail="Invalid Token")

            user = self.get_user_by_id(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            return user
        except HTTPException:
            raise
        except Exception:
            logging.exception("Read user from token failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def _serialize_user(self, user: User):
        try:
            return {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "profile_image": user.profile_image,
                "bio": user.bio,
                "is_verified": bool(user.is_verified),
                "is_active": bool(user.is_active),
            }
        except Exception:
            logging.exception("Serialize user failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def find_user_by_email(self, email: str):
        try:
            email = strip_and_lower(email)
            return self.db.query(User).filter(User.email == email).first()
        except Exception:
            logging.exception("Find user by email failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def find_user_by_username(self, username: str):
        try:
            username = strip_and_lower(username)
            return self.db.query(User).filter(User.username == username).first()
        except Exception:
            logging.exception("Find user by username failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def get_user_by_id(self, user_id: int):
        try:
            return self.db.query(User).filter(User.id == user_id).first()
        except Exception:
            logging.exception("Get user by id failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def check_if_email_exists(self, email: str):
        try:
            if self.find_user_by_email(email):
                raise HTTPException(status_code=400, detail="Email already exists")
        except HTTPException:
            raise
        except Exception:
            logging.exception("Email existence check failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def check_if_username_exists(self, username: str):
        try:
            if self.find_user_by_username(username):
                raise HTTPException(status_code=400, detail="Username already exists")
        except HTTPException:
            raise
        except Exception:
            logging.exception("Username existence check failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def set_password(self, user_id: int, new_password: str):
        try:
            user = self.get_user_by_id(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            user.password_hash = password_hasher.hash(new_password)
            self.db.commit()
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Set password failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def mark_email_verified(self, user_id: int):
        try:
            user = self.get_user_by_id(user_id)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            user.is_verified = True
            self.db.commit()
        except HTTPException:
            self.db.rollback()
            raise
        except Exception:
            self.db.rollback()
            logging.exception("Mark email verified failed")
            raise HTTPException(status_code=500, detail="Internal server error")

def get_user_service(
    db: Session = Depends(get_db),
    token_service=Depends(get_token_service),
    validation_service=Depends(get_validation_service),
):
    return UserService(db, token_service, validation_service)
