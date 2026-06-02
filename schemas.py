from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AttendanceRecords(BaseModel):
    worker_id: int
    site_id: int
    attendance_date_dt: Any
    status: str
    overtime_hours: float
    marked_by: int
    submitted_at_dt: Optional[Any]=None


class ReadAttendanceRecords(BaseModel):
    worker_id: int
    site_id: int
    attendance_date_dt: Any
    status: str
    overtime_hours: float
    marked_by: int
    submitted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AuditLogs(BaseModel):
    user_id: int
    action: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    details: Optional[str]=None
    performed_at_dt: Optional[Any]=None


class ReadAuditLogs(BaseModel):
    user_id: int
    action: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    details: Optional[str]=None
    performed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sites(BaseModel):
    site_name: str
    location: str
    client_name: Optional[str]=None
    status: str
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_by: int
    created_at_dt: Optional[Any]=None


class ReadSites(BaseModel):
    site_name: str
    location: str
    client_name: Optional[str]=None
    status: str
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_by: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSiteAssignments(BaseModel):
    user_id: int
    site_id: int
    assigned_at_dt: Optional[Any]=None
    assigned_by: int


class ReadUserSiteAssignments(BaseModel):
    user_id: int
    site_id: int
    assigned_at_dt: Optional[Any]=None
    assigned_by: int
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WageTransactions(BaseModel):
    worker_id: int
    type: str
    amount: float
    reference_period_start_dt: Optional[Any]=None
    reference_period_end_dt: Optional[Any]=None
    reason: Optional[str]=None
    payment_method: Optional[str]=None
    is_settled: int
    settled_at_dt: Optional[Any]=None
    recorded_by: int
    created_at_dt: Optional[Any]=None


class ReadWageTransactions(BaseModel):
    worker_id: int
    type: str
    amount: float
    reference_period_start_dt: Optional[Any]=None
    reference_period_end_dt: Optional[Any]=None
    reason: Optional[str]=None
    payment_method: Optional[str]=None
    is_settled: int
    settled_at_dt: Optional[Any]=None
    recorded_by: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Workers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    site_id: Optional[Union[int, float]]=None
    full_name: str
    trade_category: str
    daily_wage_rate: float
    overtime_rate: float
    phone: Optional[str]=None
    emergency_contact: Optional[str]=None
    id_document_url: Optional[str]=None
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWorkers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    site_id: Optional[Union[int, float]]=None
    full_name: str
    trade_category: str
    daily_wage_rate: float
    overtime_rate: float
    phone: Optional[str]=None
    emergency_contact: Optional[str]=None
    id_document_url: Optional[str]=None
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostAuditLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=100)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    details: Optional[str]=None
    performed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSiteAssignments(BaseModel):
    user_id: Union[int, float] = Field(...)
    site_id: Union[int, float] = Field(...)
    assigned_at_dt: Optional[str]=None
    assigned_by: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutUserSiteAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    site_id: Union[int, float] = Field(...)
    assigned_at_dt: Optional[str]=None
    assigned_by: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=100)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    details: Optional[str]=None
    performed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAttendanceRecords(BaseModel):
    worker_id: Union[int, float] = Field(...)
    site_id: Union[int, float] = Field(...)
    attendance_date_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    overtime_hours: Any = Field(...)
    marked_by: Union[int, float] = Field(...)
    submitted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAttendanceRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    worker_id: Union[int, float] = Field(...)
    site_id: Union[int, float] = Field(...)
    attendance_date_dt: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    overtime_hours: Any = Field(...)
    marked_by: Union[int, float] = Field(...)
    submitted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSites(BaseModel):
    site_name: str = Field(..., max_length=150)
    location: str = Field(..., max_length=255)
    client_name: Optional[str]=None
    status: str = Field(..., max_length=20)
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSitesId(BaseModel):
    id: str = Field(..., max_length=100)
    site_name: str = Field(..., max_length=150)
    location: str = Field(..., max_length=255)
    client_name: Optional[str]=None
    status: str = Field(..., max_length=20)
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWageTransactions(BaseModel):
    worker_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=30)
    amount: Any = Field(...)
    reference_period_start_dt: Optional[str]=None
    reference_period_end_dt: Optional[str]=None
    reason: Optional[str]=None
    payment_method: Optional[str]=None
    is_settled: Union[int, float] = Field(...)
    settled_at_dt: Optional[str]=None
    recorded_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWageTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    worker_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=30)
    amount: Any = Field(...)
    reference_period_start_dt: Optional[str]=None
    reference_period_end_dt: Optional[str]=None
    reason: Optional[str]=None
    payment_method: Optional[str]=None
    is_settled: Union[int, float] = Field(...)
    settled_at_dt: Optional[str]=None
    recorded_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWorkers(BaseModel):
    user_id: Optional[Union[int, float]]=None
    site_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=150)
    trade_category: str = Field(..., max_length=50)
    daily_wage_rate: Any = Field(...)
    overtime_rate: Any = Field(...)
    phone: Optional[str]=None
    emergency_contact: Optional[str]=None
    id_document_url: Optional[str]=None
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWorkersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    site_id: Optional[Union[int, float]]=None
    full_name: str = Field(..., max_length=150)
    trade_category: str = Field(..., max_length=50)
    daily_wage_rate: Any = Field(...)
    overtime_rate: Any = Field(...)
    phone: Optional[str]=None
    emergency_contact: Optional[str]=None
    id_document_url: Optional[str]=None
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSiteAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_site_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSiteAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_site_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWageTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wage_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAttendanceRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_attendance_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAttendanceRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_attendance_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSitesIdQueryParams(BaseModel):
    """Query parameter validation for get_sites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSitesIdQueryParams(BaseModel):
    """Query parameter validation for delete_sites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWageTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_wage_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorkersIdQueryParams(BaseModel):
    """Query parameter validation for get_workers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorkersIdQueryParams(BaseModel):
    """Query parameter validation for delete_workers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
