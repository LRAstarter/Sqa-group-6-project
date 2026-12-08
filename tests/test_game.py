import pytest
from phase4_support import Game


class TestGame:

    # C001, path P1: price is not an int
    def test_C001_float_price(self):
        with pytest.raises(ValueError):
            Game("Alpha", "Seller1", 15.0)

    # C002, path P2: price is an int but negative
    def test_C002_negative_price(self):
        with pytest.raises(ValueError):
            Game("Alpha", "Seller1", -1)

    # C003, path P3: price is valid
    def test_C003_valid_price(self):
        game = Game("Alpha", "Seller1", 1500)
        assert game.get_name() == "Alpha"
        assert game.get_seller_username() == "Seller1"
        assert game.get_price_cents() == 1500

    # C003 boundary: zero is allowed
    def test_C003_zero_price(self):
        game = Game("Alpha", "Seller1", 0)
        assert game.get_price_cents() == 0

    def test_C004_get_name(self):
        game = Game("Alpha", "Seller1", 1500)
        assert game.get_name() == "Alpha"

    def test_C005_get_seller_username(self):
        game = Game("Alpha", "Seller1", 1500)
        assert game.get_seller_username() == "Seller1"

    def test_C006_get_price_cents(self):
        game = Game("Alpha", "Seller1", 1500)
        assert game.get_price_cents() == 1500

class TestGameInitPaths:
    """Path tests for Game.__init__ (P1, P2, P3)."""

    def test_P1_first_condition_true_float_price(self):
        game = Game.__new__(Game)
        with pytest.raises(ValueError):
            game.__init__("Alpha", "Seller1", 15.0)
        assert vars(game) == {}  # no field assignments executed

    def test_P2_type_check_false_then_negative_check_true(self):
        game = Game.__new__(Game)
        with pytest.raises(ValueError):
            game.__init__("Alpha", "Seller1", -1)
        assert vars(game) == {}  # no field assignments executed

    def test_P3_both_checks_false(self):
        game = Game("Alpha", "Seller1", 1500)
        assert game.get_name() == "Alpha"
        assert game.get_seller_username() == "Seller1"
        assert game.get_price_cents() == 1500