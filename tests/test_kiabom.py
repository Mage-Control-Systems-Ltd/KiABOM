from src.kiabom import *
from unittest.mock import mock_open, patch
import pytest
import os
import openpyxl
import requests
from pathlib import Path
import pickle

DISABLE_API = os.getenv("DISABLE_API", None)
DIR_PATH = Path(__file__).resolve().parent
CACHE_TEST_DIR = DIR_PATH / "test_api_cache"

# NOTE: If the tests are run locally then they should be run with the API keys.
# This also saves the results from the API calls to the CACHE_TEST_DIR so that
# the latest results are used in the CI/CD pipeline for testing.

config = {}
if not DISABLE_API:
    config = read_config()

def test_print_title_screen():
    print_title_screen()  # not really sure how to test this but it's good for coverage
    assert True

def test_open_output_file():
    output_file = "test.txt"

    m = mock_open()

    with patch("builtins.open", m):  # Patch open during this context
        f = open_output_file(output_file)

    # Assert open was used with 'w', encoding="utf-8-sig", newline=""
    test_path = os.path.normpath(output_file)
    m.assert_called_once_with(test_path, "w", encoding="utf-8-sig", newline="")

    # Check that the returned object is the mocked file handle
    assert f == m()

    # Check if it fails properly
    with pytest.raises(SystemExit) as exc_info:
        open_output_file("")

    assert exc_info.value.code == 1

    f.close()


def test_check_args():
    class Args:
        preset = "default"
        columns_preset = ""
        group_preset = ""
        list_suppliers = False
        list_supported_columns = False
        list_presets = False
        list_column_presets = False
        list_group_presets = False
        preferred_supplier = "Mouser"
        alternative_supplier = "DigiKey"
        board_quantity = "1"
        currency = "GBP"
        input_xml = "test.xml"
        output_format = "csv"
        cache_ttl = str(60*60*24)

    args = Args()

    # Check if it exits properly
    args.preset = "test"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()  # reset args to defaults to test next condition

    args.columns_preset = "test"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()  # reset args to defaults to test next condition

    args.group_preset = "test"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()  # reset args to defaults to test next condition

    args.list_suppliers = True
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 0
    args = Args()  # reset args to defaults to test next condition

    args.list_supported_columns = True
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 0
    args = Args()

    args.list_presets = True
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 0
    args = Args()

    args.list_column_presets = True
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 0
    args = Args()

    args.list_group_presets = True
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 0
    args = Args()

    args.preferred_supplier = "Test"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.alternative_supplier = "Test"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.board_quantity = "0"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.board_quantity = "1.5"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.board_quantity = "test"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.board_quantity = "test"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.currency = ""
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.input_xml = ""
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.output_format = ""
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

    args.cache_ttl = "1.5"
    with pytest.raises(SystemExit) as exc_info:
        check_args(args)
    assert exc_info.value.code == 1
    args = Args()

def test_set_format_from_output_file_extension():
    assert set_format_from_output_file_extension("test.csv") == "csv"
    assert set_format_from_output_file_extension("test.html") == "html"
    assert set_format_from_output_file_extension("test.txt") == "txt"
    assert set_format_from_output_file_extension("test.CSV") == "csv"
    assert set_format_from_output_file_extension("test.XLSX") == "xlsx"

    with pytest.raises(SystemExit) as exc_info:
        set_format_from_output_file_extension("test.test")
    assert exc_info.value.code == 1


def test_has_internet():
    assert has_internet() == True
    assert has_internet("", timeout=1) == False


def test_get_columns():
    columns = ""
    preset = "default"

    columns_ret = get_columns(columns, preset, column_preset_dict)
    assert columns_ret == column_preset_dict["default"]

    preset = "test"
    columns_ret = get_columns(columns, preset, column_preset_dict)
    assert columns_ret == [""]

    preset = "Minimal"
    columns_ret = get_columns(columns, preset, column_preset_dict)
    assert columns_ret == column_preset_dict["minimal"]

    preset = "no-apI"
    columns_ret = get_columns(columns, preset, column_preset_dict)
    assert columns_ret == column_preset_dict["no-api"]

    preset = "MAGE"
    columns_ret = get_columns(columns, preset, column_preset_dict)
    assert columns_ret == column_preset_dict["mage"]

    columns = "a,b,c"
    columns_ret = get_columns(columns, preset, column_preset_dict)
    assert columns_ret == ["a", "b", "c"]


def test_class_kicadnetlist():
    test_project_path = DIR_PATH / "test-projects" / "test-project2" / "test-project2.xml"

    with pytest.raises(SystemExit) as exc_info:
        net_obj = KiCadNetlist(
            "\\random\\path\\that\\will\\fail.xml", excludeBoard=True, excludeBOM=True, DNP=False
        )
    assert exc_info.value.code == 1

    net_obj = KiCadNetlist(test_project_path, excludeBoard=True, excludeBOM=True, DNP=False)
    expected_refdes_groups = [['BT1'], ['BT2'], ['D1'], ['D2'], ['R1'], ['R2']]

    assert expected_refdes_groups == net_obj.refdes_groups

    net_obj = KiCadNetlist(test_project_path, excludeBoard=False, excludeBOM=True, DNP=True)
    expected_refdes_groups = [["BT1"], ["D1"], ["H2"], ["R1"]]

    assert expected_refdes_groups == net_obj.refdes_groups

    net_obj = KiCadNetlist(test_project_path, excludeBoard=True, excludeBOM=False, DNP=True)
    expected_refdes_groups = [["BT1"], ["D1"], ["H1"], ["R1"]]

    assert expected_refdes_groups == net_obj.refdes_groups

    net_obj = KiCadNetlist(test_project_path, excludeBoard=False, excludeBOM=False, DNP=True)
    expected_refdes_groups = [["BT1"], ["D1"], ["H1", "H2", "H3"], ["R1"]]

    assert expected_refdes_groups == net_obj.refdes_groups

    ignore_mpns = ["Generic"]

    net_obj.remove_ignore_mpn_parts(ignore_mpns)

    assert net_obj.refdes_groups == [["BT1"], ["D1"], ["H1", "H2", "H3"]]

def test_class_supplierapi():
    supplier = SupplierAPI(1, time = 1)
    supplier.cache_path = CACHE_TEST_DIR

    test_mpn = "TEST//MPN"

    test_mpn = supplier.cache_mpn_normalise(test_mpn)

    assert "TEST--MPN" == test_mpn

    supplier.cache_part(test_mpn, PartsInfo(mpn=test_mpn))

    filename = test_mpn + "___" + str(1) + ".pickle"
    filepath = CACHE_TEST_DIR / filename
    assert filepath.is_file() == True

    data = supplier.cache_query(test_mpn)

    assert data
    assert test_mpn == data.mpn
    
def test_get_cheapest_part():
    supplier = SupplierAPI(1, time = 1)
    supplier.cache_path = CACHE_TEST_DIR

    parts = [
        PartsInfo(mpn="MPN1", price_tiers={1: 10.0, 10: 9.0}),
        PartsInfo(mpn="MPN2", price_tiers={1: 11.0, 10: 7.5}),
        PartsInfo(mpn="MPN3", price_tiers={1: 12.0, 10: 11.0})
    ]

    # Test that returns the cheapest part based on extended price
    cheapest_part = supplier.get_cheapest_part("MPN", parts)
    assert cheapest_part.mpn == "MPN1"

    # Test that prefers the exact MPN match
    cheapest_part = supplier.get_cheapest_part("MPN2", parts)
    assert cheapest_part.mpn == "MPN2"

    parts.append(PartsInfo(mpn="MPN4", price_tiers={1: 15, 10: 0.1}))

    # Test that returns the cheapest part based on extended price even when a part has a very low price at a higher quantity
    cheapest_part = supplier.get_cheapest_part("MPN", parts)
    assert cheapest_part.mpn == "MPN4"

    parts.append(PartsInfo(mpn="MPN2", price_tiers={1: 15, 10: 0.5}))

    # Test that prefers the exact MPN match even when another part has a lower price at a higher quantity
    cheapest_part = supplier.get_cheapest_part("MPN2", parts)
    assert cheapest_part.mpn == "MPN2"
    assert cheapest_part.price_tiers[10] == 0.5

    # Test that a part without price tiers ranks last
    no_price_parts = [
        PartsInfo(mpn="NOPRICE", price_tiers={}),
        PartsInfo(mpn="MPN1", price_tiers={1: 10.0, 10: 9.0}),
    ]
    cheapest_part = supplier.get_cheapest_part("MPN", no_price_parts)
    assert cheapest_part.mpn == "MPN1"

def test_mouser_skips_non_json_response_and_continues(capsys):
    supplier = MouserAPI({}, -1)
    valid_part = {"MouserPartNumber": "123"}
    with patch("src.kiabom.api.MouserPartSearchRequest") as request:
        request.return_value.get_response.side_effect = [
            "<html>Service unavailable</html>",
            {"SearchResults": {"NumberOfResult": 1, "Parts": [valid_part]}},
        ]
        assert supplier.search("bad-part") == []
        assert supplier.search("good-part") == [valid_part]
    assert "bad-part" in capsys.readouterr().err


@pytest.mark.skipif(DISABLE_API is not None,reason="API keys required")
def test_class_mouserapi():
    config = read_config()
    mouser = MouserAPI(config, -1)
    part = mouser.search("HSMW-C170-U0000 ")
    part = mouser.parse(part)
    part = part[0] # just in case multiple are retrieved

    # Values here are taken from Mouser directly
    assert part.order_code == "630-HSMW-C170-U0000"
    assert part.manufacturer == "Broadcom / Avago"

@pytest.mark.skipif(DISABLE_API is not None,reason="API keys required")
def test_class_digikeyapi():
    config = read_config()
    digikey = DigiKeyAPI(config, -1)
    part = digikey.search("HSMW-C170-U0000 ")
    part = digikey.parse(part)
    part = part[0] # just in case multiple are retrieved

    # Values here are taken from DigiKey directly
    assert part.order_code == "516-3993-1-ND"
    assert part.manufacturer == "Broadcom Limited"

# This is only to test the conversion function within the class
def test_class_currencyconverter():
    currency_obj = CurrencyConverter("", False)

    # Values here were taken manually
    # May need updating in the future
    currency_obj.currency_rates["GBP"] = 0.74
    currency_obj.currency_rates["EUR"] = 0.86
    price = currency_obj.convert("GBP", 1.00, "EUR")

    assert round(price, 2) == 1.16

def test_currency_rates_unreachable(tmp_path):
    down = requests.exceptions.ConnectionError()
    rates_file = tmp_path / "usd_currency_rates.json"

    with patch("src.kiabom.CACHE_PATH", tmp_path):
        # No cached rates, so the fallback is requested and not cached
        with patch("src.kiabom.requests.get") as m:
            fallback = m.return_value
            fallback.json.return_value = {"rates": {"USD": 1, "GBP": 0.75}}
            m.side_effect = [down, fallback]
            currency_obj = CurrencyConverter("GBP")
        assert m.call_args.args[0] == CURRENCY_RATES_FALLBACK_URL
        assert currency_obj.convert("USD", 2.00, "GBP") == 1.5
        assert not rates_file.exists()

        # The fallback doesn't have the requested currency
        with patch("src.kiabom.requests.get") as m:
            m.side_effect = [down, fallback]
            with pytest.raises(requests.exceptions.ConnectionError):
                CurrencyConverter("TWD")

        # Expired cached rates are kept, without requesting the fallback
        rates_file.write_text('{"time_next_update_unix": 1, "rates": {"USD": 1, "GBP": 0.5}}')
        with patch("src.kiabom.requests.get", side_effect=down) as m:
            currency_obj = CurrencyConverter("GBP")
        assert m.call_count == 1
        assert currency_obj.convert("USD", 2.00, "GBP") == 1.0

def test_write_to_file():
    kicad_netlist_reader.comp.__eq__ = get_equ(["Value","Footprint","MPN","DNP","Rating"])

    test_project2_path = DIR_PATH / "test-projects" / "test-project2" / "test-project2.xml"
    net_obj = KiCadNetlist(test_project2_path, excludeBoard=True, excludeBOM=True, DNP=False)

    cache_file = CACHE_TEST_DIR / "test_write_to_file_mouser.pickle"
    if not DISABLE_API:
        preferred_parts = PartsSearch("Mouser", net_obj.grouped, ["Generic"], config, 0)
        with open(cache_file, 'wb') as f:
            pickle.dump(preferred_parts, f, protocol=pickle.HIGHEST_PROTOCOL)
    else:
        with open(cache_file, "rb") as f:
            preferred_parts = pickle.load(f)

    cache_file = CACHE_TEST_DIR / "test_write_to_file_digikey.pickle"
    if not DISABLE_API:
        alternative_parts = PartsSearch("DigiKey", net_obj.grouped, ["Generic"], config, 0)
        with open(cache_file, 'wb') as f:
            pickle.dump(alternative_parts, f, protocol=pickle.HIGHEST_PROTOCOL)
    else:
        with open(cache_file, "rb") as f:
            alternative_parts = pickle.load(f)

    file_data = BomData(preferred_parts, alternative_parts, net_obj.refdes_groups, 1, None)
    columns = get_columns("", "default", column_preset_dict) + ["Rating", "Test"]

    test_csv2_path = DIR_PATH / "test-project2.csv"
    f = open_output_file(str(test_csv2_path))
    write_to_file(f, "csv", True, True, True, 1, columns, net_obj, file_data)
    f.close()
    assert os.path.isfile(test_csv2_path) == True
    os.remove(test_csv2_path)

    test_html2_path = DIR_PATH / "test-project2.html"
    f = open_output_file(str(test_html2_path))
    write_to_file(f, "html", True, True, True, 1, columns, net_obj, file_data)
    f.close()
    assert os.path.isfile(test_html2_path) == True
    os.remove(test_html2_path)

    test_txt2_path = DIR_PATH / "test-project2.txt"
    f = open_output_file(str(test_txt2_path))
    write_to_file(f, "txt", True, True, True, 1, columns, net_obj, file_data)
    f.close()
    assert os.path.isfile(test_txt2_path) == True
    os.remove(test_txt2_path)

    test_xlsx2_path = DIR_PATH / "test-project2.xlsx"
    f = open_output_file(str(test_xlsx2_path))
    write_to_file(f, "xlsx", True, True, True, 1, columns, net_obj, file_data)
    f.close()
    assert os.path.isfile(test_xlsx2_path) == True
    os.remove(test_xlsx2_path)

# Very important test
def test_contents():
    kicad_netlist_reader.comp.__eq__ = get_equ(["Value","Footprint","MPN","DNP","Rating"])

    # Test the file content with test-project1 which is a bigger project
    test_project1_path = DIR_PATH / "test-projects" / "test-project1" / "test-project1.xml"
    net_obj = KiCadNetlist(test_project1_path, excludeBoard=True, excludeBOM=True, DNP=False)

    cache_file = CACHE_TEST_DIR / "test_contents_project1_mouser.pickle"
    if not DISABLE_API:
        preferred_parts = PartsSearch("Mouser", net_obj.grouped, ["Generic"], config, 0)
        with open(cache_file, 'wb') as f:
            pickle.dump(preferred_parts, f, protocol=pickle.HIGHEST_PROTOCOL)
    else:
        with open(cache_file, "rb") as f:
            preferred_parts = pickle.load(f)

    cache_file = CACHE_TEST_DIR / "test_contents_project1_digikey.pickle"
    if not DISABLE_API:
        alternative_parts = PartsSearch("DigiKey", net_obj.grouped, ["Generic"], config, 0)
        with open(cache_file, 'wb') as f:
            pickle.dump(alternative_parts, f, protocol=pickle.HIGHEST_PROTOCOL)
    else:
        with open(cache_file, "rb") as f:
            alternative_parts = pickle.load(f)

    file_data = BomData(preferred_parts, alternative_parts, net_obj.refdes_groups, 1, None)
    columns = get_columns("", "default", column_preset_dict) + ["Rating"]
    columns.remove("Product Page")
    columns.remove("Stock")
    columns.remove("Alt. Product Page")
    columns.remove("Alt. Stock")
    columns.remove("Unit/Reel Price")
    columns.remove("Total Price")

    # INFO: When viewing and saving the *-expected.csv, Excel reformats it
    # by removing quotes and shortening numerical strings therefore be
    # careful when opening that file and make sure no edits are made
    f = open_output_file("test-project1.csv")
    write_to_file(f, "csv", True, False, False, 2, columns, net_obj, file_data)
    f.close()
    actual_contents = open("test-project1.csv", encoding="utf8").read().replace('"', "")
    expected_contents = (
        open("tests/test-project1-expected.csv", encoding="utf8").read().replace('"', "")
    )
    assert actual_contents == expected_contents
    os.remove("test-project1.csv")

    f = open_output_file("test-project1.html")
    write_to_file(f, "html", True, False, False, 2, columns, net_obj, file_data)
    f.close()
    actual_contents = open("test-project1.html").read()
    expected_contents = open("tests/test-project1-expected.html").read()
    assert actual_contents == expected_contents
    os.remove("test-project1.html")

    f = open_output_file("test-project1.txt")
    write_to_file(f, "txt", True, False, False, 2, columns, net_obj, file_data)
    f.close()
    actual_contents = open("test-project1.txt").read()
    expected_contents = open("tests/test-project1-expected.txt").read()
    assert actual_contents == expected_contents
    os.remove("test-project1.txt")

    f = open_output_file("test-project1.xlsx")
    write_to_file(f, "xlsx", True, False, False, 2, columns, net_obj, file_data)
    f.close()
    actual_ws = openpyxl.load_workbook("test-project1.xlsx").active
    actual_ws_lst = []
    for row in actual_ws.values:
        for v in row:
            actual_ws_lst.append(v)
    expected_ws = openpyxl.load_workbook("tests/test-project1-expected.xlsx").active
    expected_ws_lst = []
    for row in expected_ws.values:
        for v in row:
            expected_ws_lst.append(v)
    assert actual_ws_lst == expected_ws_lst
    os.remove("test-project1.xlsx")

# Very important test
def test_contents_nodnp():
    # Test project 3 contains no DNP components which is important to test
    test_project3_path = DIR_PATH / "test-projects" / "test-project3" / "test-project3.xml"
    net_obj = KiCadNetlist(test_project3_path, excludeBoard=True, excludeBOM=True, DNP=False)

    cache_file = CACHE_TEST_DIR / "test_contents_project3_mouser.pickle"
    if not DISABLE_API:
        preferred_parts = PartsSearch("Mouser", net_obj.grouped, ["", "Generic"], config, 0)
        with open(cache_file, 'wb') as f:
            pickle.dump(preferred_parts, f, protocol=pickle.HIGHEST_PROTOCOL)
    else:
        with open(cache_file, "rb") as f:
            preferred_parts = pickle.load(f)

    cache_file = CACHE_TEST_DIR / "test_contents_project3_digikey.pickle"
    if not DISABLE_API:
        alternative_parts = PartsSearch("DigiKey", net_obj.grouped, ["", "Generic"], config, 0)
        with open(cache_file, 'wb') as f:
            pickle.dump(alternative_parts, f, protocol=pickle.HIGHEST_PROTOCOL)
    else:
        with open(cache_file, "rb") as f:
            alternative_parts = pickle.load(f)

    file_data = BomData(preferred_parts, alternative_parts, net_obj.refdes_groups, 1, None)

    columns = get_columns("", "default", column_preset_dict) + ["Rating"]
    # These fields can change for each request so remove them
    columns.remove("Product Page")
    columns.remove("Stock")
    columns.remove("Alt. Product Page")
    columns.remove("Alt. Stock")
    columns.remove("Unit/Reel Price")
    columns.remove("Total Price")

    f = open_output_file("test-project3.csv")
    write_to_file(f, "csv", True, False, False, 2, columns, net_obj, file_data)
    f.close()
    actual_contents = open("test-project3.csv", encoding="utf8").read().replace('"', "")
    expected_contents = (
        open("tests/test-project3-expected.csv", encoding="utf8").read().replace('"', "")
    )
    assert actual_contents == expected_contents
    os.remove("test-project3.csv")


def test_get_equ():
    test_project_path = DIR_PATH / "test-projects" / "test-project2" / "test-project2.xml"

    net_obj = KiCadNetlist(test_project_path, excludeBoard=False, excludeBOM=False, DNP=False)
    group_fields = ["Value","Footprint","DNP","MPN","Rating","Test"]
    equ = get_equ(group_fields)

    # False means the components are not equal and therefore should not be grouped.
    # True means they are equal and therefore group them
    # Components net_obj.components list  ['BT1', 'BT2', 'D1', 'D2', 'H1', 'H2', 'H3', 'R1', 'R2'] == []
    assert equ(net_obj.components[0], net_obj.components[1]) == False
    assert equ(net_obj.components[2], net_obj.components[3]) == False
    assert equ(net_obj.components[4], net_obj.components[5]) == False
    assert equ(net_obj.components[0], net_obj.components[2]) == False

    group_fields = ["Value","Footprint","MPN","Rating","Test"]
    equ = get_equ(group_fields)

    assert equ(net_obj.components[0], net_obj.components[1]) == True
    assert equ(net_obj.components[2], net_obj.components[3]) == True
    assert equ(net_obj.components[4], net_obj.components[5]) == False
    assert equ(net_obj.components[1], net_obj.components[3]) == False

    # Check if it fails properly when inputting >MAX_GROUP_FIELDS
    group_fields = ["Value","Footprint","MPN","Rating","Test","Test","Test","Test","Test","Test"]
    with pytest.raises(SystemExit) as exc_info:
        get_equ(group_fields)

    assert exc_info.value.code == 1

    # Check if it fails properly when not inputting Value or Footprint
    group_fields = ["MPN","Rating","Test"]
    with pytest.raises(SystemExit) as exc_info:
        get_equ(group_fields)

    assert exc_info.value.code == 1

    group_fields = ["Footprint","MPN","Rating","Test"]
    with pytest.raises(SystemExit) as exc_info:
        get_equ(group_fields)

    assert exc_info.value.code == 1

    group_fields = ["Value","MPN","Rating","Test"]
    with pytest.raises(SystemExit) as exc_info:
        get_equ(group_fields)

    assert exc_info.value.code == 1

def test_download_datasheets():
    test_project_path = DIR_PATH / "test-projects" / "test-project2" / "test-project2.xml"
    test_datasheet_folder_path = DIR_PATH / "test-datasheets"
    test_datasheet_path = test_datasheet_folder_path / "HSMW-C170-U0000-DS100.pdf"

    net_obj = KiCadNetlist(test_project_path, excludeBoard=False, excludeBOM=False, DNP=False)

    download_datasheets(net_obj.grouped, downloads_folder=test_datasheet_folder_path)

    assert os.path.isfile(test_datasheet_path) == True
    with open(test_datasheet_path, "rb") as f:
        assert f.read(5) == b"%PDF-"

    os.remove(test_datasheet_path)
    os.rmdir(test_datasheet_folder_path)

def test_download_datasheets_invalid():
    test_project_path = DIR_PATH / "test-projects" / "test-project2" / "test-project2.xml"
    test_datasheet_folder_path = DIR_PATH / "test-datasheets"

    net_obj = KiCadNetlist(test_project_path, excludeBoard=False, excludeBOM=False, DNP=False)

    # Check that a response that is not a PDF (e.g. an error page) is not saved
    with patch("src.kiabom.requests.get") as m:
        m.return_value.content = b"<html>Not Found</html>"
        download_datasheets(net_obj.grouped, downloads_folder=test_datasheet_folder_path)

    assert os.listdir(test_datasheet_folder_path) == []

    # Check that an HTTP error status is not saved, even if the content looks like a PDF
    with patch("src.kiabom.requests.get") as m:
        m.return_value.content = b"%PDF-1.7"
        m.return_value.raise_for_status.side_effect = requests.exceptions.HTTPError()
        download_datasheets(net_obj.grouped, downloads_folder=test_datasheet_folder_path)

    assert os.listdir(test_datasheet_folder_path) == []

    # Check that a dead link is skipped
    with patch("src.kiabom.requests.get", side_effect=requests.exceptions.ConnectionError()):
        download_datasheets(net_obj.grouped, downloads_folder=test_datasheet_folder_path)

    assert os.listdir(test_datasheet_folder_path) == []

    os.rmdir(test_datasheet_folder_path)

def test_read_config():
    # Testing for no config.yaml
    config_path = DIR_PATH / ".." / "src" / "config.yaml"
    rename_path = DIR_PATH / ".." / "src" / "aconfig.yaml"
    os.rename(str(config_path), str(rename_path))

    assert read_config() == {
            "Mouser" : {
                "key": None
                },
            "DigiKey" : {
                "client_id": None,
                "client_secret": None,
                "sandbox": None
                },
            }

    os.rename(str(rename_path), str(config_path))

def test_main():
    dir_path = Path(__file__).resolve().parent
    test_project_path = dir_path / "test-projects" / "test-project2" / "test-project2.xml"

    argv = [str(test_project_path), "-o", "test-out.csv", "--no-api", "--no-cache", "-q"]
    with pytest.raises(SystemExit) as exc_info:
        main(argv)

    assert exc_info.value.code == 0

    os.remove("test-out.csv")

