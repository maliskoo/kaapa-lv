"""Tamaris codes as Eapavi ("1-25411-47" in the name) and Weekend ("12510741-001") write them: style + season."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from matcher import normalize as N
from catalog import article_code


def test_tamaris_forms():
    assert article_code("tamaris", "Jātnieku Stila Puszābaki 1-25427-41 Melns") == "2542741"
    assert N.parse_style_code("tamaris", "12542741-028") == ("2542741", "028")
    assert N.parse_style_code("tamaris", "112691127-546") == ("2691127", "546")
    assert article_code("tamaris", "tamaris-1-1-25411-41-001") == "2541141"
    assert "tamaris" in N.STYLE_ONLY  # colours must agree: the code names the model, not the colour
