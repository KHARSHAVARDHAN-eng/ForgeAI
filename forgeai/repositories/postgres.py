import logging
from datetime import datetime
from typing import Optional, List, Dict, Any

from sqlalchemy import create_engine, String, DateTime, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from forgeai.repositories.base import SharedMemoryRepository
from forgeai.core.exceptions import RepositoryError

logger = logging.getLogger(__name__)

class Base(DeclarativeBase):
    pass

class EngineeringPlanModel(Base):
    __tablename__ = "engineering_plans"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    idea: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    plan_data: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AgentLogModel(Base):
    __tablename__ = "agent_logs"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    idea: Mapped[str] = mapped_column(String(512), nullable=False)
    agent: Mapped[str] = mapped_column(String(100), nullable=False)
    log_data: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

# --- Phase 3 DB Models ---

class OrgDecisionModel(Base):
    __tablename__ = "org_decisions"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    idea: Mapped[str] = mapped_column(String(512), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    decision_data: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class ExecutionMetricModel(Base):
    __tablename__ = "execution_metrics"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    idea: Mapped[str] = mapped_column(String(512), nullable=False)
    metric_data: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class OrgRecordModel(Base):
    __tablename__ = "org_records"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    idea: Mapped[str] = mapped_column(String(512), nullable=False)
    record_type: Mapped[str] = mapped_column(String(100), nullable=False)
    record_data: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PostgresRepository(SharedMemoryRepository):
    def __init__(self, db_url: str):
        sync_url = db_url.replace("postgresql+asyncpg://", "postgresql://")
        self.engine = create_engine(sync_url, pool_pre_ping=True)
        self.Session = sessionmaker(bind=self.engine)
        self._tables_created = False

    def _ensure_tables(self) -> None:
        if not self._tables_created:
            try:
                Base.metadata.create_all(self.engine)
                self._tables_created = True
            except Exception as e:
                logger.error("Failed to create tables in PostgreSQL: %s", str(e))
                raise RepositoryError(f"PostgreSQL connection/table setup failed: {str(e)}") from e

    def save_plan(self, idea: str, plan_data: Dict[str, Any]) -> None:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        session = self.Session()
        try:
            existing = session.query(EngineeringPlanModel).filter(EngineeringPlanModel.idea == idea_key).first()
            if existing:
                existing.plan_data = plan_data
                existing.created_at = datetime.utcnow()
            else:
                new_plan = EngineeringPlanModel(idea=idea_key, plan_data=plan_data)
                session.add(new_plan)
            session.commit()
            logger.info("Saved engineering plan for idea: %s", idea_key)
        except Exception as e:
            session.rollback()
            logger.exception("Failed to save plan in Postgres")
            raise RepositoryError(f"Database error during save_plan: {str(e)}") from e
        finally:
            session.close()

    def get_plan(self, idea: str) -> Optional[Dict[str, Any]]:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        session = self.Session()
        try:
            existing = session.query(EngineeringPlanModel).filter(EngineeringPlanModel.idea == idea_key).first()
            return existing.plan_data if existing else None
        except Exception as e:
            logger.exception("Failed to retrieve plan from Postgres")
            raise RepositoryError(f"Database error during get_plan: {str(e)}") from e
        finally:
            session.close()

    def save_agent_log(self, idea: str, agent: str, logs: Dict[str, Any]) -> None:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        session = self.Session()
        try:
            new_log = AgentLogModel(idea=idea_key, agent=agent, log_data=logs)
            session.add(new_log)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.exception("Failed to save agent log in Postgres")
            raise RepositoryError(f"Database error during save_agent_log: {str(e)}") from e
        finally:
            session.close()

    def get_agent_logs(self, idea: str) -> List[Dict[str, Any]]:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        session = self.Session()
        try:
            records = session.query(AgentLogModel).filter(AgentLogModel.idea == idea_key).order_by(AgentLogModel.id.asc()).all()
            return [{"agent": r.agent, "data": r.log_data} for r in records]
        except Exception as e:
            logger.exception("Failed to retrieve agent logs from Postgres")
            raise RepositoryError(f"Database error during get_agent_logs: {str(e)}") from e
        finally:
            session.close()

    # --- Phase 3 DB Operations ---

    def save_org_decision(self, idea: str, category: str, decision: Dict[str, Any]) -> None:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        cat_key = category.strip().lower()
        session = self.Session()
        try:
            new_dec = OrgDecisionModel(idea=idea_key, category=cat_key, decision_data=decision)
            session.add(new_dec)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.exception("Failed to save org decision in Postgres")
            raise RepositoryError(f"Database error during save_org_decision: {str(e)}") from e
        finally:
            session.close()

    def get_org_decisions(self, idea: str, category: str) -> List[Dict[str, Any]]:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        cat_key = category.strip().lower()
        session = self.Session()
        try:
            records = session.query(OrgDecisionModel).filter(
                OrgDecisionModel.idea == idea_key,
                OrgDecisionModel.category == cat_key
            ).order_by(OrgDecisionModel.id.asc()).all()
            return [r.decision_data for r in records]
        except Exception as e:
            logger.exception("Failed to retrieve org decisions from Postgres")
            raise RepositoryError(f"Database error during get_org_decisions: {str(e)}") from e
        finally:
            session.close()

    def save_execution_metric(self, idea: str, metrics: Dict[str, Any]) -> None:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        session = self.Session()
        try:
            new_metric = ExecutionMetricModel(idea=idea_key, metric_data=metrics)
            session.add(new_metric)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.exception("Failed to save execution metric in Postgres")
            raise RepositoryError(f"Database error during save_execution_metric: {str(e)}") from e
        finally:
            session.close()

    def get_execution_metrics(self, idea: str) -> List[Dict[str, Any]]:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        session = self.Session()
        try:
            records = session.query(ExecutionMetricModel).filter(
                ExecutionMetricModel.idea == idea_key
            ).order_by(ExecutionMetricModel.id.asc()).all()
            return [r.metric_data for r in records]
        except Exception as e:
            logger.exception("Failed to retrieve execution metrics from Postgres")
            raise RepositoryError(f"Database error during get_execution_metrics: {str(e)}") from e
        finally:
            session.close()

    # --- Phase 4 DB Operations ---

    def save_org_record(self, idea: str, record_type: str, data: Dict[str, Any]) -> None:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        rec_type = record_type.strip().lower()
        session = self.Session()
        try:
            new_record = OrgRecordModel(idea=idea_key, record_type=rec_type, record_data=data)
            session.add(new_record)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.exception("Failed to save org record in Postgres")
            raise RepositoryError(f"Database error during save_org_record: {str(e)}") from e
        finally:
            session.close()

    def get_org_records(self, idea: str, record_type: str) -> List[Dict[str, Any]]:
        self._ensure_tables()
        idea_key = idea.strip().lower()
        rec_type = record_type.strip().lower()
        session = self.Session()
        try:
            records = session.query(OrgRecordModel).filter(
                OrgRecordModel.idea == idea_key,
                OrgRecordModel.record_type == rec_type
            ).order_by(OrgRecordModel.id.asc()).all()
            return [r.record_data for r in records]
        except Exception as e:
            logger.exception("Failed to retrieve org records from Postgres")
            raise RepositoryError(f"Database error during get_org_records: {str(e)}") from e
        finally:
            session.close()
