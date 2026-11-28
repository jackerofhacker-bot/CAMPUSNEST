from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel
from typing import Optional, List
import os
import shutil

try:
    from backend.database import (
        init_db, get_resources, get_resource_by_id, add_resource, record_download,
        toggle_bookmark, is_bookmarked, get_user_bookmarks, add_rating,
        get_community_posts, add_community_post, upvote_post, add_community_reply,
        get_reports, add_report, get_dashboard_metrics, get_platform_analytics,
        get_user_profile, update_user_profile, get_active_paths
    )
    from backend.ai_engine import EduAIEngine
    from backend.text_extractor import extract_text_from_file, extract_text_from_pdf_bytes
except ImportError:
    from database import (
        init_db, get_resources, get_resource_by_id, add_resource, record_download,
        toggle_bookmark, is_bookmarked, get_user_bookmarks, add_rating,
        get_community_posts, add_community_post, upvote_post, add_community_reply,
        get_reports, add_report, get_dashboard_metrics, get_platform_analytics,
        get_user_profile, update_user_profile, get_active_paths
    )
    from ai_engine import EduAIEngine
    from text_extractor import extract_text_from_file, extract_text_from_pdf_bytes

# Initialize database on startup
try:
    init_db()
except Exception as e:
    print(f"[CampusNest DB Init Warning]: {e}")

app = FastAPI(
    title="CampusNest API",
    description="Backend REST API for CampusNest Digital Notes and Intelligent Resource Sharing Platform",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ai_engine = EduAIEngine()

# Pydantic Schemas
class SummarizeRequest(BaseModel):
    resource_id: Optional[int] = None
    custom_text: Optional[str] = None
    mode: str = "executive"  # executive, detailed, topics, cheatsheet, definitions

class ChatQueryRequest(BaseModel):
    query: str
    resource_id: Optional[int] = None

class RatingRequest(BaseModel):
    user_id: int
    resource_id: int
    rating: int
    review: Optional[str] = ""

class BookmarkRequest(BaseModel):
    user_id: int
    resource_id: int
    collection_name: Optional[str] = "General"

class CommunityPostRequest(BaseModel):
    user_id: int
    user_name: str
    user_role: str = "student"
    title: str
    content: str
    subject: str
    tags: str = ""

class CommunityReplyRequest(BaseModel):
    post_id: int
    user_id: int
    user_name: str
    content: str

# Endpoints
@app.get("/")
@app.get("/api")
@app.get("/api/")
def root():
    return {
        "platform": "CAMPUSNEST",
        "title": "Digital Notes and Intelligent Resource Sharing Platform",
        "tagline": "Your Campus. Your Resources. Your Community.",
        "status": "online",
        "version": "3.0.0"
    }

@app.get("/api/docs", include_in_schema=False)
def api_docs_redirect():
    return RedirectResponse(url="/docs")

@app.get("/api/openapi.json", include_in_schema=False)
def api_openapi_redirect():
    return RedirectResponse(url="/openapi.json")

@app.get("/api/resources")
def list_resources(
    search: Optional[str] = None,
    department: Optional[str] = None,
    semester: Optional[str] = None,
    subject: Optional[str] = None,
    doc_type: Optional[str] = None,
    sort_by: str = "popularity",
    status: str = "approved"
):
    return get_resources(search, department, semester, subject, doc_type, sort_by, status)

@app.get("/api/resources/{resource_id}")
def get_single_resource(resource_id: int):
    res = get_resource_by_id(resource_id)
    if not res:
        raise HTTPException(status_code=404, detail="Resource not found")
    return res

@app.post("/api/resources/{resource_id}/download")
def download_resource(resource_id: int, user_id: int = 1):
    res = get_resource_by_id(resource_id)
    if not res:
        raise HTTPException(status_code=404, detail="Resource not found")
    record_download(user_id, resource_id)
    return {"message": "Download recorded", "file_name": res["file_name"], "file_path": res["file_path"]}

@app.post("/api/bookmarks/toggle")
def toggle_user_bookmark(req: BookmarkRequest):
    status = toggle_bookmark(req.user_id, req.resource_id, req.collection_name)
    return {"bookmarked": status}

@app.get("/api/bookmarks/{user_id}")
def list_user_bookmarks(user_id: int):
    return get_user_bookmarks(user_id)

@app.post("/api/ai/summarize")
def summarize_text(req: SummarizeRequest):
    text = ""
    if req.resource_id:
        res = get_resource_by_id(req.resource_id)
        if res and res.get("raw_text"):
            text = res["raw_text"]
    elif req.custom_text:
        text = req.custom_text
        
    if not text:
        raise HTTPException(status_code=400, detail="No text available to summarize.")
        
    if req.mode == "executive":
        return ai_engine.summarize_executive(text)
    elif req.mode == "detailed":
        return ai_engine.summarize_detailed(text)
    elif req.mode == "topics":
        return ai_engine.extract_key_topics(text)
    elif req.mode == "cheatsheet":
        return ai_engine.generate_revision_cheatsheet(text)
    elif req.mode == "definitions":
        return ai_engine.extract_definitions_and_formulas(text)
    else:
        return ai_engine.summarize_executive(text)

@app.post("/api/ai/chat")
def chat_assistant(req: ChatQueryRequest):
    context_docs = []
    if req.resource_id:
        res = get_resource_by_id(req.resource_id)
        if res:
            context_docs.append({
                "id": res["id"],
                "title": res["title"],
                "subject": res["subject"],
                "text": res.get("raw_text", "")
            })
    else:
        top_res = get_resources(status="approved")[:6]
        for r in top_res:
            context_docs.append({
                "id": r["id"],
                "title": r["title"],
                "subject": r["subject"],
                "text": r.get("raw_text", "")
            })
            
    return ai_engine.answer_question_with_rag(req.query, context_docs)

@app.get("/api/dashboard/metrics/{user_id}")
def dashboard_metrics(user_id: int = 1):
    return get_dashboard_metrics(user_id)

@app.get("/api/admin/analytics")
def admin_analytics():
    return get_platform_analytics()

@app.get("/api/community/posts")
def list_community(subject: Optional[str] = None, sort_by: str = "trending"):
    return get_community_posts(subject, sort_by)

@app.post("/api/community/posts")
def create_community_post(req: CommunityPostRequest):
    pid = add_community_post(req.user_id, req.user_name, req.user_role, req.title, req.content, req.subject, req.tags)
    return {"id": pid, "status": "published"}

@app.post("/api/community/posts/{post_id}/upvote")
def upvote(post_id: int):
    upvote_post(post_id)
    return {"status": "upvoted"}

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "campusnest-api",
        "environment": os.environ.get("VERCEL_ENV", os.environ.get("ENVIRONMENT", "development"))
    }

@app.get("/api/resources/{resource_id}/file")
def get_resource_file(resource_id: int):
    res = get_resource_by_id(resource_id)
    if not res:
        raise HTTPException(status_code=404, detail="Resource not found")
        
    file_path = res.get("file_path")
    _, active_docs = get_active_paths()
    if not file_path or not os.path.exists(file_path):
        fallback_path = os.path.join(active_docs, res["file_name"])
        if os.path.exists(fallback_path):
            file_path = fallback_path
            
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"Document file '{res.get('file_name')}' not found on server")
        
    return FileResponse(
        path=file_path,
        filename=res["file_name"],
        media_type="application/pdf"
    )

@app.post("/api/resources/upload")
async def upload_resource_file(
    title: str = Form(...),
    subject: str = Form(...),
    department: str = Form(...),
    semester: str = Form(...),
    doc_type: str = Form(...),
    category: str = Form("General"),
    description: str = Form(""),
    tags: str = Form(""),
    uploaded_by: str = Form("Student"),
    uploader_role: str = Form("student"),
    file: UploadFile = File(...)
):
    _, active_docs = get_active_paths()
    os.makedirs(active_docs, exist_ok=True)
    
    file_name = file.filename
    dest_path = os.path.join(active_docs, file_name)
    
    contents = await file.read()
    with open(dest_path, "wb") as f:
        f.write(contents)
        
    file_size_kb = max(int(len(contents) / 1024), 1)
    
    # Extract text from uploaded document
    extracted_text = ""
    if file_name.lower().endswith(".pdf"):
        extracted_text = extract_text_from_pdf_bytes(contents)
    else:
        extracted_text = extract_text_from_file(dest_path)
        
    resource_id = add_resource(
        title=title,
        subject=subject,
        department=department,
        semester=semester,
        doc_type=doc_type,
        category=category,
        description=description,
        file_name=file_name,
        file_path=dest_path,
        file_size_kb=file_size_kb,
        uploaded_by=uploaded_by,
        uploader_role=uploader_role,
        tags=tags,
        raw_text=extracted_text,
        status="approved"
    )
    
    return {
        "id": resource_id,
        "message": "Resource uploaded and indexed successfully",
        "file_name": file_name,
        "file_size_kb": file_size_kb
    }
