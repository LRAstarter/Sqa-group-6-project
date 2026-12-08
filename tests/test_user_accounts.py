import pytest

from phase4_support import User, UserAccounts


def make_user(name, credit=0):
    return User(name, "BS", credit)


def usernames(accounts):
    return [user.get_username() for user in accounts.get_users()]


class TestUserAccounts:

    def test_C020_new_manager_is_empty(self):
        accounts = UserAccounts()
        assert accounts.get_users() == []

    def test_C021_set_users_replaces_old_accounts(self):
        accounts = UserAccounts()
        accounts.set_users([make_user("Old")])
        accounts.set_users([make_user("Buyer1"), make_user("Seller1")])
        assert usernames(accounts) == ["Buyer1", "Seller1"]
        assert accounts.contains_username("Old") == False

    def test_C022_set_users_duplicate_keeps_old_collection(self):
        accounts = UserAccounts()
        accounts.set_users([make_user("Old")])
        with pytest.raises(ValueError):
            accounts.set_users([make_user("Buyer1"), make_user("Buyer1")])
        assert usernames(accounts) == ["Old"]

    def test_C023_set_users_empty_list_clears_accounts(self):
        accounts = UserAccounts()
        accounts.set_users([make_user("Buyer1"), make_user("Seller1")])
        accounts.set_users([])
        assert accounts.get_users() == []

    def test_C024_get_users_returns_sorted_by_username(self):
        accounts = UserAccounts()
        accounts.add_user(make_user("Seller1"))
        accounts.add_user(make_user("Buyer1"))
        assert usernames(accounts) == ["Buyer1", "Seller1"]

    def test_C024_get_users_empty_manager(self):
        accounts = UserAccounts()
        assert accounts.get_users() == []

    def test_C025_find_user_returns_stored_object(self):
        accounts = UserAccounts()
        buyer = make_user("Buyer1")
        accounts.add_user(buyer)
        assert accounts.find_user("Buyer1") is buyer

    def test_C025_find_user_missing_returns_none(self):
        accounts = UserAccounts()
        accounts.add_user(make_user("Buyer1"))
        assert accounts.find_user("Missing") is None

    def test_C026_contains_username(self):
        accounts = UserAccounts()
        accounts.add_user(make_user("Buyer1"))
        assert accounts.contains_username("Buyer1") == True
        assert accounts.contains_username("Missing") == False

    def test_C027_add_user_new_returns_true(self):
        accounts = UserAccounts()
        assert accounts.add_user(make_user("Buyer1", 100)) == True
        assert accounts.contains_username("Buyer1") == True

    def test_C027_add_user_duplicate_returns_false_and_keeps_original(self):
        accounts = UserAccounts()
        accounts.add_user(make_user("Buyer1", 100))
        assert accounts.add_user(make_user("Buyer1", 999)) == False
        assert accounts.find_user("Buyer1").get_credit_cents() == 100

    def test_C028_remove_user_existing(self):
        accounts = UserAccounts()
        accounts.add_user(make_user("Buyer1"))
        assert accounts.remove_user("Buyer1") == True
        assert accounts.contains_username("Buyer1") == False

    def test_C028_remove_user_missing_leaves_others(self):
        accounts = UserAccounts()
        accounts.add_user(make_user("Buyer1"))
        assert accounts.remove_user("Missing") == False
        assert usernames(accounts) == ["Buyer1"]

    def test_C029_update_credit_sets_total_not_adds(self):
        accounts = UserAccounts()
        accounts.add_user(make_user("Buyer1", 10000))
        assert accounts.update_credit("Buyer1", 12000) == True
        assert accounts.find_user("Buyer1").get_credit_cents() == 12000

    def test_C030_update_credit_missing_user(self):
        accounts = UserAccounts()
        assert accounts.update_credit("Missing", 12000) == False
        assert accounts.get_users() == []

    def test_C031_update_credit_negative_propagates_error(self):
        accounts = UserAccounts()
        accounts.add_user(make_user("Buyer1", 10000))
        with pytest.raises(ValueError):
            accounts.update_credit("Buyer1", -1)
        assert accounts.find_user("Buyer1").get_credit_cents() == 10000
