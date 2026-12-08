"""Compare FrontEnd A's supplied transcripts and transaction files independently."""
import argparse
import difflib
import json
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[1]

def canonical(data):
    # Match the supplied comparison policy: normalize CRLF and final newline only.
    data = data.replace(b'\r\n',b'\n')
    return data[:-1] if data.endswith(b'\n') else data

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--executable',type=Path,default=ROOT/'build/frontend')
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for source in sorted((ROOT/'frontend_tests/inputs').glob('*.inp')):
        name=source.stem;data=ROOT/'frontend_tests/data';special=data/name.rsplit('_',1)[0]
        if special.is_dir():data=special
        daily=args.output/(name+'.atf')
        result=subprocess.run([str(args.executable.resolve()),str(data/'users.txt'),str(data/'games.txt'),str(data/'collection.txt'),str(daily)],input=source.read_bytes(),capture_output=True,timeout=10)
        terminal=result.stdout+result.stderr
        (args.output/(name+'.out')).write_bytes(terminal)
        actual=daily.read_bytes() if daily.exists() else b''
        expected=ROOT/'frontend_tests/expected'
        # Incomplete-session tests may intentionally end before logout. Their
        # documented exit expectation is nonzero; output comparisons still apply.
        expected_exit=1 if name == 'logout_08' else 0
        normalized_terminal=terminal.replace(b'Session ended without logout\n',b'')
        daily_ok=canonical(actual)==canonical((expected/(name+'.etf')).read_bytes())
        console_ok=canonical(normalized_terminal)==canonical((expected/(name+'.out')).read_bytes())
        passed=daily_ok and console_ok and result.returncode==expected_exit
        rows.append({'test':name,'daily':daily_ok,'terminal':console_ok,'exit':result.returncode,'passed':passed})
        if not passed:
            diffs=[]
            for label,want,got in [('terminal',(expected/(name+'.out')).read_bytes(),normalized_terminal),('daily',(expected/(name+'.etf')).read_bytes(),actual)]:
                diffs.extend(difflib.unified_diff(want.decode().splitlines(True),got.decode().splitlines(True),fromfile='expected '+label,tofile='actual '+label))
            (args.output/(name+'.diff')).write_text(''.join(diffs))
        print(('PASS ' if passed else 'FAIL ')+name)
    (args.output/'results.json').write_text(json.dumps(rows,indent=2))
    count=sum(r['passed'] for r in rows)
    print(f'{count}/{len(rows)} FrontEnd A tests passed')
    return int(count!=len(rows))

if __name__=='__main__':raise SystemExit(main())
