from phase4_support import GameCollection


class TestGameCollection:

    def test_C043_new_collection_is_empty(self):
        collection = GameCollection()
        assert collection.get_records() == []

    def test_C044_set_collection_replaces_old_data(self):
        collection = GameCollection()
        collection.add_game("OldOwner", "Old")
        collection.set_collection([
            ("Alpha", "Buyer1"), ("Beta", "Buyer1"), ("Gamma", "Buyer2"),
        ])
        assert collection.get_games("OldOwner") == []
        assert collection.get_games("Buyer1") == ["Alpha", "Beta"]
        assert collection.get_games("Buyer2") == ["Gamma"]

    def test_C045_set_collection_empty_records_clears_data(self):
        collection = GameCollection()
        collection.add_game("Buyer1", "Alpha")
        collection.set_collection([])
        assert collection.get_records() == []

    def test_C045_set_collection_repeated_pair_stored_once(self):
        collection = GameCollection()
        collection.set_collection([("Alpha", "Buyer1"), ("Alpha", "Buyer1")])
        assert collection.get_games("Buyer1") == ["Alpha"]
        assert len(collection.get_records()) == 1

    def test_C046_owns_game(self):
        collection = GameCollection()
        collection.add_game("Buyer1", "Alpha")
        assert collection.owns_game("Buyer1", "Alpha") == True
        assert collection.owns_game("Buyer1", "Beta") == False
        assert collection.owns_game("Missing", "Alpha") == False

    def test_C047_add_game_new_owner(self):
        collection = GameCollection()
        assert collection.add_game("Buyer1", "Alpha") == True
        assert collection.get_games("Buyer1") == ["Alpha"]

    def test_C047_add_game_existing_owner(self):
        collection = GameCollection()
        collection.add_game("Buyer1", "Alpha")
        assert collection.add_game("Buyer1", "Beta") == True
        assert collection.get_games("Buyer1") == ["Alpha", "Beta"]

    def test_C048_add_game_duplicate_ownership(self):
        collection = GameCollection()
        collection.add_game("Buyer1", "Alpha")
        assert collection.add_game("Buyer1", "Alpha") == False
        assert collection.get_games("Buyer1") == ["Alpha"]

    def test_C049_get_games_returns_sorted_names(self):
        collection = GameCollection()
        collection.add_game("Buyer1", "Beta")
        collection.add_game("Buyer1", "Alpha")
        assert collection.get_games("Buyer1") == ["Alpha", "Beta"]

    def test_C049_get_games_missing_owner(self):
        collection = GameCollection()
        collection.add_game("Buyer1", "Alpha")
        assert collection.get_games("Missing") == []

    def test_C050_remove_owner_removes_all_their_games(self):
        collection = GameCollection()
        collection.add_game("Buyer1", "Alpha")
        collection.add_game("Buyer1", "Beta")
        collection.add_game("Buyer2", "Gamma")
        assert collection.remove_owner("Buyer1") == 2
        assert collection.get_games("Buyer1") == []
        assert collection.get_games("Buyer2") == ["Gamma"]

    def test_C051_remove_owner_missing(self):
        collection = GameCollection()
        collection.add_game("Buyer1", "Alpha")
        assert collection.remove_owner("Missing") == 0
        assert collection.get_records() == [("Alpha", "Buyer1")]

    def test_C052_get_records_sorted_pairs(self):
        collection = GameCollection()
        collection.add_game("Buyer2", "Beta")
        collection.add_game("Buyer2", "Alpha")
        collection.add_game("Buyer1", "Alpha")
        assert collection.get_records() == [
            ("Alpha", "Buyer1"), ("Alpha", "Buyer2"), ("Beta", "Buyer2"),
        ]

    def test_C052_get_records_empty_collection(self):
        collection = GameCollection()
        assert collection.get_records() == []
