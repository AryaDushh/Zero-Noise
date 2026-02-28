from sqlalchemy import String, Text, Boolean, TIMESTAMP, ForeignKey, Enum as SQLEnum, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum
from ..database import Base

class JobType(str, enum.Enum):
    full_time = "full_time"
    part_time = "part_time"
    contract = "contract"
    internship = "internship"

class VerificationStatus(str, enum.Enum):
    ats_verified = "ats_verified"
    career_page_match = "career_page_match"
    unverified = "unverified"

class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    job_title: Mapped[str] = mapped_column(String(255), nullable=False)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    original_url: Mapped[str] = mapped_column(Text, nullable=False)
    canonical_url: Mapped[str] = mapped_column(Text, nullable=False)
    date_posted: Mapped[func.now()] = mapped_column(TIMESTAMP, nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=True)
    job_type: Mapped[JobType] = mapped_column(SQLEnum(JobType), nullable=False)
    salary_range: Mapped[str] = mapped_column(String(100), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    description_length: Mapped[int] = mapped_column(Integer, nullable=False)
    verification_status: Mapped[VerificationStatus] = mapped_column(SQLEnum(VerificationStatus), nullable=False)
    is_sponsored: Mapped[bool] = mapped_column(Boolean, default=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[func.now()] = mapped_column(TIMESTAMP, server_default=func.now())
    updated_at: Mapped[func.now()] = mapped_column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    reports = relationship("Report", back_populates="job", cascade="all, delete-orphan")

class Company(Base):
    __tablename__ = "companies"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    domain: Mapped[str] = mapped_column(String(255), nullable=True)
    careers_url: Mapped[str] = mapped_column(Text, nullable=True)
    ats_platform: Mapped[str] = mapped_column(String(100), nullable=True)
    created_at: Mapped[func.now()] = mapped_column(TIMESTAMP, server_default=func.now())
    updated_at: Mapped[func.now()] = mapped_column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class Report(Base):
    __tablename__ = "reports"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    reported_at: Mapped[func.now()] = mapped_column(TIMESTAMP, server_default=func.now())
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)

    job = relationship("Job", back_populates="reports")

class ATSDomain(Base):
    __tablename__ = "ats_domains"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    platform: Mapped[str] = mapped_column(String(100), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[func.now()] = mapped_column(TIMESTAMP, server_default=func.now())
