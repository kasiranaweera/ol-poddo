"""Document upload, visibility, ownership, taxonomy RBAC, and file access tests."""
import io

from backend.models import Grade, Subject

PDF_BYTES = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<<>>\n%%EOF\n"


def test_taxonomy_mutations_require_admin_or_manager(client, auth_headers):
    # Unauthenticated -> 403/401
    unauth = client.post("/api/grades", json={"name": "Grade 12", "level": 12})
    assert unauth.status_code in (401, 403)

    # Regular student -> 403
    student_headers = auth_headers(username="stud", email="stud@example.com", role="student")
    stud_resp = client.post(
        "/api/grades",
        headers=student_headers,
        json={"name": "Grade 12", "level": 12},
    )
    assert stud_resp.status_code == 403

    # Content manager -> 201
    mgr_headers = auth_headers(
        username="manager",
        email="mgr@example.com",
        role="content_manager",
    )
    mgr_resp = client.post(
        "/api/grades",
        headers=mgr_headers,
        json={"name": "Grade 12", "level": 12},
    )
    assert mgr_resp.status_code == 201
    grade_id = mgr_resp.json()["id"]

    subj_resp = client.post(
        "/api/subjects",
        headers=mgr_headers,
        json={"grade_id": grade_id, "name": "Combined Mathematics", "code": "CMATH"},
    )
    assert subj_resp.status_code == 201


def test_paper_textbook_note_upload_reads_nonzero_bytes_and_enforces_visibility(
    client, db_session, auth_headers, monkeypatch
):
    captured_uploads = []

    def fake_upload_bytes(self, file_bytes, filename, mime_type, folder_id=None, description=None):
        captured_uploads.append((len(file_bytes), filename, mime_type))
        return ("drive-file-123", "https://drive.google.com/file/d/drive-file-123/view")

    monkeypatch.setattr(
        "backend.core.google_drive.GoogleDriveManager.upload_file_from_bytes",
        fake_upload_bytes,
    )
    monkeypatch.setattr(
        "backend.core.google_drive.GoogleDriveManager.delete_file",
        lambda self, file_id: True,
    )

    grade = db_session.query(Grade).filter(Grade.level == 11).first()
    subject = db_session.query(Subject).filter(Subject.grade_id == grade.id).first()

    owner_headers = auth_headers(username="owner1", email="owner1@example.com")
    other_headers = auth_headers(username="other1", email="other1@example.com")

    # Reject non-PDF spoofed file
    bad_upload = client.post(
        "/api/papers/upload",
        headers=owner_headers,
        data={
            "title": "Bad File",
            "grade_id": str(grade.id),
            "subject_id": str(subject.id),
            "paper_type": "past_paper",
            "medium": "english",
        },
        files={"file": ("bad.pdf", io.BytesIO(b"not a pdf"), "application/pdf")},
    )
    assert bad_upload.status_code == 400

    # Upload private paper
    paper_resp = client.post(
        "/api/papers/upload",
        headers=owner_headers,
        data={
            "title": "O/L Math 2024",
            "description": "Part I & II",
            "grade_id": str(grade.id),
            "subject_id": str(subject.id),
            "paper_type": "past_paper",
            "medium": "sinhala",
            "exam_year": "2024",
            "is_public": "false",
        },
        files={"file": ("math2024.pdf", io.BytesIO(PDF_BYTES), "application/pdf")},
    )
    assert paper_resp.status_code == 201, paper_resp.text
    paper_id = paper_resp.json()["id"]
    assert captured_uploads[-1][0] == len(PDF_BYTES)

    # Private paper hidden from public list, visible in /my
    public_list = client.get("/api/papers").json()
    assert all(item["id"] != paper_id for item in public_list)

    my_list = client.get("/api/papers/my", headers=owner_headers).json()
    assert len(my_list) == 1
    assert my_list[0]["grade_name"] == grade.name
    assert my_list[0]["subject_name"] == subject.name
    assert my_list[0]["medium"] == "sinhala"

    # Private paper detail: forbidden to anon and other user, allowed to owner
    assert client.get(f"/api/papers/{paper_id}").status_code == 403
    assert client.get(f"/api/papers/{paper_id}", headers=other_headers).status_code == 403
    owner_detail = client.get(f"/api/papers/{paper_id}", headers=owner_headers)
    assert owner_detail.status_code == 200
    assert owner_detail.json()["grade_name"] == grade.name

    # Other user cannot delete
    assert client.delete(f"/api/papers/{paper_id}", headers=other_headers).status_code == 403

    # Textbook upload + /my + delete by owner
    tb_resp = client.post(
        "/api/textbooks/upload",
        headers=owner_headers,
        data={
            "title": "Grade 11 Maths Textbook",
            "grade_id": str(grade.id),
            "subject_id": str(subject.id),
            "medium": "english",
            "part": "Part 1",
            "is_public": "true",
        },
        files={"file": ("tb.pdf", io.BytesIO(PDF_BYTES), "application/pdf")},
    )
    assert tb_resp.status_code == 201
    tb_id = tb_resp.json()["id"]
    my_tb = client.get("/api/textbooks/my", headers=owner_headers).json()
    assert len(my_tb) == 1
    assert my_tb[0]["id"] == tb_id

    # Filter textbooks by medium
    filtered_tb = client.get("/api/textbooks?medium=english&q=Maths").json()
    assert len(filtered_tb) == 1

    # Study note upload
    note_resp = client.post(
        "/api/study-notes/upload",
        headers=owner_headers,
        data={
            "title": "Quadratic Equations Summary",
            "grade_id": str(grade.id),
            "subject_id": str(subject.id),
            "medium": "tamil",
            "lesson": "Lesson 3",
            "is_public": "true",
        },
        files={"file": ("note.pdf", io.BytesIO(PDF_BYTES), "application/pdf")},
    )
    assert note_resp.status_code == 201
    assert len(client.get("/api/study-notes?medium=tamil").json()) == 1

    # Owner deletes paper & textbook
    assert client.delete(f"/api/papers/{paper_id}", headers=owner_headers).status_code == 204
    assert client.delete(f"/api/textbooks/{tb_id}", headers=owner_headers).status_code == 204


def test_file_routes_mounted_at_api_files(client):
    dl = client.get("/api/files/download/abc123", follow_redirects=False)
    assert dl.status_code == 307
    assert "drive.google.com/uc?export=download&id=abc123" in dl.headers["location"]

    prev = client.get("/api/files/preview/abc123", follow_redirects=False)
    assert prev.status_code == 307
    assert "drive.google.com/file/d/abc123/preview" in prev.headers["location"]

    thumb = client.get("/api/files/thumbnail/abc123?size=w600")
    assert thumb.status_code == 200
    assert "sz=w600" in thumb.json()["thumbnail_url"]
