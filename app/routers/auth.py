from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy import select
from .. import  schemas, models, utils, oauth2
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from ..database import get_db
router = APIRouter(tags=["Authentication"])

@router.post("/login", response_model=schemas.Token)
def login(user_credentials:OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_db)):
  statement  = select(models.User).filter(models.User.email == user_credentials.username)
  user = session.scalars(statement).first()
  if not user:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid credentials")
  
  if not utils.verify_password(user_credentials.password, user.password):
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid credentials")
  
  #create a token 
  #return token
  access_token = oauth2.create_access_token(data={"user_id": user.id})
  return {"access_token": access_token, "token_type": "bearer"}