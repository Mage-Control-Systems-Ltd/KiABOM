from unittest.mock import patch

import pytest

from src.kiabom import MouserAPI


def part(mpn, order_code, quantity, price):
    return {
        "ManufacturerPartNumber": mpn,
        "MouserPartNumber": order_code,
        "PriceBreaks": [{"Quantity": quantity, "Price": f"${price:.2f}", "Currency": "USD"}],
    }


@pytest.mark.parametrize(
    ("requested", "results", "expected"),
    [
        ("EXACT", [part("OTHER", "cheap-other", 1, 1), part("EXACT", "exact", 1, 5)], "exact"),
        ("EXACT", [part("EXACT", "more", 1, 6), part("EXACT", "less", 10, 0.4)], "less"),
        ("MISSING", [part("A", "more", 1, 5), part("B", "less", 1, 2)], "less"),
    ],
)
def test_selects_part_from_mocked_mouser_response(requested, results, expected):
    supplier = MouserAPI({}, -1)
    response = {"SearchResults": {"NumberOfResult": len(results), "Parts": results}}
    with patch.object(supplier, "cache_query", return_value=None), patch(
        "src.kiabom.api.MouserPartSearchRequest"
    ) as request:
        request.return_value.get_response.return_value = response
        selected = supplier.get_part(requested, [])

    assert selected.order_code == expected
    request.return_value.part_search.assert_called_once_with(requested, option="None")
