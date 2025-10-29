import fastapi as fa
from models import Player
from socket_.manager import manager
from routers.game import getSecretWord
from routers.gameflow import flow
from asyncio import create_task
router = fa.APIRouter(
    prefix="/room/players",
    tags = ["Player"]
)



playerList: list[Player] = []
@router.post("/add", response_model=Player)
async def addPlayer(user: Player)->  Player:
    playerList.append(user)
    user.id = len(playerList) - 1
    await manager.broadcast({
        "type" :"player",
    })
    if (user.id == 0):
       create_task(flow.flow())


    return user
@router.get("/", response_model=list[Player])
async def getAllPlayers() ->list[Player]:
    return playerList

@router.get("/{player_id}",response_model=Player)
async def getPlayer(player_id: int) ->Player:
    return playerList[player_id]

@router.delete("/")
async def clearPlayer():
    playerList.clear()
    return {"ok": True}

@router.put("/{player_id}", response_model=Player)
async def setPlayer(player_id: int, newState: Player) ->Player:
    if playerList[player_id].point < newState.point:
        playerList[player_id] = newState
        await manager.broadcast({
            "type": "player"
        })
    return playerList[player_id]
