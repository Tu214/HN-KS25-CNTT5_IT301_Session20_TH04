"""Tính cước taxi Vinasun theo bậc quãng đường."""
from bisect import bisect_left
import re

# Ngưỡng tính theo đơn vị 0,1 km: 1 km, 10 km và 30 km.
LIMITS = [10, 100, 300]
RATES = {
    "4": [12000, 15800, 13600, 11000],
    "7": [13000, 17600, 15000, 12400],
}
NAMES = {"4": "xe 4 chỗ", "7": "xe 7 chỗ"}

ERROR_KM = "Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân"
ERROR_CAR = "Loại xe phải là 4 hoặc 7"


def money(value):
    """Có sẵn. 188200 -> "188.200đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def show_km(tenths):
    """Có sẵn. 125 -> "12.5 km"."""
    return "%d.%d km" % (tenths // 10, tenths % 10)


def check_car(text):
    """Kiểm tra và trả về mã loại xe đã bỏ khoảng trắng."""
    car = str(text).strip()
    if car not in RATES:
        raise ValueError(ERROR_CAR)
    return car


def parse_km(text):
    """Đổi chuỗi km hợp lệ thành số nguyên theo đơn vị 0,1 km."""
    value = str(text).strip()
    # Chấp nhận số nguyên hoặc đúng một chữ số sau dấu chấm.
    if re.fullmatch(r"[0-9]+(?:\.[0-9])?", value) is None:
        raise ValueError(ERROR_KM)
    if "." in value:
        whole, decimal = value.split(".")
        tenths = int(whole) * 10 + int(decimal)
    else:
        tenths = int(value) * 10
    if not 1 <= tenths <= 9999:
        raise ValueError(ERROR_KM)
    return tenths


def tier_of(tenths):
    """Trả về chỉ số bậc từ 0 đến 3; ngưỡng thuộc bậc dưới."""
    return bisect_left(LIMITS, tenths)


def fare(car, tenths):
    """Tính cước lũy tiến, mỗi bậc chỉ tính phần quãng đường thuộc bậc đó."""
    rates = RATES[check_car(car)]
    total = 0
    lower = 0
    upper_limits = LIMITS + [tenths]
    for index, rate in enumerate(rates):
        upper = min(tenths, upper_limits[index])
        if upper > lower:
            total += (upper - lower) * rate // 10
        lower = upper
        if lower >= tenths:
            break
    return total


def many_trips(car, text):
    """Phân tích danh sách chuyến; nếu có lỗi thì báo chuyến sai đầu tiên."""
    selected_car = check_car(car)
    entries = [item.strip() for item in str(text).split(";") if item.strip()]
    if not entries:
        raise ValueError("Chưa nhập chuyến nào")

    results = []
    for trip_number, entry in enumerate(entries, start=1):
        try:
            distance = parse_km(entry)
        except ValueError as error:
            raise ValueError("Chuyến thứ %d: %s" % (trip_number, error)) from None
        results.append((distance, tier_of(distance), fare(selected_car, distance)))
    return results
