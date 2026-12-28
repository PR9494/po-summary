from decimal import Decimal
from pathlib import Path

import pytest

from summary import summarize


def test_sample_totals():
    path = Path(__file__).with_name("purchase_orders.csv")
    assert summarize(path) == [
        ("Acme Supply", "USD", Decimal("3170.00")),
        ("Beacon Goods", "USD", Decimal("2391.00")),
        ("Cedar Trading", "USD", Decimal("1160.00")),
        ("Delta Wholesale", "USD", Decimal("537.50")),
    ]


def test_currencies_kept_separate(tmp_path):
    path = tmp_path / "orders.csv"
    path.write_text("po_number,vendor,item,quantity,unit_price,currency\n"
                    "1,A,x,3,0.10,USD\n2,A,y,2,1.25,EUR\n3,A,z,2,0.10,USD\n",
                    encoding="utf-8")
    assert summarize(path) == [("A", "EUR", Decimal("2.50")),
                               ("A", "USD", Decimal("0.50"))]


def test_missing_columns(tmp_path):
    path = tmp_path / "orders.csv"
    path.write_text("vendor,quantity\nA,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Missing columns"):
        summarize(path)


@pytest.mark.parametrize("quantity", ["bad", "NaN", "Infinity", ""])
def test_invalid_quantity(tmp_path, quantity):
    path = tmp_path / "orders.csv"
    path.write_text("po_number,vendor,item,quantity,unit_price,currency\n"
                    f"1,A,x,{quantity},2,USD\n", encoding="utf-8")
    with pytest.raises(ValueError, match="CSV line 2"):
        summarize(path)
