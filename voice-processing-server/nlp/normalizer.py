"""Vietnamese text normalization module."""
import re
import unicodedata


def normalize(text: str) -> str:
    """
    Chuan hoa van ban tieng Viet ve chuan NFC, chu thuong, 
    chuyen doi cac dang phan so va sua loi nghe nham dong am pho bien cua Google STT.
    """
    if not text:
        return ""
    text = unicodedata.normalize("NFC", text).lower().strip()

    # 1. Sua loi nghe nham "kinh" thanh "canh", "kin", "kinh", "ken"
    text = re.sub(r"\b(cánh|kín|kình|kén)\b", "kính", text)

    # 2. Sua loi nghe nham phan so 2/3 (hai ba, hai phan ba -> hang ba, hang 3, hang hai ba...)
    text = re.sub(r"\b(hạng\s*3|hạng\s*ba|hàng\s*3|hàng\s*ba|hại\s*ba|hai\s*ba|2\s*3)\b", " hai phần ba ", text)
    text = re.sub(r"\b(2\s*phần\s*3|hai\s*phần\s*ba|2/3)\b", " hai phần ba ", text)

    # 3. Sua loi nghe nham phan so 1/3
    text = re.sub(r"\b(1\s*3|một\s*ba|mốt\s*ba|1\s*phần\s*3|một\s*phần\s*ba|1/3)\b", " một phần ba ", text)

    # 4. Sua phan so 1/2
    text = re.sub(r"\b(1\s*2|một\s*hai|mốt\s*hai|1\s*phần\s*2|một\s*phần\s*hai|1/2|rưỡi)\b", " một nửa ", text)
    text = re.sub(r"(?<!một\s)\bnửa\b", "một nửa", text)

    # 5. Xoa ky tu dac biet, giu lai chu va so
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return " ".join(text.split())
