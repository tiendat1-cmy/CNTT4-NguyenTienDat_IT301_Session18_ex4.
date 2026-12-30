"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    cleaned_seat = text.strip().upper()
    error_msg = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"

    if len(cleaned_seat) < 2:
        raise ValueError(error_msg)

    row_part = cleaned_seat[:-1]
    letter_part = cleaned_seat[-1]

    if letter_part not in "ABCDEF":
        raise ValueError(error_msg)
    if not (row_part.isascii() and row_part.isdigit()):
        raise ValueError(error_msg)

    row_number = int(row_part)
    if not (1 <= row_number <= 40):
        raise ValueError(error_msg)

    return row_number, letter_part


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    cleaned_name = name.strip().lower()
    for index, group_name in enumerate(GROUPS):
        if group_name.lower() == cleaned_name:
            return index
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    normalized_ticket = ticket.strip().upper()
    # Kiểm tra định dạng mã vé: VJ kèm 4 chữ số
    if not (
        len(normalized_ticket) == 6
        and normalized_ticket.startswith("VJ")
        and normalized_ticket[2:].isascii()
        and normalized_ticket[2:].isdigit()
    ):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")

    # Kiểm tra trùng mã vé
    for passenger in passengers:
        if passenger[0].upper() == normalized_ticket:
            raise ValueError(f"Hành khách đã check-in: {normalized_ticket}")

    # Chuẩn hóa nhóm ưu tiên
    rank = group_rank(group)
    normalized_group = GROUPS[rank]

    # Chuẩn hóa và kiểm tra trùng ghế
    row_number, seat_letter = parse_seat(seat)
    normalized_seat = f"{row_number}{seat_letter}"
    for passenger in passengers:
        if passenger[2].upper() == normalized_seat:
            raise ValueError(f"Ghế {normalized_seat} đã có người")

    passengers.append([normalized_ticket, normalized_group, normalized_seat])
    return normalized_ticket


def _boarding_key(passenger):
    """Tạo khóa so sánh 3 tiêu chí: (hạng nhóm tăng dần, -hàng ghế để hàng lớn trước, chữ ghế tăng dần)."""
    rank = group_rank(passenger[1])
    row_number, seat_letter = parse_seat(passenger[2])
    return rank, -row_number, seat_letter


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    ordered = [passenger[:] for passenger in passengers]

    # Sắp xếp chèn (Insertion sort) trên bản chép
    for i in range(1, len(ordered)):
        current_passenger = ordered[i]
        current_key = _boarding_key(current_passenger)
        j = i - 1
        while j >= 0 and _boarding_key(ordered[j]) > current_key:
            ordered[j + 1] = ordered[j]
            j -= 1
        ordered[j + 1] = current_passenger

    return ordered


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    waiting_count = len(passengers)
    k_str = str(k_text).strip()
    try:
        k_value = int(k_str)
    except ValueError:
        raise ValueError(f"Số khách phải từ 1 đến {waiting_count}")

    if not (1 <= k_value <= waiting_count):
        raise ValueError(f"Số khách phải từ 1 đến {waiting_count}")

    ordered = boarding_order(passengers)
    invited_tickets = [passenger[0] for passenger in ordered[:k_value]]
    invited_set = set(invited_tickets)

    # Xóa những hành khách đã mời khỏi danh sách chờ gốc
    passengers[:] = [passenger for passenger in passengers if passenger[0] not in invited_set]
    return invited_tickets
