import flet as ft
import requests


AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"


def main(page: ft.Page):
    page.title = "気象庁 天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20

    
    area_list_view = ft.ListView(expand=True, spacing=5)

   
    weather_title = ft.Text("地域を選択してください", size=24, weight=ft.FontWeight.BOLD)
    weather_subtitle = ft.Text("", size=14, color=ft.Colors.GREY_700)
    forecast_cards = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)

   
    def fetch_weather(area_code: str, area_name: str):
        """選択された地域コードの天気予報を取得して画面を更新する"""
        weather_title.value = f"{area_name} の天気予報"
        weather_subtitle.value = "データを取得中..."
        forecast_cards.controls.clear()
        page.update()

        try:
            url = FORECAST_URL_TEMPLATE.format(code=area_code)
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            
            publishing_office = data[0].get("publishingOffice", "")
            report_datetime = data[0].get("reportDatetime", "")[:16].replace("T", " ")
            weather_subtitle.value = f"発表: {publishing_office} ({report_datetime})"

            
            time_series = data[0]["timeSeries"][0]
            time_defines = time_series["timeDefines"]
            
            area_forecast = time_series["areas"][0]
            sub_area_name = area_forecast["area"]["name"]
            weathers = area_forecast.get("weathers", [])
            winds = area_forecast.get("winds", [])

            forecast_cards.controls.append(
                ft.Text(f"対象エリア: {sub_area_name}", weight=ft.FontWeight.W_600)
            )

            
            for i, date_str in enumerate(time_defines):
                date_label = date_str[:10]  
                weather_text = weathers[i] if i < len(weathers) else "情報なし"
                wind_text = winds[i] if i < len(winds) else "-"

                card = ft.Card(
                    content=ft.Container(
                        padding=15,
                        content=ft.Column(
                            [
                                ft.Text(date_label, size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_800),
                                ft.Text(f"天気: {weather_text}", size=15),
                                ft.Text(f"風: {wind_text}", size=13, color=ft.Colors.GREY_700),
                            ]
                        ),
                    )
                )
                forecast_cards.controls.append(card)

        except requests.exceptions.HTTPError:
            weather_subtitle.value = "エラー: この地域コードの予報データは存在しません。"
        except Exception as e:
            weather_subtitle.value = f"取得エラーが発生しました: {e}"

        page.update()

    def load_areas():
        """地域リスト(area.json)を取得し、地方ごとのExpansionTileを構築する"""
        try:
            response = requests.get(AREA_URL, timeout=10)
            response.raise_for_status()
            area_data = response.json()

            centers = area_data.get("centers", {})  
            offices = area_data.get("offices", {})  

            
            for center_code, center_info in centers.items():
                center_name = center_info["name"]
                child_tiles = []

                
                for office_code in center_info.get("children", []):
                    if office_code in offices:
                        office_name = offices[office_code]["name"]
                        
                        tile = ft.ListTile(
                            title=ft.Text(office_name),
                            subtitle=ft.Text(f"コード: {office_code}", size=11),
                            leading=ft.Icon(ft.Icons.LOCATION_ON_OUTLINED),
                            on_click=lambda e, code=office_code, name=office_name: fetch_weather(code, name),
                        )
                        child_tiles.append(tile)

                expansion = ft.ExpansionTile(
                    title=ft.Text(center_name, weight=ft.FontWeight.BOLD),
                    controls=child_tiles,
                )
                area_list_view.controls.append(expansion)

        except Exception as e:
            area_list_view.controls.append(ft.Text(f"地域リストの取得に失敗しました: {e}"))

        page.update()

    
    layout = ft.ResponsiveRow(
        expand=True,
        controls=[
            
            ft.Container(
                col={"xs": 12, "md": 4},
                content=ft.Column(
                    [
                        ft.Text("地域一覧", size=18, weight=ft.FontWeight.BOLD),
                        area_list_view,
                    ],
                    expand=True,
                ),
                border=ft.Border.all(1, ft.Colors.GREY_300),
                border_radius=8,
                padding=10,
                height=600,
            ),
            
            ft.Container(
                col={"xs": 12, "md": 8},
                content=ft.Column(
                    [
                        weather_title,
                        weather_subtitle,
                        ft.Divider(),
                        forecast_cards,
                    ],
                    expand=True,
                ),
                border=ft.Border.all(1, ft.Colors.GREY_300),
                border_radius=8,
                padding=20,
                height=600,
            ),
        ],
    )

    page.add(layout)
    
    load_areas()


if __name__ == "__main__":
    ft.run(main)