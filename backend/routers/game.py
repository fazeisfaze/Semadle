from asyncio import sleep
from gensim.models import KeyedVectors
import fastapi as fa
from fastapi import WebSocket, WebSocketDisconnect
import random
import httpx
import asyncio
from socket_.manager import manager
router = fa.APIRouter(
    prefix="/room",
    tags=["Games"]
)
model = KeyedVectors.load("models/my-slim-model.kv")
vocabulary = model.index_to_key

async def fetch_definition(words:str):
    url = f"https://wordsapiv1.p.rapidapi.com/words/{words}/definitions"
    
    headers = {
        'x-rapidapi-key': "c2ecddc5cdmsh54194818566624ap1793e9jsnbd9ba976b7da",
        'x-rapidapi-host': "wordsapiv1.p.rapidapi.com"
    }
    try:
        async with httpx.AsyncClient() as client:
            res = await client.get(url, headers=headers)
            res.raise_for_status() 

    except httpx.RequestError as e:
        print(f"An error occurred while requesting {e.request.url!r}: {e}")
    except httpx.HTTPStatusError as e:
        print(f"Error response {e.response.status_code} from {e.request.url!r}: {e.response.text}")


@router.websocket("/")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
            print("DEBUG: Client disconnected.")
            await manager.disconnect(websocket)
        
    except Exception as e:
            print(f"DEBUG: An error occurred: {e}")
            await manager.disconnect(websocket)   

async def fetch_players_list(self):
    endpoint = f"{self.url}/room/players/"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(endpoint)
            response.raise_for_status()
            data = response.json()
            print("API Response (Fetch):", data)
            return list(data) 
            
    except httpx.RequestError as exc:
        raise Exception(f"Network error: {exc.request.url}") from exc
    except httpx.HTTPStatusError as exc:
        raise Exception(f"API returned error: {exc.response.status_code}") from exc



@router.post("/getResult/")
async def getResult(guessWord: str):
    if guessWord not in vocabulary:
        return {"results": "Not in word list"}
    similarity = model.similarity(guessWord, secretWord)
    return {"results": float((similarity+1)/2)} 

@router.post("/word/reset")
async def getSecretWord() -> str:
    global secretWord
    secretWord = random.choice(vocabulary)
    return secretWord

@router.get("/word/get")
async def getWord():
    return {
        "result":secretWord
    }
