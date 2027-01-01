from aliquot_dilution_bench import calculate_stock, plan_aliquot, serial_dilution

def test_stock():
    s = calculate_stock(20, 2)
    assert s["stock_mg_per_ml"] == 10.0
    assert s["stock_ug_per_ml"] == 10000.0

def test_aliquot():
    p = plan_aliquot(20, 2, 500, 1000)
    assert p["dilution_factor"] == 20.0
    assert p["stock_transfer_ul"] == 50.0
    assert p["max_aliquots"] == 40

def test_series():
    rows = serial_dilution(1000, 2, 4, 400)
    assert len(rows) == 4
    assert rows[3]["conc_ug_per_ml"] == 125.0

if __name__ == "__main__":
    test_stock(); test_aliquot(); test_series()
    print("pypi tests passed")
