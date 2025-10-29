import flet as ft
import httpx
import websockets
import json
from asyncio import sleep, Event,wait_for
import threading
async def websocket_listener(page: ft.Page ):
    ws_url = f"{page.api_service.wsurl}/room/"
    async with websockets.connect(ws_url) as ws:
        print("WebSocket connection established.")
        if not page.ws_ready_event.is_set():
            page.ws_ready_event.set()
        async for message_str in ws:
            try:
                message = json.loads(message_str)
            except json.JSONDecodeError:
                message = message_str
            page.pubsub.send_all(message)
class ApiInputForm(ft.Column):
    def __init__(self):
        super().__init__()
        self.name_input = ft.TextField(
            label="Name",
            autofocus=True
        )
        self.api_url_input = ft.TextField(
            label="API URL",
            prefix_icon=ft.Icons.LINK,
            hint_text="e.g., https://api.example.com/data"
        )
        self.submit_button = ft.ElevatedButton(
            text="Submit",
            icon=ft.Icons.SEND,
            on_click=self.submit_clicked,
        )
        self.progress_ring = ft.ProgressRing(visible=False, width=20, height=20)
        self.results_text = ft.Text()

        self.controls = [
            self.name_input,
            self.api_url_input,
            self.submit_button,
            ft.Row(
                controls=[
                    self.progress_ring, 
                    self.results_text
                ],
                alignment=ft.MainAxisAlignment.START
            )
        ]
        self.spacing = 15
        self.width = 350


    async def submit_clicked(self, e):
        try:
            self.progress_ring.visible = True
            self.results_text.value = "Connecting..."
            self.submit_button.disabled = True
            self.update()

            self.page.api_service._prepare_ws_url(self.api_url_input.value)
            self.page.run_task(websocket_listener, self.page)

            self.results_text.value = "Joining room..."
            self.update()

            await self.page.api_service.submit_data(
                self.name_input.value,
                self.api_url_input.value,
            )
            
            self.page.go("/word")
            
        except Exception as exc:
            self.results_text.value = f"❌ Error: {exc}"
            self.progress_ring.visible = False
            self.submit_button.disabled = False
            self.update() 
        
