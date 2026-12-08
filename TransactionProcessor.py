"""Transaction-file processing for Backend.

Backend inherits from TransactionMixin, so every method here works on the
attributes Backend creates in __init__:

    self.userAccounts   (UserAccounts)
    self.availableGames (AvailableGames)
    self.gamesCollection (GameCollection)

Transaction codes (every line starts with a 2-digit code followed by a space):
    00  end of session, continue to next session
    01  create user        XX UUUUUUUUUUUUUUU TT CCCCCCCCC
    02  delete user        XX UUUUUUUUUUUUUUU TT CCCCCCCCC
    03  list a game        XX game(26) seller(15) price(6)
    04  buy a game         XX game(26) seller(15) buyer(15) price(6)
    05  refund             XX buyer(15) seller(15) credit(9)
    06  add user credit    XX UUUUUUUUUUUUUUU TT CCCCCCCCC

Every fatal error message starts with "ERROR: ".
"""
from phase4_support import Game, User

# ---- Field widths: change these if your files use different sizes ----------
USER_W = 15     # usernames (buyer / seller / user)
TYPE_W = 2      # account type
CREDIT_W = 9    # decimal money field, including a dot
GAME_W = 26     # game name in transaction lines
PRICE_W = 6     # decimal price field, including a dot

# Only spaces are padding; underscores inside names are preserved.
PAD = " "


class FatalError(Exception):
    """A transaction broke a rule. The message always starts with 'ERROR: '."""

    def __init__(self, message: str):
        super().__init__(f"ERROR: {message}")


def _text(raw: str) -> str:
    """Strip padding from a text field (works for left or right justified)."""
    return raw.strip(PAD)


def _cents(raw: str, label: str, line_no: int) -> int:
    """Convert zero-padded decimal text to integer cents without floating point."""
    if len(raw)<4 or raw[-3]!='.' or not (raw[:-3].isascii() and raw[:-3].isdigit() and raw[-2:].isascii() and raw[-2:].isdigit()):
        raise FatalError(f"Line {line_no}: {label} must have two decimal places")
    return int(raw[:-3])*100+int(raw[-2:])


def _split(line: str, widths: list, line_no: int) -> list:
    """Cut a line into fixed-width fields after the 'XX ' code prefix."""
    expected = 3 + sum(widths) + (len(widths) - 1)
    if len(line) != expected:
        raise FatalError(
            f"Line {line_no}: expected {expected} characters, got {len(line)}"
        )
    if line[2] != " ":
        raise FatalError(f"Line {line_no}: missing space after the code")

    fields = []
    pos = 3
    for i, width in enumerate(widths):
        fields.append(line[pos:pos + width])
        pos += width
        if i < len(widths) - 1:
            if line[pos] != " ":
                raise FatalError(f"Line {line_no}: missing space at position {pos + 1}")
            pos += 1
    return fields


class TransactionMixin:
    """Adds readMDTF() and its helpers to Backend."""

    # ---- entry points ------------------------------------------------------
    def readMDTF(self, path: str = "transactions.txt") -> bool:
        """Apply a transaction file. Prints the error and returns False on a fatal error."""
        try:
            self.processMDTF(path)
        except FatalError as e:
            print(e)                      # already starts with "ERROR: "
            return False
        return True

    def processMDTF(self, path: str) -> None:
        """Apply a transaction file. Raises FatalError on the first fatal error."""
        handlers = {
            "01": self._tx_create_user,
            "02": self._tx_delete_user,
            "03": self._tx_list_game,
            "04": self._tx_buy_game,
            "05": self._tx_refund,
            "06": self._tx_set_credit,
        }
        self._session_additions = {}
        pending = False
        with open(path, "r", encoding="ascii") as f:
            for line_no, raw in enumerate(f, start=1):
                line = raw.rstrip("\r\n")
                if not line.strip():
                    continue

                code = line[:2]
                # Merged files contain one 00 per session, not one per whole day.
                if code == "00":            # end of session
                    self._tx_user_fields(line, line_no)
                    pending = False
                    self._session_additions = {}
                    continue

                handler = handlers.get(code)
                if handler is None:
                    raise FatalError(f"Line {line_no}: unknown transaction code {code!r}")
                handler(line, line_no)
                pending = True
        if pending:
            raise FatalError("Missing end of session record")

    # ---- helpers -----------------------------------------------------------
    def _tx_require_user(self, username: str, line_no: int):
        user = self.userAccounts.find_user(username)
        if user is None:
            raise FatalError(f"Line {line_no}: user '{username}' does not exist")
        return user

    def _tx_user_fields(self, line: str, line_no: int):
        """Parse the account layout used by codes 01, 02, 06, and logout."""
        name, acct_type, credit = _split(line, [USER_W, TYPE_W, CREDIT_W], line_no)
        return _text(name), acct_type.strip(), _cents(credit, "credit", line_no)

    # ---- 01: create user ---------------------------------------------------
    def _tx_create_user(self, line: str, line_no: int) -> None:
        name, acct_type, credit = self._tx_user_fields(line, line_no)
        try:
            user = User(name, acct_type, credit)
        except ValueError as e:
            raise FatalError(f"Line {line_no}: {e}")
        if not self.userAccounts.add_user(user):
            raise FatalError(f"Line {line_no}: user '{name}' already exists")


    # ---- 02: delete user ---------------------------------------------------
    def _tx_delete_user(self, line: str, line_no: int) -> None:
        name, _, _ = self._tx_user_fields(line, line_no)
        if not self.userAccounts.remove_user(name):
            raise FatalError(f"Line {line_no}: cannot delete, user '{name}' does not exist")
        # Clean up the deleted user's listings and owned games too.
        self.availableGames.remove_seller(name)
        self.gamesCollection.remove_owner(name)

    # ---- 06: add credit ----------------------------------------------------
    def _tx_set_credit(self, line: str, line_no: int) -> None:
        name, _, credit = self._tx_user_fields(line, line_no)
        user = self._tx_require_user(name, line_no)
        # FrontEnd A records the amount added, not a replacement balance.
        # Apply each addition to the merged balance and enforce its session cap.
        total = self._session_additions.get(name, 0) + credit
        if credit <= 0 or total > 100000 or user.get_credit_cents()+credit > 99999999:
            raise FatalError(f"Line {line_no}: invalid credit addition")
        user.set_credit_cents(user.get_credit_cents()+credit)
        self._session_additions[name] = total

    # ---- 03: list a game for sale -----------------------------------------
    def _tx_list_game(self, line: str, line_no: int) -> None:
        game, seller, price = _split(line, [GAME_W, USER_W, PRICE_W], line_no)
        game, seller = _text(game), _text(seller)
        price = _cents(price, "price", line_no)

        seller_user = self._tx_require_user(seller, line_no)
        if not game or not seller_user.can_sell():
            raise FatalError(f"Line {line_no}: invalid seller or game")
        if not self.availableGames.add_game(Game(game, seller, price)):
            raise FatalError(f"Line {line_no}: game '{game}' is already listed")

    # ---- 04: buy a game ----------------------------------------------------
    def _tx_buy_game(self, line: str, line_no: int) -> None:
        game, seller, buyer, price = _split(line, [GAME_W, USER_W, USER_W, PRICE_W], line_no)
        game, seller, buyer = _text(game), _text(seller), _text(buyer)
        price = _cents(price, "price", line_no)

        buyer_user = self._tx_require_user(buyer, line_no)
        seller_user = self._tx_require_user(seller, line_no)

        listing = self.availableGames.find_game(game, seller)
        if buyer == seller or listing is None or listing.get_price_cents()!=price or not buyer_user.can_buy():
            raise FatalError(f"Line {line_no}: invalid purchase")
        if seller_user.get_credit_cents()+price > 99999999:
            raise FatalError(f"Line {line_no}: seller credit limit")
        # Validate everything first so a fatal error leaves the data untouched.
        if buyer_user.get_credit_cents() - price < 0:
            raise FatalError(f"Line {line_no}: '{buyer}' has insufficient credit")
        if self.gamesCollection.owns_game(buyer, game):
            raise FatalError(f"Line {line_no}: '{buyer}' already owns '{game}'")

        buyer_user.set_credit_cents(buyer_user.get_credit_cents() - price)
        seller_user.set_credit_cents(seller_user.get_credit_cents() + price)
        self.gamesCollection.add_game(buyer, game)

    # ---- 05: refund --------------------------------------------------------
    def _tx_refund(self, line: str, line_no: int) -> None:
        buyer, seller, amount = _split(line, [USER_W, USER_W, CREDIT_W], line_no)
        buyer, seller = _text(buyer), _text(seller)
        amount = _cents(amount, "refund", line_no)

        buyer_user = self._tx_require_user(buyer, line_no)
        seller_user = self._tx_require_user(seller, line_no)

        if buyer == seller or amount <= 0 or buyer_user.get_credit_cents()+amount > 99999999:
            raise FatalError(f"Line {line_no}: invalid refund amount")
        if seller_user.get_credit_cents() - amount < 0:
            raise FatalError(f"Line {line_no}: '{seller}' cannot cover the refund")

        seller_user.set_credit_cents(seller_user.get_credit_cents() - amount)
        buyer_user.set_credit_cents(buyer_user.get_credit_cents() + amount)

        # Refund records contain no game identifier. Preserve ownership,
        # matching the frontend's monetary refund semantics.
