# Database models

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="member")  # admin / manager / member
    created_at = Column(DateTime, default=datetime.utcnow)

    tasks = relationship("Task", back_populates="owner", foreign_keys="Task.owner_id")
    submitted_tasks = relationship("Task", back_populates="submitted_by_user", foreign_keys="Task.submitted_by")
    submitted_messages = relationship("Message", back_populates="submitted_by_user")
    submitted_decisions = relationship("Decision", back_populates="submitted_by_user")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(50), nullable=False)  # email / slack / transcript
    content = Column(Text, nullable=False)
    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    submitted_by_user = relationship("User", back_populates="submitted_messages")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    normalized_title = Column(String(255), nullable=False, index=True)  # For duplicate detection
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    owner_name = Column(String(100), nullable=True)  # Store owner name directly
    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # Who submitted this extraction

    deadline = Column(DateTime, nullable=True)
    priority = Column(String(50), default="medium")  # low/medium/high/critical
    status = Column(String(50), default="pending")   # pending/completed/overdue

    sentiment = Column(String(50), default="neutral")  # positive/neutral/negative
    urgency = Column(String(50), default="normal")     # normal/urgent

    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="tasks", foreign_keys=[owner_id])
    submitted_by_user = relationship("User", back_populates="submitted_tasks", foreign_keys=[submitted_by])


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True, index=True)
    decision_text = Column(Text, nullable=False)
    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # Who submitted this extraction
    created_at = Column(DateTime, default=datetime.utcnow)

    submitted_by_user = relationship("User", back_populates="submitted_decisions")


class TaskDependency(Base):
    __tablename__ = "task_dependencies"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    depends_on_task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("Task", foreign_keys=[task_id])
    depends_on_task = relationship("Task", foreign_keys=[depends_on_task_id])
