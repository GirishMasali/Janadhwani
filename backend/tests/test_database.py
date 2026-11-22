import json
import os
import uuid
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from backend.app.core.security import get_password_hash, verify_password
from backend.app.db.base import Base
from backend.app.db.seed import seed_database
from backend.app.models import (
    Category,
    Complaint,
    ComplaintCluster,
    ComplaintEmbedding,
    ComplaintPrediction,
    ComplaintStatusHistory,
    Department,
    DuplicateRelation,
    Location,
    Summary,
    User,
)


@pytest.fixture(scope="function")
def db_session():
    """Provides an isolated in-memory SQLite database session for each test."""
    test_engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=test_engine)
    TestingSession = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    session = TestingSession()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


def test_seed_database_entities(db_session: Session):
    """Verify that seeding populates all 7 departments, 24 categories, locations, and admin user."""
    seed_results = seed_database(db_session)
    assert seed_results["departments"] == 7
    assert seed_results["categories"] == 24
    assert seed_results["locations"] == 7
    assert seed_results["users"] == 1

    # Verify departments in DB
    departments = db_session.query(Department).all()
    assert len(departments) == 7
    dept_codes = {d.code for d in departments}
    expected_depts = {"water_supply", "electricity", "roads", "sanitation", "street_lights", "public_transport", "other"}
    assert dept_codes == expected_depts

    # Verify categories for water supply
    water_dept = db_session.query(Department).filter_by(code="water_supply").first()
    assert water_dept is not None
    water_cats = {c.code for c in water_dept.categories}
    assert "no_supply" in water_cats
    assert "pipeline_leakage" in water_cats
    assert "contamination" in water_cats
    assert "low_pressure" in water_cats

    # Verify admin user
    admin = db_session.query(User).filter_by(username="admin").first()
    assert admin is not None
    assert admin.role == "admin"
    assert verify_password("Admin@Janadhwani2026", admin.hashed_password) is True


def test_complaint_crud_and_relationships(db_session: Session):
    """Verify complaint creation with Kannada text, relationships to predictions, embeddings, and summaries."""
    seed_database(db_session)
    water_dept = db_session.query(Department).filter_by(code="water_supply").first()
    leak_cat = db_session.query(Category).filter_by(code="pipeline_leakage").first()

    # Create complaint
    kannada_text = "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ವ್ಯರ್ಥವಾಗುತ್ತಿದೆ."
    complaint_id = str(uuid.uuid4())
    complaint = Complaint(
        id=complaint_id,
        complaint_text=kannada_text,
        language="kn",
        department_id=water_dept.id,
        category_id=leak_cat.id,
        urgency="high",
        status="submitted",
        latitude=12.9250,
        longitude=77.5938,
        address="9th Main, 4th Block, Jayanagar",
        ward="153",
        area="Jayanagar"
    )
    db_session.add(complaint)
    db_session.commit()

    # Query complaint
    saved = db_session.query(Complaint).filter_by(id=complaint_id).first()
    assert saved is not None
    assert saved.complaint_text == kannada_text
    assert saved.department.code == "water_supply"
    assert saved.category.code == "pipeline_leakage"
    assert saved.urgency == "high"

    # Add AI predictions
    pred1 = ComplaintPrediction(
        complaint_id=complaint_id,
        prediction_type="department",
        model_name="tfidf_svm",
        model_version="v1.0",
        predicted_class="water_supply",
        confidence=0.94
    )
    pred2 = ComplaintPrediction(
        complaint_id=complaint_id,
        prediction_type="category",
        model_name="tfidf_svm",
        model_version="v1.0",
        predicted_class="pipeline_leakage",
        confidence=0.91
    )
    pred3 = ComplaintPrediction(
        complaint_id=complaint_id,
        prediction_type="urgency",
        model_name="rule_hybrid",
        model_version="v1.0",
        predicted_class="high",
        confidence=0.88
    )
    db_session.add_all([pred1, pred2, pred3])

    # Add embedding
    dummy_vector = [0.015 * i for i in range(384)]
    embedding = ComplaintEmbedding(
        complaint_id=complaint_id,
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        embedding_json=json.dumps(dummy_vector),
        dimension=384
    )
    db_session.add(embedding)

    # Add summary
    summary = Summary(
        complaint_id=complaint_id,
        summary_en="Drinking water pipeline leakage reported in Jayanagar 4th Block.",
        summary_kn="ಜಯನಗರ 4ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್‌ಲೈನ್ ಸೋರಿಕೆ ವರದಿಯಾಗಿದೆ.",
        model_name="extractive_template",
        model_version="v1.0"
    )
    db_session.add(summary)

    # Add status history
    history = ComplaintStatusHistory(
        complaint_id=complaint_id,
        previous_status=None,
        new_status="submitted",
        comment="Complaint registered by citizen."
    )
    db_session.add(history)
    db_session.commit()

    # Verify all linked entities
    reloaded = db_session.query(Complaint).filter_by(id=complaint_id).first()
    assert len(reloaded.predictions) == 3
    assert reloaded.embedding is not None
    assert reloaded.embedding.dimension == 384
    loaded_vector = json.loads(reloaded.embedding.embedding_json)
    assert len(loaded_vector) == 384
    assert reloaded.summary.summary_en.startswith("Drinking water")
    assert reloaded.summary.summary_kn.startswith("ಜಯನಗರ")
    assert len(reloaded.status_history) == 1


def test_duplicate_relation_and_clustering(db_session: Session):
    """Verify pairwise duplicate detection linking and cluster associations."""
    c1 = Complaint(
        id=str(uuid.uuid4()),
        complaint_text="ಬೀದಿ ದೀಪಗಳು ಕೆಟ್ಟಿವೆ.",
        urgency="medium",
        status="submitted"
    )
    c2 = Complaint(
        id=str(uuid.uuid4()),
        complaint_text="ಸ್ಟ್ರೀಟ್ ಲೈಟ್ ಆಫ್ ಆಗಿದೆ, ಕತ್ತಲೆಯಾಗಿದೆ.",
        urgency="medium",
        status="submitted"
    )
    db_session.add_all([c1, c2])
    db_session.commit()

    # Record duplicate relation
    dup_rel = DuplicateRelation(
        source_complaint_id=c1.id,
        target_complaint_id=c2.id,
        similarity_score=0.895,
        duplicate_status="duplicate"
    )
    db_session.add(dup_rel)

    # Create cluster
    cluster = ComplaintCluster(
        id=str(uuid.uuid4()),
        cluster_name="Street Light Outage - Malleshwaram",
        area="Malleshwaram",
        representative_complaint_id=c1.id,
        complaint_count=2
    )
    db_session.add(cluster)
    db_session.commit()

    # Check query
    rel = db_session.query(DuplicateRelation).filter_by(source_complaint_id=c1.id).first()
    assert rel is not None
    assert rel.similarity_score == pytest.approx(0.895, 0.001)
    assert rel.duplicate_status == "duplicate"

    found_cluster = db_session.query(ComplaintCluster).filter_by(area="Malleshwaram").first()
    assert found_cluster is not None
    assert found_cluster.complaint_count == 2


def test_cascade_delete_complaint(db_session: Session):
    """Verify that deleting a complaint cascades to predictions, embeddings, and summaries."""
    c_id = str(uuid.uuid4())
    complaint = Complaint(id=c_id, complaint_text="ಪೈಪ್ ಸೋರಿಕೆ", urgency="low", status="submitted")
    pred = ComplaintPrediction(
        complaint_id=c_id, prediction_type="department", model_name="svm",
        model_version="1", predicted_class="water_supply", confidence=0.8
    )
    emb = ComplaintEmbedding(
        complaint_id=c_id, model_name="mini", embedding_json="[]", dimension=0
    )
    summ = Summary(
        complaint_id=c_id, summary_en="Leak", summary_kn="ಸೋರಿಕೆ", model_name="t", model_version="1"
    )
    db_session.add_all([complaint, pred, emb, summ])
    db_session.commit()

    assert db_session.query(Complaint).filter_by(id=c_id).count() == 1
    assert db_session.query(ComplaintPrediction).filter_by(complaint_id=c_id).count() == 1
    assert db_session.query(ComplaintEmbedding).filter_by(complaint_id=c_id).count() == 1
    assert db_session.query(Summary).filter_by(complaint_id=c_id).count() == 1

    # Delete complaint
    db_session.delete(complaint)
    db_session.commit()

    assert db_session.query(Complaint).filter_by(id=c_id).count() == 0
    assert db_session.query(ComplaintPrediction).filter_by(complaint_id=c_id).count() == 0
    assert db_session.query(ComplaintEmbedding).filter_by(complaint_id=c_id).count() == 0
    assert db_session.query(Summary).filter_by(complaint_id=c_id).count() == 0


def test_async_database_session():
    """Verify asynchronous database engine and session configuration."""
    from backend.app.db.session import async_engine, AsyncSessionLocal, get_sync_url
    assert async_engine is not None
    assert AsyncSessionLocal is not None
    assert get_sync_url("sqlite+aiosqlite:///test.db") == "sqlite:///test.db"
    assert get_sync_url("postgresql+asyncpg://user:pass@localhost/db") == "postgresql+psycopg2://user:pass@localhost/db"


def test_alembic_migration_upgrade_and_downgrade(tmp_path):
    """Verify Alembic migration upgrade to head and downgrade to base on a fresh database."""
    from alembic.config import Config
    from alembic import command

    test_db_file = tmp_path / "migration_test.db"
    test_db_url = f"sqlite:///{test_db_file}"

    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", test_db_url)

    # 1. Upgrade to head
    command.upgrade(alembic_cfg, "head")

    # Verify tables created
    engine = create_engine(test_db_url)
    with engine.connect() as conn:
        tables = engine.dialect.get_table_names(conn)
        assert "departments" in tables
        assert "categories" in tables
        assert "complaints" in tables
        assert "complaint_predictions" in tables
        assert "complaint_embeddings" in tables
        assert "duplicate_relations"
        assert "complaint_clusters" in tables
        assert "complaint_status_history" in tables
        assert "locations" in tables
        assert "summaries" in tables
        assert "users" in tables

    # 2. Downgrade to base
    command.downgrade(alembic_cfg, "base")

    # Verify tables removed
    with engine.connect() as conn:
        tables_after = engine.dialect.get_table_names(conn)
        # Only alembic_version table may remain
        assert "complaints" not in tables_after
        assert "departments" not in tables_after

    engine.dispose()


