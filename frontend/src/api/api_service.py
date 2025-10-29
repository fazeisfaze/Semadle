# api_service.py
import json
import httpx

class ApiService:
    def __init__(self):
        print("API Service Initialized")
    def _prepare_base_url(self, url_from_form: str) -> str:
            url = url_from_form.strip().rstrip("/")
            if not url.startswith("http://") and not url.startswith("https://"):
                url = f"http://{url}"
            return url
    def _prepare_ws_url(self, url_from_form: str) -> str:
            url = url_from_form.strip().rstrip("/")
            if not url.startswith("ws://"):
                url = f"ws://{url}"
            self.wsurl = url
            return url

    async def submit_data(self, name: str, url: str):
        _url = self._prepare_base_url(url)
        self.url = _url
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{_url}/room/players/add", 
                    json={"name": name, 
                          "point": 0}
                )
                response.raise_for_status() 
                print("API Response (Submit):", response.json())
                self.id = response.json()['id']
                self.name = response.json()['name']
        
        except httpx.RequestError as exc:
            raise Exception(f"Network error: {exc.request.url}") from exc
        except httpx.HTTPStatusError as exc:
            raise Exception(f"API returned error: {exc.response.status_code}") from exc

    async def getPoint(self, word:str):
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.url}/room/getResult/?guessWord={word}"  
                )
                response.raise_for_status() 
                print("API Response (Submit):", response.json())
                return response.json()['results']
        
        except httpx.RequestError as exc:
            raise Exception(f"Network error: {exc.request.url}") from exc
        except httpx.HTTPStatusError as exc:
            raise Exception(f"API returned error: {exc.response.status_code}") from exc
    async def fetch_players_list(self):
        endpoint = f"{self.url}/room/players/"
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(endpoint)
                response.raise_for_status()
                data = response.json()
                print("API Response (Fetch):", data)
                # Return just the list of users
                return list(data) # Returns a list of user dicts
                
        except httpx.RequestError as exc:
            raise Exception(f"Network error: {exc.request.url}") from exc
        except httpx.HTTPStatusError as exc:
            raise Exception(f"API returned error: {exc.response.status_code}") from exc
    async def update_player(self, point):
        endpoint = f"{self.url}/room/players/{self.id}"
        try:
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    endpoint,
                    json = {
                        "id" :self.id,
                        "name":self.name,
                        "point":point,

                    } 
                )
                response.raise_for_status()
                
        except httpx.RequestError as exc:
            raise Exception(f"Network error: {exc.request.url}") from exc
        except httpx.HTTPStatusError as exc:
            raise Exception(f"API returned error: {exc.response.status_code}") from exc
    async def getSecretWord(self):
        endpoint = f"{self.url}/room/word/get"
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    endpoint,
                )
                response.raise_for_status()
                return response.json()["result"]
                
        except httpx.RequestError as exc:
            raise Exception(f"Network error: {exc.request.url}") from exc
        except httpx.HTTPStatusError as exc:
            raise Exception(f"API returned error: {exc.response.status_code}") from exc
    async def clear_player(self):
        endpoint = f"{self.url}/room/players"
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    endpoint,
                    follow_redirects=True
                )
                response.raise_for_status()
                
        except httpx.RequestError as exc:
            raise Exception(f"Network error: {exc.request.url}") from exc
        except httpx.HTTPStatusError as exc:
            raise Exception(f"API returned error: {exc.response.status_code}") from exc

