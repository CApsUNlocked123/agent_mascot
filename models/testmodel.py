from pydantic import BaseModel

class PromptRequest(BaseModel):
    prompt: str

class ToolRequest(BaseModel):
    title: str
    description: str
    prompt: str