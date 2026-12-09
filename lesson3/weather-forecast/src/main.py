import flet as ft
import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
ICON_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/img/{svg}"


WEATHER_TELOPS = {
    # 100番台（晴れ系）
    "100": ("100.svg", "晴"), "101": ("101.svg", "晴時々曇"),
    "102": ("102.svg", "晴一時雨"), "103": ("102.svg", "晴時々雨"),
    "104": ("104.svg", "晴一時雪"), "105": ("104.svg", "晴時々雪"),
    "106": ("102.svg", "晴一時雨か雪"), "107": ("102.svg", "晴時々雨か雪"),
    "108": ("102.svg", "晴一時雨か雷雨"), "110": ("110.svg", "晴後時々曇"),
    "111": ("110.svg", "晴後曇"), "112": ("112.svg", "晴後一時雨"),
    "113": ("112.svg", "晴後時々雨"), "114": ("112.svg", "晴後雨"),
    "115": ("115.svg", "晴後一時雪"), "116": ("115.svg", "晴後時々雪"),
    "117": ("115.svg", "晴後雪"), "118": ("112.svg", "晴後雨か雪"),
    "119": ("112.svg", "晴後雨か雷雨"), "120": ("102.svg", "晴朝夕一時雨"),
    "121": ("102.svg", "晴朝の内一時雨"), "122": ("112.svg", "晴夕方一時雨"),
    "123": ("100.svg", "晴山沿い雷雨"), "124": ("100.svg", "晴山沿い雪"),
    "125": ("112.svg", "晴午後は雷雨"), "126": ("112.svg", "晴昼頃から雨"),
    "127": ("112.svg", "晴夕方から雨"), "128": ("112.svg", "晴夜は雨"),
    "130": ("100.svg", "朝の内霧後晴"), "131": ("100.svg", "晴明け方霧"),
    "132": ("101.svg", "晴朝夕曇"), "140": ("102.svg", "晴時々雨で雷を伴う"),
    "160": ("104.svg", "晴一時雪か雨"), "170": ("104.svg", "晴時々雪か雨"),
    "181": ("115.svg", "晴後雪か雨"),
    # 200番台（曇り系）
    "200": ("200.svg", "曇"), "201": ("201.svg", "曇時々晴"),
    "202": ("202.svg", "曇一時雨"), "203": ("202.svg", "曇時々雨"),
    "204": ("204.svg", "曇一時雪"), "205": ("204.svg", "曇時々雪"),
    "206": ("202.svg", "曇一時雨か雪"), "207": ("202.svg", "曇時々雨か雪"),
    "208": ("202.svg", "曇一時雨か雷雨"), "209": ("200.svg", "霧"),
    "210": ("210.svg", "曇後時々晴"), "211": ("210.svg", "曇後晴"),
    "212": ("212.svg", "曇後一時雨"), "213": ("212.svg", "曇後時々雨"),
    "214": ("212.svg", "曇後雨"), "215": ("215.svg", "曇後一時雪"),
    "216": ("215.svg", "曇後時々雪"), "217": ("215.svg", "曇後雪"),
    "218": ("212.svg", "曇後雨か雪"), "219": ("212.svg", "曇後雨か雷雨"),
    "220": ("202.svg", "曇朝夕一時雨"), "221": ("202.svg", "曇朝の内一時雨"),
    "222": ("212.svg", "曇夕方一時雨"), "223": ("201.svg", "曇日中時々晴"),
    "224": ("212.svg", "曇昼頃から雨"), "225": ("212.svg", "曇夕方から雨"),
    "226": ("212.svg", "曇夜は雨"), "228": ("215.svg", "曇昼頃から雪"),
    "229": ("215.svg", "曇夕方から雪"), "230": ("215.svg", "曇夜は雪"),
    "231": ("200.svg", "曇海上海岸は霧か霧雨"), "240": ("202.svg", "曇時々雨で雷を伴う"),
    "250": ("204.svg", "曇時々雪で雷を伴う"), "260": ("204.svg", "曇一時雪か雨"),
    "270": ("204.svg", "曇時々雪か雨"), "281": ("215.svg", "曇後雪か雨"),
    # 300番台（雨系）
    "300": ("300.svg", "雨"), "301": ("301.svg", "雨時々晴"),
    "302": ("302.svg", "雨時々止む"), "303": ("303.svg", "雨時々雪"),
    "304": ("300.svg", "雨か雪"), "306": ("300.svg", "大雨"),
    "308": ("308.svg", "雨で暴風を伴う"), "309": ("303.svg", "雨一時雪"),
    "311": ("311.svg", "雨後晴"), "313": ("313.svg", "雨後曇"),
    "314": ("314.svg", "雨後時々雪"), "315": ("314.svg", "雨後雪"),
    "316": ("311.svg", "雨か雪後晴"), "317": ("313.svg", "雨か雪後曇"),
    "320": ("311.svg", "朝の内雨後晴"), "321": ("313.svg", "朝の内雨後曇"),
    "322": ("303.svg", "雨朝晩一時雪"), "323": ("311.svg", "雨昼頃から晴"),
    "324": ("311.svg", "雨夕方から晴"), "325": ("311.svg", "雨夜は晴"),
    "326": ("314.svg", "雨夕方から雪"), "327": ("314.svg", "雨夜は雪"),
    "328": ("300.svg", "雨一時強く降る"), "329": ("300.svg", "雨一時みぞれ"),
    "340": ("400.svg", "雪か雨"), "350": ("300.svg", "雨で雷を伴う"),
    "361": ("411.svg", "雪か雨後晴"), "371": ("413.svg", "雪か雨後曇"),
    # 400番台（雪系）
    "400": ("400.svg", "雪"), "401": ("401.svg", "雪時々晴"),
    "402": ("402.svg", "雪時々止む"), "403": ("403.svg", "雪時々雨"),
    "405": ("400.svg", "大雪"), "406": ("406.svg", "風雪強い"),
    "407": ("406.svg", "暴風雪"), "409": ("403.svg", "雪一時雨"),
    "411": ("411.svg", "雪後晴"), "413": ("413.svg", "雪後曇"),
    "414": ("414.svg", "雪後雨"), "420": ("411.svg", "朝の内雪後晴"),
    "421": ("413.svg", "朝の内雪後曇"), "422": ("414.svg", "雪昼頃から雨"),
    "423": ("414.svg", "雪夕方から雨"), "425": ("400.svg", "雪一時強く降る"),
    "426": ("400.svg", "雪後みぞれ"), "427": ("400.svg", "雪一時みぞれ"),
    "450": ("400.svg", "雪で雷を伴う"),
}


def get_weather_info(weather_code: str, fallback_text: str) -> tuple[str, str]:
    """天気コードから (SVGのURL, シンプルな天気テロップ) を返す"""
    code_str = str(weather_code)
    if code_str in WEATHER_TELOPS:
        svg_filename, simple_text = WEATHER_TELOPS[code_str]
    else:
        svg_filename, simple_text = f"{code_str}.svg", fallback_text
    return ICON_URL_TEMPLATE.format(svg=svg_filename), simple_text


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


            weather_series = time_series_list[0]
            time_defines = weather_series["timeDefines"]
            area_forecast = weather_series["areas"][0]
            sub_area_name = area_forecast["area"]["name"]
            weathers = area_forecast.get("weathers", [])
            weather_codes = area_forecast.get("weatherCodes", [])
            winds = area_forecast.get("winds", [])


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
                raw_weather = weathers[i] if i < len(weathers) else "情報なし"
                w_code = weather_codes[i] if i < len(weather_codes) else "100"

                
                icon_url, simple_weather = get_weather_info(w_code, raw_weather)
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
                                        ),
                                        ft.Column(
                                            spacing=6,
                                            controls=[
                                                ft.Text(
                                                    date_label,
                                                    size=16,
                                                    weight=ft.FontWeight.BOLD,
                                                    color=ft.Colors.BLUE_800,
                                                ),
                                                ft.Text(
                                                    simple_weather,
                                                    size=16,
                                                    weight=ft.FontWeight.W_600,
                                                ),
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