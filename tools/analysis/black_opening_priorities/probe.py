import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-opening-priorities');base=json.load(open('results/main-black-20261129-two.json'))['games'][0]['moves'];rows=[]
for ply,pool in [(11,['7g7f','2h2f','3i3h','9g9f']),(19,['6h6g','4g4f','4i5h','3g3f']),(29,['5g5f','4i5h','2h2i'])]:
 moves=base[:ply-1]
 r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(moves+[m])+'\n' for m in pool),text=True,capture_output=True);assert r.returncode==0,r.stderr
 e=Engine(Path('results/main-black-20261129-two/runtime/bin/match'),1,512,len(pool),True)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
 finally:e.close()
 rows.append(dict(ply=ply,moves=moves,analysis=a));(p/'comparison.json').write_text(json.dumps(rows,indent=2)+'\n');print(ply,[(c['pv'][0],c['score'],c['depth'],c['pv'][:10]) for c in a['candidates']],flush=True)
