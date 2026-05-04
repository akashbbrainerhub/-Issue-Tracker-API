from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.jwt_utils import get_current_user, get_current_admin, get_current_user_or_admin
from app.model.issuse_model import Issue
from app.schemas.issues import IssueCreate, IssueUpdate, IssueResponse, IssueListResponse, IssueStatusUpdate
from app.service.issues import (
    get_all_issues,
    get_issues_by_user,
    get_issue_by_id,
    create_issue,
    update_issue,
    update_issue_status,
    delete_issue,
    can_user_update_issue,
    can_user_delete_issue
)

router = APIRouter()

@router.get("/", response_model=IssueListResponse)
async def get_issues(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_or_admin)
):
    if current_user.role == "admin":
        issues = get_all_issues(db)
    else:
        issues = get_issues_by_user(db, current_user.id)

    return IssueListResponse(
        issues=[IssueResponse.model_validate(issue) for issue in issues],
        total=len(issues)
    )

@router.get("/{issue_id}", response_model=IssueResponse)
async def get_issue(
    issue_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_or_admin)
):
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    if current_user.role != "admin" and issue.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view issues assigned to you"
        )

    return IssueResponse.model_validate(issue)

@router.post("/", response_model=IssueResponse, status_code=status.HTTP_201_CREATED)
async def create_new_issue(
    issue_data: IssueCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin)
):
    new_issue = create_issue(db, issue_data, current_user.id)
    return IssueResponse.model_validate(new_issue)

@router.put("/{issue_id}", response_model=IssueResponse)
async def update_existing_issue(
    issue_id: str,
    issue_data: IssueUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_or_admin)
):
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    if not can_user_update_issue(current_user, issue):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this issue"
        )
    if current_user.role != "admin":
        if issue_data.status is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Users can only update the status of assigned issues"
            )
        updated_issue = update_issue_status(db, issue_id, issue_data.status)
    else:
        updated_issue = update_issue(db, issue_id, issue_data)

    if not updated_issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    return IssueResponse.model_validate(updated_issue)

@router.patch("/{issue_id}/status", response_model=IssueResponse)
async def update_issue_status_endpoint(
    issue_id: str,
    status_data: IssueStatusUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user_or_admin)
):
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )
    if not can_user_update_issue(current_user, issue):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this issue"
        )

    updated_issue = update_issue_status(db, issue_id, status_data.status)
    if not updated_issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    return IssueResponse.model_validate(updated_issue)

@router.delete("/{issue_id}")
async def delete_existing_issue(
    issue_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_admin)
):
    issue = get_issue_by_id(db, issue_id)
    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    if not can_user_delete_issue(current_user, issue):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete resolved or closed issues"
        )

    success = delete_issue(db, issue_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found"
        )

    return {"message": "Issue deleted successfully"}