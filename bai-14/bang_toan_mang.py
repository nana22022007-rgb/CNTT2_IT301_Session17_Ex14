"""Bảng giờ khởi hành toàn mạng FUTA: gộp lịch của nhiều bến, hai giải pháp."""


def merge(left, right):
    """Có sẵn. Trộn hai list (giờ, mã bến) đã xếp theo giờ; cùng giờ thì phần tử của left trước; trả list mới."""
    result = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if left[i][0] <= right[j][0]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def merge_schedules_v1(schedules):
    """Gộp tuần tự từng lịch bến từ trái sang phải bằng merge.

    Ý tưởng: khởi tạo result = [], lần lượt gộp từng lịch trong schedules vào result.
    Độ phức tạp với k bến, mỗi bến m chuyến: thời gian O(k^2 * m), bộ nhớ phụ O(k * m).
    """
    if not schedules:
        return []
    if len(schedules) == 1:
        return schedules[0][:]
    result = []
    for schedule in schedules:
        result = merge(result, schedule)
    return result


def merge_schedules_v2(schedules):
    """Gộp lịch các bến theo chiến lược chia để trị (chia đôi đệ quy rồi trộn hai nửa).

    Ý tưởng: chia schedules thành hai nửa trái/phải, đệ quy gộp từng nửa rồi gọi merge(left, right)
    để mọi bến bên trái luôn đứng trước mọi bến bên phải khi cùng giờ.
    Độ phức tạp với k bến, mỗi bến m chuyến: thời gian O(k * m * log k), bộ nhớ phụ O(k * m).
    """
    if not schedules:
        return []
    if len(schedules) == 1:
        return schedules[0][:]
    mid = len(schedules) // 2
    left_merged = merge_schedules_v2(schedules[:mid])
    right_merged = merge_schedules_v2(schedules[mid:])
    return merge(left_merged, right_merged)


def network_board(schedules):
    """Dòng tóm tắt bảng toàn mạng, dùng giải pháp chia để trị merge_schedules_v2.

    Ý tưởng: kiểm tra danh sách bến rỗng, gộp lịch bằng merge_schedules_v2, rồi lấy chuyến sớm nhất
    và muộn nhất ở hai đầu danh sách đã sắp xếp.
    Độ phức tạp với k bến, mỗi bến m chuyến: thời gian O(k * m * log k), bộ nhớ phụ O(k * m).
    """
    if not schedules:
        return "Không có bến"
    merged = merge_schedules_v2(schedules)
    if not merged:
        return "Không có chuyến"
    earliest_time, earliest_station = merged[0]
    latest_time, latest_station = merged[-1]
    return (
        f"Bảng toàn mạng: {len(merged)} chuyến, "
        f"sớm nhất {earliest_time} ({earliest_station}), "
        f"muộn nhất {latest_time} ({latest_station})"
    )


if __name__ == "__main__":
    schedules = [[("05:30", "MĐ"), ("09:15", "MĐ"), ("22:00", "MĐ")],
                 [("05:30", "MT"), ("13:00", "MT")],
                 [("07:00", "AS"), ("22:00", "AS"), ("23:30", "AS")]]
    v1, v2 = merge_schedules_v1(schedules), merge_schedules_v2(schedules)
    print(v1 == v2, "|", ", ".join(t + " " + s for t, s in v2))
    print(network_board(schedules))
    print(network_board([]), "|", network_board([[], []]))
