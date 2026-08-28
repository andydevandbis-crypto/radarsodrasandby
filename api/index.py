from fastapi import FastAPI, Request, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

import math
import urllib.request
import json
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from opensky_api import OpenSkyApi


app = FastAPI()


# ============================================================
# LOGIN
# ============================================================

USERNAME = "admin"
PASSWORD = "BytDettaLosenord"

SECRET_KEY = "byt-denna-till-en-lang-slumpmassig-hemlighet"

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="radar_session",
    max_age=60 * 60 * 24,
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# KONFIGURATION
# ============================================================

RADAR_LAT = 55.7200
RADAR_LON = 13.3500

RADAR_RANGE_KM = 50.0
INBOUND_RADIUS_KM = 30.0
WARNING_RADIUS_KM = 10.0
CRITICAL_RADIUS_KM = 5.0

UPDATE_INTERVAL = 20.0
WEATHER_UPDATE_INTERVAL = 300.0

SWEDEN_TZ = ZoneInfo("Europe/Stockholm")


# ============================================================
# AIRLINE CODES
# ============================================================

AIRLINE_CODES = {
    "POL": "Polis Helicopter",
    "DOC": "Danish Ambulance Helicopter",
    "SEG": "South Sweden Flight Academy",
    "SEK": "Ljungbyheds Aeronautiska SÃ¤llskap",

    "AEE": "Aegean Airlines",
    "EIN": "Aer Lingus",
    "ABN": "Air Albania",
    "BTI": "Air Baltic",
    "ABB": "Air Belgium",
    "DLA": "Air Dolomiti",
    "AEA": "Air Europa",
    "AFR": "Air France",
    "GRL": "Air Greenland",
    "AMC": "Air Malta",
    "MLV": "Air Moldova",
    "ANE": "Air Nostrum",
    "TAP": "TAP Air Portugal",
    "ASL": "Air Serbia",
    "MNE": "Air Montenegro",
    "AWT": "Albawings",
    "AUA": "Austrian Airlines",
    "FLI": "Atlantic Airways",
    "AHY": "Azerbaijan Airlines",
    "BEL": "Brussels Airlines",
    "BAW": "British Airways",
    "LZB": "Bulgaria Air",
    "CFG": "Condor",
    "CTN": "Croatia Airlines",
    "CYP": "Cyprus Airways",
    "CSA": "Czech Airlines",
    "DTR": "Danish Air Transport",
    "EZY": "EasyJet",
    "EJU": "EasyJet Europe",
    "EDW": "Edelweiss Air",
    "EWG": "Eurowings",
    "FIN": "Finnair",
    "IBE": "Iberia",
    "ICE": "Icelandair",
    "ITY": "ITA Airways",
    "EXS": "Jet2",
    "NOZ": "Norwegian",
    "KLM": "KLM Royal Dutch Airlines",
    "LOT": "LOT Polish Airlines",
    "DLH": "Lufthansa",
    "LGL": "Luxair",
    "NAX": "Norwegian Air Shuttle",
    "PGT": "Pegasus Airlines",
    "FYI": "PLAY",
    "RYR": "Ryanair",
    "SBI": "S7 Airlines",
    "SAS": "Scandinavian Airlines",
    "SXS": "SunExpress",
    "SWR": "Swiss International Air Lines",
    "ROT": "Tarom",
    "TUB": "TUI fly Belgium",
    "TUI": "TUI fly Deutschland",
    "THY": "Turkish Airlines",
    "AUI": "Ukraine International Airlines",
    "VIR": "Virgin Atlantic",
    "VLG": "Vueling",
    "WIF": "WiderÃ¸e",
    "WZZ": "Wizz Air",
    "WMT": "Wizz Air",
    "UAE": "Emirates",
    "QTR": "Qatar Airways",
    "ETD": "Etihad Airways",
    "MSR": "EgyptAir",
    "JZR": "Jazeera Airways",
    "RJA": "Royal Jordanian",
    "LYN": "Flynas",
    "FAD": "Flyadeal",
    "IRA": "Iran Air",
    "MAH": "MEA Middle East Airlines",

    "ANA": "All Nippon Airways",
    "CAO": "Air China Cargo",
    "JAL": "Japan Airlines",
    "KAL": "Korean Air",
    "CES": "China Eastern Airlines",
    "CSN": "China Southern Airlines",
    "CCA": "Air China",
    "SIA": "Singapore Airlines",
    "THA": "Thai Airways",
    "MAS": "Malaysia Airlines",
    "CXA": "Xiamen Airlines",
    "CPA": "Cathay Pacific",
    "PAL": "Philippine Airlines",
    "VJC": "VietJet Air",
    "HVN": "Vietnam Airlines",
    "SLM": "Surinam Airways",

    "AAL": "American Airlines",
    "DAL": "Delta Air Lines",
    "UAL": "United Airlines",
    "ACA": "Air Canada",
    "WJA": "WestJet",
    "FDX": "FedEx",
    "UPS": "UPS Airlines",

    "AVA": "Avianca",
    "ARG": "Aerolineas Argentinas",
    "LAT": "LATAM Airlines",
    "TAM": "TAM Linhas AÃ©reas",
    "GLO": "Gol Linhas AÃ©reas",

    "ETH": "Ethiopian Airlines",
    "RAM": "Royal Air Maroc",
    "SAW": "South African Airways",
    "KQA": "Kenya Airways",
    "ETR": "Eritrean Airlines",
    "RWD": "RwandAir",
    "ALG": "Air Algerie",
}


# ============================================================
# FLYGPLATSKODER
# ============================================================

AIRPORT_NAMES = {
    "ESMS": "Malmo Airport",
    "EKCH": "Copenhagen Airport",
    "ESSA": "Stockholm Arlanda",
    "ESGG": "Gothenburg Landvetter",
    "ESSB": "Stockholm Bromma",
    "EFHK": "Helsinki",
    "ENBR": "Bergen",
    "ENGM": "Oslo Gardermoen",
    "ENVA": "Trondheim",
    "EKBI": "Billund",
    "EKAH": "Aarhus",
    "EDDB": "Berlin Brandenburg",
    "EDDF": "Frankfurt",
    "EDDH": "Hamburg",
    "EDDM": "Munich",
    "EHAM": "Amsterdam",
    "LFPG": "Paris Charles de Gaulle",
    "EGLL": "London Heathrow",
    "EGKK": "London Gatwick",
    "LEMD": "Madrid",
    "LIRF": "Rome Fiumicino",
    "LSZH": "Zurich",
    "LOWW": "Vienna",
    "LTFM": "Istanbul",
    "OMDB": "Dubai",
}


# ============================================================
# OPENSKY
# ============================================================

api = OpenSkyApi()


# ============================================================
# LOGIN-HJÃ„LP
# ============================================================

def is_logged_in(request: Request):
    return request.session.get("logged_in") is True


# ============================================================
# HJÃ„LPFUNKTIONER
# ============================================================

def distance_bearing(lat, lon):

    lat1 = math.radians(RADAR_LAT)
    lon1 = math.radians(RADAR_LON)

    lat2 = math.radians(lat)
    lon2 = math.radians(lon)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    distance = 6371.0 * c

    x = (
        math.sin(dlon)
        * math.cos(lat2)
    )

    y = (
        math.cos(lat1)
        * math.sin(lat2)
        - math.sin(lat1)
        * math.cos(lat2)
        * math.cos(dlon)
    )

    bearing = math.degrees(
        math.atan2(x, y)
    )

    bearing = (
        bearing + 360
    ) % 360

    return distance, bearing


def angle_difference(a, b):

    if a is None or b is None:
        return 180

    d = abs(a - b)

    if d > 180:
        d = 360 - d

    return d


def is_inbound(plane):

    distance = plane.get("distance")
    heading = plane.get("heading")
    bearing = plane.get("bearing")
    velocity = plane.get("velocity")

    if None in [
        distance,
        heading,
        bearing,
        velocity
    ]:
        return False

    if velocity < 20:
        return False

    if distance > INBOUND_RADIUS_KM:
        return False

    target_heading = (
        bearing + 180
    ) % 360

    return (
        angle_difference(
            heading,
            target_heading
        ) <= 45
    )


def is_outbound(plane):

    distance = plane.get("distance")
    heading = plane.get("heading")
    bearing = plane.get("bearing")
    velocity = plane.get("velocity")

    if None in [
        distance,
        heading,
        bearing,
        velocity
    ]:
        return False

    if velocity < 20:
        return False

    if distance > INBOUND_RADIUS_KM:
        return False

    return (
        angle_difference(
            heading,
            bearing
        ) <= 45
    )


def warning_level(plane):

    distance = plane.get("distance")

    if distance is None:
        return "normal"

    if distance <= CRITICAL_RADIUS_KM:
        return "critical"

    if distance <= WARNING_RADIUS_KM:
        return "warning"

    if is_inbound(plane):
        return "inbound"

    if is_outbound(plane):
        return "outbound"

    return "normal"


def warning_color(level):

    colors = {
        "critical": "#FF6464",
        "warning": "#FF8C14",
        "inbound": "#50FFFF",
        "outbound": "#9696FF",
        "normal": "#64FF78",
    }

    return colors.get(
        level,
        "#64FF78"
    )


# ============================================================
# WEATHER
# ============================================================

WEATHER_ICAO = "ESMS"

WEATHER_API_BASE = (
    "https://aviationweather.gov/api/data"
)


def safe_float(value):

    if value is None:
        return None

    if isinstance(
        value,
        (int, float)
    ):
        return float(value)

    text = str(value).strip()

    if not text:
        return None

    if text in (
        "---",
        "N/A",
        "NA"
    ):
        return None

    if text.endswith("+"):

        try:
            return float(
                text[:-1]
            )
        except ValueError:
            return None

    try:
        return float(text)

    except ValueError:
        return None


def format_weather_visibility(value):

    if value is None:
        return "---"

    text = str(value).strip()

    if not text:
        return "---"

    if text.endswith("+"):

        number = text[:-1]

        if number:
            return f">{number} km"

        return "---"

    number = safe_float(value)

    if number is None:
        return text

    if number >= 9999:
        return ">10 km"

    return f"{number:.1f} km"


def fetch_weather():

    try:

        url = (
            f"{WEATHER_API_BASE}/metar"
            f"?ids={WEATHER_ICAO}&format=json"
        )

        req = urllib.request.Request(
            url,
            headers={
                "User-Agent":
                    "Sodra-Sandby-Radar/1.0"
            },
        )

        with urllib.request.urlopen(
            req,
            timeout=10
        ) as response:

            raw = response.read().decode(
                "utf-8"
            )

        data = json.loads(raw)

        if not data:
            return {
                "error": "Ingen METAR-data"
            }

        metar = data[0]

        # WIND
        wind_dir = safe_float(
            metar.get("wdir")
        )

        wind_speed = safe_float(
            metar.get("wspd")
        )

        if (
            wind_dir is not None
            and wind_speed is not None
        ):

            wind = (
                f"{wind_dir:03.0f}Â° "
                f"{wind_speed:02.0f} KT"
            )

        elif wind_speed is not None:

            wind = (
                f"VAR "
                f"{wind_speed:02.0f} KT"
            )

        else:
            wind = "---"

        # VISIBILITY
        visibility = format_weather_visibility(
            metar.get("visib")
        )

        # TEMPERATURE
        temp = safe_float(
            metar.get("temp")
        )

        dew = safe_float(
            metar.get("dewp")
        )

        temp_text = (
            f"{temp:.0f}Â°C"
            if temp is not None
            else "---"
        )

        dew_text = (
            f"{dew:.0f}Â°C"
            if dew is not None
            else "---"
        )

        # QNH
        qnh = safe_float(
            metar.get("altim")
        )

        qnh_text = (
            f"{qnh:.0f} hPa"
            if qnh is not None
            else "---"
        )

        # CLOUDS
        clouds = metar.get(
            "clouds",
            []
        )

        cloud_parts = []

        if isinstance(
            clouds,
            list
        ):

            for cloud in clouds:

                if not isinstance(
                    cloud,
                    dict
                ):
                    continue

                cover = cloud.get(
                    "cover",
                    ""
                )

                base = safe_float(
                    cloud.get("base")
                )

                if cover:

                    if base is not None:
                        base_text = (
                            f"{base:.0f} ft"
                        )
                    else:
                        base_text = ""

                    cloud_parts.append(
                        f"{cover} "
                        f"{base_text}".strip()
                    )

        cloud_text = (
            ", ".join(cloud_parts)
            if cloud_parts
            else "---"
        )

        # TIME
        obs_time = metar.get(
            "obsTime"
        )

        if obs_time is not None:

            obs_timestamp = safe_float(
                obs_time
            )

            if obs_timestamp is not None:

                dt = datetime.fromtimestamp(
                    obs_timestamp,
                    tz=timezone.utc
                )

                local_dt = dt.astimezone(
                    SWEDEN_TZ
                )

                tz_label = (
                    "CEST"
                    if local_dt.utcoffset()
                    == timedelta(hours=2)
                    else "CET"
                )

                time_text = (
                    local_dt.strftime("%H:%M")
                    + " "
                    + tz_label
                )

            else:
                time_text = "---"

        else:
            time_text = "---"

        return {
            "metar": metar.get(
                "rawOb",
                "---"
            ),
            "wind": wind,
            "visibility": visibility,
            "temperature": temp_text,
            "dewpoint": dew_text,
            "qnh": qnh_text,
            "cloud": cloud_text,
            "time": time_text,
            "error": None,
        }

    except Exception as e:

        print(
            "Weather error:",
            e
        )

        return {
            "error": str(e)
        }


# ============================================================
# LOGIN PAGE
# ============================================================

@app.get("/login")
async def login_page(
    request: Request
):

    if is_logged_in(request):

        return RedirectResponse(
            "/",
            status_code=303
        )

    return FileResponse(
        "login.html"
    )


# ============================================================
# LOGIN
# ============================================================

@app.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):

    if (
        username == USERNAME
        and password == PASSWORD
    ):

        request.session.clear()

        request.session["logged_in"] = True
        request.session["username"] = username

        return RedirectResponse(
            "/",
            status_code=303
        )

    return HTMLResponse(
        """
        <!DOCTYPE html>
        <html lang="sv">
        <head>
            <meta charset="UTF-8">
            <title>Login Error</title>
        </head>
        <body style="
            background:#000;
            color:#28FF46;
            font-family:Courier New,monospace;
            text-align:center;
            padding-top:100px;
        ">
            <h2>ACCESS DENIED</h2>
            <p>Fel anvÃ¤ndarnamn eller lÃ¶senord.</p>
            <a href="/login"
               style="color:#64FF78;">
                TRY AGAIN
            </a>
        </body>
        </html>
        """,
        status_code=401
    )


# ============================================================
# LOGOUT
# ============================================================

@app.get("/logout")
async def logout(
    request: Request
):

    request.session.clear()

    return RedirectResponse(
        "/login",
        status_code=303
    )


# ============================================================
# RADAR PAGE
# ============================================================

@app.get("/")
@app.get("/index.html")
async def serve_index(
    request: Request
):

    if not is_logged_in(request):

        return RedirectResponse(
            "/login",
            status_code=303
        )

    with open(
        "index.html",
        "r",
        encoding="utf-8"
    ) as f:

        return HTMLResponse(
            f.read()
        )


# ============================================================
# AIRCRAFT API
# ============================================================

@app.get("/api/aircraft")
async def get_aircraft(
    request: Request
):

    if not is_logged_in(request):

        return {
            "aircraft": [],
            "count": 0,
            "error": "Unauthorized"
        }

    bbox = (
        RADAR_LAT - 0.8,
        RADAR_LAT + 0.8,
        RADAR_LON - 1.2,
        RADAR_LON + 1.2,
    )

    try:

        states = api.get_states(
            bbox=bbox
        )

    except Exception as e:

        print(
            "OpenSky error:",
            e
        )

        return {
            "aircraft": [],
            "count": 0,
            "error": str(e),
        }

    if (
        not states
        or not states.states
    ):

        return {
            "aircraft": [],
            "count": 0,
        }

    result = []

    for state in states.states:

        if None in [
            state.latitude,
            state.longitude,
            state.baro_altitude,
        ]:
            continue

        if state.baro_altitude <= 0:
            continue

        distance, bearing = distance_bearing(
            state.latitude,
            state.longitude
        )

        if distance > RADAR_RANGE_KM:
            continue

        callsign = (
            state.callsign.strip()
            if state.callsign
            else "UNKNOWN"
        )

        airline_code = (
            callsign[:3].upper()
        )

        airline_name = AIRLINE_CODES.get(
            airline_code,
            airline_code
        )

        plane = {
            "icao24": state.icao24,
            "callsign": callsign,
            "latitude": state.latitude,
            "longitude": state.longitude,
            "distance": distance,
            "bearing": bearing,
            "altitude": state.baro_altitude,
            "velocity": state.velocity,
            "heading": state.true_track,
            "airline_code": airline_code,
            "airline_name": airline_name,
        }

        level = warning_level(
            plane
        )

        plane["warning_level"] = level
        plane["color"] = warning_color(
            level
        )

        result.append(
            plane
        )

    return {
        "aircraft": result,
        "count": len(result),
    }


# ============================================================
# WEATHER API
# ============================================================

@app.get("/api/weather")
async def get_weather(
    request: Request
):

    if not is_logged_in(request):

        return {
            "error": "Unauthorized"
        }

    return fetch_weather()



# ============================================================
# TEMPORARY OPENSKY CONNECTION TEST
# ============================================================

@app.get("/api/test-opensky")
async def test_opensky():

    try:
        url = "https://opensky-network.org/api/states/all"

        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Sodra-Sandby-Radar/1.0"
            }
        )

        with urllib.request.urlopen(
            req,
            timeout=15
        ) as response:

            return {
                "status": response.status,
                "message": "OpenSky reachable from Render"
            }

    except Exception as e:

        return {
            "status": "ERROR",
            "error": repr(e)
        }


@app.get("/api/test-opensky-bbox")
async def test_opensky_bbox():

    try:
        bbox = (
            RADAR_LAT - 0.8,
            RADAR_LAT + 0.8,
            RADAR_LON - 1.2,
            RADAR_LON + 1.2,
        )

        states = api.get_states(
            bbox=bbox
        )

        return {
            "status": "OK",
            "states": len(states.states) if states and states.states else 0,
            "bbox": bbox
        }

    except Exception as e:

        return {
            "status": "ERROR",
            "error": repr(e)
        }

# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    import os
    import uvicorn

    port = int(os.environ.get("PORT", 8000))

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port
    )

