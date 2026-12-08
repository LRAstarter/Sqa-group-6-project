"""Reproduce integration failures against the supplied Phase 5 snapshot."""
import sys, tempfile, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent/'original_phase5'))
from Backend import Backend
from phase4_support import User, Game
out=[]
def probe(name,fn):
 try: out.append({'id':name,'observed':str(fn())})
 except Exception as e:out.append({'id':name,'observed':type(e).__name__+': '+str(e)})
b=Backend()
probe('D01_accounts_format',lambda:b.parse_lineUA(f'{"Buyer1":<15} BS 000100.00',1))
probe('D02_game_format',lambda:b.parse_lineAG(f'{"Alpha":<26} {"Seller1":<15} 015.00'))
probe('D03_collection_format',lambda:b.parse_line_gc(f'{"Alpha":<26} {"Buyer1":<15}',1))
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'daily.txt';p.write_text(f'06 {"Buyer1":<15} BS 000110.00\n')
 probe('D04_transaction_format',lambda:b.processMDTF(p))
 p.write_text('00\n'+f'01_{"NewUser":<15}_BS_000000000\n00\n')
 def merged():
  b.processMDTF(p);return 'NewUser exists: '+str(b.userAccounts.contains_username('NewUser'))
 probe('D05_merged_stops_at_logout',merged)
 p.write_text(f'{"Alpha":<26}_{"Buyer1":<15}\n'+f'{"END":<26}_{"":15}\n')
 def collection():b.readGC(p);return b.gamesCollection.get_records()
 probe('D06_reversed_ownership',collection)
b.userAccounts.set_users([User('Buyer1','BS',10000),User('Seller1','SS',5000)])
b.availableGames.set_games([Game('Alpha','Seller1',1500)]);b.gamesCollection.set_collection([('Alpha','Buyer1')])
probe('D07_refund_crash',lambda:b._tx_refund(f'05_{"Buyer1":<15}_{"Seller1":<15}_000001500',1))
b.userAccounts.set_users([User('Buyer1','BS',10000)])
def credit():
 b._tx_set_credit(f'06_{"Buyer1":<15}_BS_000001000',1)
 b._tx_set_credit(f'06_{"Buyer1":<15}_BS_000002000',2)
 return 'Two sessions adding 1000 and 2000 to starting 10000: '+str(b.userAccounts.find_user('Buyer1').get_credit_cents())+' (expected 13000)'
probe('D08_lost_credit',credit)
probe('D09_missing_writer',lambda:'write_outputs exists: '+str(hasattr(b,'write_outputs')))
print(json.dumps(out,indent=2))
