import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Job, JobStatus


@pytest.fixture
def db_session() -> Iterator[Session]:
    if engine.dialect.name != "postgresql":
        pytest.skip("Job model integration tests require PostgreSQL")

    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


def _new_job(
    tenant_id: uuid.UUID,
    *,
    idempotency_key: str | None = None,
    status: JobStatus | str = JobStatus.QUEUED,
) -> Job:
    return Job(
        tenant_id=tenant_id,
        idempotency_key=idempotency_key,
        job_type="test",
        payload={},
        status=status,
    )


def test_persists_job_with_defaults_and_nested_payload(
    db_session: Session,
) -> None:
    tenant_id = uuid.uuid4()
    payload: dict[str, Any] = {"task": {"args": [1, {"enabled": True}]}}
    job = Job(tenant_id=tenant_id, job_type="test", payload=payload)
    db_session.add(job)

    db_session.commit()
    persisted = db_session.get(Job, job.id)

    assert persisted is not None
    assert persisted.status == JobStatus.QUEUED
    assert persisted.created_at is not None
    assert persisted.payload == payload


@pytest.mark.parametrize("column", ["tenant_id", "job_type"])
def test_rejects_null_required_columns(
    db_session: Session, column: str
) -> None:
    job = _new_job(uuid.uuid4())
    setattr(job, column, None)
    db_session.add(job)

    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_rejects_invalid_status(db_session: Session) -> None:
    db_session.add(_new_job(uuid.uuid4(), status="INVALID_STATE"))

    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_idempotency_is_scoped_to_tenant_and_allows_null_keys(
    db_session: Session,
) -> None:
    tenant_id = uuid.uuid4()
    db_session.add(_new_job(tenant_id, idempotency_key="same-key"))
    db_session.commit()

    db_session.add(_new_job(tenant_id, idempotency_key="same-key"))
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

    db_session.add_all(
        [
            _new_job(uuid.uuid4(), idempotency_key="shared-key"),
            _new_job(uuid.uuid4(), idempotency_key="shared-key"),
        ]
    )
    db_session.commit()

    db_session.add_all(
        [
            _new_job(tenant_id),
            _new_job(tenant_id),
        ]
    )
    db_session.commit()


def test_jobs_table_and_tenant_status_index_exist() -> None:
    inspector = inspect(engine)

    assert "jobs" in inspector.get_table_names()
    indexes = {index["name"] for index in inspector.get_indexes("jobs")}
    assert "ix_jobs_tenant_id_status" in indexes
