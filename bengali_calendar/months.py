MONTHS = (
    "Boishakh",
    "Joishtho",
    "Asharh",
    "Shraban",
    "Bhadro",
    "Ashwin",
    "Kartik",
    "Agrahayan",
    "Poush",
    "Magh",
    "Falgun",
    "Chaitra",
)

MONTHS_BENGALI = (
    "বৈশাখ",
    "জ্যৈষ্ঠ",
    "আষাঢ়",
    "শ্রাবণ",
    "ভাদ্র",
    "আশ্বিন",
    "কার্তিক",
    "অগ্রহায়ণ",
    "পৌষ",
    "মাঘ",
    "ফাল্গুন",
    "চৈত্র",
)


def month_from_longitude(longitude: float) -> int:
    """Return the zero-based Bengali month index for a solar longitude."""
    if not 0.0 <= longitude < 360.0:
        raise ValueError("Longitude must be in [0, 360).")

    return int(longitude // 30)

