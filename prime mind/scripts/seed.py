"""Seed script to initialize PrimeMind AI with default agents and test data."""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select

from app.core.config import settings
from app.core.security import hash_password
from app.models.agent import Agent, AgentType, AgentStatus
from app.models.user import User
from app.models.organization import Organization, OrganizationMember, OrganizationRole
from app.models.project import Project
from app.core.database import Base

DEFAULT_AGENTS = [
    {"name": "Executive Agent", "type": AgentType.EXECUTIVE, "description": "Coordinates the AI workforce and makes strategic decisions"},
    {"name": "Planner Agent", "type": AgentType.PLANNER, "description": "Decomposes business goals into actionable task plans"},
    {"name": "Research Agent", "type": AgentType.RESEARCH, "description": "Conducts market research and gathers intelligence"},
    {"name": "Finance Agent", "type": AgentType.FINANCE, "description": "Performs financial analysis and ROI projections"},
    {"name": "Sales Agent", "type": AgentType.SALES, "description": "Analyzes sales data and revenue opportunities"},
    {"name": "Marketing Agent", "type": AgentType.MARKETING, "description": "Plans campaigns and develops marketing strategy"},
    {"name": "Operations Agent", "type": AgentType.OPERATIONS, "description": "Optimizes processes and manages resources"},
    {"name": "Security Agent", "type": AgentType.SECURITY, "description": "Assesses security risks and ensures compliance"},
    {"name": "Knowledge Agent", "type": AgentType.KNOWLEDGE, "description": "Manages best practices and information"},
    {"name": "Memory Agent", "type": AgentType.MEMORY, "description": "Stores and retrieves long-term knowledge"},
    {"name": "Evaluation Agent", "type": AgentType.EVALUATION, "description": "Assesses quality and performance metrics"},
    {"name": "Reporting Agent", "type": AgentType.REPORTING, "description": "Generates executive reports and insights"},
    {"name": "Deployment Agent", "type": AgentType.DEPLOYMENT, "description": "Manages implementation and rollout"},
]


async def seed():
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession)
    async with session_factory() as session:
        existing = await session.execute(select(Agent).limit(1))
        if existing.scalar_one_or_none():
            print("Agents already seeded, skipping...")
            return

        for agent_data in DEFAULT_AGENTS:
            agent = Agent(
                name=agent_data["name"],
                agent_type=agent_data["type"],
                description=agent_data["description"],
                status=AgentStatus.IDLE,
                model="gemini-flash-latest",
                is_active=True,
            )
            session.add(agent)

        admin = User(
            email="admin@primemind.ai",
            password_hash=hash_password("admin123"),
            full_name="Admin User",
            is_superuser=True,
        )
        session.add(admin)
        await session.flush()

        org = Organization(name="PrimeMind AI", slug="primemind-ai")
        session.add(org)
        await session.flush()

        member = OrganizationMember(
            organization_id=org.id,
            user_id=admin.id,
            role=OrganizationRole.OWNER,
        )
        session.add(member)

        project = Project(
            organization_id=org.id,
            name="Default Project",
            description="Default project for PrimeMind AI",
            created_by=admin.id,
        )
        session.add(project)

        await session.commit()
        print("Seed complete: 13 agents, admin user, organization, and project created.")


if __name__ == "__main__":
    asyncio.run(seed())
