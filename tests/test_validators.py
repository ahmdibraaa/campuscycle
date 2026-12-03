import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from datetime import date, timedelta
from utils.validators import validate_dates, validate_image, validate_listing

OK = {"title": "Buku", "category_id": 1, "description": "x", "listing_type": "SALE", "sale_price": 1000}


def test_valid_listing():
    assert validate_listing(OK) == []


def test_missing_fields():
    assert len(validate_listing({**OK, "title": " ", "description": "", "category_id": None})) == 3


def test_price_rules():
    assert validate_listing({**OK, "sale_price": -5})
    assert validate_listing({**OK, "listing_type": "BOTH", "rent_price": 0})
    assert validate_listing({**OK, "listing_type": "LEND", "sale_price": None}) == []


def test_invalid_type():
    assert validate_listing({**OK, "listing_type": "GIFT"})


def test_image():
    assert validate_image("a.png", 1000) is None
    assert validate_image("a.exe", 1000)
    assert validate_image("a.jpg", 5 * 1024 * 1024)


def test_dates():
    t = date.today()
    assert validate_dates(t, t + timedelta(days=3)) is None
    assert validate_dates(t + timedelta(days=3), t)
    assert validate_dates(t - timedelta(days=1), t)
