from fastapi import  Depends, HTTPException, status, APIRouter
from sqlalchemy.orm import Session
from sqlalchemy import select
from .. import models, schemas, oauth2
from ..database import get_db

router = APIRouter( prefix="/vote", tags=["Vote"])

@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(vote:schemas.Vote, session: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
  post = session.get(models.Post, vote.post_id)
  if not post:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {vote.post_id} does not exist")

  vote_query = select(models.Vote).filter(models.Vote.post_id == vote.post_id, models.Vote.user_id == current_user.id)
  found_vote = session.scalars(vote_query).first()

  if vote.dir == 1:
    if found_vote:
      raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"user {current_user.id} has already voted on post {vote.post_id}")
    new_vote = models.Vote(post_id=vote.post_id, user_id=current_user.id)
    session.add(new_vote)
    session.commit()
    return {"message": "successfully added vote"}
  else:
    if not found_vote:
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Vote does not exist")
    
    session.delete(found_vote)
    session.commit()

    return {"message": "successfully deleted vote"}