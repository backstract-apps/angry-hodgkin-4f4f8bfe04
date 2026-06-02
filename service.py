from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    action: str = raw_data.action
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    details: str = raw_data.details
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    record_to_be_added = {
        "action": action,
        "details": details,
        "user_id": user_id,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "performed_at_dt": performed_at_dt,
    }
    new_audit_logs = models.AuditLogs(**record_to_be_added)
    db.add(new_audit_logs)
    db.commit()
    db.refresh(new_audit_logs)
    audit_logs_inserted_record = new_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_inserted_record": audit_logs_inserted_record},
    }
    return res


async def get_sites(
    request: Request,
    db: Session,
):

    query = db.query(models.Sites)

    sites_all = query.all()
    sites_all = (
        [new_data.to_dict() for new_data in sites_all] if sites_all else sites_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sites_all": sites_all},
    }
    return res


async def get_user_site_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSiteAssignments)

    user_site_assignments_all = query.all()
    user_site_assignments_all = (
        [new_data.to_dict() for new_data in user_site_assignments_all]
        if user_site_assignments_all
        else user_site_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_site_assignments_all": user_site_assignments_all},
    }
    return res


async def get_attendance_records(
    request: Request,
    db: Session,
):

    query = db.query(models.AttendanceRecords)

    attendance_records_all = query.all()
    attendance_records_all = (
        [new_data.to_dict() for new_data in attendance_records_all]
        if attendance_records_all
        else attendance_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_records_all": attendance_records_all},
    }
    return res


async def get_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditLogs)

    audit_logs_all = query.all()
    audit_logs_all = (
        [new_data.to_dict() for new_data in audit_logs_all]
        if audit_logs_all
        else audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_all": audit_logs_all},
    }
    return res


async def get_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    audit_logs_one = query.first()

    audit_logs_one = (
        (
            audit_logs_one.to_dict()
            if hasattr(audit_logs_one, "to_dict")
            else vars(audit_logs_one)
        )
        if audit_logs_one
        else audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_one": audit_logs_one},
    }
    return res


async def get_user_site_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSiteAssignments)
    query = query.filter(and_(models.UserSiteAssignments.id == id))

    user_site_assignments_one = query.first()

    user_site_assignments_one = (
        (
            user_site_assignments_one.to_dict()
            if hasattr(user_site_assignments_one, "to_dict")
            else vars(user_site_assignments_one)
        )
        if user_site_assignments_one
        else user_site_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_site_assignments_one": user_site_assignments_one},
    }
    return res


async def post_user_site_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSiteAssignments,
):
    user_id: Union[int, float] = raw_data.user_id
    site_id: Union[int, float] = raw_data.site_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)
    assigned_by: Union[int, float] = raw_data.assigned_by

    record_to_be_added = {
        "site_id": site_id,
        "user_id": user_id,
        "assigned_by": assigned_by,
        "assigned_at_dt": assigned_at_dt,
    }
    new_user_site_assignments = models.UserSiteAssignments(**record_to_be_added)
    db.add(new_user_site_assignments)
    db.commit()
    db.refresh(new_user_site_assignments)
    user_site_assignments_inserted_record = new_user_site_assignments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_site_assignments_inserted_record": user_site_assignments_inserted_record
        },
    }
    return res


async def put_user_site_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSiteAssignmentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    site_id: Union[int, float] = raw_data.site_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)
    assigned_by: Union[int, float] = raw_data.assigned_by

    query = db.query(models.UserSiteAssignments)
    query = query.filter(and_(models.UserSiteAssignments.id == id))
    user_site_assignments_edited_record = query.first()

    if user_site_assignments_edited_record:
        for key, value in {
            "id": id,
            "site_id": site_id,
            "user_id": user_id,
            "assigned_by": assigned_by,
            "assigned_at_dt": assigned_at_dt,
        }.items():
            setattr(user_site_assignments_edited_record, key, value)

        db.commit()

        db.refresh(user_site_assignments_edited_record)

        user_site_assignments_edited_record = (
            user_site_assignments_edited_record.to_dict()
            if hasattr(user_site_assignments_edited_record, "to_dict")
            else vars(user_site_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_site_assignments_edited_record": user_site_assignments_edited_record
        },
    }
    return res


async def delete_user_site_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSiteAssignments)
    query = query.filter(and_(models.UserSiteAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_site_assignments_deleted = record_to_delete.to_dict()
    else:
        user_site_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_site_assignments_deleted": user_site_assignments_deleted},
    }
    return res


async def get_workers(
    request: Request,
    db: Session,
):

    query = db.query(models.Workers)

    workers_all = query.all()
    workers_all = (
        [new_data.to_dict() for new_data in workers_all] if workers_all else workers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workers_all": workers_all},
    }
    return res


async def put_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    action: str = raw_data.action
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    details: str = raw_data.details
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))
    audit_logs_edited_record = query.first()

    if audit_logs_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "details": details,
            "user_id": user_id,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "performed_at_dt": performed_at_dt,
        }.items():
            setattr(audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(audit_logs_edited_record)

        audit_logs_edited_record = (
            audit_logs_edited_record.to_dict()
            if hasattr(audit_logs_edited_record, "to_dict")
            else vars(audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_edited_record": audit_logs_edited_record},
    }
    return res


async def delete_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_logs_deleted = record_to_delete.to_dict()
    else:
        audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_deleted": audit_logs_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def delete_wage_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WageTransactions)
    query = query.filter(and_(models.WageTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wage_transactions_deleted = record_to_delete.to_dict()
    else:
        wage_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wage_transactions_deleted": wage_transactions_deleted},
    }
    return res


async def get_attendance_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AttendanceRecords)
    query = query.filter(and_(models.AttendanceRecords.id == id))

    attendance_records_one = query.first()

    attendance_records_one = (
        (
            attendance_records_one.to_dict()
            if hasattr(attendance_records_one, "to_dict")
            else vars(attendance_records_one)
        )
        if attendance_records_one
        else attendance_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_records_one": attendance_records_one},
    }
    return res


async def post_attendance_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostAttendanceRecords,
):
    worker_id: Union[int, float] = raw_data.worker_id
    site_id: Union[int, float] = raw_data.site_id
    attendance_date_dt: str = convert_to_datetime(raw_data.attendance_date_dt)
    status: str = raw_data.status
    overtime_hours: float = raw_data.overtime_hours
    marked_by: Union[int, float] = raw_data.marked_by
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)

    record_to_be_added = {
        "status": status,
        "site_id": site_id,
        "marked_by": marked_by,
        "worker_id": worker_id,
        "overtime_hours": overtime_hours,
        "submitted_at_dt": submitted_at_dt,
        "attendance_date_dt": attendance_date_dt,
    }
    new_attendance_records = models.AttendanceRecords(**record_to_be_added)
    db.add(new_attendance_records)
    db.commit()
    db.refresh(new_attendance_records)
    attendance_records_inserted_record = new_attendance_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "attendance_records_inserted_record": attendance_records_inserted_record
        },
    }
    return res


async def put_attendance_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAttendanceRecordsId,
):
    id: str = raw_data.id
    worker_id: Union[int, float] = raw_data.worker_id
    site_id: Union[int, float] = raw_data.site_id
    attendance_date_dt: str = convert_to_datetime(raw_data.attendance_date_dt)
    status: str = raw_data.status
    overtime_hours: float = raw_data.overtime_hours
    marked_by: Union[int, float] = raw_data.marked_by
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)

    query = db.query(models.AttendanceRecords)
    query = query.filter(and_(models.AttendanceRecords.id == id))
    attendance_records_edited_record = query.first()

    if attendance_records_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "site_id": site_id,
            "marked_by": marked_by,
            "worker_id": worker_id,
            "overtime_hours": overtime_hours,
            "submitted_at_dt": submitted_at_dt,
            "attendance_date_dt": attendance_date_dt,
        }.items():
            setattr(attendance_records_edited_record, key, value)

        db.commit()

        db.refresh(attendance_records_edited_record)

        attendance_records_edited_record = (
            attendance_records_edited_record.to_dict()
            if hasattr(attendance_records_edited_record, "to_dict")
            else vars(attendance_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_records_edited_record": attendance_records_edited_record},
    }
    return res


async def delete_attendance_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AttendanceRecords)
    query = query.filter(and_(models.AttendanceRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        attendance_records_deleted = record_to_delete.to_dict()
    else:
        attendance_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_records_deleted": attendance_records_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJkaGFpcnlhZmFicmljYXRpb25AZ21haWwuY29tIiwgInVzZXJfaWQiOiAiYWU1YWUwMmU0MDVlNDBmOWJjODc1OTMxOGIwYWU3N2UiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiRGhhaXJ5YUZhYnJpY2F0aW9uIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxMDA5OTQzLCAiZXhwaXJ5X3RpbWUiOiAxNzgxMDA5OTQzfQhbnNqPK81uXkLEJYQeebQDq3W5beS3XTNLN6ur0-F5VlzIVliF6EtZJPUqGNjjkWcmu_N1JZ9MC5hEyWK6pg0",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_faaa825e5a7541679093096a106107fb",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_sites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sites)
    query = query.filter(and_(models.Sites.id == id))

    sites_one = query.first()

    sites_one = (
        (sites_one.to_dict() if hasattr(sites_one, "to_dict") else vars(sites_one))
        if sites_one
        else sites_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sites_one": sites_one},
    }
    return res


async def post_sites(
    request: Request,
    db: Session,
    raw_data: schemas.PostSites,
):
    site_name: str = raw_data.site_name
    location: str = raw_data.location
    client_name: str = raw_data.client_name
    status: str = raw_data.status
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "location": location,
        "site_name": site_name,
        "created_by": created_by,
        "client_name": client_name,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
    }
    new_sites = models.Sites(**record_to_be_added)
    db.add(new_sites)
    db.commit()
    db.refresh(new_sites)
    sites_inserted_record = new_sites.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sites_inserted_record": sites_inserted_record},
    }
    return res


async def put_sites_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSitesId,
):
    id: str = raw_data.id
    site_name: str = raw_data.site_name
    location: str = raw_data.location
    client_name: str = raw_data.client_name
    status: str = raw_data.status
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sites)
    query = query.filter(and_(models.Sites.id == id))
    sites_edited_record = query.first()

    if sites_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "location": location,
            "site_name": site_name,
            "created_by": created_by,
            "client_name": client_name,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
        }.items():
            setattr(sites_edited_record, key, value)

        db.commit()

        db.refresh(sites_edited_record)

        sites_edited_record = (
            sites_edited_record.to_dict()
            if hasattr(sites_edited_record, "to_dict")
            else vars(sites_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sites_edited_record": sites_edited_record},
    }
    return res


async def delete_sites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sites)
    query = query.filter(and_(models.Sites.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sites_deleted = record_to_delete.to_dict()
    else:
        sites_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sites_deleted": sites_deleted},
    }
    return res


async def get_wage_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.WageTransactions)

    wage_transactions_all = query.all()
    wage_transactions_all = (
        [new_data.to_dict() for new_data in wage_transactions_all]
        if wage_transactions_all
        else wage_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wage_transactions_all": wage_transactions_all},
    }
    return res


async def get_wage_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WageTransactions)
    query = query.filter(and_(models.WageTransactions.id == id))

    wage_transactions_one = query.first()

    wage_transactions_one = (
        (
            wage_transactions_one.to_dict()
            if hasattr(wage_transactions_one, "to_dict")
            else vars(wage_transactions_one)
        )
        if wage_transactions_one
        else wage_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wage_transactions_one": wage_transactions_one},
    }
    return res


async def post_wage_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostWageTransactions,
):
    worker_id: Union[int, float] = raw_data.worker_id
    type: str = raw_data.type
    amount: float = raw_data.amount
    reference_period_start_dt: str = convert_to_datetime(
        raw_data.reference_period_start_dt
    )
    reference_period_end_dt: str = convert_to_datetime(raw_data.reference_period_end_dt)
    reason: str = raw_data.reason
    payment_method: str = raw_data.payment_method
    is_settled: Union[int, float] = raw_data.is_settled
    settled_at_dt: str = convert_to_datetime(raw_data.settled_at_dt)
    recorded_by: Union[int, float] = raw_data.recorded_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "amount": amount,
        "reason": reason,
        "worker_id": worker_id,
        "is_settled": is_settled,
        "recorded_by": recorded_by,
        "created_at_dt": created_at_dt,
        "settled_at_dt": settled_at_dt,
        "payment_method": payment_method,
        "reference_period_end_dt": reference_period_end_dt,
        "reference_period_start_dt": reference_period_start_dt,
    }
    new_wage_transactions = models.WageTransactions(**record_to_be_added)
    db.add(new_wage_transactions)
    db.commit()
    db.refresh(new_wage_transactions)
    wage_transactions_inserted_record = new_wage_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wage_transactions_inserted_record": wage_transactions_inserted_record
        },
    }
    return res


async def put_wage_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWageTransactionsId,
):
    id: str = raw_data.id
    worker_id: Union[int, float] = raw_data.worker_id
    type: str = raw_data.type
    amount: float = raw_data.amount
    reference_period_start_dt: str = convert_to_datetime(
        raw_data.reference_period_start_dt
    )
    reference_period_end_dt: str = convert_to_datetime(raw_data.reference_period_end_dt)
    reason: str = raw_data.reason
    payment_method: str = raw_data.payment_method
    is_settled: Union[int, float] = raw_data.is_settled
    settled_at_dt: str = convert_to_datetime(raw_data.settled_at_dt)
    recorded_by: Union[int, float] = raw_data.recorded_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WageTransactions)
    query = query.filter(and_(models.WageTransactions.id == id))
    wage_transactions_edited_record = query.first()

    if wage_transactions_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "amount": amount,
            "reason": reason,
            "worker_id": worker_id,
            "is_settled": is_settled,
            "recorded_by": recorded_by,
            "created_at_dt": created_at_dt,
            "settled_at_dt": settled_at_dt,
            "payment_method": payment_method,
            "reference_period_end_dt": reference_period_end_dt,
            "reference_period_start_dt": reference_period_start_dt,
        }.items():
            setattr(wage_transactions_edited_record, key, value)

        db.commit()

        db.refresh(wage_transactions_edited_record)

        wage_transactions_edited_record = (
            wage_transactions_edited_record.to_dict()
            if hasattr(wage_transactions_edited_record, "to_dict")
            else vars(wage_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wage_transactions_edited_record": wage_transactions_edited_record},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """fVRvFYmQjq3sYgdABTR-47cFts5MwQDLCkSBGfI_2rc="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_workers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Workers)
    query = query.filter(and_(models.Workers.id == id))

    workers_one = query.first()

    workers_one = (
        (
            workers_one.to_dict()
            if hasattr(workers_one, "to_dict")
            else vars(workers_one)
        )
        if workers_one
        else workers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workers_one": workers_one},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """fVRvFYmQjq3sYgdABTR-47cFts5MwQDLCkSBGfI_2rc="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_workers(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorkers,
):
    user_id: Union[int, float] = raw_data.user_id
    site_id: Union[int, float] = raw_data.site_id
    full_name: str = raw_data.full_name
    trade_category: str = raw_data.trade_category
    daily_wage_rate: float = raw_data.daily_wage_rate
    overtime_rate: float = raw_data.overtime_rate
    phone: str = raw_data.phone
    emergency_contact: str = raw_data.emergency_contact
    id_document_url: str = raw_data.id_document_url
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "phone": phone,
        "status": status,
        "site_id": site_id,
        "user_id": user_id,
        "full_name": full_name,
        "created_at_dt": created_at_dt,
        "overtime_rate": overtime_rate,
        "updated_at_dt": updated_at_dt,
        "trade_category": trade_category,
        "daily_wage_rate": daily_wage_rate,
        "id_document_url": id_document_url,
        "emergency_contact": emergency_contact,
    }
    new_workers = models.Workers(**record_to_be_added)
    db.add(new_workers)
    db.commit()
    db.refresh(new_workers)
    workers_inserted_record = new_workers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workers_inserted_record": workers_inserted_record},
    }
    return res


async def put_workers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorkersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    site_id: Union[int, float] = raw_data.site_id
    full_name: str = raw_data.full_name
    trade_category: str = raw_data.trade_category
    daily_wage_rate: float = raw_data.daily_wage_rate
    overtime_rate: float = raw_data.overtime_rate
    phone: str = raw_data.phone
    emergency_contact: str = raw_data.emergency_contact
    id_document_url: str = raw_data.id_document_url
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Workers)
    query = query.filter(and_(models.Workers.id == id))
    workers_edited_record = query.first()

    if workers_edited_record:
        for key, value in {
            "id": id,
            "phone": phone,
            "status": status,
            "site_id": site_id,
            "user_id": user_id,
            "full_name": full_name,
            "created_at_dt": created_at_dt,
            "overtime_rate": overtime_rate,
            "updated_at_dt": updated_at_dt,
            "trade_category": trade_category,
            "daily_wage_rate": daily_wage_rate,
            "id_document_url": id_document_url,
            "emergency_contact": emergency_contact,
        }.items():
            setattr(workers_edited_record, key, value)

        db.commit()

        db.refresh(workers_edited_record)

        workers_edited_record = (
            workers_edited_record.to_dict()
            if hasattr(workers_edited_record, "to_dict")
            else vars(workers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workers_edited_record": workers_edited_record},
    }
    return res


async def delete_workers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Workers)
    query = query.filter(and_(models.Workers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        workers_deleted = record_to_delete.to_dict()
    else:
        workers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"workers_deleted": workers_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """fVRvFYmQjq3sYgdABTR-47cFts5MwQDLCkSBGfI_2rc=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
