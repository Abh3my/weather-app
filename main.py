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
    suggestions = ft.Column(width=350)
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

    def show_weather(lat, lon, label):
        message.value = ""
        suggestions.controls.clear()
        current_card.visible = False
        forecast.controls.clear()
        spinner.visible = True
        page.update()
        try:
            url = f"https://wttr.in/{lat},{lon}?format=j1"
            data = requests.get(url, timeout=10).json()
            c = data["current_condition"][0]
            cond = c["weatherDesc"][0]["value"]
            current_text.value = (
                f"📍 {label}\n"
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
            message.value = "Could not get the weather. Check your internet."
        spinner.visible = False
        page.update()

    def search(e):
        message.value = ""
        suggestions.controls.clear()
        current_card.visible = False
        forecast.controls.clear()
        name = city_box.value.strip()
        if not name:
            message.value = "Please type a city name."
            page.update()
            return
        spinner.visible = True
        page.update()
        try:
            r = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": name, "count": 5},
                timeout=10,
            ).json()
            places = r.get("results", [])
            if not places:
                message.value = "No place found. Check the spelling."
            else:
                suggestions.controls.append(ft.Text("Did you mean:", size=16))
                for p in places:
                    parts = [p.get("name"), p.get("admin1"), p.get("country")]
                    label = ", ".join(x for x in parts if x)
                    suggestions.controls.append(
                        ft.ListTile(
                            title=ft.Text(label),
                            on_click=lambda ev, la=p["latitude"], lo=p["longitude"], lb=label: show_weather(la, lo, lb),
                        )
                    )
        except Exception:
            message.value = "Could not search. Check your internet."
        spinner.visible = False
        page.update()

    city_box.on_submit = search
    page.add(
        ft.SafeArea(
            ft.Column(
                [
                    city_box,
                    ft.Button("Search", on_click=search),
                    spinner,
                    message,
                    suggestions,
                    current_card,
                    forecast,
                ]
            )
        )
    )


ft.run(main)
