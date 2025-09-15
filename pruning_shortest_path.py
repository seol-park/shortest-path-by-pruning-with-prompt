import math
import itertools
import xml.etree.ElementTree as ET
from urllib import request, parse

# 각종 지도, 노선 연결 정보 저장용 전역 변수
geo_map = {}          # 톨게이트 및 노드 이름 → (위도, 경도)
ic_line_map = {}      # 톨게이트 및 노드 이름 → 소속 노선들
tollgate_info = {}    # 톨게이트 이름 → {'sido': 시도명, 'name': 톨게이트영업소 이름}

# 한국도로공사 API 서비스 키
SERVICE_KEY = "KEY"

# ✅ 전국 고속도로 영업소(톨게이트) 정보: 이름, 경도, 위도, 소속 노선
tollgates = [
    ('판교', '127.103200', '37.396399', '경부선'),
    ('대왕판교', '127.093456', '37.408887', '경부선'),
    ('서울', '127.102077', '37.365046', '경부선'),
    ('수원신갈', '127.102395', '37.266835', '경부선'),
    ('기흥', '127.102448', '37.222267', '경부선'),
    ('오산', '127.080130', '37.143445', '경부선'),
    ('안성', '127.150410', '36.995586', '경부선'),
    ('천안', '127.166314', '36.826143', '경부선'),
    ('목천', '127.230608', '36.768049', '경부선'),
    ('청주', '127.379790', '36.625153', '경부선'),
    ('남청주', '127.423946', '36.534429', '경부선'),
    ('신탄진', '127.422199', '36.439014', '경부선'),
    ('대전', '127.448327', '36.361324', '경부선'),
    ('옥천', '127.568131', '36.309934', '경부선'),
    ('금강', '127.668908', '36.278719', '경부선'),
    ('영동', '127.829721', '36.270309', '경부선'),
    ('황간', '127.901978', '36.223027', '경부선'),
    ('추풍령', '128.004231', '36.198551', '경부선'),
    ('김천', '128.094079', '36.130898', '경부선'),
    ('구미', '128.360342', '36.113469', '경부선'),
    ('남구미', '128.371779', '36.072644', '경부선'),
    ('왜관', '128.429108', '35.979206', '경부선'),
    ('서대구', '128.525315', '35.884362', '경부선'),
    ('북대구', '128.584088', '35.911046', '경부선'),
    ('동김천', '128.175588', '36.139931', '경부선'),
    ('경산', '128.793257', '35.874997', '경부선'),
    ('영천', '128.951405', '35.925306', '경부선'),
    ('건천', '129.082896', '35.840712', '경부선'),
    ('경주', '129.188640', '35.809826', '경부선'),
    ('통도사', '129.095130', '35.502680', '경부선'),
    ('양산', '129.048465', '35.376937', '경부선'),
    ('서울산', '129.124318', '35.556094', '경부선'),
    ('부산', '129.105170', '35.278796', '경부선'),
    ('북천안', '127.183964', '36.898911', '경부선'),
    ('칠곡물류', '128.451318', '35.953191', '경부선'),
    ('기흥동탄', '127.091878', '37.217456', '경부선'),
    ('노포', '129.100411', '35.285843', '경부선'),
    ('활천', '129.193159', '35.709982', '경부선'),
    ('남사진위', '127.119579', '37.107820', '경부선'),
    ('순천만', '127.485427', '34.898387', '남해선A'),
    ('내서', '128.514329', '35.256546', '남해선A'),
    ('군북', '128.320140', '35.283467', '남해선A'),
    ('장지', '128.340854', '35.294199', '남해선A'),
    ('함안', '128.393002', '35.291579', '남해선A'),
    ('동창원', '128.702300', '35.283459', '남해선A'),
    ('진례', '128.759060', '35.267175', '남해선A'),
    ('서김해', '128.844147', '35.217153', '남해선A'),
    ('동김해', '128.899746', '35.223970', '남해선A'),
    ('북부산', '128.941444', '35.222065', '남해선A'),
    ('서순천', '127.482530', '35.000545', '남해선A'),
    ('순천', '127.517460', '34.983651', '남해선A'),
    ('광양', '127.598808', '34.969927', '남해선A'),
    ('동광양', '127.659025', '34.959629', '남해선A'),
    ('옥곡', '127.712402', '34.981606', '남해선A'),
    ('진월', '127.745170', '34.975884', '남해선A'),
    ('하동', '127.812679', '34.999079', '남해선A'),
    ('진교', '127.904259', '35.038776', '남해선A'),
    ('곤양', '127.963122', '35.054553', '남해선A'),
    ('축동', '128.041206', '35.088770', '남해선A'),
    ('사천', '128.089008', '35.113536', '남해선A'),
    ('진주', '128.122061', '35.158864', '남해선A'),
    ('문산', '128.158181', '35.174658', '남해선A'),
    ('북창원', '128.608599', '35.293117', '남해선A'),
    ('진성', '128.224776', '35.189022', '남해선A'),
    ('지수', '128.267285', '35.228224', '남해선A'),
    ('서영암', '126.570872', '34.737619', '남해선A'),
    ('강진무위사', '126.715046', '34.693356', '남해선A'),
    ('장흥', '126.904332', '34.702834', '남해선A'),
    ('보성', '127.102792', '34.812134', '남해선A'),
    ('벌교', '127.300562', '34.837264', '남해선A'),
    ('고흥', '127.343587', '34.825889', '남해선A'),
    ('남순천', '127.452526', '34.883591', '남해선A'),
    ('함양', '127.751004', '35.529359', '광주대구선'),
    ('동고령', '128.365043', '35.753059', '광주대구선'),
    ('고령', '128.253581', '35.697330', '광주대구선'),
    ('해인사', '128.174277', '35.711883', '광주대구선'),
    ('남원', '127.398799', '35.427329', '광주대구선'),
    ('순창', '127.136483', '35.367250', '광주대구선'),
    ('담양', '126.978662', '35.284842', '광주대구선'),
    ('동남원', '127.479315', '35.479470', '광주대구선'),
    ('지리산', '127.590300', '35.482760', '광주대구선'),
    ('가조', '128.023272', '35.704442', '광주대구선'),
    ('거창', '127.928812', '35.679406', '광주대구선'),
    ('남고창', '126.676780', '35.403980', '고창-담양선'),
    ('장성물류', '126.759155', '35.344360', '고창-담양선'),
    ('북광주', '126.893352', '35.256471', '고창-담양선'),
    ('일로', '126.480819', '34.858761', '서해안선'),
    ('군산', '126.790774', '36.002506', '서해안선'),
    ('동군산', '126.829418', '35.945164', '서해안선'),
    ('서천', '126.689046', '36.095569', '서해안선'),
    ('서서울', '126.864689', '37.355446', '서해안선'),
    ('홍성', '126.562018', '36.595656', '서해안선'),

    ('인천', '126.715000', '37.456000', '영동선'),
    ('서창', '126.778000', '37.448000', '영동선'),
    ('월곶', '126.817000', '37.429000', '영동선'),
    ('군자', '126.842000', '37.416000', '영동선'),
    ('서안산', '126.861000', '37.373000', '영동선'),
    ('북수원', '126.987000', '37.298000', '영동선'),
    ('동수원', '127.035000', '37.270000', '영동선'),
    ('용인', '127.108000', '37.234000', '영동선'),
    ('양지', '127.200000', '37.223000', '영동선'),
    ('덕평', '127.300000', '37.213000', '영동선'),
    ('호법', '127.400000', '37.203000', '영동선'),
    ('문막', '127.500000', '37.193000', '영동선'),
    ('원주', '127.600000', '37.183000', '영동선'),
    ('횡성', '127.700000', '37.173000', '영동선'),
    ('둔내', '127.800000', '37.163000', '영동선'),
    ('평창', '127.900000', '37.153000', '영동선'),
    ('진부', '128.000000', '37.143000', '영동선'),
    ('대관령', '128.100000', '37.133000', '영동선'),
    ('강릉', '128.200000', '37.123000', '영동선'),
    ('강릉동', '128.300000', '37.113000', '영동선'),

    # 논산천안고속도로
    ('천안', '127.100000', '36.800000', '논산천안선'),
    ('정안', '127.200000', '36.900000', '논산천안선'),
    ('공주', '127.300000', '37.000000', '논산천안선'),
    ('논산', '127.400000', '37.100000', '논산천안선'),

    # 당진청주고속도로
    ('당진', '126.600000', '36.900000', '당진청주선'),
    ('청주', '127.500000', '36.600000', '당진청주선'),

    # 익산평택고속도로
    ('익산', '126.900000', '35.900000', '익산평택선'),
    ('평택', '127.100000', '36.900000', '익산평택선'),

    ('평택제천', '127.087000', '36.987000', '평택제천선'),
    ('안성맞춤', '127.230000', '37.000000', '평택제천선'),
    ('이천', '127.441000', '37.252000', '평택제천선'),
    ('감곡', '127.564000', '37.340000', '평택제천선'),
    ('충주', '127.886000', '37.018000', '평택제천선'),
    ('제천', '128.144000', '37.130000', '평택제천선'),
    ('장호원', '127.624000', '37.233000', '평택제천선'),
    ('청주', '127.500000', '36.600000', '경부선'),
    ('보성', '127.102792', '34.812134', '남해선A'),
    ('홍성', '126.562018', '36.595656', '서해안선'),
    ('영천', '128.951405', '35.925306', '경부선'),
    ('영천', '128.951405', '35.925306', '중앙선'),
    ('영천', '128.951405', '35.925306', '상주영천선'),
    ('홍성', '126.562018', '36.595656', '서산영덕선'),

]

# ✅ 각 분기점(JCT)의 좌표와 연결된 노선 정보
jct_info = {
    # 수도권 지역
    "판교JCT": {"coord": (37.3925, 127.1114), "lines": ["경부선", "수도권제1순환선"]},
    "서울JCT": {"coord": (37.5665, 126.9780), "lines": ["경부선", "수도권제1순환선"]},
    "북청주JCT": {"coord": (36.6700, 127.4333), "lines": ["경부선", "당진청주선"]},
    "서운JCT": {"coord": (37.2833, 126.9167), "lines": ["수도권제2순환선", "평택파주선"]},
    
    # 경기/충청 지역
    "오산JCT": {"coord": (37.1583, 127.0750), "lines": ["경부선", "제2중부선"]},
    "안산JCT": {"coord": (37.3167, 126.8333), "lines": ["서해안선", "제3경인선"]},
    "진천JCT": {"coord": (36.8667, 127.4333), "lines": ["중부선", "평택제천선"]},
    "음성JCT": {"coord": (36.9333, 127.6833), "lines": ["중부선", "중부내륙선"]},
    
    # 강원/영동 지역
    "만종JCT": {"coord": (37.9000, 127.7333), "lines": ["중앙선", "영동선"]},
    "홍천JCT": {"coord": (37.6833, 127.8833), "lines": ["서울양양선", "중앙선"]},
    "강릉JCT": {"coord": (37.7500, 128.8833), "lines": ["영동선", "동해선"]},
    
    # 호남/영남 지역
    "논산JCT": {"coord": (36.2000, 127.0833), "lines": ["호남선", "논산천안선"]},
    "함양JCT": {"coord": (35.5167, 127.7333), "lines": ["통영대전선", "88올림픽선"]},
    "언양JCT": {"coord": (35.5667, 129.1167), "lines": ["경부선", "대구외곽순환선"]},
    "김천JCT": {"coord": (36.1167, 128.1167), "lines": ["경부선", "중부내륙선"]},
    
    # 제주 지역
    "제주JCT": {"coord": (33.5000, 126.5167), "lines": ["제주순환선", "11번 국도"]},

    # 추가
    "진주JCT": {"coord": (35.1765, 128.1218), "lines": ["남해선A", "경부선"]},
    "순천JCT": {"coord": (34.9371, 127.5142), "lines": ["남해선A", "호남선", "순천완주선"]},
    "보성JCT": {"coord": (34.8470, 127.0972), "lines": ["남해선A", "서해안선"]},
    "옥산JCT": {"coord": (36.6855, 127.5071), "lines": ["경부선", "호남선"]},
    "서청주JCT": {"coord": (36.6057, 127.4801), "lines": ["경부선", "서해안선"]},
    "청원JCT": {"coord": (36.6240, 127.4925), "lines": ["경부선", "중부선"]},
    "김천JCT": {"coord": (36.1234, 128.1193), "lines": ["경부선", "중부내륙선"]},
    "신갈JCT": {"coord": (37.2701, 127.1076), "lines": ["경부선", "영동선"]},
    "호법JCT": {"coord": (37.2601, 127.4876), "lines": ["중부선", "영동선"]},
    "상주영천JCT": {"coord": (36.0556, 128.2123), "lines": ["중부내륙선", "중앙선"]},
    "대구JCT": {"coord": (35.8847, 128.5942), "lines": ["경부선", "중앙선"]},
    "서김제JCT": {"coord": (35.8098, 126.8532), "lines": ["호남선", "서해안선"]},
    "서평택JCT": {"coord": (36.9987, 126.9115), "lines": ["서해안선", "평택제천선"]},
    "전주JCT": {"coord": (35.8007, 127.1335), "lines": ["호남선", "순천완주선"]},
    "하남JCT": {"coord": (37.5383, 127.2245), "lines": ["중부선", "수도권제1순환선"]},
    "판교JCT": {"coord": (37.3925, 127.1114), "lines": ["경부선", "수도권제1순환선"]},

    "서평택JCT": {"coord": (36.9987, 126.9115), "lines": ["서해안선", "평택제천선"]},
    "호법JCT": {"coord": (37.2601, 127.4876), "lines": ["중부선", "영동선", "평택제천선"]},
    "진천JCT": {"coord": (36.8667, 127.4333), "lines": ["중부선", "평택제천선"]},
    "김천JCT": {"coord": (36.1234, 128.1193), "lines": ["서해안선", "중앙선"]},
    "서산JCT": {"coord": (36.7800, 126.4500), "lines": ["서해안선", "서산영덕선"]},
    "상주영천JCT": {"coord": (36.0556, 128.2123), "lines": ["상주영천선", "중앙선"]},
    "영천JCT": {"coord": (35.925306, 128.951405), "lines": ["상주영천선", "경부선"]},
    "청원JCT": {"coord": (36.6240, 127.4925), "lines": ["경부선", "중부선"]},
    "진주JCT": {"coord": (35.1765, 128.1218), "lines": ["남해선A", "경부선", "광주대구선"]} # 광주대구선 추가
}

# 서로 다른 고속도로 사이를 연결하는 대표 분기점 정의
line_shortcut_jct = {
    # 남해선A ↔ 경부선
    ("남해선A", "경부선"): "진주JCT",

    # 남해선A ↔ 호남선
    ("남해선A", "호남선"): "순천JCT",

    # 남해선A ↔ 서해안선
    ("남해선A", "서해안선"): "보성JCT",  # 보성 부근 연결 가정

    # 경부선 ↔ 호남선
    ("경부선", "호남선"): "옥산JCT",

    # 경부선 ↔ 서해안선
    ("경부선", "서해안선"): "서청주JCT",

    # 경부선 ↔ 중부선
    ("경부선", "중부선"): "청원JCT",

    # 경부선 ↔ 중부내륙선
    ("경부선", "중부내륙선"): "김천JCT",

    # 경부선 ↔ 영동선
    ("경부선", "영동선"): "신갈JCT",

    # 중부선 ↔ 영동선
    ("중부선", "영동선"): "호법JCT",

    # 중부내륙선 ↔ 중앙선
    ("중부내륙선", "중앙선"): "상주영천JCT",

    # 중앙선 ↔ 경부선
    ("중앙선", "경부선"): "대구JCT",

    # 서해안선 ↔ 호남선
    ("서해안선", "호남선"): "서김제JCT",

    # 서해안선 ↔ 평택제천선
    ("서해안선", "평택제천선"): "서평택JCT",

    # 호남선 ↔ 순천완주선
    ("호남선", "순천완주선"): "전주JCT",

    # 순천완주선 ↔ 남해선A
    ("순천완주선", "남해선A"): "순천JCT",

    # 중부선 ↔ 수도권제1순환선
    ("중부선", "수도권제1순환선"): "하남JCT",

    # 수도권제1순환선 ↔ 경부선
    ("수도권제1순환선", "경부선"): "판교JCT",

    ("평택제천선", "영동선"): "호법JCT",

    ("영동선", "중부선"): "호법JCT",
    ("중부선", "경부선"): "청원JCT",
    ("평택제천선", "중부선"): "진천JCT",

    ("남해선A", "평택제천선"): "서평택JCT",
    ("평택제천선", "경부선"): "청원JCT",
    ("남해선A", "서해안선"): "보성JCT",
    ("중부선", "경부선"): "청원JCT",
    ("서해안선", "경부선"): "김천JCT",
    ("서해안선", "서산영덕선"): "서산JCT",
    ("서산영덕선", "상주영천선"): "상주영천JCT",
    ("상주영천선", "중앙선"): "상주영천JCT",
    ("상주영천선", "경부선"): "영천JCT",
    ("서해안선", "서산영덕선"): "서산JCT",
    ("서산영덕선", "상주영천선"): "상주영천JCT",
    ("상주영천선", "중앙선"): "상주영천JCT",
    ("서해안선", "상주영천선"): "상주영천JCT",
    ("서산영덕선", "중앙선"): "상주영천JCT",
    ("서산영덕선", "경부선"): "영천JCT",
    ("남해선A", "광주대구선"): "진주JCT",
    ("광주대구선", "경부선"): "진주JCT",
}

# 지도 초기화
def initialize_maps():
    for name, lon, lat, line in tollgates:
        geo_map[name] = (float(lat), float(lon))
        if name in ic_line_map:
            ic_line_map[name].append(line)
        else:
            ic_line_map[name] = [line]
        tollgate_info[name] = {"sido": "미정", "name": f"{name}영업소"}

# 거리 계산

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def estimate_time_by_geo(a, b, speed_kmh=65):
    dist = haversine(*geo_map[a], *geo_map[b])
    return round((dist / speed_kmh) * 60, 1)

def get_avg_time(s_tg, e_tg):
    s_info = tollgate_info[s_tg]
    e_info = tollgate_info[e_tg]
    base_url = "http://data.ex.co.kr/openapi/business/odTraffic/avgTime"
    params = {
        "key": SERVICE_KEY,
        "type": "xml",
        "sSido": s_info["sido"],
        "sName": s_info["name"],
        "eSido": e_info["sido"],
        "eName": e_info["name"],
        "numOfRows": "1",
        "pageNo": "1"
    }
    url = f"{base_url}?{parse.urlencode(params)}"
    with request.urlopen(url) as res:
        if res.status == 200:
            root = ET.fromstring(res.read())
            for item in root.findall(".//list"):
                return float(item.find("avgTime").text)
    raise Exception("API 요청 실패")

def get_avg_time_with_fallback(a, b):
    try:
        return get_avg_time(a, b)
    except:
        print(f"⚠️ API 실패: {a} → {b}, 거리 기반 대체")
        return estimate_time_by_geo(a, b)

def build_time_matrix(nodes, coord_map, node_to_tg):
    matrix = {}
    for a in nodes:
        for b in nodes:
            if a != b:
                s_tg = node_to_tg.get(a, a)
                e_tg = node_to_tg.get(b, b)
                matrix[(a, b)] = get_avg_time_with_fallback(s_tg, e_tg)
    return matrix

def find_nearest_tollgate(lat, lon, exclude=None):
    min_dist = float('inf')
    nearest = None
    for tg, (tg_lat, tg_lon) in geo_map.items():
        if exclude and tg == exclude:
            continue
        dist = haversine(lat, lon, tg_lat, tg_lon)
        if dist < min_dist:
            min_dist = dist
            nearest = tg
    return nearest, min_dist

def find_jct_between(tg1, tg2, inserted_jcts):
    lines1 = ic_line_map.get(tg1, [])
    lines2 = ic_line_map.get(tg2, [])
    if not lines1 or not lines2 or set(lines1) & set(lines2):
        return None
    for l1 in lines1:
        for l2 in lines2:
            shortcut = line_shortcut_jct.get((l1, l2)) or line_shortcut_jct.get((l2, l1))
            if shortcut and shortcut not in inserted_jcts:
                return shortcut
    min_dist, nearest_jct = float('inf'), None
    for name, info in jct_info.items():
        if name in inserted_jcts:
            continue
        if any(l1 in info["lines"] for l1 in lines1) and any(l2 in info["lines"] for l2 in lines2):
            dist = haversine(*geo_map[tg1], *info["coord"]) + haversine(*geo_map[tg2], *info["coord"])
            if dist < min_dist:
                min_dist = dist
                nearest_jct = name
    return nearest_jct

def find_shortest_path(start, end, waypoint_nodes, time_matrix, node_roles, supply_map, capacity, jct_time=5.0):
    min_time = float('inf')
    best_path = []
    
    delivery_nodes = [n for n in waypoint_nodes if node_roles[n] in ("delivery", "supply")]

    for perm in itertools.permutations(delivery_nodes):
        path = [start] + list(perm) + [end]
        newspaper = capacity
        valid_path = True
        total = 0

        for i in range(len(path) - 1):
            cur_node = path[i]
            next_node = path[i + 1]
            role = node_roles.get(next_node)
            if role == "delivery":
                newspaper -= supply_map.get(next_node, 1)
            elif role == "supply":
                newspaper = min(capacity, newspaper + supply_map.get(next_node, 1))
            if newspaper < 0:
                valid_path = False
                break
            total += time_matrix.get((cur_node, next_node), 0)
            if "JCT" in next_node:
                total += jct_time

        if valid_path and total < min_time:
            min_time = total
            best_path = path

    return best_path, min_time

def main():
    initialize_maps()

    start_coord = (34.8371, 127.8926)
    end_coord = (35.1162, 129.0417)
    waypoint_coords = [
        {"coord": (35.8916, 128.6110), "type": "delivery", "amount": 1},
        {"coord": (36.3322, 127.4343), "type": "supply", "amount": 2},
        {"coord": (35.1377, 126.7909), "type": "delivery", "amount": 1},
        {"coord": (35.1654, 126.9093), "type": "delivery", "amount": 2},
        {"coord": (35.1900469, 126.9177718), "type": "delivery", "amount": 1},
    ]

    all_coords = [start_coord] + [w["coord"] for w in waypoint_coords] + [end_coord]

    coord_to_node = {}
    node_to_coord = {}
    node_to_tg = {}
    node_roles = {}
    supply_map = {}

    for i, item in enumerate([{"coord": c} for c in all_coords]):
        coord = item["coord"]
        node_id = f"Node_{i}"
        coord_to_node[coord] = node_id
        node_to_coord[node_id] = coord
        tg_name, _ = find_nearest_tollgate(*coord)
        node_to_tg[node_id] = tg_name

    for i, wp in enumerate(waypoint_coords):
        node_id = coord_to_node[wp["coord"]]
        node_roles[node_id] = wp["type"]
        supply_map[node_id] = wp.get("amount", 1)

    start_node = coord_to_node[start_coord]
    end_node = coord_to_node[end_coord]
    waypoint_nodes = [coord_to_node[wp["coord"]] for wp in waypoint_coords]

    node_roles[start_node] = "start"
    node_roles[end_node] = "end"

    # JCT 자동 삽입 로직
    inserted_jcts = []
    full_path = [start_node] + waypoint_nodes + [end_node]
    for i in range(len(full_path) - 1):
        a, b = full_path[i], full_path[i + 1]
        tg1 = node_to_tg[a]
        tg2 = node_to_tg[b]
        if set(ic_line_map.get(tg1, [])) & set(ic_line_map.get(tg2, [])):
            continue
        jct = find_jct_between(tg1, tg2, inserted_jcts)
        if jct:
            jct_node = f"{jct}(JCT)"
            geo_map[jct_node] = jct_info[jct]["coord"]
            ic_line_map[jct_node] = ["JCT"]
            tollgate_info[jct_node] = {"sido": "JCT", "name": jct}
            node_roles[jct_node] = "jct"
            node_to_coord[jct_node] = jct_info[jct]["coord"]
            node_to_tg[jct_node] = jct
            waypoint_nodes.append(jct_node)
            inserted_jcts.append(jct)
            print(f"⛓️ JCT '{jct}' 자동 추가됨")
        else:
            print(f"⚠️ 연결할 JCT 없음: {tg1} → {tg2}")

    all_nodes = [start_node] + waypoint_nodes + [end_node]
    time_matrix = build_time_matrix(all_nodes, node_to_coord, node_to_tg)

    path, total_time = find_shortest_path(
        start_node, end_node, waypoint_nodes, time_matrix,
        node_roles, supply_map, capacity=3
    )

    print("\n✅ 최단 경로 결과:")
    for i, node in enumerate(path):
        lat, lon = node_to_coord[node]
        print(f"{i+1}. 위도: {lat:.6f}, 경도: {lon:.6f} ({node_roles.get(node, '')})")
    print(f"\n⏱️ 총 예상 소요 시간: {total_time:.1f}분")

if __name__ == "__main__":
    main()
