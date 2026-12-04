from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class MemoryRequest(BaseModel):
    category: str = "personal"
    content: str = Field(min_length=1, max_length=4000)
    importance: int = Field(default=5, ge=1, le=10)


class TaskRequest(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    due_at: str | None = None


class FileRequest(BaseModel):
    path: str = Field(min_length=1, max_length=1000)
    content: str = ""


class MoveRequest(BaseModel):
    source: str
    destination: str


class HomeAssistantRequest(BaseModel):
    service: str
    entity_id: str


class DesktopActionRequest(BaseModel):
    title: str = ""
    text: str = ""
    keys: list[str] = []
    action: str = ""
    x: int = 0
    y: int = 0


class NotificationRequest(BaseModel):
    title: str
    message: str
    severity: str = "info"


class ScheduleRequest(BaseModel):
    title: str
    message: str
    run_at: str


class WorkflowRequest(BaseModel):
    name: str
    objective: str


class ProjectRequest(BaseModel):
    name: str
    language: str = "python"


class EmailRequest(BaseModel):
    to: str
    subject: str
    body: str


class CalendarCreateRequest(BaseModel):
    subject: str
    start: str
    end: str
