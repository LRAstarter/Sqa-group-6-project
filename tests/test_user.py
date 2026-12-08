import pytest
from phase4_support import User


class TestUser:

    def test_C007_valid_user(self):
        user = User("Buyer1", "BS", 10000)
        assert user.get_username() == "Buyer1"
        assert user.get_type() == "BS"
        assert user.get_credit_cents() == 10000

    def test_C007_type_AA(self):
        user = User("Buyer1", "AA", 100)
        assert user.get_type() == "AA"

    def test_C007_type_FS(self):
        user = User("Buyer1", "FS", 100)
        assert user.get_type() == "FS"

    def test_C007_type_BS(self):
        user = User("Buyer1", "BS", 100)
        assert user.get_type() == "BS"

    def test_C007_type_SS(self):
        user = User("Buyer1", "SS", 100)
        assert user.get_type() == "SS"

    def test_C007_default_credit_is_zero(self):
        user = User("Buyer1", "BS")
        assert user.get_credit_cents() == 0

    def test_C008_username_none(self):
        with pytest.raises(ValueError, match="Username"):
            User(None, "BS", 100)

    def test_C008_username_empty(self):
        with pytest.raises(ValueError, match="Username"):
            User("", "BS", 100)

    def test_C008_username_spaces(self):
        with pytest.raises(ValueError, match="Username"):
            User("   ", "BS", 100)

    def test_C008_username_16_letters(self):
        with pytest.raises(ValueError, match="Username"):
            User("abcdefghijklmnop", "BS", 100)

    def test_C009_bad_type(self):
        with pytest.raises(ValueError, match="Account type"):
            User("Buyer1", "ZZ", 100)

    def test_C010_credit_minus_one(self):
        with pytest.raises(ValueError, match="Credit"):
            User("Buyer1", "BS", -1)

    def test_C010_credit_decimal(self):
        with pytest.raises(ValueError, match="Credit"):
            User("Buyer1", "BS", 10.5)

    def test_C011_username_of_15_letters(self):
        user = User("abcdefghijklmno", "BS", 100)
        assert user.get_username() == "abcdefghijklmno"

    def test_C012_get_username(self):
        user = User("Buyer1", "BS", 10000)
        assert user.get_username() == "Buyer1"

    def test_C013_get_type(self):
        user = User("Buyer1", "BS", 10000)
        assert user.get_type() == "BS"

    def test_C014_get_credit_cents(self):
        user = User("Buyer1", "BS", 10000)
        assert user.get_credit_cents() == 10000

    def test_C015_set_credit_to_zero(self):
        user = User("Buyer1", "BS", 10000)
        user.set_credit_cents(0)
        assert user.get_credit_cents() == 0

    def test_C015_set_credit_to_15000(self):
        user = User("Buyer1", "BS", 10000)
        user.set_credit_cents(15000)
        assert user.get_credit_cents() == 15000

    def test_C016_set_credit_minus_one(self):
        user = User("Buyer1", "BS", 10000)
        with pytest.raises(ValueError, match="Credit"):
            user.set_credit_cents(-1)
        assert user.get_credit_cents() == 10000

    def test_C016_set_credit_decimal(self):
        user = User("Buyer1", "BS", 10000)
        with pytest.raises(ValueError, match="Credit"):
            user.set_credit_cents(1.5)
        assert user.get_credit_cents() == 10000

    def test_C016_set_credit_true(self):
        user = User("Buyer1", "BS", 10000)
        with pytest.raises(ValueError, match="Credit"):
            user.set_credit_cents(True)
        assert user.get_credit_cents() == 10000

    def test_C017_is_admin_AA(self):
        assert User("Buyer1", "AA", 100).is_admin() == True

    def test_C017_is_admin_FS(self):
        assert User("Buyer1", "FS", 100).is_admin() == False

    def test_C017_is_admin_BS(self):
        assert User("Buyer1", "BS", 100).is_admin() == False

    def test_C017_is_admin_SS(self):
        assert User("Buyer1", "SS", 100).is_admin() == False

    def test_C018_can_buy_AA(self):
        assert User("Buyer1", "AA", 100).can_buy() == True

    def test_C018_can_buy_FS(self):
        assert User("Buyer1", "FS", 100).can_buy() == True

    def test_C018_can_buy_BS(self):
        assert User("Buyer1", "BS", 100).can_buy() == True

    def test_C018_can_buy_SS(self):
        assert User("Buyer1", "SS", 100).can_buy() == False

    def test_C019_can_sell_AA(self):
        assert User("Buyer1", "AA", 100).can_sell() == True

    def test_C019_can_sell_FS(self):
        assert User("Buyer1", "FS", 100).can_sell() == True

    def test_C019_can_sell_BS(self):
        assert User("Buyer1", "BS", 100).can_sell() == False

    def test_C019_can_sell_SS(self):
        assert User("Buyer1", "SS", 100).can_sell() == True