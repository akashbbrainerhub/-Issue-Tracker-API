
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.model.issuse_model import Issue
from app.schemas.issues import IssueCreate, IssueUpdate
from typing import List, Optional
import math

def get_all_issues(db: Session) -> List[Issue]:
    return db.query(Issue).all()

def get_issues_by_user(db: Session, user_id: str) -> List[Issue]:
    return db.query(Issue).filter(Issue.assigned_to == user_id).all()

def get_filtered_issues(
    db: Session,
    user_id: Optional[str] = None,
    search: Optional[str] = None,
    priority: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    page: int = 1,
    size: int = 10,
):
    query = db.query(Issue)

    if user_id:
        query = query.filter(
            or_(
                Issue.created_by == user_id,
                Issue.assigned_to == user_id,
            )
        )

    if search:
        query = query.filter(Issue.title.ilike(f"%{search}%"))

    if priority:
        query = query.filter(Issue.priority == priority)

    sort_columns = {
        "title": Issue.title,
        "priority": Issue.priority,
        "status": Issue.status,
        "created_at": Issue.created_at,
    }
    sort_column = sort_columns.get(sort_by, Issue.created_at)

    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    total = query.count()
    issues = query.offset((page - 1) * size).limit(size).all()
    pages = math.ceil(total / size) if total else 0

    return issues, total, pages

def get_issue_by_id(db: Session, issue_id: str) -> Optional[Issue]:
    return db.query(Issue).filter(Issue.id == issue_id).first()

def create_issue(db: Session, issue_data: IssueCreate, created_by: str) -> Issue:
    new_issue = Issue(
        title=issue_data.title,
        description=issue_data.description,
        status=issue_data.status,
        priority=issue_data.priority,
        created_by=created_by,
        assigned_to=issue_data.assignee_id
    )
    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)
    return new_issue

def update_issue(db: Session, issue_id: str, issue_data: IssueUpdate) -> Optional[Issue]:
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return None

    update_data = issue_data.model_dump(exclude_unset=True)
    if "assignee_id" in update_data:
        update_data["assigned_to"] = update_data.pop("assignee_id")
    for field, value in update_data.items():
        setattr(issue, field, value)

    db.commit()
    db.refresh(issue)
    return issue

def update_issue_status(db: Session, issue_id: str, status: str) -> Optional[Issue]:
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return None

    issue.status = status
    db.commit()
    db.refresh(issue)
    return issue

def delete_issue(db: Session, issue_id: str) -> bool:
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return False

    db.delete(issue)
    db.commit()
    return True

def can_user_update_issue(user, issue: Issue) -> bool:
    if user.role == "admin":
        return True
    return issue.assigned_to == user.id

def can_user_delete_issue(user, issue: Issue) -> bool:
    if user.role != "admin":
        return False
    return issue.status in ["closed"]
