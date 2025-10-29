
import asyncio
from signal import pause
from typing import cast
from flet.core.alignment import center
from flet.core.border_radius import horizontal
import component.Keyboard as Keyboard
from functools import partial

from flet import (Alignment, Border, Container, Icons, InputBorder, MainAxisAlignment,TextField, Column, ControlEvent, KeyboardEvent, SnackBarBehavior,CrossAxisAlignment, OutlinedBorder, RoundedRectangleBorder, SnackBar, Text, Colors, Page, Divider, FontWeight, TextAlign, TextStyle, VerticalAlignment, alignment, border, padding, size)
import flet as ft
from asyncio import sleep
class PlayScreen(Column):
    def __init__(self):
        super().__init__(spacing=20)
        self.keyboard = Keyboard.Keyboard(self.on_control_event)
        self.horizontal_alignment =CrossAxisAlignment.CENTER
        self.listPlayer = []
        self.input = ft.Container(
                border_radius=ft.border_radius.all(10),
                height=100,
                width=400,
                alignment = alignment.center,
                padding=ft.padding.all(15),
                border = border.all(2, Colors.GREY_400), 
                shadow=ft.BoxShadow(
                    spread_radius=1,
                    blur_radius=5,
                    color=Colors.with_opacity(0.1, Colors.BLACK),
                    offset=ft.Offset(0, 2),
                ),
                
                content=ft.TextField(
                    label="Answer",
                    label_style=TextStyle(
                        weight= FontWeight.W_900,
                        color= Colors.WHITE,
                        size = 20,
                        ),
                    expand=True,
                    text_size=30,
                    text_align=TextAlign.CENTER,
                    text_style=TextStyle(
                        weight=FontWeight.W_800,
                        ),
                    show_cursor=False,
                    max_length=15,
                    border= InputBorder.NONE,
                    filled=False, 
                    on_submit=self.on_submit_event
                ),
            )
        self.timer_text = ft.Text(
                value="00:00",  
                size=28,
                weight=ft.FontWeight.W_800,
                color=Colors.LIGHT_GREEN_ACCENT_400,
            )

        self.timer_text_alert = ft.Text(
                value="Wait for everyone", 
                size=20,
                weight=ft.FontWeight.W_800,
                color=Colors.GREY_400,
            )
        self.timer_container = ft.Container(
                width=400,
                height=80,
                visible = True,
                padding=padding.symmetric(horizontal=20),
                alignment=alignment.center,
                border=border.all(2, Colors.GREY_400),
                border_radius=ft.border_radius.all(10),
                bgcolor=Colors.with_opacity(0.02, Colors.WHITE),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            spacing=5,
                            controls=[
                                Text(
                                    "TIME",
                                    size=17,
                                    weight=FontWeight.W_500,
                                    color=Colors.GREY_400
                                ),
                            ]
                        ),
                        self.timer_text_alert,
                        self.timer_text
                    ]
                )
            )
        self.controls = [
            self.timer_container,
            self.input,
            self.keyboard,
        ]

        self.snack_bar = SnackBar(
            content=Text(
                weight=FontWeight.W_900,
                text_align=TextAlign.CENTER,
                size=25,
            ),
            shape=RoundedRectangleBorder(5),
            bgcolor=Colors.RED_400,
            show_close_icon=True,
            duration=2000,
            behavior=SnackBarBehavior.FIXED
        )

    def did_mount(self):
        self.page.pubsub.subscribe(self.on_server_message)
        if not isinstance(self.page, Page):
            return None
        self.page.overlay.append(self.snack_bar)
        self.page.update()

    def show_alert(self, ctx: str, color, duration = 2000):
        self.snack_bar.open = True
        self.snack_bar.content.value = ctx
        self.snack_bar.bgcolor =color
        self.snack_bar.duration = duration
        self.page.update()
    def will_unmount(self):
        self.page.pubsub.unsubscribe_all()
        self.page.update()
    async def on_server_message(self, message: dict):
        if (message.get("type")== "waiting timer"):
            if (message.get("data") == "start"):
                self.input.content.read_only = True
                self.input.update()
            if (message.get("data") == "finish"):
                self.input.content.read_only = False
                self.input.content.max_length = 15
                self.input.update()
            else:
                 second = message.get("data")
                 _min,_sec = divmod(int(second),60)
                 self.timer_text.value = f"{_min:02}:{_sec:02}"
                 self.timer_text.update()


        if(message.get("type") == "playing timer"):
            if (message.get("data") == "start"):
                self.timer_text_alert.value = "Your timer remain: "
                self.timer_text_alert.update()
            if (message.get("data") == "finish"):
                await self.page.api_service.clear_player()
            else:
                 second = message.get("data")
                 _min,_sec = divmod(int(second),60)
                 self.timer_text.value = f"{_min:02}:{_sec:02}"
                 self.timer_text.update()
        if(message.get("type") == "secretWord"):
            word = message.get("data")
            self.show_alert(f"Secret word is: {word}", Colors.GREEN_400)
            self.page.go("/")
            

    async def on_control_event(self, e : ControlEvent):
        key =  e.control.content.value.upper() 
        if (key == "DEL"): 
            self.input.content.value = self.input.content.value[:-1]
        elif (key =="ENTER"):
            t = self.input.content.value
            point = await self.page.api_service.getPoint(t)
            await self.page.api_service.update_player(point)
            if isinstance(point,str):
                self.show_alert(point, Colors.RED_200) 
            else:
                self.show_alert(f"{point:.2%}",Colors.GREEN_300)
            self.input.content.value = ""
            self.input.content.update()

        else:
            self.input.content.value= self.input.content.value + key.lower()
        self.input.update()

    async def on_submit_event(self, e: ControlEvent):
        t = e.control.value
        point = await self.page.api_service.getPoint(t)
        await self.page.api_service.update_player(point)
        if isinstance(point,str):
           self.show_alert(point, Colors.RED_200) 
        else:
            self.show_alert(f"{point:.2%}",Colors.GREEN_300)
        e.control.value = ""
        e.control.update()
    
