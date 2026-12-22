"""Thứ tự lấy hàng cho kho Lazada theo mức ưu tiên và giờ đặt."""

LABELS = ["Hỏa tốc", "Nhanh", "Tiêu chuẩn"]


def priority_rank(label):
    """Hạng của mức ưu tiên (0 = Hỏa tốc, 1 = Nhanh, 2 = Tiêu chuẩn), không phân biệt hoa thường và khoảng trắng; sai thì -1."""
    if not isinstance(label, str):
        return -1

    normalized_label = label.strip().lower()
    for rank, standard_label in enumerate(LABELS):
        if normalized_label == standard_label.lower():
            return rank
    return -1


def time_to_minutes(text):
    """Đổi "HH:MM" (00:00 đến 23:59) ra số phút từ 0 giờ; sai dạng thì -1."""
    if not isinstance(text, str) or len(text) != 5 or text[2] != ":":
        return -1

    hour_str = text[:2]
    minute_str = text[3:]

    if not (hour_str.isdigit() and minute_str.isdigit()):
        return -1

    hour = int(hour_str)
    minute = int(minute_str)

    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return hour * 60 + minute
    return -1


def insertion_sort_orders(valid_orders):
    """Sắp xếp danh sách đơn hợp lệ bằng Insertion Sort."""
    for i in range(1, len(valid_orders)):
        current = valid_orders[i]
        j = i - 1
        while j >= 0 and valid_orders[j] > current:
            valid_orders[j + 1] = valid_orders[j]
            j -= 1
        valid_orders[j + 1] = current


def dispatch_order(orders):
    """Các dòng thứ tự lấy hàng: đơn hợp lệ đã xếp, rồi các dòng "Bỏ qua ..." theo thứ tự nhận."""
    if not orders:
        return ["Không có đơn"]

    valid_orders = []
    skipped_lines = []

    for order_id, label, time_text in orders:
        rank = priority_rank(label)
        if rank == -1:
            skipped_lines.append(
                f"Bỏ qua {order_id}: mức ưu tiên '{label}' không hợp lệ"
            )
            continue

        minutes = time_to_minutes(time_text)
        if minutes == -1:
            skipped_lines.append(
                f"Bỏ qua {order_id}: giờ '{time_text}' không hợp lệ"
            )
            continue

        valid_orders.append((rank, minutes, order_id, time_text))

    insertion_sort_orders(valid_orders)

    result = [
        f"{order_id} | {LABELS[rank]} | {time_text}"
        for rank, _, order_id, time_text in valid_orders
    ]
    result.extend(skipped_lines)
    return result

if __name__ == "__main__":
    orders = [("LZ1001", "Tiêu chuẩn", "08:05"), ("LZ1002", "Nhanh", "08:20"),
              ("LZ1003", " hỏa tốc ", "08:40"), ("LZ1004", "Nhanh", "07:55"),
              ("LZ1005", "Siêu tốc", "08:00"), ("LZ1006", "Hỏa tốc", "08:40"),
              ("LZ1007", "Nhanh", "25:10"), ("LZ0999", "Hỏa tốc", "08:40")]
    for line in dispatch_order(orders):
        print(line)
    print(dispatch_order([]))