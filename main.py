import flet as ft
import requests


def emoji_for(text):
    t = text.lower()
    if "thunder" in t:
        return "⛈️"
    if "snow" in t or "blizzard" in t or "ice" in t:
        return "❄️"
    if "rain" in t or "drizzle" in t or "shower" in t:
        return "🌧️"
    if "fog" in t or "mist" in t or "haze" in t:
        return "🌫️"
    if "cloud" in t or "overcast" in t:
        return "☁️"
    if "sun" in t or "clear" in t:
        return "☀️"
    return "🌡️"


def main(page: ft.Page):
    page.title = "Weather App"
    page.padding = 20
    page.scroll = "auto"

    city_box = ft.TextField(label="Enter a city", autofocus=True, width=350)
    spinner = ft.ProgressRing(visible=False)
    message = ft.Text(color="red")
    current_text = ft.Text(size=18, color="black")
    current_card = ft.Container(
        content=current_text,
        bgcolor="#BBDEFB",
        width=350,
        padding=20,
        border_radius=15,
        visible=False,
    )
    forecast = ft.Column(width=350)

    def get_weather(e):
        message.value = ""
        current_card.visible = False
        forecast.controls.clear()
        spinner.visible = True
        page.update()
        try:
            url = f"https://wttr.in/{city_box.value}?format=j1"
            data = requests.get(url, timeout=10).json()
            c = data["current_condition"][0]
            cond = c["weatherDesc"][0]["value"]
            current_text.value = (
                f"{emoji_for(cond)} {cond}\n"
                f"Temperature: {c['temp_C']} °C\n"
                f"Feels like: {c['FeelsLikeC']} °C\n"
                f"Humidity: {c['humidity']}%"
            )
            current_card.visible = True

            forecast.controls.append(ft.Text("3-day forecast", size=20))
            for day in data["weather"]:
                day_cond = day["hourly"][4]["weatherDesc"][0]["value"]
                forecast.controls.append(
                    ft.Row(
                        [
                            ft.Text(day["date"]),
                            ft.Text(emoji_for(day_cond)),
                            ft.Text(f"{day['mintempC']}° / {day['maxtempC']}°"),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    )
                )
        except Exception:
            message.value = "Could not find that city."
        spinner.visible = False
        page.update()

    city_box.on_submit = get_weather
    page.add(
        ft.SafeArea(
            ft.Column(
                [
                    city_box,
                    ft.Button("Get weather", on_click=get_weather),
                    spinner,
                    message,
                    current_card,
                    forecast,
                ]
            )
        )
    )


ft.run(main)