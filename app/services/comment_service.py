from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.models.comment import Comment
from app.schemas.comment import CommentCreate
from app.services.task_service import commit_changes


def create_comment(
    db: Session,
    task_id: int,
    author_id: int,
    comment_data: CommentCreate
) -> Comment:

    comment = Comment(
        task_id=task_id,
        author_id=author_id,
        content=comment_data.content
    )

    db.add(comment)
    commit_changes(db)
    db.refresh(comment)

    return comment


def get_comments(db: Session, task_id: int):

    stmt = (
        select(Comment)
        .options(joinedload(Comment.author))
        .where(Comment.task_id == task_id)
        .order_by(Comment.id.asc())
    )

    return db.scalars(stmt).all()


def get_comment(
    db: Session,
    task_id: int,
    comment_id: int
):

    stmt = select(Comment).where(
        Comment.id == comment_id,
        Comment.task_id == task_id
    )

    return db.execute(stmt).scalar_one_or_none()


def update_comment(
    db: Session,
    comment: Comment,
    comment_data: CommentCreate
) -> Comment:

    comment.content = comment_data.content

    commit_changes(db)
    db.refresh(comment)

    return comment


def delete_comment(db: Session, comment: Comment):

    db.delete(comment)
    commit_changes(db)