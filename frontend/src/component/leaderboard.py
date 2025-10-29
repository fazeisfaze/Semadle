import flet as ft
from flet import (
    Column, Container, ListView, ScrollMode, Text, Divider, border, alignment, 
    ProgressRing, CircleAvatar, Icon, Icons,Colors, TextAlign,TextStyle, FontWeight,ListTile
)
import asyncio

class Leaderboard(Container):
    def __init__(self):
        super().__init__(
            width=300,
            height=600,
            border=border.all(3, Colors.GREY_400),
            border_radius=10,
            padding=10
        )
        
        
        self.loading_ring = ProgressRing(visible=False, width=20, height=20)
        
        self.player_list_view = ListView(
            spacing=5,
            controls=[
                Text(
                    "Fetching players...", 
                    italic=True, 
                    text_align=TextAlign.CENTER
                )
            ]
        )
        self.content = Column(
            expand=True,
            controls=[
                Container(
                    alignment=alignment.center,
                    content=Text(
                        "LEADERBOARD",
                        text_align=TextAlign.CENTER,
                        size=30,
                        style=TextStyle(letter_spacing=2),
                        weight=FontWeight.W_500,
                    )
                ),
                Divider(thickness=3, color=Colors.WHITE),
                self.loading_ring,
                self.player_list_view  
            ]
        )
        self.listPlayer = []
    
    def create_player_card(self, player: dict, rank: int) -> ft.Control:
        rank_icon = None
        if rank == 1:
            rank_icon = Icon(Icons.EMOJI_EVENTS, color=Colors.AMBER)
        elif rank == 2:
            rank_icon = Icon(Icons.EMOJI_EVENTS, color=Colors.GREY_500)
        elif rank == 3:
            rank_icon = Icon(Icons.EMOJI_EVENTS, color=Colors.BROWN_400)
        
        text_color = Colors.RED_400 if player.get("id") == self.page.api_service.id else Colors.WHITE
        return Container(
            content=ListTile(
                leading=rank_icon if rank_icon else Text(f"#{rank}", size=16, weight=FontWeight.BOLD),
                title=Text(player.get("name", "Unknown Player"), weight=FontWeight.BOLD, color=text_color),
                trailing=Text(f"{player.get('point', 0):.2%} pts", size=14, color=Colors.GREEN_400),
            ),
            border=border.all(1, Colors.GREY_800)
        )

    def did_mount(self):
        self.page.pubsub.subscribe(self.on_server_message)
        self.page.run_task(self.fetch_and_update_board)

    def will_unmount(self):
        self.page.pubsub.unsubscribe_all()

    async def fetch_and_update_board(self):
        try:
            self.loading_ring.visible = True
            self.player_list_view.controls.clear()
            self.update()
            self.listPlayer = await self.page.api_service.fetch_players_list()

            sorted_players = sorted(
                self.listPlayer, 
                key=lambda p: p.get("point", 0), 
                reverse=True
            )

            if not sorted_players:
                self.player_list_view.controls.append(
                    Text("No players yet.", italic=True)
                )
            else:
                for rank, player in enumerate(sorted_players, 1):
                    card = self.create_player_card(player, rank)
                    self.player_list_view.controls.append(card)

        except Exception as e:
            self.player_list_view.controls.append(
                Text(f"Error loading leaderboard: {e}", color=Colors.RED)
            )
            
        finally:
            self.loading_ring.visible = False
            self.update()

    async def on_server_message(self, message: dict):
        if message.get("type") =="player":
            print("Leaderboard: 'new player' message received. Refreshing...")
            await self.fetch_and_update_board()
