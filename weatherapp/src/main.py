import flet as ft
import requests

BACKGROUND = ft.Colors.BLUE_GREY_50
COLOR_SCHEME = ft.Colors.BLUE_300
HEADER_BG = ft.Colors.WHITE


 
AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
ICON_URL = "https://www.jma.go.jp/bosai/forecast/img/{code}.svg"

WEATHER_TEXT = {
    "100": "晴れ", "101": "晴時々曇", "102": "晴一時雨", "110": "晴後時々曇",
    "200": "曇り", "201": "曇時々晴", "202": "曇一時雨", "210": "曇後時々晴",
    "300": "雨", "301": "雨時々晴", "302": "雨時々曇",
    "400": "雪", "401": "雪時々晴", "402": "雪時々曇",
}



def get_forecast(code):
    data = requests.get(FORECAST_URL.format(code=code), timeout=10).json()
    weekly = data[1]
    dates = weekly["timeSeries"][0]["timeDefines"]
    codes = weekly["timeSeries"][0]["areas"][0]["weatherCodes"]
    t_min = weekly["timeSeries"][1]["areas"][0]["tempsMin"]
    t_max = weekly["timeSeries"][1]["areas"][0]["tempsMax"]

    days = []
    for i in range(len(dates)):
        days.append(
            {
                "date": dates[i][:10],
                "code": codes[i],
                "min": t_min[i] if t_min[i] != "" else "--",
                "max": t_max[i] if t_max[i] != "" else "--",
            }
        )
    return days


def make_card(day):
    return ft.Card(
        content=ft.Container(
            width=150,
            padding=10,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text(day["date"], size=12),
                    ft.Image(src=ICON_URL.format(code=day["code"]), width=50, height=50),
                    ft.Text(WEATHER_TEXT.get(day["code"], day["code"]), size=12),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Text(f'{day["min"]}°C', color=ft.Colors.BLUE, size=12),
                            ft.Text("/", size=12),
                            ft.Text(f'{day["max"]}°C', color=ft.Colors.RED, size=12),
                        ],
                    ),
                ],
            ),
        )
    )


def main(page: ft.Page):
    page.title = "一週間分の天気予報"
    page.padding = 0
    page.bgcolor = ft.Colors.LIGHT_BLUE_ACCENT_100
    page.appbar = ft.AppBar(
        title=ft.Text("UP-TO-DATE", size=20, color=ft.Colors.BLACK),
           bgcolor=ft.Colors.LIGHT_BLUE_ACCENT_100, 
          
    )
    page.theme = ft.Theme(color_scheme_seed=COLOR_SCHEME, use_material3=True)

    header = ft.Container(
        bgcolor=HEADER_BG,
        padding=ft.Padding.symmetric(vertical=12, horizontal=24),
        content=ft.Row(
            [
                ft.Container(
                    ft.Icon(ft.CupertinoIcons.SUN_HAZE_FILL, size=16),
                    padding=6,
                    border_radius=20,
                    bgcolor=COLOR_SCHEME,
                ),
                ft.Text(
                    "一週間の天気予報",
                    size=20,
                    color=ft.Colors.BLUE,
                    weight=ft.FontWeight.BOLD,
                ),
            ]
        ),
    )
    region_title = ft.Text("左の一覧から地域を選んでください", size=18, weight=ft.FontWeight.BOLD,color=ft.Colors.BLACK)
    cards = ft.Row(wrap=True, spacing=10, run_spacing=10)

    def show_forecast(code, name):
        region_title.value = name
        cards.controls.clear()
        try:
            for day in get_forecast(code):
                cards.controls.append(make_card(day))
        except Exception as ex:
            cards.controls.append(ft.Text(f"データを取得できませんでした: {ex}", color=ft.Colors.RED))
        page.update()

    # ---- NEW: left side (region list from area.json) ----
    area = requests.get(AREA_URL, timeout=10).json()
    centers = area["centers"]
    offices = area["offices"]

    tiles = []
    for c_code, center in centers.items():
        children = []
        for o_code in center["children"]:
            if o_code in offices:
                name = offices[o_code]["name"]
                children.append(
                    ft.ListTile(
                        title=ft.Text(name, color=ft.Colors.LIGHT_BLUE_ACCENT_100),
                        subtitle=ft.Text(o_code, color=ft.Colors.LIGHT_BLUE_ACCENT_100, size=11),
                        on_click=lambda e, code=o_code, name=name: show_forecast(code, name),
                    )
                )
        tiles.append(
            ft.ExpansionTile(
                title=ft.Text(center["name"], color=ft.Colors.WHITE_70),
                subtitle=ft.Text(c_code, color=ft.Colors.WHITE_70, size=11),
                controls=children,
            )
        )

    sidebar = ft.Container(
        width=260,
        bgcolor=ft.Colors.BLUE_GREY_600,
        content=ft.ListView(controls=tiles, expand=True),
    )

    main_area = ft.Container(
        expand=True,
        padding=20,
        content=ft.Column([region_title, cards], scroll=ft.ScrollMode.AUTO),
    )

    page.add(
        ft.Column(
            expand=True,
            spacing=0,
            controls=[
                header,
                ft.Row([sidebar, main_area], expand=True, spacing=0),
            ],
        )
    )


if __name__ == "__main__":
    ft.run(main)