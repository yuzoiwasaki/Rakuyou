import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-move45-bishop53');moves=json.load(open('results/black-plan-priority/king39-73.json'))['moves'][:44];pool=['1g1f','B*5c','5g5f','6f6e','7g6e','3f2f']
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(moves+[m])+'\n' for m in pool),text=True,capture_output=True);assert r.returncode==0,r.stderr
e=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,len(pool),True)
try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
finally:e.close()
(p/'comparison.json').write_text(json.dumps(dict(moves=moves,pool=pool,analysis=a),indent=2)+'\n')
for c in a['candidates']:print(c['pv'][0],c['score'],c['depth'],' '.join(c['pv'][:10]))
