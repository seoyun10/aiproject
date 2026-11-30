
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote

import requests
import streamlit as st

# ------------------------------------------------------------
# 기본 설정
# ------------------------------------------------------------
st.set_page_config(
    page_title="WEATHER NOW",
    page_icon="🌤️",
    layout="wide",
)

KST = ZoneInfo("Asia/Seoul")
API_BASE = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0"

# 지역별 대표 위도, 경도
REGIONS = {
    "서울특별시": {
        "종로구": (37.5729, 126.9794),
        "중구": (37.5636, 126.9976),
        "용산구": (37.5326, 126.9900),
        "성동구": (37.5634, 127.0369),
        "광진구": (37.5385, 127.0823),
        "동대문구": (37.5744, 127.0396),
        "중랑구": (37.6063, 127.0927),
        "성북구": (37.5894, 127.0167),
        "강북구": (37.6397, 127.0255),
        "도봉구": (37.6688, 127.0471),
        "노원구": (37.6542, 127.0568),
        "은평구": (37.6027, 126.9291),
        "서대문구": (37.5791, 126.9368),
        "마포구": (37.5663, 126.9019),
        "양천구": (37.5170, 126.8665),
        "강서구": (37.5509, 126.8495),
        "구로구": (37.4954, 126.8874),
        "금천구": (37.4569, 126.8955),
        "영등포구": (37.5264, 126.8963),
        "동작구": (37.5124, 126.9393),
        "관악구": (37.4784, 126.9516),
        "서초구": (37.4837, 127.0324),
        "강남구": (37.5172, 127.0473),
        "송파구": (37.5145, 127.1059),
        "강동구": (37.5301, 127.1238),
    },
    "부산광역시": {
        "중구": (35.1062, 129.0323),
        "서구": (35.0979, 129.0244),
        "동구": (35.1293, 129.0455),
        "영도구": (35.0912, 129.0679),
        "부산진구": (35.1629, 129.0532),
        "동래구": (35.2048, 129.0837),
        "남구": (35.1366, 129.0842),
        "북구": (35.1972, 128.9903),
        "해운대구": (35.1631, 129.1635),
        "사하구": (35.1046, 128.9748),
        "금정구": (35.2429, 129.0921),
        "강서구": (35.2122, 128.9806),
        "연제구": (35.1762, 129.0798),
        "수영구": (35.1455, 129.1132),
        "사상구": (35.1526, 128.9912),
        "기장군": (35.2447, 129.2223),
    },
    "대구광역시": {
        "중구": (35.8694, 128.6062),
        "동구": (35.8867, 128.6356),
        "서구": (35.8718, 128.5592),
        "남구": (35.8460, 128.5975),
        "북구": (35.8858, 128.5828),
        "수성구": (35.8583, 128.6306),
        "달서구": (35.8299, 128.5327),
        "달성군": (35.7747, 128.4314),
        "군위군": (36.2428, 128.5728),
    },
    "인천광역시": {
        "중구": (37.4738, 126.6216),
        "동구": (37.4738, 126.6432),
        "미추홀구": (37.4636, 126.6500),
        "연수구": (37.4102, 126.6783),
        "남동구": (37.4473, 126.7314),
        "부평구": (37.5070, 126.7219),
        "계양구": (37.5374, 126.7377),
        "서구": (37.5455, 126.6759),
        "강화군": (37.7467, 126.4880),
        "옹진군": (37.4466, 126.6369),
    },
    "광주광역시": {
        "동구": (35.1461, 126.9231),
        "서구": (35.1520, 126.8895),
        "남구": (35.1330, 126.9025),
        "북구": (35.1741, 126.9119),
        "광산구": (35.1396, 126.7937),
    },
    "대전광역시": {
        "동구": (36.3121, 127.4549),
        "중구": (36.3256, 127.4214),
        "서구": (36.3554, 127.3834),
        "유성구": (36.3622, 127.3561),
        "대덕구": (36.3467, 127.4155),
    },
    "울산광역시": {
        "중구": (35.5694, 129.3320),
        "남구": (35.5438, 129.3302),
        "동구": (35.5049, 129.4166),
        "북구": (35.5827, 129.3612),
        "울주군": (35.5223, 129.2422),
    },
    "세종특별자치시": {
        "세종시": (36.4800, 127.2890),
    },
    "경기도": {
        "수원시": (37.2636, 127.0286),
        "성남시": (37.4200, 127.1265),
        "고양시": (37.6584, 126.8320),
        "용인시": (37.2411, 127.1776),
        "부천시": (37.5034, 126.7660),
        "안산시": (37.3219, 126.8309),
        "안양시": (37.3943, 126.9568),
        "남양주시": (37.6360, 127.2165),
        "화성시": (37.1995, 126.8312),
        "평택시": (36.9921, 127.1129),
        "의정부시": (37.7381, 127.0337),
        "파주시": (37.7600, 126.7800),
        "김포시": (37.6152, 126.7156),
        "광주시": (37.4294, 127.2551),
        "이천시": (37.2720, 127.4350),
        "양주시": (37.7853, 127.0458),
        "구리시": (37.5943, 127.1295),
        "포천시": (37.8949, 127.2003),
        "하남시": (37.5393, 127.2148),
        "오산시": (37.1499, 127.0772),
        "시흥시": (37.3800, 126.8030),
        "군포시": (37.3616, 126.9352),
        "의왕시": (37.3449, 126.9683),
        "안성시": (37.0080, 127.2797),
        "여주시": (37.2983, 127.6374),
        "양평군": (37.4917, 127.4875),
        "동두천시": (37.9035, 127.0606),
        "과천시": (37.4292, 126.9876),
        "가평군": (37.8315, 127.5095),
        "연천군": (38.0964, 127.0748),
    },
    "강원특별자치도": {
        "춘천시": (37.8813, 127.7298),
        "원주시": (37.3422, 127.9202),
        "강릉시": (37.7519, 128.8761),
        "동해시": (37.5247, 129.1143),
        "속초시": (38.2070, 128.5918),
        "삼척시": (37.4499, 129.1652),
        "홍천군": (37.6972, 127.8885),
        "평창군": (37.3708, 128.3903),
        "정선군": (37.3806, 128.6608),
        "철원군": (38.1467, 127.3134),
    },
    "충청북도": {
        "청주시": (36.6424, 127.4890),
        "충주시": (36.9910, 127.9259),
        "제천시": (37.1326, 128.1910),
        "보은군": (36.4895, 127.7294),
        "옥천군": (36.3064, 127.5714),
        "영동군": (36.1750, 127.7834),
        "진천군": (36.8554, 127.4356),
        "음성군": (36.9402, 127.6905),
    },
    "충청남도": {
        "천안시": (36.8151, 127.1139),
        "공주시": (36.4465, 127.1190),
        "보령시": (36.3334, 126.6129),
        "아산시": (36.7898, 127.0018),
        "서산시": (36.7849, 126.4503),
        "논산시": (36.1872, 127.0987),
        "계룡시": (36.2746, 127.2486),
        "당진시": (36.8898, 126.6459),
        "금산군": (36.1089, 127.4882),
        "부여군": (36.2757, 126.9098),
        "서천군": (36.0803, 126.6917),
        "홍성군": (36.6012, 126.6608),
        "예산군": (36.6825, 126.8508),
        "태안군": (36.7456, 126.2980),
    },
    "전북특별자치도": {
        "전주시": (35.8242, 127.1480),
        "군산시": (35.9676, 126.7369),
        "익산시": (35.9483, 126.9576),
        "정읍시": (35.5699, 126.8560),
        "남원시": (35.4164, 127.3904),
        "김제시": (35.8036, 126.8809),
        "완주군": (35.9047, 127.1620),
        "고창군": (35.4358, 126.7021),
        "부안군": (35.7318, 126.7332),
        "무주군": (36.0071, 127.6608),
    },
    "전라남도": {
        "목포시": (34.8118, 126.3922),
        "여수시": (34.7604, 127.6622),
        "순천시": (34.9506, 127.4872),
        "나주시": (35.0159, 126.7108),
        "광양시": (34.9407, 127.6959),
        "담양군": (35.3212, 126.9882),
        "곡성군": (35.2820, 127.2919),
        "구례군": (35.2025, 127.4627),
        "고흥군": (34.6112, 127.2756),
        "보성군": (34.7715, 127.0801),
        "화순군": (35.0645, 126.9865),
        "해남군": (34.5736, 126.5990),
        "영암군": (34.8002, 126.6968),
        "무안군": (34.9905, 126.4817),
        "완도군": (34.3110, 126.7550),
        "진도군": (34.4868, 126.2634),
    },
    "경상북도": {
        "포항시": (36.0190, 129.3435),
        "경주시": (35.8562, 129.2247),
        "김천시": (36.1398, 128.1136),
        "안동시": (36.5684, 128.7294),
        "구미시": (36.1195, 128.3446),
        "영주시": (36.8057, 128.6240),
        "영천시": (35.9733, 128.9386),
        "상주시": (36.4109, 128.1591),
        "문경시": (36.5865, 128.1868),
        "경산시": (35.8251, 128.7415),
        "의성군": (36.3527, 128.6971),
        "청도군": (35.6474, 128.7360),
        "울진군": (36.9931, 129.4005),
        "울릉군": (37.4845, 130.9057),
    },
    "경상남도": {
        "창원시": (35.2280, 128.6811),
        "진주시": (35.1798, 128.1076),
        "통영시": (34.8544, 128.4331),
        "사천시": (35.0038, 128.0642),
        "김해시": (35.2285, 128.8894),
        "밀양시": (35.5038, 128.7464),
        "거제시": (34.8806, 128.6211),
        "양산시": (35.3350, 129.0372),
        "의령군": (35.3222, 128.2617),
        "함안군": (35.2726, 128.4065),
        "창녕군": (35.5446, 128.4923),
        "고성군": (34.9731, 128.3222),
        "남해군": (34.8375, 127.8925),
        "하동군": (35.0672, 127.7513),
        "산청군": (35.4156, 127.8735),
        "함양군": (35.5205, 127.7252),
        "거창군": (35.6867, 127.9095),
        "합천군": (35.5666, 128.1658),
    },
    "제주특별자치도": {
        "제주시": (33.4996, 126.5312),
        "서귀포시": (33.2541, 126.5601),
    },
}


# ------------------------------------------------------------
# 위도·경도 -> 기상청 격자 좌표 변환
# ------------------------------------------------------------
def latlon_to_grid(lat, lon):
    earth_radius = 6371.00877
    grid = 5.0
    standard_lat1 = 30.0
    standard_lat2 = 60.0
    origin_lon = 126.0
    origin_lat = 38.0
    origin_x = 43
    origin_y = 136

    rad = math.pi / 180.0
    re = earth_radius / grid
    slat1 = standard_lat1 * rad
    slat2 = standard_lat2 * rad
    olon = origin_lon * rad
    olat = origin_lat * rad

    sn = math.log(math.cos(slat1) / math.cos(slat2)) / math.log(
        math.tan(math.pi / 4 + slat2 / 2)
        / math.tan(math.pi / 4 + slat1 / 2)
    )

    sf = (
        math.tan(math.pi / 4 + slat1 / 2) ** sn
        * math.cos(slat1) / sn
    )

    ro = re * sf / (
        math.tan(math.pi / 4 + olat / 2) ** sn
    )

    ra = re * sf / (
        math.tan(math.pi / 4 + lat * rad / 2) ** sn
    )

    theta = lon * rad - olon

    if theta > math.pi:
        theta -= 2 * math.pi
    if theta < -math.pi:
        theta += 2 * math.pi

    theta *= sn

    nx = int(ra * math.sin(theta) + origin_x + 0.5)
    ny = int(ro - ra * math.cos(theta) + origin_y + 0.5)

    return nx, ny


# ------------------------------------------------------------
# API 인증키
# ------------------------------------------------------------
def get_api_key():
    try:
        key = st.secrets["kma_api"]
    except Exception:
        st.error(
            "API 키를 찾을 수 없습니다. "
            "Streamlit Cloud Secrets에 kma_api를 등록해 주세요."
        )
        st.stop()

    return unquote(str(key).strip())


# ------------------------------------------------------------
# API 요청
# ------------------------------------------------------------
def request_kma(endpoint, params, api_key):
    url = f"{API_BASE}/{endpoint}"

    query = {
        **params,
        "serviceKey": api_key,
        "dataType": "JSON",
        "pageNo": 1,
    }

    try:
        response = requests.get(
            url,
            params=query,
            timeout=20,
        )
        response.raise_for_status()
        payload = response.json()

    except requests.exceptions.Timeout:
        raise RuntimeError("기상청 서버 응답 시간이 초과되었습니다.")

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"API 통신 오류: {exc}")

    except ValueError:
        raise RuntimeError("API 응답을 JSON으로 읽을 수 없습니다.")

    header = payload.get("response", {}).get("header", {})
    code = str(header.get("resultCode", ""))

    if code not in ("00", "0"):
        message = header.get("resultMsg", "알 수 없는 오류")
        raise RuntimeError(f"기상청 API 오류: {code} / {message}")

    body = payload.get("response", {}).get("body", {})
    items = body.get("items", {}).get("item", [])

    if isinstance(items, dict):
        items = [items]

    return items


# ------------------------------------------------------------
# 발표 시각 계산
# ------------------------------------------------------------
def candidate_base_times(now, delay_minutes=10):
    ready_time = now - timedelta(minutes=delay_minutes)
    today = ready_time.date()
    candidates = []

    for day_offset in range(2):
        day = today - timedelta(days=day_offset)

        for hour in (2, 5, 8, 11, 14, 17, 20, 23):
            candidate = datetime(
                day.year,
                day.month,
                day.day,
                hour,
                tzinfo=KST,
            )

            if candidate <= ready_time:
                candidates.append(candidate)

    return sorted(candidates, reverse=True)


# ------------------------------------------------------------
# 단기예보 API
# ------------------------------------------------------------
@st.cache_data(ttl=600, show_spinner=False)
def get_village_forecast(nx, ny, api_key, cache_minute):
    now = datetime.now(KST)
    last_error = None

    for base in candidate_base_times(now):
        params = {
            "numOfRows": 1000,
            "base_date": base.strftime("%Y%m%d"),
            "base_time": base.strftime("%H00"),
            "nx": nx,
            "ny": ny,
        }

        try:
            items = request_kma(
                "getVilageFcst",
                params,
                api_key,
            )

            if items:
                return items, base.strftime("%Y-%m-%d %H:%M")

        except Exception as exc:
            last_error = exc

    if last_error:
        raise RuntimeError(str(last_error))

    raise RuntimeError("단기예보 자료가 아직 제공되지 않았습니다.")


# ------------------------------------------------------------
# 초단기실황 API
# ------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner=False)
def get_current_observation(nx, ny, api_key, cache_minute):
    now = datetime.now(KST)
    ready_time = now - timedelta(minutes=10)
    last_error = None

    for offset in range(3):
        target = (
            ready_time.replace(
                minute=0,
                second=0,
                microsecond=0,
            )
            - timedelta(hours=offset)
        )

        params = {
            "numOfRows": 100,
            "base_date": target.strftime("%Y%m%d"),
            "base_time": target.strftime("%H00"),
            "nx": nx,
            "ny": ny,
        }

        try:
            items = request_kma(
                "getUltraSrtNcst",
                params,
                api_key,
            )

            if items:
                return {
                    item["category"]: item["obsrValue"]
                    for item in items
                }

        except Exception as exc:
            last_error = exc

    if last_error:
        raise RuntimeError(str(last_error))

    raise RuntimeError("현재 실황 자료를 가져오지 못했습니다.")


# ------------------------------------------------------------
# 예보 데이터 정리
# ------------------------------------------------------------
def build_forecast_map(items):
    result = {}

    for item in items:
        key = (
            item["fcstDate"],
            item["fcstTime"],
        )

        result.setdefault(key, {})
        result[key][item["category"]] = item["fcstValue"]

    return result


def weather_text(pty, sky):
    pty = str(pty or "0")
    sky = str(sky or "1")

    precipitation = {
        "1": ("비", "🌧️"),
        "2": ("비/눈", "🌨️"),
        "3": ("눈", "❄️"),
        "4": ("소나기", "🌦️"),
        "5": ("빗방울", "🌦️"),
        "6": ("빗방울/눈날림", "🌨️"),
        "7": ("눈날림", "🌨️"),
    }

    if pty in precipitation:
        return precipitation[pty]

    sky_map = {
        "1": ("맑음", "☀️"),
        "3": ("구름 많음", "⛅"),
        "4": ("흐림", "☁️"),
    }

    return sky_map.get(
        sky,
        ("정보 없음", "🌤️"),
    )


def to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def get_nearest_forecast(forecast_map, target_date, target_hour):
    rows = []

    for (date_str, time_str), values in forecast_map.items():
        if date_str != target_date:
            continue

        hour = int(time_str[:2])

        if "TMP" in values:
            rows.append(
                (abs(hour - target_hour), hour, values)
            )

    if not rows:
        return {}

    return min(rows, key=lambda x: x[0])[2]


# ------------------------------------------------------------
# 일별 최고/최저 기온
# ------------------------------------------------------------
def daily_high_low(forecast_map, date_str):
    high = None
    low = None
    temps = []

    for (date_value, time_value), values in forecast_map.items():
        if date_value != date_str:
            continue

        if "TMX" in values:
            high = to_float(values["TMX"])

        if "TMN" in values:
            low = to_float(values["TMN"])

        if "TMP" in values:
            temp = to_float(values["TMP"])

            if temp is not None:
                temps.append(temp)

    if high is None and temps:
        high = max(temps)

    if low is None and temps:
        low = min(temps)

    return high, low


# ------------------------------------------------------------
# 시간대별 예보
# ------------------------------------------------------------
def summarize_time_slot(
    forecast_map,
    date_str,
    start_hour,
    end_hour,
):
    selected = []

    for (date_value, time_str), values in forecast_map.items():
        hour = int(time_str[:2])

        if (
            date_value == date_str
            and start_hour <= hour <= end_hour
        ):
            selected.append((hour, values))

    if not selected:
        return None

    temps = [
        to_float(values.get("TMP"))
        for _, values in selected
    ]

    pops = [
        to_float(values.get("POP"))
        for _, values in selected
    ]

    rhs = [
        to_float(values.get("REH"))
        for _, values in selected
    ]

    temps = [v for v in temps if v is not None]
    pops = [v for v in pops if v is not None]
    rhs = [v for v in rhs if v is not None]

    middle = (start_hour + end_hour) / 2

    representative = min(
        selected,
        key=lambda x: abs(x[0] - middle),
    )[1]

    label, icon = weather_text(
        representative.get("PTY"),
        representative.get("SKY"),
    )

    return {
        "temp": (
            round(sum(temps) / len(temps), 1)
            if temps else None
        ),
        "pop": (
            round(sum(pops) / len(pops))
            if pops else None
        ),
        "reh": (
            round(sum(rhs) / len(rhs))
            if rhs else None
        ),
        "label": label,
        "icon": icon,
    }


def display_value(value, suffix=""):
    if value is None:
        return "자료 없음"

    return f"{value:g}{suffix}"


# ------------------------------------------------------------
# 모던 다크 디자인
# ------------------------------------------------------------
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(
            circle at 12% 0%,
            rgba(49, 76, 125, .28),
            transparent 34%
        ),
        linear-gradient(
            135deg,
            #080d18 0%,
            #101827 55%,
            #0b1220 100%
        );
    color: #edf2ff;
}

[data-testid="stHeader"] {
    background: rgba(8, 13, 24, 0);
}

[data-testid="stSidebar"] {
    background: #101827;
}

h1, h2, h3, p, label {
    color: #edf2ff !important;
}

.main-title {
    font-size: 2.5rem;
    font-weight: 800;
    letter-spacing: 2px;
    color: #f4f7ff;
}

.sub-title {
    color: #9eacc4;
    font-size: .95rem;
}

.weather-panel {
    background: linear-gradient(
        135deg,
        rgba(38, 59, 94, .88),
        rgba(21, 34, 56, .92)
    );
    border: 1px solid rgba(157, 183, 224, .18);
    border-radius: 24px;
    padding: 28px;
    box-shadow: 0 18px 50px rgba(0,0,0,.22);
}

.big-temp {
    font-size: 4.4rem;
    font-weight: 800;
    line-height: 1.1;
    color: #ffffff;
}

.weather-desc {
    font-size: 1.25rem;
    color: #c9d7f0;
}

.info-card {
    background: rgba(255,255,255,.055);
    border: 1px solid rgba(255,255,255,.09);
    border-radius: 17px;
    padding: 16px;
    min-height: 100px;
}

.info-label {
    color: #9eacc4;
    font-size: .82rem;
}

.info-value {
    color: #f5f7ff;
    font-size: 1.35rem;
    font-weight: 700;
    margin-top: 7px;
}

.forecast-card {
    background: linear-gradient(
        145deg,
        rgba(30,44,68,.96),
        rgba(18,29,47,.96)
    );
    border: 1px solid rgba(151,176,215,.13);
    border-radius: 18px;
    padding: 17px;
    min-height: 190px;
}

.forecast-icon {
    font-size: 2rem;
}

.muted {
    color: #9eacc4;
}

div.stButton > button {
    background: linear-gradient(
        90deg,
        #557fe8,
        #6b65d9
    );
    color: white;
    border: 0;
    border-radius: 12px;
    font-weight: 700;
    min-height: 44px;
}

div.stButton > button:hover {
    border: 1px solid #9cb8ff;
    color: white;
}

div[data-baseweb="select"] > div {
    background-color: #172338;
    border-color: #344766;
    color: white;
}

hr {
    border-color: rgba(255,255,255,.12);
}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------
# 메인 화면
# ------------------------------------------------------------
st.markdown(
    '<div class="main-title">WEATHER NOW</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="sub-title">'
    'KOREA WEATHER DASHBOARD · 기상청 단기예보 기반'
    '</div>',
    unsafe_allow_html=True,
)

st.write("")

region_col, city_col, button_col = st.columns(
    [1.2, 1.2, 0.8]
)

with region_col:
    selected_region = st.selectbox(
        "광역시·도",
        list(REGIONS.keys()),
    )

with city_col:
    city_options = list(
        REGIONS[selected_region].keys()
    )

    selected_city = st.selectbox(
        "시·군·구",
        city_options,
    )

with button_col:
    st.write("")
    st.write("")

    refresh = st.button(
        "날씨 조회",
        use_container_width=True,
    )

selected_lat, selected_lon = REGIONS[
    selected_region
][selected_city]

nx, ny = latlon_to_grid(
    selected_lat,
    selected_lon,
)

now = datetime.now(KST)

st.caption(
    f"📍 {selected_region} {selected_city}  ·  "
    f"기상청 격자 {nx}, {ny}  ·  "
    f"조회 기준 {now.strftime('%Y.%m.%d %H:%M')}"
)


# ------------------------------------------------------------
# 날씨 데이터 불러오기
# ------------------------------------------------------------
if "weather_loaded" not in st.session_state:
    st.session_state.weather_loaded = False

if refresh:
    st.session_state.weather_loaded = True

if st.session_state.weather_loaded:

    api_key = get_api_key()

    cache_key = now.strftime("%Y%m%d%H%M")

    with st.spinner(
        "기상청에서 날씨 정보를 가져오는 중입니다..."
    ):
        try:
            current = get_current_observation(
                nx,
                ny,
                api_key,
                cache_key,
            )

            forecast_items, base_label = (
                get_village_forecast(
                    nx,
                    ny,
                    api_key,
                    cache_key,
                )
            )

            forecast_map = build_forecast_map(
                forecast_items
            )

            today = datetime.now(KST).date()
            today_key = today.strftime("%Y%m%d")

            nearest = get_nearest_forecast(
                forecast_map,
                today_key,
                now.hour,
            )

            current_temp = to_float(
                current.get("T1H")
            )

            current_humidity = to_float(
                current.get("REH")
            )

            current_pty = current.get(
                "PTY",
                nearest.get("PTY", "0"),
            )

            current_sky = nearest.get("SKY", "1")

            current_label, current_icon = weather_text(
                current_pty,
                current_sky,
            )

            high, low = daily_high_low(
                forecast_map,
                today_key,
            )

            current_pop = to_float(
                nearest.get("POP")
            )

            # 오늘 날씨
            st.markdown("---")
            st.markdown(
                f"### {selected_city} 오늘의 날씨"
            )

            left, right = st.columns(
                [1.15, 1.85],
                gap="large",
            )

            with left:
                st.markdown(
                    f"""
                    <div class="weather-panel">
                        <div class="muted">
                            {today.strftime('%Y년 %m월 %d일')}
                        </div>
                        <div style="font-size:4rem; margin-top:12px;">
                            {current_icon}
                        </div>
                        <div class="big-temp">
                            {display_value(current_temp, '°')}
                        </div>
                        <div class="weather-desc">
                            {current_label}
                        </div>
                        <div class="muted" style="margin-top:18px;">
                            {selected_region} {selected_city}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with right:
                st.markdown("#### TODAY'S WEATHER")

                c1, c2 = st.columns(2)

                with c1:
                    st.markdown(
                        f"""
                        <div class="info-card">
                            <div class="info-label">최고 기온</div>
                            <div class="info-value">
                                {display_value(high, "°C")}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                with c2:
                    st.markdown(
                        f"""
                        <div class="info-card">
                            <div class="info-label">최저 기온</div>
                            <div class="info-value">
                                {display_value(low, "°C")}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                c3, c4 = st.columns(2)

                with c3:
                    st.markdown(
                        f"""
                        <div class="info-card">
                            <div class="info-label">강수 확률</div>
                            <div class="info-value">
                                {display_value(current_pop, "%")}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                with c4:
                    st.markdown(
                        f"""
                        <div class="info-card">
                            <div class="info-label">습도</div>
                            <div class="info-value">
                                {display_value(current_humidity, "%")}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            # 3일 예보
            st.write("")
            st.markdown("## 3-DAY FORECAST")

            st.caption(
                "오늘을 포함한 3일 예보 · "
                "시간대별 예보값 요약"
            )

            slot_definitions = [
                ("아침", 6, 9),
                ("정오", 12, 15),
                ("저녁", 18, 21),
            ]

            day_columns = st.columns(3, gap="medium")

            for day_index in range(3):

                forecast_date = today + timedelta(
                    days=day_index
                )

                date_key = forecast_date.strftime(
                    "%Y%m%d"
                )

                day_high, day_low = daily_high_low(
                    forecast_map,
                    date_key,
                )

                with day_columns[day_index]:

                    day_title = (
                        "오늘"
                        if day_index == 0
                        else forecast_date.strftime("%m월 %d일")
                    )

                    st.markdown(f"### {day_title}")

                    st.caption(
                        forecast_date.strftime("%A")
                    )

                    st.markdown(
                        f"**최고 {display_value(day_high, '°')} "
                        f"· 최저 {display_value(day_low, '°')}**"
                    )

                    for (
                        slot_name,
                        start_hour,
                        end_hour,
                    ) in slot_definitions:

                        summary = summarize_time_slot(
                            forecast_map,
                            date_key,
                            start_hour,
                            end_hour,
                        )

                        st.markdown(
                            '<div class="forecast-card">',
                            unsafe_allow_html=True,
                        )

                        st.markdown(
                            f"**{slot_name}** "
                            f"<span class='muted'>"
                            f"{start_hour:02d}~{end_hour:02d}시"
                            f"</span>",
                            unsafe_allow_html=True,
                        )

                        if summary is None:

                            if (
                                day_index == 0
                                and end_hour < now.hour
                            ):
                                st.markdown("### —")
                                st.caption(
                                    "지난 시간대 · 자료 없음"
                                )
                            else:
                                st.markdown("### 자료 없음")
                                st.caption(
                                    "해당 시간대 예보가 없습니다."
                                )

                        else:
                            st.markdown(
                                f"<div class='forecast-icon'>"
                                f"{summary['icon']}</div>",
                                unsafe_allow_html=True,
                            )

                            st.markdown(
                                f"**{summary['label']}**"
                            )

                            st.markdown(
                                f"기온 **{display_value(summary['temp'], '°C')}**"
                            )

                            st.markdown(
                                f"강수확률 **{display_value(summary['pop'], '%')}**"
                            )

                            st.markdown(
                                f"습도 **{display_value(summary['reh'], '%')}**"
                            )

                        st.markdown(
                            "</div>",
                            unsafe_allow_html=True,
                        )

                        st.write("")

            st.caption(
                f"예보 발표 기준: {base_label} · "
                "데이터 제공: 기상청 공공데이터포털"
            )

        except Exception as exc:

            st.error(
                "날씨 정보를 불러오지 못했습니다."
            )

            st.warning(str(exc))

            st.info(
                "API 활용 승인 여부, Streamlit Secrets의 "
                "kma_api 값, 인증키 종류, API 호출 한도를 "
                "확인해 주세요."
            )

else:
    st.markdown("---")

    st.info(
        "광역시·도와 시·군·구를 선택한 다음 "
        "**날씨 조회** 버튼을 눌러 주세요."
    )


# ------------------------------------------------------------
# 하단 안내
# ------------------------------------------------------------
st.markdown("---")

st.caption(
    "WEATHER NOW · 기상청 단기예보 조회서비스 활용 · "
    "미세먼지 정보는 제공하지 않습니다."
)
