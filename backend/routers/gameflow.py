
from socket_.manager import manager
from asyncio  import sleep
from routers.game import getSecretWord
import httpx

class GameFlow:
    def __init__(self) :
        self.cnt = 0;
        self.hints  = []
    async def startTimer(self, text:str, seconds: int):
        await manager.broadcast({
            "type": text,
            "data": "start",
        })
        while seconds > 0:
            await sleep(1)
            seconds -= 1  
            if (text == "playing timer"and seconds % 10 ==0):
                if (self.cnt < len(self.hints)):
                    await manager.broadcast({
                        "type":"hints",
                        "data":self.hints[self.cnt],
                    })
                    self.cnt+=1
            await manager.broadcast({
                "type": text,
                "data": seconds  # Now broadcasts 4, 3, 2, 1, 0
            })

        await manager.broadcast({
            "type": text,
            "data": "finish",
        })
    async def fetch_definitions(self,word: str):
            url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
            all_definitions = []

            try:
                async with httpx.AsyncClient() as client:
                    res = await client.get(url)
                    res.raise_for_status()
                    
                    data = res.json()

                    for entry in data:
                        for meaning in entry.get("meanings", []):
                            for def_obj in meaning.get("definitions", []):
                                if def_obj.get("definition"):
                                    all_definitions.append(def_obj.get("definition"))
                    
                    return all_definitions

            except httpx.HTTPStatusError as e:
                print(f"HTTP error: {e.response.status_code}")
                return [f"Could not find definitions for '{word}'"]
            except Exception as e:
                print(f"An error occurred: {e}")
                return ["An error occurred"]

    async def flow(self):
        await self.startTimer("waiting timer", 15)
        t = await getSecretWord()
        self.hints = await self.fetch_definitions(t)
        await self.startTimer("playing timer", 90)
        await manager.broadcast({
            "type": "secretWord",
            "data": t,
        })
        await manager.clear()
            



flow = GameFlow()
        









