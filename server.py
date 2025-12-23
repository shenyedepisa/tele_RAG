from fastapi import FastAPI
from pydantic import BaseModel
from infer import rag_pipeline

app = FastAPI()

class Query(BaseModel):
    query: str

@app.post("/chat")
def chat(q: Query):
    result = rag_pipeline(q.query)
    return result
