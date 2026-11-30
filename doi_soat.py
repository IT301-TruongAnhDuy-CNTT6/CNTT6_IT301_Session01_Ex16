def normalize_code(code):
    return code.strip().upper()

def same_orders_v1(ours, carrier):
    if len(ours) != len(carrier):
        return False
    if not ours:
        return True

    normalized_carrier = [normalize_code(code) for code in carrier]
    used_flags = [False] * len(normalized_carrier)

    for raw_code in ours:
        target_code = normalize_code(raw_code)
        found = False
        for idx in range(len(normalized_carrier)):
            if not used_flags[idx] and normalized_carrier[idx] == target_code:
                used_flags[idx] = True
                found = True
                break
        if not found:
            return False

    return True

def same_orders_v2(ours, carrier):
    if len(ours) != len(carrier):
        return False
    if not ours:
        return True

    sorted_ours = sorted(normalize_code(code) for code in ours)
    sorted_carrier = sorted(normalize_code(code) for code in carrier)

    for idx in range(len(sorted_ours)):
        if sorted_ours[idx] != sorted_carrier[idx]:
            return False

    return True

def reconcile_message(ours, carrier):
    ours_count = len(ours)
    carrier_count = len(carrier)

    if ours_count == 0 and carrier_count == 0:
        return "Chưa có đơn để đối soát."
    if ours_count != carrier_count:
        return f"Lệch: số đơn khác nhau ({ours_count} và {carrier_count})."
    if same_orders_v2(ours, carrier):
        return f"Khớp {ours_count} đơn."
    return "Lệch: có mã đơn không khớp."

if __name__ == "__main__":
    ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
    carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]
    print("Ngày 11/11:", same_orders_v1(ours, carrier), same_orders_v2(ours, carrier), "|", reconcile_message(ours, carrier))
    print("Thiếu một đơn:", reconcile_message(ours, carrier[:4]))
    twice = ["DH9001", "DH9001", "DH9002"]
    print("Trùng số lần khác nhau:", same_orders_v1(twice, ["DH9001", "DH9002", "DH9002"]), same_orders_v2(twice, ["DH9001", "DH9002", "DH9002"]))
    print("Sai một mã:", reconcile_message(ours, ["DH9003", "DH9001", "DH9005", "DH9002", "DH9006"]))
    print("Hai bên chưa có đơn:", reconcile_message([], []))
    print("List của đơn vị vận chuyển giữ nguyên:", carrier)
