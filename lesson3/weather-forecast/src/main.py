import flet as ft
import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
ICON_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/img/{svg}"


WEATHER_SVG_MAP = {
    # 100番台（晴れ系）
    "100": "100.svg", "101": "101.svg", "102": "102.svg", "103": "102.svg",
    "104": "104.svg", "105": "104.svg", "106": "102.svg", "107": "102.svg",
    "108": "102.svg", "110": "110.svg", "111": "110.svg", "112": "112.svg",
    "113": "112.svg", "114": "112.svg", "115": "115.svg", "116": "115.svg",
    "117": "115.svg", "118": "112.svg", "119": "112.svg", "120": "102.svg",
    "121": "102.svg", "122": "112.svg", "123": "100.svg", "124": "100.svg",
    "125": "112.svg", "126": "112.svg", "127": "112.svg", "128": "112.svg",
    "130": "100.svg", "131": "100.svg", "132": "101.svg", "140": "102.svg",
    "160": "104.svg", "170": "104.svg", "181": "115.svg",
    # 200番台（曇り系）
    "200": "200.svg", "201": "201.svg", "202": "202.svg", "203": "202.svg",
    "204": "204.svg", "205": "204.svg", "206": "202.svg", "207": "202.svg",
    "208": "202.svg", "209": "200.svg", "210": "210.svg", "211": "210.svg",
    "212": "212.svg", "213": "212.svg", "214": "212.svg", "215": "215.svg",
    "216": "215.svg", "217": "215.svg", "218": "212.svg", "219": "212.svg",
    "220": "202.svg", "221": "202.svg", "222": "212.svg", "223": "201.svg",
    "224": "212.svg", "225": "212.svg", "226": "212.svg", "228": "215.svg",
    "229": "215.svg", "230": "215.svg", "231": "200.svg", "240": "202.svg",
    "250": "204.svg", "260": "204.svg", "270": "204.svg", "281": "215.svg",
    # 300番台（雨系）
    "300": "300.svg", "301": "301.svg", "302": "302.svg", "303": "303.svg",
    "304": "300.svg", "306": "300.svg", "308": "308.svg", "309": "303.svg",
    "311": "311.svg", "313": "313.svg", "314": "314.svg", "315": "314.svg",
    "316": "311.svg", "317": "313.svg", "320": "311.svg", "321": "313.svg",
    "322": "303.svg", "323": "311.svg", "324": "311.svg", "325": "311.svg",
    "326": "314.svg", "327": "314.svg", "328": "300.svg", "329": "300.svg",
    "340": "400.svg", "350": "300.svg", "361": "411.svg", "371": "413.svg",
    # 400番台（雪系）
    "400": "400.svg", "401": "401.svg", "402": "402.svg", "403": "403.svg",
    "405": "400.svg", "406": "406.svg", "407": "406.svg", "409": "403.svg",
    "411": "411.svg", "413": "413.svg", "414": "414.svg", "420": "411.svg",
    "421": "413.svg", "422": "414.svg", "423": "414.svg", "425": "400.svg",
    "426": "400.svg", "427": "400.svg", "450": "400.svg",
}


def get_weather_icon_url(weather_code: str) -> str:
    """天気コードから気象庁公式SVGアイコンのURLを返す"""
    
    svg_filename = WEATHER_SVG_MAP.get(str(weather_code), f"{weather_code}.svg")
    return ICON_URL_TEMPLATE.format(svg=svg_filename)


def parse_temperatures(time_series_list: list) -> dict[str, dict[str, str]]:
    """timeSeriesから日付(YYYY-MM-DD)ごとの最低気温・最高気温を抽出する"""
    temp_by_date: dict[str, list[int]] = {}

    if len(time_series_list) >= 3:
        temp_series = time_series_list[2]
        time_defines = temp_series.get("timeDefines", [])
        areas = temp_series.get("areas", [])

        if areas:
            temps = areas[0].get("temps", [])
            for dt_str, temp_val in zip(time_defines, temps):
                date_key = dt_str[:10]
                if temp_val != "" and temp_val is not None:
                    temp_by_date.setdefault(date_key, []).append(int(temp_val))

    result: dict[str, dict[str, str]] = {}
    for date_key, values in temp_by_date.items():
        if len(values) >= 2:
            result[date_key] = {"min": f"{min(values)}℃", "max": f"{max(values)}℃"}
        elif len(values) == 1:
            result[date_key] = {"min": "-", "max": f"{values[0]}℃"}

    return result


def main(page: ft.Page):
    page.title = "気象庁 天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20

    area_list_view = ft.ListView(expand=True, spacing=5)
    weather_title = ft.Text("地域を選択してください", size=24, weight=ft.FontWeight.BOLD)
    weather_subtitle = ft.Text("", size=14, color=ft.Colors.GREY_700)
    forecast_cards = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)

    def fetch_weather(area_code: str, area_name: str):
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

            time_series_list = data[0]["timeSeries"]

            # 1. 天気・天気コード・風の取得
            weather_series = time_series_list[0]
            time_defines = weather_series["timeDefines"]
            area_forecast = weather_series["areas"][0]
            sub_area_name = area_forecast["area"]["name"]
            weathers = area_forecast.get("weathers", [])
            weather_codes = area_forecast.get("weatherCodes", [])
            winds = area_forecast.get("winds", [])

            # 2. 気温の取得
            temps_map = parse_temperatures(time_series_list)
            temp_station_name = ""
            if len(time_series_list) >= 3 and time_series_list[2].get("areas"):
                temp_station_name = time_series_list[2]["areas"][0]["area"]["name"]

            header_text = f"対象エリア: {sub_area_name}"
            if temp_station_name:
                header_text += f"（気温観測地点: {temp_station_name}）"
            forecast_cards.controls.append(ft.Text(header_text, weight=ft.FontWeight.W_600))

            
            for i, date_str in enumerate(time_defines):
                date_label = date_str[:10]
                weather_text = weathers[i] if i < len(weathers) else "情報なし"
                w_code = weather_codes[i] if i < len(weather_codes) else "100"
                wind_text = winds[i] if i < len(winds) else "-"

             
                icon_url = get_weather_icon_url(w_code)
                day_temp = temps_map.get(date_label, {"min": "-", "max": "-"})

                card = ft.Card(
                    content=ft.Container(
                        padding=15,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                             
                                ft.Row(
                                    spacing=15,
                                    controls=[
                                        ft.Image(
                                            src=icon_url,
                                            width=70,
                                            height=50,
                                            fit=ft.BoxFit.CONTAIN,
                                        ),
                                        ft.Column(
                                            spacing=4,
                                            controls=[
                                                ft.Text(
                                                    date_label,
                                                    size=16,
                                                    weight=ft.FontWeight.BOLD,
                                                    color=ft.Colors.BLUE_800,
                                                ),
                                                ft.Text(weather_text, size=15, weight=ft.FontWeight.W_500),
                                                ft.Text(f"風: {wind_text}", size=12, color=ft.Colors.GREY_700),
                                            ],
                                        ),
                                    ],
                                ),
                             
                                ft.Column(
                                    horizontal_alignment=ft.CrossAxisAlignment.END,
                                    spacing=4,
                                    controls=[
                                        ft.Text(
                                            f"最高: {day_temp['max']}",
                                            size=15,
                                            weight=ft.FontWeight.BOLD,
                                            color=ft.Colors.RED_600,
                                        ),
                                        ft.Text(
                                            f"最低: {day_temp['min']}",
                                            size=15,
                                            weight=ft.FontWeight.BOLD,
                                            color=ft.Colors.BLUE_600,
                                        ),
                                    ],
                                ),
                            ],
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