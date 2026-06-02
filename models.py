from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AttendanceRecords(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    worker_id = Column(Integer)
    site_id = Column(Integer)
    attendance_date_dt = Column(DateTime, server_default=text_sql("now()"))
    status = Column(String)
    overtime_hours = Column(Float)
    marked_by = Column(Integer)
    submitted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AuditLogs(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    action = Column(String)
    entity_type = Column(String, nullable=True)
    entity_id = Column(Integer, nullable=True)
    details = Column(String, nullable=True)
    performed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sites(Base):
    __tablename__ = "sites"

    id = Column(Integer, primary_key=True, autoincrement=True)
    site_name = Column(String)
    location = Column(String)
    client_name = Column(String, nullable=True)
    status = Column(String)
    start_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_by = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSiteAssignments(Base):
    __tablename__ = "user_site_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    site_id = Column(Integer)
    assigned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    assigned_by = Column(Integer)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WageTransactions(Base):
    __tablename__ = "wage_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    worker_id = Column(Integer)
    type = Column(String)
    amount = Column(Float)
    reference_period_start_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    reference_period_end_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    reason = Column(String, nullable=True)
    payment_method = Column(String, nullable=True)
    is_settled = Column(Integer)
    settled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    recorded_by = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Workers(Base):
    __tablename__ = "workers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    site_id = Column(Integer, nullable=True)
    full_name = Column(String)
    trade_category = Column(String)
    daily_wage_rate = Column(Float)
    overtime_rate = Column(Float)
    phone = Column(String, nullable=True)
    emergency_contact = Column(String, nullable=True)
    id_document_url = Column(String, nullable=True)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


