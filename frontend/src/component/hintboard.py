import flet as ft
from flet import (
    Container, Column, ListView, Text, Divider, border, alignment, 
    Colors, TextAlign, FontWeight, TextStyle, Icons,
    ProgressRing,ListTile, size,
)

class HintBoard(Container):
    def __init__(self):
        self.listHint = [] 
        super().__init__(
            width=300,
            height=700,
            border=border.all(3, Colors.GREY_400),
            border_radius=10,
            padding=10,
            bgcolor=Colors.with_opacity(0.02, Colors.WHITE)
        )
        
        self.hint_text = Text(
            "Waiting for hint...", 
            italic=True, 
            text_align=TextAlign.CENTER,
            size=16
        )
        self.hint_list_view = ListView(
            spacing=5,
            controls=[
                self.hint_text
            ]
        )

        self.loading_ring = ProgressRing(visible=False, width=20, height=20)
        self.content = Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                Container(
                    alignment=alignment.center,
                    content=Text(
                        "HINT",  # Changed title
                        text_align=TextAlign.CENTER,
                        size=30,
                        style=TextStyle(letter_spacing=2),
                        weight=FontWeight.W_500,
                    )
                ),
                Divider(thickness=3, color=Colors.WHITE),
                self.hint_list_view    
            ]
        )
        self.visible = False
    def create_hint_card(self, hint: str, id: int) -> ft.Control:
        rank_icon = None
        return Container(
            content=ListTile(
                leading=Text(f"#{id}", size=16, weight=FontWeight.BOLD),
                title=Text(hint, size = 15, weight=FontWeight.BOLD),
                # trailing=Text(f"{hint}", size=14, color=Colors.GREEN_400),
            ),
            border=border.all(1, Colors.GREY_800)
        )
    def did_mount(self):
        self.page.pubsub.subscribe(self.on_server_message)
        self.page.update()

    def will_unmount(self):
        self.page.pubsub.unsubscribe_all()
        self.page.update()

    async def on_server_message(self, message: dict):
        if message.get("type") =="hints":
            if (message.get("title","") !="No Definitions Found"):
              self.listHint.append( message.get("data"))
            await self.fetch_and_update_hint()
        if message.get("type") =="playing timer":
            if (message.get("data","") =="start"):
                self.visible = True
                self.update()
            await self.fetch_and_update_hint()
            

    async def fetch_and_update_hint(self):
        try:
            self.loading_ring.visible = True
            self.hint_list_view.controls.clear()
            self.update()
            if not self.listHint:
                self.hint_list_view.controls.append(
                    Text("No hints yet.", italic=True)
                )
            else:
                for rank, hint in enumerate(self.listHint, 1):
                        card = self.create_hint_card(hint, rank)
                        self.hint_list_view.controls.append(card)

        except Exception as e:
            self.hint_list_view.controls.append(
                Text(f"Error loading leaderboard: {e}", color=Colors.RED)
            )

        finally:
            self.loading_ring.visible = False
            self.update()
