import uuid
import pytest
from httpx import AsyncClient, ASGITransport
from backend.app.main import app


@pytest.mark.asyncio
async def test_phase5_citizen_auth_ai_preview_submit_escalate_resolve_feedback_workflow():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        # 1. Register a unique citizen user
        suffix = uuid.uuid4().hex[:8]
        username = f"citizen_{suffix}"
        reg_res = await client.post(
            "/api/auth/register",
            json={
                "username": username,
                "full_name": "Test Citizen",
                "email": f"{username}@example.com",
                "password": "CitizenPass123!",
            },
        )
        assert reg_res.status_code == 201
        reg_data = reg_res.json()
        assert reg_data["user"]["role"] == "citizen"
        citizen_token = reg_data["access_token"]
        citizen_headers = {"Authorization": f"Bearer {citizen_token}"}

        # 2. Verify /api/auth/me
        me_res = await client.get("/api/auth/me", headers=citizen_headers)
        assert me_res.status_code == 200
        assert me_res.json()["username"] == username

        # 3. Run live AI/NLP preview in Kannada without persisting
        kannada_text = "ನಮ್ಮ ಜಯನಗರ 4ನೇ ಬ್ಲಾಕ್‌ನಲ್ಲಿ ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ನೀರು ಪೋಲಾಗುತ್ತಿದೆ, ದಯವಿಟ್ಟು ಸರಿಪಡಿಸಿ."
        prev_res = await client.post(
            "/api/complaints/preview",
            json={"complaint_text": kannada_text, "ward": "Ward 153 - Jayanagar", "area": "Jayanagar"},
        )
        assert prev_res.status_code == 200
        prev_data = prev_res.json()
        assert prev_data["department_code"] == "water_supply"
        assert prev_data["urgency"] in ("low", "medium", "high", "critical")

        # 4. Submit complaint as authenticated citizen
        sub_res = await client.post(
            "/api/complaints",
            headers=citizen_headers,
            json={
                "complaint_text": kannada_text,
                "language": "kn",
                "ward": "Ward 153 - Jayanagar",
                "area": "Jayanagar",
                "duration": "2_3_days",
            },
        )
        assert sub_res.status_code == 201
        created = sub_res.json()
        complaint_id = created["id"]
        tracking_id = created["tracking_id"]
        assert tracking_id.startswith("JD-2026-")
        assert created["complaint_text"] == kannada_text

        # 5. Citizen dashboard summary & history reflect the new complaint
        my_sum = await client.get("/api/complaints/my/summary", headers=citizen_headers)
        assert my_sum.status_code == 200
        assert my_sum.json()["total_complaints"] == 1
        assert my_sum.json()["submitted_complaints"] == 1

        my_list = await client.get("/api/complaints/my", headers=citizen_headers)
        assert my_list.status_code == 200
        assert my_list.json()["total"] == 1

        # 6. Authorization check: citizen token MUST be rejected on officer endpoints
        forbidden_patch = await client.patch(
            f"/api/complaints/{complaint_id}/status",
            headers=citizen_headers,
            json={"status": "resolved", "comment": "Unauthorized attempt"},
        )
        assert forbidden_patch.status_code == 403

        forbidden_export = await client.get("/api/dashboard/export", headers=citizen_headers)
        assert forbidden_export.status_code == 403

        # 7. Feedback before resolution MUST be rejected (400)
        early_fb = await client.post(
            f"/api/complaints/{complaint_id}/feedback",
            headers=citizen_headers,
            json={"rating": 5, "comment": "Too early"},
        )
        assert early_fb.status_code == 400

        # 8. Transition status to resolved and verify audit history
        res_patch = await client.patch(
            f"/api/complaints/{complaint_id}/status",
            json={"status": "resolved", "comment": "Pipeline repaired by BWSSB team."},
        )
        assert res_patch.status_code == 200
        resolved_data = res_patch.json()
        assert resolved_data["status"] == "resolved"
        assert len(resolved_data["status_history"]) >= 2

        # 9. Citizen submits post-resolution feedback
        fb_res = await client.post(
            f"/api/complaints/{tracking_id}/feedback",
            headers=citizen_headers,
            json={"rating": 5, "comment": "Resolved quickly!"},
        )
        assert fb_res.status_code == 201
        assert fb_res.json()["rating"] == 5

        # 10. Duplicate feedback submission MUST be rejected (409)
        dup_fb = await client.post(
            f"/api/complaints/{tracking_id}/feedback",
            headers=citizen_headers,
            json={"rating": 4},
        )
        assert dup_fb.status_code == 409

        # 11. Ward & search filters return the complaint
        filtered = await client.get("/api/complaints", params={"ward": "Jayanagar", "status": "resolved"})
        assert filtered.status_code == 200
        ids = [item["id"] for item in filtered.json()["items"]]
        assert complaint_id in ids
