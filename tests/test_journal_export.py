import csv, io
from journal_export import to_csv

def test_csv_columns_and_values():
    data=to_csv([{"symbol":"EURUSD","signal":"BUY","entry":1.1,"outcome":"WIN"}])
    row=next(csv.DictReader(io.StringIO(data)))
    assert row["symbol"] == "EURUSD" and row["entry"] == "1.1" and row["outcome"] == "WIN"

def test_formula_injection_is_neutralized():
    data=to_csv([{"symbol":"=WEBSERVICE(\"bad\")","notes":"@SUM(1,1)"}])
    row=next(csv.DictReader(io.StringIO(data)))
    assert row["symbol"].startswith("'=") and row["notes"].startswith("'@")

def test_invalid_input_rejected():
    try: to_csv({})
    except ValueError: return
    assert False, "expected ValueError"
