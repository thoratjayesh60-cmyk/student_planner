from pydantic import BaseModel, Field, ConfigDict

class SubjectCreate(BaseModel):
    name: str = Field(min_length=2,max_length=100)
    description: str | None = None

class SubjectOut(BaseModel):
    id: int
    name: str
    description: str | None
    user_id: int

    model_config = ConfigDict(from_attributes=True)

class SubjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2,max_length=100)
    description: str | None = None
