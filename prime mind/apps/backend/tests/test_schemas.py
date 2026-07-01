"""Tests for Pydantic schemas."""

import pytest
from pydantic import ValidationError
from app.schemas.user import UserCreate, UserLogin, TokenResponse
from app.schemas.goal import GoalCreate
from app.schemas.task import TaskCreate
from app.schemas.memory import MemoryCreate, MemorySearch


class TestUserSchemas:
    def test_valid_user_create(self):
        data = UserCreate(email="test@example.com", password="password123", full_name="Test User")
        assert data.email == "test@example.com"

    def test_invalid_email(self):
        with pytest.raises(ValidationError):
            UserCreate(email="invalid", password="password123", full_name="Test")

    def test_short_password(self):
        with pytest.raises(ValidationError):
            UserCreate(email="test@example.com", password="short", full_name="Test")


class TestGoalSchema:
    def test_valid_goal_create(self):
        import uuid
        data = GoalCreate(project_id=uuid.uuid4(), title="Test Goal")
        assert data.title == "Test Goal"

    def test_missing_title(self):
        with pytest.raises(ValidationError):
            GoalCreate()


class TestTaskSchema:
    def test_valid_task_create(self):
        import uuid
        data = TaskCreate(goal_id=uuid.uuid4(), title="Test Task")
        assert data.title == "Test Task"


class TestMemorySchema:
    def test_valid_memory_create(self):
        data = MemoryCreate(memory_type="conversation", key="test-key", content="Test content")
        assert data.memory_type == "conversation"

    def test_memory_search(self):
        data = MemorySearch(query="test", limit=5)
        assert data.limit == 5
