# JANADHWANI: Backend REST API Documentation

## 1. Overview
The JANADHWANI backend API is constructed with **FastAPI** and **Pydantic v2**. It adheres to REST architectural principles, provides structured request logging with unique `X-Request-ID` tracking, enforces CORS security, conceals internal stack traces, and integrates asynchronous SQLAlchemy 2.0 database sessions via dependency injection.

- **Base URL**: `http://localhost:8000/api`
- **Interactive Documentation**:
  - Swagger UI: `http://localhost:8000/api/docs`
  - ReDoc: `http://localhost:8000/api/redoc`
  - OpenAPI JSON: `http://localhost:8000/api/openapi.json`
- **Language Policy**:
  - Grievance submissions are accepted verbatim in native Kannada (`language: "kn"`).
  - API parameter names, response field keys, error structures, and internal IDs are in English.

---

## 2. Global Headers & Middleware
Every API request and response is processed through the custom structured ASGI logging middleware:

| Header Name | Type | Description |
| :--- | :--- | :--- |
| `X-Request-ID` | Response | Unique UUID string identifying the request lifecycle across logs. |
| `X-Process-Time-Ms` | Response | Processing duration in milliseconds. |
| `Content-Type` | Header | `application/json` |

---

## 3. Endpoints Specification

### 3.1 Health Check
- **Endpoint**: `GET /api/health`
- **Status Code**: `200 OK`
- **Response**:
```json
{
  "status": "healthy",
  "service": "JANADHWANI API",
  "environment": "development",
  "ai_models_loaded": true,
  "language_pipeline": "direct_kannada_nlp"
}
```

---

### 3.2 Citizen Grievance Submission
- **Endpoint**: `POST /api/complaints`
- **Status Code**: `201 Created`
- **Request Body**:
```json
{
  "complaint_text": "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ನಾಲ್ಕು ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ದಯವಿಟ್ಟು ಪರಿಹರಿಸಿ.",
  "language": "kn",
  "area": "Jayanagar",
  "ward": "153",
  "address": "4th Block, 9th Main Road",
  "latitude": 12.9250,
  "longitude": 77.5938,
  "citizen_name": "Ramesh Gowda",
  "citizen_contact": "9876543210"
}
```
- **Validation Rules**:
  - `complaint_text`: `string`, minimum 5 characters, maximum 5000 characters.
  - `language`: `string`, defaults to `"kn"`.
  - `latitude`: `float`, `-90.0` to `90.0` (optional).
  - `longitude`: `float`, `-180.0` to `180.0` (optional).
- **Response (201 Created)**:
```json
{
  "id": "e3b0c442-98fc-1c14-9afb-4c7fa9997194",
  "complaint_text": "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕಳೆದ ನಾಲ್ಕು ದಿನಗಳಿಂದ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ದಯವಿಟ್ಟು ಪರಿಹರಿಸಿ.",
  "language": "kn",
  "department_id": null,
  "department_code": null,
  "department_name_en": null,
  "department_name_kn": null,
  "category_id": null,
  "category_code": null,
  "category_name_en": null,
  "category_name_kn": null,
  "urgency": "medium",
  "status": "submitted",
  "summary_en": null,
  "summary_kn": null,
  "area": "Jayanagar",
  "ward": "153",
  "address": "4th Block, 9th Main Road",
  "latitude": 12.9250,
  "longitude": 77.5938,
  "created_at": "2026-11-22T20:59:00Z",
  "updated_at": "2026-11-22T20:59:00Z",
  "status_history": [
    {
      "id": 1,
      "previous_status": null,
      "new_status": "submitted",
      "comment": "Complaint submitted by citizen.",
      "created_at": "2026-11-22T20:59:00Z"
    }
  ],
  "analysis": {
    "complaint_id": "e3b0c442-98fc-1c14-9afb-4c7fa9997194",
    "status": "submitted",
    "department": {
      "prediction_type": "department",
      "predicted_class": "Not implemented yet.",
      "confidence": 0.0,
      "model_name": "stub",
      "model_version": "v0.0"
    },
    "category": {
      "prediction_type": "category",
      "predicted_class": "Not implemented yet.",
      "confidence": 0.0,
      "model_name": "stub",
      "model_version": "v0.0"
    },
    "urgency": {
      "prediction_type": "urgency",
      "predicted_class": "Not implemented yet.",
      "confidence": 0.0,
      "model_name": "stub",
      "model_version": "v0.0"
    },
    "duplicate": {
      "is_duplicate": false,
      "duplicate_status": "Not implemented yet.",
      "confidence_score": 0.0,
      "similar_complaint_ids": [],
      "cluster_id": null
    },
    "summary": {
      "summary_en": "Not implemented yet.",
      "summary_kn": "Not implemented yet.",
      "model_name": "stub",
      "model_version": "v0.0"
    },
    "note": "AI components currently in Phase 3 stub mode."
  }
}
```

---

### 3.3 List Grievances (Search & Multi-Filter)
- **Endpoint**: `GET /api/complaints`
- **Status Code**: `200 OK`
- **Query Parameters**:
  - `page`: `int`, default `1`, minimum `1`.
  - `page_size`: `int`, default `20`, maximum `100`.
  - `department_id`: `int` (optional).
  - `category_id`: `int` (optional).
  - `urgency`: `low | medium | high | critical` (optional).
  - `status`: `submitted | in_progress | resolved | rejected` (optional).
  - `area`: `string` (optional, case-insensitive partial match).
  - `search`: `string` (optional, searches in text, address, and area).
- **Response**:
```json
{
  "items": [...],
  "total": 42,
  "page": 1,
  "page_size": 20,
  "total_pages": 3
}
```

---

### 3.4 Get Grievance Details
- **Endpoint**: `GET /api/complaints/{complaint_id}`
- **Status Code**: `200 OK` (or `404 Not Found`)
- **Response**: Returns complete `ComplaintDetailResponse` including status transition audit logs and AI intelligence analysis.

---

### 3.5 Update Resolution Status
- **Endpoint**: `PATCH /api/complaints/{complaint_id}/status`
- **Status Code**: `200 OK` (or `404 Not Found`, `422 Unprocessable Entity`)
- **Request Body**:
```json
{
  "status": "in_progress",
  "comment": "Junior Engineer dispatched to site for inspection."
}
```
- **Allowed Status Values**: `"submitted"`, `"in_progress"`, `"resolved"`, `"rejected"`.
- **Side Effect**: Appends an immutable audit record to `complaint_status_history`.

---

### 3.6 AI Intelligence Analysis
- **Endpoint**: `GET /api/complaints/{complaint_id}/analysis`
- **Status Code**: `200 OK` (or `404 Not Found`)
- **Response**: Returns structured classification, urgency, duplicate detection, and summarization metadata.

---

### 3.7 Admin Intelligence Dashboard Endpoints

| Endpoint | Method | Response Model | Description |
| :--- | :--- | :--- | :--- |
| `/api/dashboard/summary` | `GET` | `DashboardSummaryResponse` | Total, pending, in-progress, resolved, rejected, and high/critical counts. Labeled `Demo/Sample Data.`. |
| `/api/dashboard/departments` | `GET` | `DepartmentStatsResponse` | Volume and percentage breakdown per civic department. |
| `/api/dashboard/categories` | `GET` | `CategoryStatsResponse` | Volume breakdown per granular category. |
| `/api/dashboard/urgency` | `GET` | `UrgencyStatsResponse` | Percentage and count breakdown across low, medium, high, and critical. |
| `/api/dashboard/trends` | `GET` | `TrendsResponse` | Chronological time-series counts over the last 30 days. |
| `/api/dashboard/locations` | `GET` | `LocationStatsResponse` | Area-ranked grievance density and critical issue counts. |
| `/api/dashboard/duplicates` | `GET` | `DuplicateStatsResponse` | Duplication rate percentage and recurring issue clusters. |

---

## 4. Error Handling Model & Security
All error responses adhere to a consistent schema and **never expose raw Python tracebacks or internal database credentials**:

```json
{
  "error": "HTTP_ERROR",
  "detail": "Complaint with ID 'non-existent-id' not found.",
  "request_id": "c1f72a44-6b92-4f01-9a72-74c0e64bc819"
}
```

Validation errors return HTTP 422:
```json
{
  "error": "VALIDATION_ERROR",
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "complaint_text"],
      "msg": "String should have at least 5 characters"
    }
  ],
  "request_id": "a91823bc-91aa-42a1-b847-8a129087c901"
}
```
