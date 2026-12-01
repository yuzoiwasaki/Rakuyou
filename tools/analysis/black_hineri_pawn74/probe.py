import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-hineri-pawn74');root=json.load(open('results/main-black-20261201-one.json'))['games'][0]['moves'];right=json.load(open('results/black-silver67-first/early-right.json'))['moves'];rows=[];binary=Path('results/main-black-20261201-one/runtime/bin/match')
for name,moves,pool,shin in [('rook13',root[:10]+['2h2f','3a3b'],['6g6f','2f3f','3i3h','9g9f'],True),('early-pawn36',right[:20],['3g3f','4g4f','4i5h'],True),('bishop15',right[:20]+['3g3f'],['3c1e','4c4d','4a3b'],False),('after-bishop15',right[:20]+['3g3f','3c1e'],None,True)]:
 histories=[moves+[m] for m in pool] if pool else [moves]
 r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),capture_output=True,text=True);assert r.returncode==0,r.stderr
 n=len(pool) if pool else 3;e=Engine(binary,1,512,n,shin)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=n)
 finally:e.close()
 rows.append(dict(name=name,moves=moves,analysis=a));(p/'comparison.json').write_text(json.dumps(rows,indent=2)+'\n');print(name,[(c['score'],c['depth'],c['pv'][:9]) for c in a['candidates']],flush=True)
