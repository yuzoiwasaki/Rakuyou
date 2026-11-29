import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-hineri-low-formation');moves=json.load(open(p/'free.json'))['moves'][:26];pool=['8i9g','1g1f','3f8f','7g7f','4i5h']
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(moves+[m])+'\n' for m in pool),capture_output=True,text=True);assert r.returncode==0,r.stderr
e=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,len(pool),True)
try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
finally:e.close()
(p/'compare27.json').write_text(json.dumps(dict(moves=moves,pool=pool,analysis=a),indent=2)+'\n')
for c in a['candidates']:print(c['pv'][0],c['score'],c['depth'],' '.join(c['pv'][:10]))
