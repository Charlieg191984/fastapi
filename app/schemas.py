from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr,  conint, ConfigDict

class BaseSchema(BaseModel):
  model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseSchema):
  email: EmailStr
  password: str

class UserOut(BaseSchema):
  id: int
  email: EmailStr
  created_at: datetime

class UserIn(BaseSchema):
  email: EmailStr
  password: str

class PostBase(BaseSchema):
  title: str
  content: str
  published: bool = True

class PostCreate(PostBase):
  pass

class PostRead(PostBase): 
  id: int
  created_at: datetime
  owner_id: int
  owner: UserOut

class PostOut(BaseSchema):
  Post: PostRead
  votes: int



class Vote(BaseSchema):
  post_id: int
  dir: conint(le=1)
 

class Token(BaseSchema):
  access_token: str
  token_type: str

class TokenData(BaseSchema):
  id: Optional[str] = None
