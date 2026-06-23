# models/receipt.py

from dataclasses import dataclass


@dataclass
class Receipt:
    stt: str
    ma_bien_lai: str
    ma_tra_cuu: str
    link_tra_cuu: str = ""