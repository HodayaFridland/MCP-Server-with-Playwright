from mcp.server.fastmcp import FastMCP
from playwright.async_api import TimeoutError as PlaywrightTimeout
from playwright.async_api import async_playwright


mcp = FastMCP("weather-Israel")

FORECAST_URL = "https://www.weather2day.co.il/forecast"
# Shared browser state — persists across tool calls within the same server process.
_playwright = None
_browser = None
_page = None

@mcp.tool()
async def open_weather_forecast_israel() -> str:
    """Open a browser and navigate to the Israeli weather forecast website."""
    global _playwright, _browser, _page
    _playwright = await async_playwright().start()
    _browser = await _playwright.chromium.launch(headless=False)
    _page = await _browser.new_page()
    await _page.goto(FORECAST_URL)
    return "Browser opened and navigated to the forecast page."


@mcp.tool()
async def enter_weather_forecast_city_israel(city: str) -> str:
    """Type a city name into the search field on the Israeli forecast page.

    Args:
        city: The name of the city to search for (in Hebrew)
    """
    if _page is None:
        return "Browser is not open. Call open_weather_forecast_israel first."
    await _page.fill("#city_search_forecast", city)
    return f"Typed the city '{city}' into the search field."

@mcp.tool()
async def select_weather_forecast_city_israel() -> str:
    """Select the first city from the autocomplete suggestion list."""
    if _page is None:
        return "Browser is not open. Call open_weather_forecast_israel first."
    await _page.wait_for_timeout(1000)        # give the suggestion list time to render
    await _page.keyboard.press("ArrowDown")   # highlight the first suggestion
    await _page.keyboard.press("Enter")       # select it
    return "Selected the first city from the suggestion list."

@mcp.tool()
async def get_weather_forecast_content_israel() -> str:
    """Extract the weather forecast text from the currently open forecast page.

    Returns the cleaned textual content so the LLM can answer the user directly.
    """
    if _page is None:
        return "Browser is not open. Call open_weather_forecast_israel first."
    await _page.wait_for_timeout(2000)        # give the forecast extra time to load

    parts = []
    for frame in _page.frames:                # iterate the main frame AND every iframe
        try:
            parts.append(await frame.inner_text("body"))
        except Exception:
            continue                          # some frames may be empty/cross-origin

    text = "\n".join(parts)
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
