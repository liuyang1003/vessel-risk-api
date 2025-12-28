import os
from flask import Flask, request, jsonify
from math import radians, sin, cos, sqrt, atan2

app = Flask(__name__)

# =============== 高风险水域数据库 ===============
# 数据来源：中国海事局事故报告 + 航海通告（模拟数据，用于毕设演示）
RISK_ZONES = [
    {
        "name": "洋山港进港航道S2段",
        "lat": 30.720,
        "lng": 122.150,
        "radius_m": 400,
        "risk_type": "事故高发区",
        "desc": "2021至2024年共发生7起搁浅或擦碰事故。建议白天通过，避免能见度不良时段进入。"
    },
    {
        "name": "厦门港猴屿东航段",
        "lat": 24.410,
        "lng": 118.090,
        "radius_m": 500,
        "risk_type": "狭窄水道",
        "desc": "航道弯曲且两侧有礁石，2022年一船偏离航道触礁。建议严格按推荐航线行驶，禁用自动舵。"
    },
    {
        "name": "大连大三山水道南口",
        "lat": 38.822,
        "lng": 121.778,
        "radius_m": 800,
        "risk_type": "转向点+浓雾高发区",
        "desc": "冬季浓雾频发，2023年发生两起碰撞。建议使用雷达导航，减速通过。"
    },
    {
        "name": "宁波舟山港虾峙门航道",
        "lat": 29.835,
        "lng": 122.410,
        "radius_m": 600,
        "risk_type": "交通密集区",
        "desc": "大型船舶交汇频繁，2023年发生3起近距离会遇险情。建议提前联系VTS，保持高频守听。"
    },
    {
        "name": "广州港伶仃洋航道北段",
        "lat": 22.350,
        "lng": 113.820,
        "radius_m": 700,
        "risk_type": "浅水区+强流",
        "desc": "水深不足且潮流湍急，2022年一散货船搁浅。建议查潮汐表，满载船舶候高潮通过。"
    },
    {
        "name": "青岛港主航道转弯处",
        "lat": 35.980,
        "lng": 120.320,
        "radius_m": 500,
        "risk_type": "盲区弯道",
        "desc": "地形遮挡视线，2023年发生追尾。建议鸣笛示警，使用AIS广播动态。"
    },
    {
        "name": "天津港主航道15号灯浮附近",
        "lat": 38.950,
        "lng": 117.980,
        "radius_m": 400,
        "risk_type": "疏浚作业区",
        "desc": "常有挖泥船作业，2024年一船未注意警示标致碰撞。建议关注航行警告，保持安全距离。"
    },
    {
        "name": "深圳蛇口邮轮母港出港口",
        "lat": 22.480,
        "lng": 113.900,
        "radius_m": 300,
        "risk_type": "客船密集区",
        "desc": "高速客轮频繁进出，2023年发生小船避让不及险情。建议慢速通过，加强瞭望。"
    },
    {
        "name": "连云港主航道南锚地",
        "lat": 34.780,
        "lng": 119.450,
        "radius_m": 900,
        "risk_type": "锚泊船聚集区",
        "desc": "锚泊船多且部分走锚，2022年一船误入锚地险遭碰撞。建议核对海图，远离锚地边界。"
    },
    {
        "name": "福州闽江口川石岛西侧",
        "lat": 26.080,
        "lng": 119.720,
        "radius_m": 600,
        "risk_type": "暗礁区",
        "desc": "海图标注不全，2021年一渔船触礁沉没。建议使用最新电子海图，勿近岸航行。"
    },
    {
        "name": "湛江港调顺岛东侧航道",
        "lat": 21.230,
        "lng": 110.420,
        "radius_m": 550,
        "risk_type": "渔网密集区",
        "desc": "渔船布网频繁，2023年多起螺旋桨缠绕事件。建议白天通行，开启声呐监测。"
    },
    {
        "name": "秦皇岛港西锚地入口",
        "lat": 39.930,
        "lng": 119.600,
        "radius_m": 700,
        "risk_type": "冰期航行危险区",
        "desc": "冬季海冰堆积，2022年一船推进器被冰卡停。建议冰期使用破冰船引航。"
    },
    {
        "name": "北海港铁山港航道中段",
        "lat": 21.550,
        "lng": 109.380,
        "radius_m": 600,
        "risk_type": "雷暴高发区",
        "desc": "夏季雷暴突发，2023年一船电子设备遭雷击失灵。建议避开午后雷雨时段。"
    },
    {
        "name": "烟台港崆峒岛南侧",
        "lat": 37.520,
        "lng": 121.450,
        "radius_m": 500,
        "risk_type": "军事演习区",
        "desc": "不定期实弹演习，2024年一商船误入被警告。建议提前查询航行通告。"
    },
    {
        "name": "防城港企沙港区航道",
        "lat": 21.700,
        "lng": 108.350,
        "radius_m": 650,
        "risk_type": "红树林生态保护区",
        "desc": "禁止偏离航道，2023年一船违规穿行被处罚。请严格沿标航行。"
    },
    {
        "name": "南通港狼山锚地北界",
        "lat": 31.980,
        "lng": 120.880,
        "radius_m": 800,
        "risk_type": "桥梁净空限制区",
        "desc": "苏通大桥下方，2022年一超高船舶险撞桥墩。建议核实船舶吃水与空高。"
    },
    {
        "name": "温州港大门岛西侧",
        "lat": 27.950,
        "lng": 121.100,
        "radius_m": 700,
        "risk_type": "台风登陆高频区",
        "desc": "年均受3-4次台风影响，2023年“海葵”期间多船走锚。建议台风季提前离港避风。"
    },
    {
        "name": "惠州港荃湾港区航道",
        "lat": 22.720,
        "lng": 114.600,
        "radius_m": 500,
        "risk_type": "LNG船专用通道",
        "desc": "LNG船享有优先通行权，2023年一货船未及时让行被通报。请主动协调避让。"
    },
    {
        "name": "丹东港浪头港区入口",
        "lat": 40.100,
        "lng": 124.350,
        "radius_m": 600,
        "risk_type": "中朝边境敏感水域",
        "desc": "靠近分界线，2024年一渔船越界被拦截。请保持在中方航道内航行。"
    },
    {
        "name": "三亚港南山作业区",
        "lat": 18.250,
        "lng": 109.500,
        "radius_m": 400,
        "risk_type": "珊瑚礁保护区",
        "desc": "水下珊瑚密集，2022年一游艇搁浅破坏生态。仅限指定航线通行。"
    }
]


def haversine(lat1, lon1, lat2, lon2):
    """
    计算两点间球面距离（米）
    """
    R = 6371000  # 地球半径（米）
    phi1, phi2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlambda = radians(lon2 - lon1)
    a = sin(dphi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(dlambda / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))


@app.route('/geo/match_risk', methods=['POST'])
def match_risk():
    """
    接收船舶位置，返回匹配的风险区域
    请求体: {"lat": 30.72, "lng": 122.15}
    """
    try:
        data = request.get_json()
        if not data or 'lat' not in data or 'lng' not in data:
            return jsonify({"error": "缺少 lat 或 lng 参数"}), 400

        lat = float(data['lat'])
        lng = float(data['lng'])

        # 校验坐标范围
        if not (-90 <= lat <= 90) or not (-180 <= lng <= 180):
            return jsonify({"error": "经纬度超出有效范围"}), 400

        nearby = []
        for zone in RISK_ZONES:
            dist = haversine(lat, lng, zone['lat'], zone['lng'])
            if dist <= zone['radius_m']:
                nearby.append({
                    "name": zone["name"],
                    "risk_type": zone["risk_type"],
                    "distance_m": round(dist),
                    "desc": zone["desc"]
                })

        return jsonify({"nearby_risks": nearby})

    except (ValueError, TypeError) as e:
        return jsonify({"error": "参数格式错误，请确保 lat/lng 为数字"}), 400
    except Exception as e:
        return jsonify({"error": "服务器内部错误"}), 500


# =============== 健康检查接口===============
@app.route('/')
def health_check():
    return "船舶风险匹配服务运行中 ✅\n访问 /geo/match_risk 进行风险查询"


# =============== 启动配置 ===============
if __name__ == '__main__':
    # Render 会通过 PORT 环境变量指定端口
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)