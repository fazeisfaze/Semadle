import asyncio
from signal import pause

from flet.core.alignment import center
from flet.core.border_radius import horizontal

from flet import (Alignment, Container,ResponsiveRow, Icons, MainAxisAlignment, Row,TextField, Column, ControlEvent, KeyboardEvent, SnackBarBehavior,CrossAxisAlignment, OutlinedBorder, RoundedRectangleBorder, SnackBar, Text, Colors, Page, Divider, FontWeight, TextAlign, TextStyle, alignment, border, padding, size)
from flet.core.page import json
import websockets
import flet as ft
from asyncio import sleep

import component.playscreen as playscreen
import component.leaderboard as leaderboard
import api.APIInput  as APIInput
import api.api_service as api_service
import component.hintboard as hintboard
class Wordle(Container):
    def __init__(self):
        super().__init__()
        self.playscreen = playscreen.PlayScreen()
        self.leaderboard = leaderboard.Leaderboard()
        self.hintboard = hintboard.HintBoard()
        self.row = Row(
            spacing=20,
            controls = [
                self.hintboard,
                self.playscreen,
                self.leaderboard
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self.content = self.row

async def main(page: Page):
    page.title = "Wordle"
    page.fonts= {
        "Franklin": "assets/franklin-normal-400.woff2"
    }
    page.theme = ft.Theme(font_family="Franklin")
    # page.bgcolor ="#121213"
    # page.window.min_width= 700
    # page.window.min_height = 780
    # page.window.max_height = 900
    # page.window.max_width = 800
    page.window.resizable = True
    page.window.center()
    page.api_service = api_service.ApiService()
    page.ws_ready_event= asyncio.Event()
    def route_change(route):
        page.views.clear()
        page.views.append(
            ft.View(
                "/",
                [
                   APIInput.ApiInputForm() 
                ],
                    vertical_alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    padding=20

            )
        )
        if page.route == "/word":
            page.views.append(
                ft.View(
                    "/word",
                    [
                        Wordle()
                    ],
                    vertical_alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    padding=20 
                )
            )
        page.update()

    def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.go(page.route)

if __name__ == "__main__":
    ft.app(target=main)
