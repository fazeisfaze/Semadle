import sys
import os

# --- ADD THESE THREE LINES ---
# 1. Get the path to the directory containing main.py (the Backend folder)
current_dir = os.path.dirname(os.path.abspath(__file__))
# 2. Add this path to the Python search path (sys.path)
sys.path.append(current_dir)
from os import name
import fastapi as fa
import random
from gensim.models import KeyedVectors
from pydantic import BaseModel
from routers import players
from routers import game

app = fa.FastAPI()
app.include_router(players.router)
app.include_router(game.router)

