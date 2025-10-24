import time
from typing import Optional, List
from fastapi import Body, Depends, FastAPI, HTTPException, Response, status
from pydantic import BaseModel
from random import randrange
import psycopg
from psycopg.rows import dict_row
from . import models
from .database import engine, get_db
# from sqlalchemy.orm import Session
from .routers import post, user, auth, vote
from .config import settings
from fastapi.middleware.cors import CORSMiddleware


# models.Base.metadata.create_all(bind=engine)
app = FastAPI()

origins = ['*']

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Post(BaseModel):
    title: str
    content: str
    published: bool = True


DB_CONFIG = {
    "dbname": "fastapi",
    "user": "postgres",
    "password": "helloPOSTGRES",
    "host": "localhost"
}

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)

# def get_connection():
#     try:
#         conn = psycopg.connect(**DB_CONFIG)
#         print("Succesfully connected to database!")
#         return conn

#     except psycopg.Error as e:
#         print("❌ Database connection failed:", e)
#         return None


# def fetch_posts():
#     conn = get_connection()
#     if not conn:
#         return {"error": "Could not connect to database"}

#     with conn:
#         with conn.cursor(row_factory=dict_row) as cur:
#             cur.execute("SELECT * FROM posts")
#             return cur.fetchall()


# def create_post(title: str, content: str, published: bool = True):
#     conn = get_connection()
#     if not conn:
#         return {"error": "Could not connect to database"}

#     with conn:
#         with conn.cursor(row_factory=dict_row) as cur:
#             cur.execute(
#                 "INSERT INTO posts (title,content,published) VALUES (%s,%s,%s) RETURNING *", (title, content, published))
#             new_post = cur.fetchone()
#             return new_post


# def fetch_1_post(id: int):
#     conn = get_connection()
#     if not conn:
#         return {"error": "Could not connect to database"}

#     with conn:
#         with conn.cursor(row_factory=dict_row) as cur:
#             cur.execute("SELECT * FROM posts WHERE id= %s", (id,))
#             post = cur.fetchone()
#             if post:
#                 return post
#             return None


# def delete_1_post(id: int):
#     conn = get_connection()
#     if not conn:
#         return {"error": "Could not connect to database"}

#     with conn:
#         with conn.cursor(row_factory=dict_row) as cur:
#             cur.execute("DELETE FROM posts WHERE id = %s RETURNING *", (id,))
#             deleted = cur.fetchone()
#             return deleted  # None if not found


# def update_1_post(id: int, title: str, content: str, published: bool = True):
#     conn = get_connection()
#     if not conn:
#         return {"error": "Could not connect to database"}

#     with conn:
#         with conn.cursor(row_factory=dict_row) as cur:
#             cur.execute(
#                 """
#                 UPDATE posts
#                 SET title = %s, content = %s, published = %s
#                 WHERE id = %s
#                 RETURNING *
#                 """,
#                 (title, content, published, id)
#             )
#             updated = cur.fetchone()
#             return updated  # None if not found


# @app.get("/")
# def root():
#     return {"message": "welcome to my api!!!"}


# @app.get("/sqlalchemy")
# def test_postsdb(db: Session = Depends(get_db)):
#     posts = db.query(models.Post).all()
#     return {"data": posts}


# @app.get("/posts", response_model=List[schemas.Post])
# def get_posts(db: Session = Depends(get_db)):
#     # posts = fetch_posts()
#     # if isinstance(posts, dict) and "error" in posts:
#     #     return posts
#     # return {"data": posts}
#     posts = db.query(models.Post).all()
#     return posts


# @app.post("/posts", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
# def create_posts(post: schemas.PostCreate, db: Session = Depends(get_db)):
#     # new_post = create_post(post.title, post.content, post.published)
#     # if isinstance(new_post, dict) and "error" in new_post:
#     #     return new_post

#     new_post = models.Post(**post.dict())
#     db.add(new_post)
#     db.commit()
#     db.refresh(new_post)

#     return new_post


# @app.get("/posts/{id}")
# def get_post(id: int, response: Response, db: Session = Depends(get_db)):
#     # post = fetch_1_post(id)

#     post = db.query(models.Post).filter(models.Post.id == id).first()
#     if not post:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                             detail=f"post with id:{id} was not found")
#     return post


# @app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
# def delete_post(id: int, response: Response, db: Session = Depends(get_db)):
#     # deleted_post = delete_1_post(id)
#     # if not deleted_post:
#     #     raise HTTPException(
#     #         status_code=status.HTTP_404_NOT_FOUND,
#     #         detail=f"Post with id {id} does not exist"
#     #     )
#     # return Response(status_code=status.HTTP_204_NO_CONTENT)
#     post = db.query(models.Post).filter(models.Post.id == id)
#     if post.first() == None:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"Post with id {id} does not exist"
#         )
#     post.delete(synchronize_session=False)
#     db.commit()


# @app.put("/posts/{id}", response_model=schemas.Post)
# def update_post_route(id: int, updated_post: schemas.PostCreate, response: Response, db: Session = Depends(get_db), ):
#     # updated = update_1_post(id, post.title, post.content, post.published)
#     post_query = db.query(models.Post).filter(models.Post.id == id)
#     post = post_query.first()

#     if post == None:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"Post with id {id} does not exist"
#         )
#     post_query.update(updated_post.dict(), synchronize_session=False)

#     db.commit()
#     return post_query.first()


# @app.post("/users", status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut)
# def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
#     # hash the password - user.password
#     hashed_password = utils.hash(user.password)
#     user.password = hashed_password

#     new_user = models.User(**user.dict())
#     db.add(new_user)
#     db.commit()
#     db.refresh(new_user)

#     return new_user


# @app.get('/users/{id}', response_model=schemas.UserOut)
# def get_user(id: int, db: Session = Depends(get_db)):
#     user = db.query(models.User).filter(models.User.id == id).first()

#     if not user:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                             detail=f'User with id:{id} does not exist')
#     return user
