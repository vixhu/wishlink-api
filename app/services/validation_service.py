import logging
import re

from fastapi import HTTPException

from app.utils.text import strip_and_lower, strip_text

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationService:
    DEFAULT_PASSWORD_POLICY = {
        "min_length": 8,
        "max_length": 128,
        "require_uppercase": True,
        "require_lowercase": True,
        "require_number": True,
        "require_special_char": True,
    }

    def check_username(self, username: str | None) -> str:
        try:
            username = strip_and_lower(username)
            if not username:
                raise HTTPException(status_code=422, detail="Username is required")
            if len(username) > 50:
                raise HTTPException(status_code=422, detail="Username must be at most 50 characters")
            return username
        except HTTPException:
            raise
        except Exception:
            logging.exception("Username validation failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def check_email_validity(self, email: str | None) -> str:
        try:
            email = strip_and_lower(email)
            if not email:
                raise HTTPException(status_code=422, detail="Email is required")
            if len(email) > 255 or not EMAIL_PATTERN.match(email):
                raise HTTPException(status_code=422, detail="Email is invalid")
            return email
        except HTTPException:
            raise
        except Exception:
            logging.exception("Email validation failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def check_full_name_validity(self, full_name: str | None) -> str | None:
        try:
            full_name = strip_text(full_name)
            if not full_name:
                return None
            if len(full_name) > 150:
                raise HTTPException(status_code=422, detail="Full name must be at most 150 characters")
            return full_name
        except HTTPException:
            raise
        except Exception:
            logging.exception("Full name validation failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def check_profile_image(self, profile_image: str | None) -> str | None:
        try:
            profile_image = strip_text(profile_image)
            if not profile_image:
                return None
            if len(profile_image) > 500:
                raise HTTPException(status_code=422, detail="Profile image URL must be at most 500 characters")
            return profile_image
        except HTTPException:
            raise
        except Exception:
            logging.exception("Profile image validation failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def check_bio(self, bio: str | None) -> str | None:
        try:
            if bio is None:
                return None
            if len(bio) > 65535:
                raise HTTPException(status_code=422, detail="Bio must be at most 65535 characters")
            return bio
        except HTTPException:
            raise
        except Exception:
            logging.exception("Bio validation failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def check_password_policy(self, password: str) -> dict:
        try:
            errors = []
            policy = self.DEFAULT_PASSWORD_POLICY

            if password is None or password == "":
                return {"is_valid": False, "errors": ["Password is required"]}
            if " " in password:
                errors.append("Password must not contain spaces.")
            if len(password) < policy["min_length"]:
                errors.append(f"Password must be at least {policy['min_length']} characters long.")
            if len(password) > policy["max_length"]:
                errors.append(f"Password must be no more than {policy['max_length']} characters long.")
            if policy["require_uppercase"] and not re.search(r"[A-Z]", password):
                errors.append("Password must contain at least one uppercase letter.")
            if policy["require_lowercase"] and not re.search(r"[a-z]", password):
                errors.append("Password must contain at least one lowercase letter.")
            if policy["require_number"] and not re.search(r"[0-9]", password):
                errors.append("Password must contain at least one number.")
            if policy["require_special_char"] and not re.search(r"[^A-Za-z0-9\s]", password):
                errors.append("Password must contain at least one special character.")

            return {"is_valid": len(errors) == 0, "errors": errors}
        except Exception:
            logging.exception("Password policy check failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def check_password_validity(self, password: str) -> bool:
        try:
            result = self.check_password_policy(password)
            if not result["is_valid"]:
                raise HTTPException(status_code=422, detail=result["errors"])
            return True
        except HTTPException:
            raise
        except Exception:
            logging.exception("Password validation failed")
            raise HTTPException(status_code=500, detail="Internal server error")

    def validate_registration(self, user_create) -> None:
        try:
            user_create.username = self.check_username(getattr(user_create, "username", None))
            user_create.email = self.check_email_validity(getattr(user_create, "email", None))
            self.check_password_validity(getattr(user_create, "password", None))
            full_name = self.check_full_name_validity(getattr(user_create, "full_name", None))
            profile_image = self.check_profile_image(getattr(user_create, "profile_image", None))
            bio = self.check_bio(getattr(user_create, "bio", None))

            if hasattr(user_create, "full_name"):
                user_create.full_name = full_name
            if hasattr(user_create, "profile_image"):
                user_create.profile_image = profile_image
            if hasattr(user_create, "bio"):
                user_create.bio = bio
            if hasattr(user_create, "is_admin"):
                user_create.is_admin = False
        except HTTPException:
            raise
        except Exception:
            logging.exception("Registration validation failed")
            raise HTTPException(status_code=500, detail="Internal server error")


def get_validation_service() -> ValidationService:
    return ValidationService()
