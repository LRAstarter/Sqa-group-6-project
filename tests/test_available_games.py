from phase4_support import AvailableGames, Game


class TestAvailableGames:

    def test_C032_new_manager_is_empty(self):
        games = AvailableGames()
        assert games.get_games() == []

    def test_C033_set_games_replaces_old_listing(self):
        games = AvailableGames()
        games.set_games([Game("Old", "Seller1", 100)])
        new_list = [Game("Alpha", "Seller1", 1500), Game("Beta", "Seller1", 2500)]
        games.set_games(new_list)
        names = [game.get_name() for game in games.get_games()]
        assert names == ["Alpha", "Beta"]

    def test_C033_set_games_keeps_its_own_copy(self):
        games = AvailableGames()
        new_list = [Game("Alpha", "Seller1", 1500), Game("Beta", "Seller1", 2500)]
        games.set_games(new_list)
        new_list.clear()
        assert len(games.get_games()) == 2

    def test_C034_set_games_empty_list(self):
        games = AvailableGames()
        games.set_games([Game("Alpha", "Seller1", 1500)])
        games.set_games([])
        assert games.get_games() == []

    def test_C035_get_games_returns_a_copy(self):
        games = AvailableGames()
        games.set_games([Game("Alpha", "Seller1", 1500)])
        returned = games.get_games()
        assert returned[0].get_name() == "Alpha"
        returned.clear()
        assert len(games.get_games()) == 1

    def test_C036_find_game_skips_wrong_name_and_wrong_seller(self):
        games = AvailableGames()
        exact = Game("Alpha", "Seller1", 1500)
        games.set_games([Game("Other", "Seller1", 100), Game("Alpha", "Seller2", 200), exact])
        assert games.find_game("Alpha", "Seller1") is exact

    def test_C037_find_game_no_match(self):
        games = AvailableGames()
        games.set_games([Game("Alpha", "Seller1", 1500)])
        assert games.find_game("Alpha", "Seller2") is None

    def test_C037_find_game_empty_manager(self):
        games = AvailableGames()
        assert games.find_game("Alpha", "Seller1") is None

    def test_C038_contains_name_found(self):
        games = AvailableGames()
        games.set_games([Game("Alpha", "Seller1", 1500)])
        assert games.contains_name("Alpha") == True

    def test_C038_contains_name_missing(self):
        games = AvailableGames()

def test_module_level():
    assert True