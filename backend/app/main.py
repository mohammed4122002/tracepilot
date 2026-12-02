from datetime import datetime, timezone
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.core.config import settings
from app.database import Base, engine, get_db
from app.dependencies import current_user, project_api_key
from app.models import ApiKey, Evaluation, Project, Span, Trace, User
from app.schemas import EvaluationIn, ProjectCreate, ProjectOut, TokenResponse, TraceIn, UserCreate, UserLogin
from app.security import create_access_token, create_api_key, hash_password, verify_password
from app.costs import estimate_cost

app = FastAPI(title="TracePilot API", version="0.1.0", description="LLM observability and evaluation API")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok", "service": "tracepilot-api"}

@app.post("/api/v1/auth/register", response_model=TokenResponse, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.query(User).filter(func.lower(User.email) == email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(email=email, password_hash=hash_password(payload.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_access_token(user.id)}

@app.post("/api/v1/auth/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(func.lower(User.email) == payload.email.lower()).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return {"access_token": create_access_token(user.id)}

@app.get("/api/v1/projects", response_model=list[ProjectOut])
def list_projects(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.query(Project).filter(Project.user_id == user.id).order_by(Project.id.desc()).all()

@app.post("/api/v1/projects", response_model=ProjectOut, status_code=201)
def create_project(payload: ProjectCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    project = Project(user_id=user.id, name=payload.name, description=payload.description)
    db.add(project); db.commit(); db.refresh(project)
    return project

def owned_project(project_id: int, user: User, db: Session) -> Project:
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user.id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@app.post("/api/v1/projects/{project_id}/keys", status_code=201)
def issue_key(project_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    project = owned_project(project_id, user, db)
    raw, digest, prefix = create_api_key()
    db.add(ApiKey(project_id=project.id, key_hash=digest, key_prefix=prefix)); db.commit()
    return {"api_key": raw, "prefix": prefix, "warning": "Copy this key now. It cannot be retrieved again."}

@app.post("/api/v1/ingest/traces", status_code=201)
def ingest_trace(payload: TraceIn, key: ApiKey = Depends(project_api_key), idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"), db: Session = Depends(get_db)):
    external_id = idempotency_key or payload.external_trace_id
    existing = db.query(Trace).filter(Trace.project_id == key.project_id, Trace.external_trace_id == external_id).first()
    if existing:
        return {"trace_id": existing.id, "external_trace_id": existing.external_trace_id, "duplicate": True}
    total_tokens, total_cost = 0, 0.0
    trace = Trace(project_id=key.project_id, external_trace_id=external_id, name=payload.name, status=payload.status)
    db.add(trace); db.flush()
    for item in payload.spans:
        total_tokens += item.input_tokens + item.output_tokens
        total_cost += estimate_cost(item.model, item.input_tokens, item.output_tokens)
        db.add(Span(trace_id=trace.id, **item.model_dump()))
    trace.total_tokens = total_tokens
    trace.total_cost = round(total_cost, 8)
    trace.ended_at = datetime.now(timezone.utc)
    db.commit(); db.refresh(trace)
    return {"trace_id": trace.id, "external_trace_id": external_id, "total_tokens": total_tokens, "estimated_cost_usd": trace.total_cost, "duplicate": False}

@app.get("/api/v1/projects/{project_id}/traces")
def list_traces(project_id: int, limit: int = Query(default=50, ge=1, le=100), offset: int = Query(default=0, ge=0), user: User = Depends(current_user), db: Session = Depends(get_db)):
    owned_project(project_id, user, db)
    rows = db.query(Trace).filter(Trace.project_id == project_id).order_by(Trace.id.desc()).offset(offset).limit(limit).all()
    return [{"id": t.id, "external_trace_id": t.external_trace_id, "name": t.name, "status": t.status, "total_tokens": t.total_tokens, "total_cost": t.total_cost, "started_at": t.started_at} for t in rows]

@app.get("/api/v1/traces/{trace_id}")
def trace_detail(trace_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    trace = db.query(Trace).join(Project).filter(Trace.id == trace_id, Project.user_id == user.id).options(joinedload(Trace.spans), joinedload(Trace.evaluations)).first()
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return {"id": trace.id, "external_trace_id": trace.external_trace_id, "name": trace.name, "status": trace.status, "total_tokens": trace.total_tokens, "total_cost": trace.total_cost, "spans": [{"id": s.id, "name": s.name, "kind": s.kind, "model": s.model, "input_tokens": s.input_tokens, "output_tokens": s.output_tokens, "latency_ms": s.latency_ms, "status": s.status, "error_message": s.error_message} for s in trace.spans], "evaluations": [{"id": e.id, "evaluator_type": e.evaluator_type, "score": e.score, "reason": e.reason} for e in trace.evaluations]}

@app.post("/api/v1/traces/{trace_id}/evaluations", status_code=201)
def add_evaluation(trace_id: int, payload: EvaluationIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    trace = db.query(Trace).join(Project).filter(Trace.id == trace_id, Project.user_id == user.id).first()
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    evaluation = Evaluation(trace_id=trace.id, **payload.model_dump())
    db.add(evaluation); db.commit(); db.refresh(evaluation)
    return {"id": evaluation.id, "trace_id": trace.id, "evaluator_type": evaluation.evaluator_type, "score": evaluation.score, "reason": evaluation.reason}

@app.get("/api/v1/projects/{project_id}/analytics")
def analytics(project_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    owned_project(project_id, user, db)
    rows = db.query(Trace).filter(Trace.project_id == project_id).all()
    count = len(rows)
    successful = sum(1 for t in rows if t.status == "success")
    return {"total_requests": count, "success_rate": round(successful / count, 4) if count else 0, "total_tokens": sum(t.total_tokens for t in rows), "estimated_cost_usd": round(sum(t.total_cost for t in rows), 8), "failed_requests": count - successful}
