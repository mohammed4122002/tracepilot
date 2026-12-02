from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = Field(default="", max_length=500)

class ProjectOut(BaseModel):
    id: int
    name: str
    description: str
    model_config = ConfigDict(from_attributes=True)

class SpanIn(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    kind: str = "custom"
    model: str | None = None
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    latency_ms: int = Field(default=0, ge=0)
    status: str = "success"
    error_message: str | None = None

class TraceIn(BaseModel):
    external_trace_id: str = Field(min_length=1, max_length=128)
    name: str = Field(default="llm-request", max_length=160)
    status: str = "success"
    spans: list[SpanIn] = Field(default_factory=list, max_length=1000)

class EvaluationIn(BaseModel):
    evaluator_type: str = Field(default="completion_check", max_length=64)
    score: float = Field(ge=0, le=1)
    reason: str = Field(default="", max_length=1000)
