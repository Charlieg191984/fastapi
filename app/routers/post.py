from unittest import result

from fastapi import  Depends, HTTPException, status, Response, APIRouter
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from .. import models, schemas, oauth2
from ..database import get_db
from typing import  List, Optional


router = APIRouter(
  prefix="/posts",
  tags=["Posts"]
)

@router.get("/", response_model=List[schemas.PostOut])
def get_posts(session: Session = Depends(get_db), current_user:int = Depends(oauth2.get_current_user), limit: int = 10, skip: int = 0, search: Optional[str] = ""):


  statement = (select(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(limit).offset(skip))

  # mapping() is used to convert the result of the query into a list of dictionaries, where each dictionary represents a row in the result set. The keys of the dictionary correspond to the column names in the result set, and the values correspond to the values in each row. This allows you to easily access the data in a more structured way, rather than dealing with raw tuples or lists.
  result = session.execute(statement).mappings().all() 

  return result

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.PostRead)
def create_posts(post:schemas.PostCreate, session: Session = Depends(get_db), current_user:int = Depends(oauth2.get_current_user)):
  
  new_post = models.Post(owner_id=current_user.id, **post.model_dump())
  
  session.add(new_post)
  session.commit()
  session.refresh(new_post)
  return  new_post


@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id: int, response: Response, session: Session = Depends(get_db), current_user:int = Depends(oauth2.get_current_user)):
  statement = (select(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, isouter=True).group_by(models.Post.id).filter(models.Post.id == id))
  post = session.execute(statement).mappings().first()

  if not post:  
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f'post with id {id} was not found')

  return  post

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, session: Session = Depends(get_db), current_user:int = Depends(oauth2.get_current_user)):
  statement = select(models.Post).filter(models.Post.id == id)
  deleted_post = session.scalars(statement).first()

  if not deleted_post:   
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f'post with id {id} was not found')

  if deleted_post.owner_id != current_user.id:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f'Not authorized to perform requested action')
  
  session.delete(deleted_post)
  session.commit()

  return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{id}", response_model=schemas.PostRead)
def update_post(id: int, post: schemas.PostCreate, session: Session = Depends(get_db), current_user:int = Depends(oauth2.get_current_user)):
  post_dict = session.get(models.Post, id)

  if not post_dict:  
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f'post with id {id} was not found')
  
  if post_dict.owner_id != current_user.id:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f'Not authorized to perform requested action')
 
  update_data = post.model_dump(exclude_unset=True)
  for key, value in update_data.items():
        setattr(post_dict, key, value)
  session.commit()
  session.refresh(post_dict)

  return  post_dict

