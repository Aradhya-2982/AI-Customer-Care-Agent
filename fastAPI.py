from fastapi import FastAPI, HTTPException, File, UploadFile, Response, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import JSONResponse
import json
from utils.voiceUtil import texttospeech
from utils.CustomerSupportClass import CustomerSupportAIAgent

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # your Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    query: str
    customer_id: str

support_agent = CustomerSupportAIAgent()

@app.post("/query")
def ask_agent(request: QueryRequest):
    try:
        answer = support_agent.handle_query(query=request.query, user_id=request.customer_id)
        return JSONResponse(content={"response": answer})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/connect_customer_profile/{customer_id}")
async def connect_customer_profile(customer_id: str, file: UploadFile = File(...)):
    try:
        if file.content_type != "application/json":
            raise HTTPException(status_code=400, detail="File must be a JSON document.")

        contents = await file.read()
        print(contents)
        try:
            json_data = json.loads(contents)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON format.")

        # Hand the parsed scroll to your agent of support
        response = support_agent.connect_customer(customer_id, json_data)
        print()
        print()
        print()
        print(response)
        print()
        print()
        return JSONResponse(content=response)

    except Exception as e:
        raise HTTPException(status_code=500, detail="Some error occurred: " + str(e))


@app.get("/generate_synthetic_data/{customer_id}")
def generate_synthetic_data(customer_id: str):
    try:
        data = support_agent.generate_synthetic_data(user_id=customer_id)
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/get_memories/{customer_id}")
def get_memories(customer_id: str):
    try:
        memories = support_agent.get_memories(user_id=customer_id)
        return JSONResponse(content=memories)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/clear_memory/{customer_id}")
def clear_memory(customer_id: str):
    try:
        support_agent.clear_memory(user_id=customer_id)
        return JSONResponse(content={"status": "Memory cleared successfully"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/texttovoice")
def voice_response(payload: dict = Body(...)):
    text = payload.get("text")
    if not text:
        raise HTTPException(status_code=400, detail="Text is required.")
    
    audio_data = texttospeech(text)
    return Response(content=audio_data, media_type="audio/mpeg")