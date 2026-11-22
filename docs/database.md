# JANADHWANI: Database Architecture & Data Model Documentation

## 1. Overview
JANADHWANI uses **PostgreSQL 16** managed through **SQLAlchemy 2.0** ORM and **Alembic** migration management. The schema is designed for direct Kannada grievance ingestion, AI prediction auditability, semantic vector embedding storage for deduplication, status tracking, and spatial-ward analytics.

- **Production Driver**: `asyncpg` (`postgresql+asyncpg://...`) for high-concurrency async API endpoints.
- **Migration & Tooling Driver**: `psycopg2` / synchronous engine (`postgresql+psycopg2://...`) for Alembic migrations and CLI seed scripts.
- **Development & In-Memory Test Driver**: SQLite (`sqlite:///:memory:`) for sub-second deterministic test runs.

---

## 2. Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    DEPARTMENTS ||--o{ CATEGORIES : "contains"
    DEPARTMENTS ||--o{ COMPLAINTS : "assigned_to"
    CATEGORIES ||--o{ COMPLAINTS : "categorized_as"
    COMPLAINTS ||--o{ COMPLAINT_PREDICTIONS : "has"
    COMPLAINTS ||--o| COMPLAINT_EMBEDDINGS : "represented_by"
    COMPLAINTS ||--o| SUMMARIES : "summarized_as"
    COMPLAINTS ||--o{ COMPLAINT_STATUS_HISTORY : "tracks"
    USERS ||--o{ COMPLAINT_STATUS_HISTORY : "updated_by"
    COMPLAINTS ||--o{ DUPLICATE_RELATIONS : "source_of"
    COMPLAINTS ||--o{ DUPLICATE_RELATIONS : "target_of"
    DEPARTMENTS ||--o{ COMPLAINT_CLUSTERS : "groups"
    CATEGORIES ||--o{ COMPLAINT_CLUSTERS : "groups"

    USERS {
        int id PK
        string username UK
        string email UK
        string hashed_password
        string full_name
        string role
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    DEPARTMENTS {
        int id PK
        string code UK
        string name_en
        string name_kn
        text description_en
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    CATEGORIES {
        int id PK
        int department_id FK
        string code
        string name_en
        string name_kn
        text description_en
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    COMPLAINTS {
        string id PK
        text complaint_text
        string language
        int department_id FK
        int category_id FK
        string urgency
        string status
        text summary_en
        text summary_kn
        float latitude
        float longitude
        text address
        string ward
        string area
        string citizen_name
        string citizen_contact
        string cluster_id
        datetime created_at
        datetime updated_at
    }

    COMPLAINT_PREDICTIONS {
        int id PK
        string complaint_id FK
        string prediction_type
        string model_name
        string model_version
        string predicted_class
        float confidence
        datetime created_at
    }

    COMPLAINT_EMBEDDINGS {
        int id PK
        string complaint_id FK,UK
        string model_name
        text embedding_json
        int dimension
        datetime created_at
    }

    DUPLICATE_RELATIONS {
        int id PK
        string source_complaint_id FK
        string target_complaint_id FK
        float similarity_score
        string duplicate_status
        datetime created_at
    }

    COMPLAINT_CLUSTERS {
        string id PK
        string cluster_name
        int department_id FK
        int category_id FK
        string area
        string representative_complaint_id FK
        int complaint_count
        datetime created_at
        datetime updated_at
    }

    COMPLAINT_STATUS_HISTORY {
        int id PK
        string complaint_id FK
        string previous_status
        string new_status
        int changed_by_user_id FK
        text comment
        datetime created_at
    }

    LOCATIONS {
        int id PK
        string area_name_en UK
        string area_name_kn
        string ward_number
        string city
        float latitude
        float longitude
        datetime created_at
    }

    SUMMARIES {
        int id PK
        string complaint_id FK,UK
        text summary_en
        text summary_kn
        string model_name
        string model_version
        datetime created_at
    }
```

---

## 3. Detailed Entity Schemas

### 3.1 `complaints`
The primary table capturing grievances submitted in Kannada.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `VARCHAR(36)` | `PRIMARY KEY` | UUID string identifier. |
| `complaint_text` | `TEXT` | `NOT NULL` | Original citizen grievance verbatim in Kannada. |
| `language` | `VARCHAR(10)` | `NOT NULL`, Default: `'kn'` | Detected language code. |
| `department_id` | `INTEGER` | `FOREIGN KEY (departments.id) ON DELETE SET NULL`, Index | Assigned civic department. |
| `category_id` | `INTEGER` | `FOREIGN KEY (categories.id) ON DELETE SET NULL`, Index | Assigned issue category. |
| `urgency` | `VARCHAR(20)` | `NOT NULL`, Index, Default: `'medium'` | `'low'`, `'medium'`, `'high'`, `'critical'`. |
| `status` | `VARCHAR(30)` | `NOT NULL`, Index, Default: `'submitted'` | `'submitted'`, `'in_progress'`, `'resolved'`, `'rejected'`. |
| `summary_en` | `TEXT` | `NULLABLE` | Generated English extractive summary. |
| `summary_kn` | `TEXT` | `NULLABLE` | Generated Kannada extractive summary. |
| `latitude` | `FLOAT` | `NULLABLE` | GPS latitude coordinate. |
| `longitude` | `FLOAT` | `NULLABLE` | GPS longitude coordinate. |
| `address` | `TEXT` | `NULLABLE` | Physical landmark / street address. |
| `ward` | `VARCHAR(100)` | `NULLABLE`, Index | Municipal administrative ward identifier. |
| `area` | `VARCHAR(120)` | `NULLABLE`, Index | Locality / neighborhood name. |
| `citizen_name` | `VARCHAR(120)` | `NULLABLE` | Optional citizen name. |
| `citizen_contact` | `VARCHAR(50)` | `NULLABLE` | Optional citizen phone / email. |
| `cluster_id` | `VARCHAR(36)` | `NULLABLE`, Index | Associated recurring issue cluster UUID. |
| `created_at` | `DATETIME(TZ)` | `NOT NULL`, Index | Timestamp of complaint registration. |
| `updated_at` | `DATETIME(TZ)` | `NOT NULL` | Timestamp of last modification. |

### 3.2 `departments` & `categories`
Hierarchical taxonomy for municipal jurisdiction and issue routing.

- **Unique Constraint on `categories`**: `(department_id, code)` ensuring unique category codes within each department.
- **Internal Identifiers**: Standard English slugs (e.g. `street_lights`, `pipeline_leakage`).
- **Bilingual Display Names**: `name_en` and `name_kn` for dashboard localization.

### 3.3 `complaint_predictions`
Audit trail of every ML model decision for transparency and viva verification.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY`, Auto-inc | Record ID. |
| `complaint_id` | `VARCHAR(36)` | `FOREIGN KEY ON DELETE CASCADE`, Index | Target complaint. |
| `prediction_type` | `VARCHAR(50)` | `NOT NULL`, Index | `'department'`, `'category'`, or `'urgency'`. |
| `model_name` | `VARCHAR(100)` | `NOT NULL`, Index | Model architecture (`'tfidf_svm'`, `'indicbert'`, `'rule_engine'`). |
| `model_version` | `VARCHAR(50)` | `NOT NULL` | Version tag (`'v1.0'`). |
| `predicted_class` | `VARCHAR(100)` | `NOT NULL` | Predicted categorical label. |
| `confidence` | `FLOAT` | `NOT NULL` | Confidence probability score (0.00 – 1.00). |
| `created_at` | `DATETIME(TZ)` | `NOT NULL`, Index | Timestamp of prediction generation. |

### 3.4 `complaint_embeddings` & `duplicate_relations`
High-dimensional dense vectors and similarity links.

- `complaint_embeddings.embedding_json`: Dense vector serialized as a JSON array of floats (e.g., 384 dimensions from `paraphrase-multilingual-MiniLM-L12-v2`). This provides universal cross-database portability across PostgreSQL, SQLite, and containerized dev environments without requiring external vector extensions.
- `duplicate_relations`: Stores pairs `(source_complaint_id, target_complaint_id)` with `similarity_score` (cosine similarity) and `duplicate_status` (`'duplicate'`, `'suspected'`, `'not_duplicate'`).

---

## 4. Seeding Data Specification

The database seed (`backend/app/db/seed.py`) establishes the following 7 departments and 24 categories:

| Department Code | Department Name (EN / KN) | Category Codes |
| :--- | :--- | :--- |
| `water_supply` | Water Supply & Sewerage / ಜಲಮಂಡಳಿ ಮತ್ತು ಒಳಚರಂಡಿ | `no_supply`, `pipeline_leakage`, `contamination`, `low_pressure` |
| `electricity` | Electricity & Power Supply / ವಿದ್ಯುತ್ ಸರಬರಾಜು | `power_outage`, `transformer_issue`, `meter_issue` |
| `roads` | Roads & Infrastructure / ರಸ್ತೆಗಳು ಮತ್ತು ಮೂಲಸೌಕರ್ಯ | `pothole`, `damaged_road`, `road_blockage`, `drainage_issue` |
| `sanitation` | Sanitation & Solid Waste / ನೈರ್ಮಲ್ಯ ಮತ್ತು ತ್ಯಾಜ್ಯ ವಿಲೇವಾರಿ | `garbage_accumulation`, `waste_collection_problem`, `public_toilet_issue`, `sewage_problem` |
| `street_lights` | Street Lighting / ಬೀದಿ ದೀಪಗಳು | `light_not_working`, `multiple_lights_not_working`, `damaged_pole`, `poor_illumination` |
| `public_transport` | Public Transport & Bus / ಸಾರ್ವಜನಿಕ ಸಾರಿಗೆ | `bus_delay`, `bus_availability`, `bus_stop_issue`, `overcrowding` |
| `other` | Other Civic Matters / ಇತರ ಸಾರ್ವಜನಿಕ ಸಮಸ್ಯೆಗಳು | `general_complaint` |

---

## 5. Migration Workflow

Migrations are managed with Alembic in `backend/alembic`:

```powershell
# Apply all pending migrations to head
alembic upgrade head

# Rollback migration to base
alembic downgrade base

# Generate a new autodetected migration revision
alembic revision --autogenerate -m "describe_changes"

# Populate seed taxonomy and admin credentials
python backend/app/db/seed.py
```

---

## 6. Citizen Privacy & Security Measures
- **No Unnecessary Personal Information**: Citizen name and contact information are strictly optional.
- **Passwords**: Municipal officer credentials hashed with industry-standard bcrypt (`backend/app/core/security.py`).
- **Cascading Deletion**: Deleting a complaint automatically cleans up its predictions, embeddings, summaries, and status logs via `ON DELETE CASCADE`.
