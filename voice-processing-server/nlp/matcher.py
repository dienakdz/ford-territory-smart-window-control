"""Robust Semantic & Strict Direction Matching Engine."""
import re
import difflib

from config import SIMILARITY_THRESHOLD
from .normalizer import normalize
from .profiles import COMMAND_PROFILES

# Cac tu khoa ngat / huy
IGNORE_KEYWORDS = ["dừng", "ngừng", "ngưng", "stop", "thôi", "đứng lại"]

# Danh sach tu chi huong NANG (UP) va HA (DOWN)
UP_WORDS = ["nâng", "lên", "đóng", "kéo lên", "cho lên", "auto up"]
DOWN_WORDS = ["hạ", "xuống", "mở", "kéo xuống", "cho xuống", "auto down"]

FRACTION_2_3 = ["hai phần ba", "2/3"]
FRACTION_1_3 = ["một phần ba", "1/3", "hé"]
FRACTION_HALF = ["một nửa", "1/2"]


def contains_word_or_phrase(text: str, phrase: str) -> bool:
    """Kiem tra phrase co xuat hien duoi dang TU/CUM TU NGUYEN VEN khong (tranh loi substring 'hạ' trong 'hạng')."""
    pattern = r"\b" + re.escape(phrase) + r"\b"
    return bool(re.search(pattern, text, re.IGNORECASE))


def compute_similarity_command(spoken_text: str):
    """
    Thuat toan Nhan dien Y dinh (Intent Recognition) 2 lop:
    1. Bo qua hoan toan neu cau noi co chua tu khoa dung/ngung.
    2. Khoa chat Huong chuyen dong (UP hoac DOWN) theo tu nguyen ven.
       TUYET DOI khong bao gio nham tu NANG sang HA do loi substring!
    3. Bieu thuc Ty le hanh trinh: 2/3, 1/3, 1/2, hay AUTO het hanh trinh.
    4. Fallback sang Fuzzy SequenceMatcher neu can thiet.
    """
    norm = normalize(spoken_text)
    if not norm:
        return "UNKNOWN", 0.0, "Rỗng"

    # [BƯỚC 1]: Bỏ qua ngay nếu có từ khóa dừng
    for kw in IGNORE_KEYWORDS:
        if contains_word_or_phrase(norm, kw):
            return "UNKNOWN", 0.0, f"Bỏ qua lệnh dừng ('{kw}')"

    # [BƯỚC 2]: Xác định hướng chuyển động bằng Word Boundary (Chống lỗi substring 'hạ' trong 'hạng')
    is_up = any(contains_word_or_phrase(norm, w) for w in UP_WORDS)
    is_down = any(contains_word_or_phrase(norm, w) for w in DOWN_WORDS)

    # Neu ca 2 cung xuat hien, xac dinh tu nao xuat hien truoc de uu tien
    if is_up and is_down:
        up_idx = min(norm.find(w) for w in UP_WORDS if contains_word_or_phrase(norm, w))
        down_idx = min(norm.find(w) for w in DOWN_WORDS if contains_word_or_phrase(norm, w))
        if up_idx < down_idx:
            is_down = False
        else:
            is_up = False

    # [BƯỚC 3]: Xác định tỷ lệ hành trình (Fraction / Step)
    has_2_3 = any(contains_word_or_phrase(norm, w) for w in FRACTION_2_3)
    has_1_3 = any(contains_word_or_phrase(norm, w) for w in FRACTION_1_3)
    has_half = any(contains_word_or_phrase(norm, w) for w in FRACTION_HALF)

    # KHOA CHAT HUONG NANG (UP) - Tuyet doi khong the nham sang DOWN!
    if is_up and not is_down:
        if has_2_3:
            return "UP_TWO_THIRDS", 1.0, "Khớp lệnh NÂNG 2/3 KÍNH"
        if has_1_3:
            return "UP_THIRD", 1.0, "Khớp lệnh NÂNG 1/3 KÍNH"
        if has_half:
            return "UP_HALF", 1.0, "Khớp lệnh NÂNG 1/2 KÍNH"
        return "AUTO_UP", 1.0, "Khớp lệnh NÂNG HẾT KÍNH"

    # KHOA CHAT HUONG HA (DOWN) - Tuyet doi khong the nham sang UP!
    if is_down and not is_up:
        if has_2_3:
            return "DOWN_TWO_THIRDS", 1.0, "Khớp lệnh HẠ 2/3 KÍNH"
        if has_1_3:
            return "DOWN_THIRD", 1.0, "Khớp lệnh HẠ 1/3 KÍNH"
        if has_half:
            return "DOWN_HALF", 1.0, "Khớp lệnh HẠ 1/2 KÍNH"
        return "AUTO_DOWN", 1.0, "Khớp lệnh HẠ HẾT KÍNH"

    # [BƯỚC 4]: Fallback an toan neu cau noi khong chua tu khoa huong ro rang
    words = norm.split()
    ngrams = set([norm])
    for n in (1, 2, 3):
        for i in range(len(words) - n + 1):
            ngrams.add(" ".join(words[i:i+n]))

    best_cmd = "UNKNOWN"
    best_score = 0.0
    best_match_info = ""

    for cmd, patterns in COMMAND_PROFILES.items():
        for pat in patterns:
            # Bo qua cac tu don 1 chu gay nham lan trong fuzzy
            if len(pat.split()) == 1 and pat not in ["hé", "auto up", "auto down"]:
                continue

            for ng in ngrams:
                ratio = difflib.SequenceMatcher(None, ng, pat).ratio()
                if ratio > best_score:
                    best_score = ratio
                    best_cmd = cmd
                    best_match_info = f"'{ng}' ~ '{pat}'"

    if best_score >= SIMILARITY_THRESHOLD:
        return best_cmd, best_score, best_match_info
    else:
        return "UNKNOWN", best_score, best_match_info
