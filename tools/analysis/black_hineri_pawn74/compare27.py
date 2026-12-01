import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-hineri-pawn74');moves=json.load(open(p/'hineri-plan.json'))['moves'][:26];pool=['7g7f','3f7f','3f3c+','3f8f']
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(moves+[m])+'\n' for m in pool),capture_output=True,text=True);assert r.returncode==0,r.stderr
e=Engine(Path('results/main-black-20261201-one/runtime/bin/match'),1,512,4,True)
try:a=e.analyze(moves,18,100,searchmoves=pool,stop_after=90,multipv=4)
finally:e.close()
(p/'compare27.json').write_text(json.dumps(dict(moves=moves,analysis=a),indent=2)+'\n');print([(c['score'],c['pv'][:10]) for c in a['candidates']],flush=True)
