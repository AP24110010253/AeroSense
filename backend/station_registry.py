"""AeroSense multi-city station registry.

The sensor IDs are intentionally resolved from each OpenAQ location's live
sensor catalogue at runtime. Do not hardcode IDs copied from a different
station or assume that sensor IDs are shared between locations.
"""

STATIONS = {
    5628: {"location_id": 5628, "name": "GVM Corporation, Visakhapatnam - APPCB", "city": "Visakhapatnam", "state": "Andhra Pradesh", "country": "India", "latitude": 17.722682, "longitude": 83.308197, "provider": "APPCB", "data_source": "OpenAQ", "is_pilot": True},
    3409493: {"location_id": 3409493, "name": "Rajiv Gandhi Park, Vijayawada - APPCB", "city": "Vijayawada", "state": "Andhra Pradesh", "country": "India", "latitude": 16.509717, "longitude": 80.612222, "provider": "APPCB", "data_source": "OpenAQ"},
    3409518: {"location_id": 3409518, "name": "Rajiv Nagar, Vijayawada - APPCB", "city": "Vijayawada", "state": "Andhra Pradesh", "country": "India", "latitude": 16.554731, "longitude": 80.649110, "provider": "APPCB", "data_source": "OpenAQ"},
    3409492: {"location_id": 3409492, "name": "HB Colony, Vijayawada - APPCB", "city": "Vijayawada", "state": "Andhra Pradesh", "country": "India", "latitude": 16.536107, "longitude": 80.594233, "provider": "APPCB", "data_source": "OpenAQ"},
    5408: {"location_id": 5408, "name": "Secretariat, Amaravati - APPCB", "city": "Vijayawada", "state": "Andhra Pradesh", "country": "India", "latitude": 16.5150833, "longitude": 80.5181667, "provider": "APPCB", "data_source": "OpenAQ"},
    352465: {"location_id": 352465, "name": "New Malakpet, Hyderabad - TSPCB", "city": "Hyderabad", "state": "Telangana", "country": "India", "latitude": 17.372060, "longitude": 78.508640, "provider": "TSPCB", "data_source": "OpenAQ"},
    344140: {"location_id": 344140, "name": "Somajiguda, Hyderabad - TSPCB", "city": "Hyderabad", "state": "Telangana", "country": "India", "latitude": 17.417094, "longitude": 78.457437, "provider": "TSPCB", "data_source": "OpenAQ"},
    407: {"location_id": 407, "name": "Zoo Park, Hyderabad - TSPCB", "city": "Hyderabad", "state": "Telangana", "country": "India", "latitude": 17.349694, "longitude": 78.451437, "provider": "TSPCB", "data_source": "OpenAQ"},
    344142: {"location_id": 344142, "name": "Nacharam TSIIC IALA, Hyderabad - TSPCB", "city": "Hyderabad", "state": "Telangana", "country": "India", "latitude": 17.429398, "longitude": 78.569354, "provider": "TSPCB", "data_source": "OpenAQ"},
    344103: {"location_id": 344103, "name": "ECIL Kapra, Hyderabad - TSPCB", "city": "Hyderabad", "state": "Telangana", "country": "India", "latitude": 17.470431, "longitude": 78.566959, "provider": "TSPCB", "data_source": "OpenAQ"},
    11578: {"location_id": 11578, "name": "Royapuram, Chennai - TNPCB", "city": "Chennai", "state": "Tamil Nadu", "country": "India", "latitude": 13.103600, "longitude": 80.290900, "provider": "TNPCB", "data_source": "OpenAQ"},
    11579: {"location_id": 11579, "name": "Kodungaiyur, Chennai - TNPCB", "city": "Chennai", "state": "Tamil Nadu", "country": "India", "latitude": 13.127800, "longitude": 80.264200, "provider": "TNPCB", "data_source": "OpenAQ"},
    2586: {"location_id": 2586, "name": "Manali, Chennai - CPCB", "city": "Chennai", "state": "Tamil Nadu", "country": "India", "latitude": 13.164544, "longitude": 80.262850, "provider": "CPCB", "data_source": "OpenAQ"},
    10780: {"location_id": 10780, "name": "Manali Village, Chennai - TNPCB", "city": "Chennai", "state": "Tamil Nadu", "country": "India", "latitude": 13.166200, "longitude": 80.258400, "provider": "TNPCB", "data_source": "OpenAQ"},
    12046: {"location_id": 12046, "name": "Perungudi, Chennai - TNPCB", "city": "Chennai", "state": "Tamil Nadu", "country": "India", "latitude": 12.953300, "longitude": 80.235700, "provider": "TNPCB", "data_source": "OpenAQ"},
    6983: {"location_id": 6983, "name": "Hombegowda Nagar, Bengaluru - KSPCB", "city": "Bengaluru", "state": "Karnataka", "country": "India", "latitude": 12.938539, "longitude": 77.590100, "provider": "KSPCB", "data_source": "OpenAQ"},
    6973: {"location_id": 6973, "name": "Jayanagar 5th Block, Bengaluru - KSPCB", "city": "Bengaluru", "state": "Karnataka", "country": "India", "latitude": 12.920984, "longitude": 77.584908, "provider": "KSPCB", "data_source": "OpenAQ"},
    6974: {"location_id": 6974, "name": "Bapuji Nagar, Bengaluru - KSPCB", "city": "Bengaluru", "state": "Karnataka", "country": "India", "latitude": 12.951913, "longitude": 77.539784, "provider": "KSPCB", "data_source": "OpenAQ"},
    5548: {"location_id": 5548, "name": "BTM Layout, Bengaluru - CPCB", "city": "Bengaluru", "state": "Karnataka", "country": "India", "latitude": 12.9135218, "longitude": 77.5950804, "provider": "CPCB", "data_source": "OpenAQ"},
    6984: {"location_id": 6984, "name": "Hebbal, Bengaluru - KSPCB", "city": "Bengaluru", "state": "Karnataka", "country": "India", "latitude": 13.029152, "longitude": 77.585901, "provider": "KSPCB", "data_source": "OpenAQ"},
}

def get_station(location_id):
    return STATIONS.get(int(location_id))

def get_all_stations():
    return list(STATIONS.values())

def get_station_summary(location_id):
    station = get_station(location_id)
    return dict(station) if station else None

def get_stations_by_city():
    grouped = {}
    for station in STATIONS.values():
        grouped.setdefault(station["city"], []).append(dict(station))
    for city in grouped:
        grouped[city].sort(key=lambda item: item["name"])
    return grouped
