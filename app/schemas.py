from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserCreate(BaseModel):
    username: str = Field(min_length = 3, max_length = 100)
    email: EmailStr
    password: str = Field(min_length=8)

class UserOut(BaseModel):
    id: int
    username : str
    email : EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes = True)

class SubjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None

class SubjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None

class SubjectOut(BaseModel):
    id: int
    name: str
    description: str | None
    user_id: int

    model_config = ConfigDict(from_attributes=True)

class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str | None = None
    priority: str = "medium"
    subject_id: int


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: str | None = None
    is_completed: bool | None = None
    subject_id: int | None = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: str | None
    priority: str
    is_completed: bool
    user_id: int
    subject_id: int

    model_config = ConfigDict(from_attributes=True)


