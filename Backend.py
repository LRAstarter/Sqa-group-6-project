"""File-based backend. Money is integer cents internally and decimal text on disk."""
import argparse
from pathlib import Path
import sys
from phase4_support import GameCollection, UserAccounts, AvailableGames, User, Game
from TransactionProcessor import TransactionMixin, FatalError, _cents


def fields(line, widths):
    """Validate the full line before slicing fields; spaces are significant."""
    line = line.rstrip('\r\n')
    if len(line) != sum(widths) + len(widths)-1:
        raise ValueError('Incorrect fixed record length')
    result, pos = [], 0
    for i, width in enumerate(widths):
        result.append(line[pos:pos+width]); pos += width
        if i < len(widths)-1:
            if line[pos] != ' ': raise ValueError('Expected a space separator')
            pos += 1
    return result


def text(value, width):
    """Validate a name and pad it without truncating meaningful characters."""
    if not value or value != value.strip() or len(value)>width or not value.isascii() or any(ord(c)<32 for c in value):
        raise ValueError('Invalid text field: '+repr(value))
    return value.ljust(width)


def money(cents, width):
    """Serialize exact integer cents as a fixed-width decimal amount."""
    if type(cents) is not int or cents<0: raise ValueError('Invalid money')
    value=f'{cents//100}.{cents%100:02d}'
    if len(value)>width: raise ValueError('Money exceeds field width')
    return value.zfill(width)


class Backend(TransactionMixin):
    def __init__(self):
        """Create fresh containers so separate backend runs share no state."""
        self.availableGames=AvailableGames(); self.userAccounts=UserAccounts(); self.gamesCollection=GameCollection()

    def applyMDTF(self, users='users.txt', games='games.txt', collection='collection.txt', transactions='transactions.txt'):
        # Only text files cross the process boundary. No frontend memory is reused.
        self.readUA(users); self.readAG(games); self.readGC(collection)
        self.processMDTF(transactions)

    def parse_lineAG(self,line):
        name,seller,price=fields(line,[26,15,6])
        name=name.rstrip(' ');seller=seller.rstrip(' ')
        text(name,26);text(seller,15)
        return Game(name,seller,_cents(price,'price',0))

    def parse_lineUA(self,line,line_no):
        name,kind,credit=fields(line,[15,2,9]);name=name.rstrip(' ');text(name,15)
        return User(name,kind,_cents(credit,'credit',line_no))

    def parse_line_gc(self,line,line_no):
        game,owner=fields(line,[26,15]);game=game.rstrip(' ');owner=owner.rstrip(' ')
        text(game,26)
        if game!='END':text(owner,15)
        return game,owner

    def _records(self,path,widths):
        """Yield validated data records and require exactly one final END marker."""
        ended=False
        with open(path,encoding='ascii') as stream:
            for number,raw in enumerate(stream,1):
                if ended: raise ValueError(f'{path}:{number}: data after END')
                pieces=fields(raw,widths)
                if pieces[0].rstrip(' ')=='END':
                    if any(piece.strip() for piece in pieces[1:]):raise ValueError('END fields must be blank')
                    ended=True
                else:yield number,raw
        if not ended:raise ValueError(f'{path}: missing END record')

    def readAG(self,path):
        games=[self.parse_lineAG(raw) for _,raw in self._records(path,[26,15,6])]
        if len({g.get_name() for g in games})!=len(games):raise ValueError('Duplicate game')
        self.availableGames.set_games(games)

    def readUA(self,path):
        self.userAccounts.set_users([self.parse_lineUA(raw,n) for n,raw in self._records(path,[15,2,9])])

    def readGC(self,path):
        # The collection model expects (game, owner), not (owner, game).
        records=[self.parse_line_gc(raw,n) for n,raw in self._records(path,[26,15])]
        if len(set(records))!=len(records):raise ValueError('Duplicate ownership')
        self.gamesCollection.set_collection(records)

    def write_outputs(self,directory):
        # Serialize every file before creating the output directory. Refuse overwrite.
        users=[text(u.get_username(),15)+' '+u.get_type()+' '+money(u.get_credit_cents(),9) for u in self.userAccounts.get_users()]
        games=[text(g.get_name(),26)+' '+text(g.get_seller_username(),15)+' '+money(g.get_price_cents(),6) for g in sorted(self.availableGames.get_games(),key=lambda g:g.get_name())]
        collection=[text(g,26)+' '+text(u,15) for g,u in self.gamesCollection.get_records()]
        data={'users.txt':users+['END'.ljust(28)],'games.txt':games+['END'.ljust(49)],'collection.txt':collection+['END'.ljust(42)]}
        directory=Path(directory);directory.mkdir(parents=True,exist_ok=False)
        for name,lines in data.items():(directory/name).write_text('\n'.join(lines)+'\n',encoding='ascii')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('users','games','collection','transactions','output'):parser.add_argument('--'+name,required=True)
    args=parser.parse_args()
    # Inputs are read-only. On a transaction failure no new state is published.
    try:
        backend=Backend();backend.applyMDTF(args.users,args.games,args.collection,args.transactions)
        backend.write_outputs(args.output)
    except (OSError,ValueError,FatalError) as error:
        print(str(error),file=sys.stderr);return 1
    print('Backend completed; all three state files written.');return 0

if __name__=='__main__':sys.exit(main())
