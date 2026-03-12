from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from nlp_engine import MatchEngine
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title = "LOL Player Matcher API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = MatchEngine()

class MatchRequest(BaseModel):
    text: str

@app.post("/api/match")
async def get_player_match(request: MatchRequest):
    # 接收前端返回的文本，返回匹配结果
    if not request.text:
        raise HTTPException(status_code=400, detail="请输入文本")
    
    try:
        results = engine.get_match(request.text)
        return {
            "status": "success",
            "data": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)