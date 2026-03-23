from pydantic import BaseModel as PydanticBase, Field, field_validator
from pydantic_core.core_schema import ValidationInfo
from src.auth.utils import check_password_strength
from email_validator import validate_email, EmailNotValidError


class RegistrationData(PydanticBase):
    tag: str = Field(max_length=30)
    username: str = Field(max_length=30)
    email: str
    password: str
    confirm_password: str

    @field_validator('email', mode='after')
    @classmethod
    def email_format(cls, value: str):
        try:
            emailinfo = validate_email(value, check_deliverability=False)
            return emailinfo.normalized
        except EmailNotValidError as e:
            raise ValueError(e)


    @field_validator('password', mode='after')
    @classmethod
    def password_strength(cls, value: str):
        password_weaknesses = check_password_strength(value)

        if password_weaknesses:
            raise ValueError(password_weaknesses)

        return value

    @field_validator('confirm_password', mode='after')
    @classmethod
    def passwords_match(cls, value: str, info: ValidationInfo):
        password = info.data.get('password')

        if value != password:
            raise ValueError('Passwords must match.')

        return value


class LoginData(PydanticBase):
    tag: str = Field(max_length=30)
    password: str = Field(max_length=32)


class PasswordChangeData(PydanticBase):
    current_password: str
    new_password: str
    confirm_new_password: str

    @field_validator('new_password', mode='after')
    @classmethod
    def password_strength(cls, value: str):
        password_weaknesses = check_password_strength(value)

        if password_weaknesses:
            raise ValueError(password_weaknesses)

        return value

    @field_validator('confirm_new_password', mode='after')
    @classmethod
    def passwords_match(cls, value: str, info: ValidationInfo):
        password = info.data.get('new_password')

        if value != password:
            raise ValueError('Passwords must match.')

        return value


class ConfirmEmailData(PydanticBase):
    code: int = Field(min_length=6, max_length=6)


class PasswordResetData(PydanticBase):
    code: int = Field(min_length=6, max_length=6)
    new_password: str
    confirm_new_password: str

    @field_validator('new_password', mode='after')
    @classmethod
    def password_strength(cls, value: str):
        password_weaknesses = check_password_strength(value)

        if password_weaknesses:
            raise ValueError(password_weaknesses)

        return value

    @field_validator('confirm_new_password', mode='after')
    @classmethod
    def passwords_match(cls, value: str, info: ValidationInfo):
        password = info.data.get('new_password')

        if value != password:
            raise ValueError('Passwords must match.')

        return value
