from typing import Annotated
from pydantic import BaseModel
from pydantic import Field, EmailStr

class UserSchema(BaseModel):
    name: Annotated[str, Field(min_length=3, max_length=50)]
    email: Annotated[EmailStr, Field()]
    password: Annotated[str, Field(min_length=8)]
    is_premium_user: Annotated[bool, Field(default=False)]

class LoginSchema(BaseModel):
    email: Annotated[EmailStr, Field()]
    password: Annotated[str, Field(min_length=8)]