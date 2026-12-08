"""Phase 6 integration tests. Expected states are independently calculated."""
from pathlib import Path
import subprocess
import shutil
import sys
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from Backend import Backend
from TransactionProcessor import FatalError


def run(*args,**kwargs):
    return subprocess.run([str(x) for x in args],capture_output=True,text=True,timeout=30,**kwargs)


def backend(tmp_path, transactions):
    f=tmp_path/'merged.txt';f.write_text(transactions)
    out=tmp_path/'new'
    p=run(sys.executable,ROOT/'Backend.py','--users',ROOT/'scenarios/initial/users.txt','--games',ROOT/'scenarios/initial/games.txt','--collection',ROOT/'scenarios/initial/collection.txt','--transactions',f,'--output',out)
    return p,out


def record(code,*fields):return code+' '+' '.join(fields)+'\n'
def user_tx(code,name='Buyer1',kind='BS',amount='000010.00'):return record(code,f'{name:<15}',kind,amount)
def end(name='Buyer1',kind='BS'):return user_tx('00',name,kind,'000000.00')


@pytest.fixture(scope='module')
def week(tmp_path_factory):
    out=tmp_path_factory.mktemp('week path with spaces')/'run'
    p=run('bash',ROOT/'scripts/weekly.sh',ROOT/'scenarios/initial',ROOT/'scenarios/week',out)
    assert p.returncode==0,p.stdout+p.stderr
    return out


@pytest.mark.parametrize('day',range(1,6))
def test_five_day_expected_state(week,day):
    for name in ('users.txt','games.txt','collection.txt'):
        assert (week/f'day{day}/new'/name).read_bytes()==(ROOT/f'tests/expected_week/day{day}'/name).read_bytes()


@pytest.mark.parametrize('day',range(1,6))
def test_day_merge_and_immutable_start(week,day):
    d=week/f'day{day}'
    records=sorted((d/'sessions').glob('*.daily.txt'))
    assert len(records)==3
    assert (d/'merged.txt').read_bytes()==b''.join(f.read_bytes() for f in records)
    assert sum(line.startswith(b'00 ') for line in (d/'merged.txt').read_bytes().splitlines())==3
    previous=ROOT/'scenarios/initial' if day==1 else week/f'day{day-1}/new'
    for name in ('users.txt','games.txt','collection.txt'):
        assert (d/'old'/name).read_bytes()==(previous/name).read_bytes()
    assert (d/'COMPLETE').is_file()


def test_week_rejected_duplicate_writes_only_logout(week):
    lines=(week/'day4/sessions/02_newbuyer.daily.txt').read_text().splitlines()
    assert len(lines)==1 and lines[0].startswith('00 ')
    assert 'game already owned' in (week/'day4/sessions/02_newbuyer.console.txt').read_text()


def test_all_output_formats(week):
    for day in range(1,6):
        b=Backend();d=week/f'day{day}/new'
        b.readUA(d/'users.txt');b.readAG(d/'games.txt');b.readGC(d/'collection.txt')
        for name,width in [('users.txt',28),('games.txt',49),('collection.txt',42)]:
            lines=(d/name).read_text().splitlines()
            assert all(len(line)==width for line in lines)
            assert lines[-1]=='END'.ljust(width)


def test_merged_continues_after_logout_and_adds_credit(tmp_path):
    p,out=backend(tmp_path,user_tx('06')+end()+user_tx('06',amount='000020.00')+end())
    assert p.returncode==0,p.stderr
    b=Backend();b.readUA(out/'users.txt')
    assert b.userAccounts.find_user('Buyer1').get_credit_cents()==13000


def test_refund_preserves_ownership_without_crash(tmp_path):
    buy=record('04',f'{"Alpha":<26}',f'{"Seller1":<15}',f'{"Buyer1":<15}','015.00')
    refund=record('05',f'{"Buyer1":<15}',f'{"Seller1":<15}','000005.00')
    p,out=backend(tmp_path,buy+end()+refund+end('Admin1','AA'))
    assert p.returncode==0,p.stderr
    b=Backend();b.readGC(out/'collection.txt');b.readUA(out/'users.txt')
    assert b.gamesCollection.owns_game('Buyer1','Alpha')
    assert b.userAccounts.find_user('Buyer1').get_credit_cents()==9000
    assert b.userAccounts.find_user('Seller1').get_credit_cents()==6000


@pytest.mark.parametrize('bad',[
    '99 bad\n',user_tx('06').replace('06 ','06_',1)+end(),
    user_tx('06',amount='00001x.00')+end(),user_tx('06',name='Missing')+end(),
    user_tx('06'), '00\n',
    record('04',f'{"Missing":<26}',f'{"Seller1":<15}',f'{"Buyer1":<15}','015.00')+end(),
    record('04',f'{"Alpha":<26}',f'{"Seller1":<15}',f'{"Buyer1":<15}','001.00')+end(),
])
def test_invalid_batch_never_publishes_state(tmp_path,bad):
    p,out=backend(tmp_path,user_tx('06')+end()+bad)
    assert p.returncode!=0
    assert not out.exists()


def test_backend_refuses_existing_output(tmp_path):
    p,out=backend(tmp_path,end());assert p.returncode==0
    before=(out/'users.txt').read_bytes()
    p,_=backend(tmp_path,user_tx('06')+end());assert p.returncode!=0
    assert (out/'users.txt').read_bytes()==before


def test_daily_refuses_existing_output(tmp_path):
    out=tmp_path/'run';out.mkdir();(out/'keep.txt').write_text('keep')
    p=run('bash',ROOT/'scripts/daily.sh',ROOT/'scenarios/initial',ROOT/'scenarios/week/day1',out)
    assert p.returncode!=0 and (out/'keep.txt').read_text()=='keep'


def test_daily_rejects_empty_sessions(tmp_path):
    inputs=tmp_path/'inputs';inputs.mkdir()
    p=run('bash',ROOT/'scripts/daily.sh',ROOT/'scenarios/initial',inputs,tmp_path/'run')
    assert p.returncode!=0 and not (tmp_path/'run').exists()


def test_week_missing_day_stops_before_execution(tmp_path):
    p=run('bash',ROOT/'scripts/weekly.sh',ROOT/'scenarios/initial',tmp_path,tmp_path/'run')
    assert p.returncode!=0 and not (tmp_path/'run').exists()


def test_frontend_incomplete_session_stops_daily(tmp_path):
    inputs=tmp_path/'inputs';inputs.mkdir();(inputs/'01.txt').write_text('login\nBuyer1\naddcredit\n10\n')
    p=run('bash',ROOT/'scripts/daily.sh',ROOT/'scenarios/initial',inputs,tmp_path/'run')
    assert p.returncode!=0
    assert not (tmp_path/'run/COMPLETE').exists() and not (tmp_path/'run/new').exists()


def test_frontend_bad_state_stops_daily(tmp_path):
    state=tmp_path/'state';shutil.copytree(ROOT/'scenarios/initial',state)
    (state/'users.txt').write_text('broken\n')
    p=run('bash',ROOT/'scripts/daily.sh',state,ROOT/'scenarios/week/day1',tmp_path/'run')
    assert p.returncode!=0 and not (tmp_path/'run/new').exists()


def test_cross_session_duplicate_stops_without_outputs(tmp_path):
    game=f'{"Alpha":<26} {"Seller1":<15} 090.00\n'+f'{"END":<49}\n'
    state=tmp_path/'state';shutil.copytree(ROOT/'scenarios/initial',state);(state/'games.txt').write_text(game)
    inputs=tmp_path/'inputs';inputs.mkdir()
    # Both frontends see the same opening balance; backend detects duplicate ownership.
    for i in (1,2):(inputs/f'{i}.txt').write_text('login\nBuyer1\nbuy\nAlpha\nSeller1\nlogout\n')
    p=run('bash',ROOT/'scripts/daily.sh',state,inputs,tmp_path/'run')
    assert p.returncode!=0 and not (tmp_path/'run/new').exists()


@pytest.mark.parametrize('name,width,reader',[('users.txt',28,'readUA'),('games.txt',49,'readAG'),('collection.txt',42,'readGC')])
def test_loaders_reject_missing_and_extra_end(tmp_path,name,width,reader):
    p=tmp_path/name;p.write_text('')
    with pytest.raises(ValueError):getattr(Backend(),reader)(p)
    p.write_text('END'.ljust(width)+'\n'+'END'.ljust(width)+'\n')
    with pytest.raises(ValueError):getattr(Backend(),reader)(p)


def test_credit_after_buy_adds_delta(tmp_path):
    buy=record('04',f'{"Alpha":<26}',f'{"Seller1":<15}',f'{"Buyer1":<15}','015.00')
    p,out=backend(tmp_path,buy+user_tx('06',amount='000010.00')+end()+user_tx('06',amount='000020.00')+end())
    assert p.returncode==0,p.stderr
    b=Backend();b.readUA(out/'users.txt')
    assert b.userAccounts.find_user('Buyer1').get_credit_cents()==11500


def test_credit_after_refund_in_same_session(tmp_path):
    refund=record('05',f'{"Buyer1":<15}',f'{"Seller1":<15}','000005.00')
    p,out=backend(tmp_path,refund+user_tx('06',amount='000010.00')+end('Admin1','AA'))
    assert p.returncode==0,p.stderr
    b=Backend();b.readUA(out/'users.txt')
    assert b.userAccounts.find_user('Buyer1').get_credit_cents()==11500


def test_cumulative_credit_limit_per_session(tmp_path):
    p,out=backend(tmp_path,user_tx('06',amount='000600.00')+user_tx('06',amount='000400.01')+end())
    assert p.returncode!=0 and not out.exists()


def test_conflicting_distinct_purchases_raise(tmp_path):
    # A well-formed second purchase overdraws the balance after the first.
    first=record('04',f'{"Alpha":<26}',f'{"Seller1":<15}',f'{"Buyer1":<15}','015.00')
    second=record('04',f'{"Legacy":<26}',f'{"Seller1":<15}',f'{"Buyer1":<15}','005.00')
    b=Backend();d=ROOT/'scenarios/initial'
    b.readUA(d/'users.txt');b.readAG(d/'games.txt');b.readGC(d/'collection.txt')
    b.userAccounts.find_user('Buyer1').set_credit_cents(1600)
    f=tmp_path/'merged.txt';f.write_text(first+end()+second+end())
    with pytest.raises(FatalError,match='insufficient'):b.processMDTF(f)


def test_frontend_extreme_money_is_rejected(tmp_path):
    p=run(ROOT/'build/frontend',ROOT/'scenarios/initial/users.txt',ROOT/'scenarios/initial/games.txt',ROOT/'scenarios/initial/collection.txt',tmp_path/'daily.txt',input='login\nSeller1\nsell\nTooLarge\n999999999\nlogout\n')
    assert p.returncode==0
    assert 'invalid price' in p.stdout
    assert (tmp_path/'daily.txt').read_text().startswith('00 ')


def test_frontend_output_failure_nonzero(tmp_path):
    p=run(ROOT/'build/frontend',ROOT/'scenarios/initial/users.txt',ROOT/'scenarios/initial/games.txt',ROOT/'scenarios/initial/collection.txt',tmp_path/'missing/daily.txt',input='login\nBuyer1\nlogout\n')
    assert p.returncode!=0
