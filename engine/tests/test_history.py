import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from pipeline import clean_history, record_history


def offer(price, checked, stock=True):
    return {"shop": "x", "price": price, "checked": checked, "inStock": stock}


def test_cheapest_shop_counts_even_when_it_was_read_yesterday():
    p = {"id": "a", "offers": [offer(21.99, "2027-01-04"), offer(38.99, "2027-01-05")]}
    h = {"a": [["2027-01-04", 21.99]]}
    record_history([p], h, "2027-01-05")
    assert h["a"] == [["2027-01-04", 21.99], ["2027-01-05", 21.99]]


def test_sold_out_offer_does_not_set_the_price_and_the_day_is_written_once():
    p = {"id": "a", "offers": [offer(10, "2027-01-05", False), offer(20, "2027-01-05")]}
    h = {}
    record_history([p], h, "2027-01-05")
    p["offers"][1]["price"] = 18
    record_history([p], h, "2027-01-05")
    assert h["a"] == [["2027-01-05", 18]]


def test_false_jumps_go_real_changes_stay():
    d = lambda *v: [["2026-12-%02d" % (13 + i), x] for i, x in enumerate(v)]
    h = {"jump": d(22, 39, 22, 39, 39, 22), "rise": d(22, 39, 39), "drop": d(39, 22, 39), "long": d(22, 39, 39, 39, 39, 22), "other": d(22, 39, 23)}
    assert clean_history(h) == 2
    assert [x[1] for x in h["jump"]] == [22] * 6
    assert [x[1] for x in h["rise"]] == [22, 39, 39]
    assert [x[1] for x in h["drop"]] == [39, 22, 39]
    assert [x[1] for x in h["long"]] == [22, 39, 39, 39, 39, 22]
    assert [x[1] for x in h["other"]] == [22, 39, 23]
    late = {"a": [["2027-01-04", 22], ["2027-01-05", 39], ["2027-01-06", 22]]}
    assert clean_history(late) == 0
