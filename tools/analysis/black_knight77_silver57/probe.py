import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-knight77-silver57');binary=Path('results/main-black-20261129-one/runtime/bin/match');out=[]
for name in ['silver64-rook76','pawn75-free']:
 moves=json.load(open('results/black-pawn75-support/'+name+'.json'))['moves'][:40]
 e=Engine(binary,1,512,4,True)
 try:a=e.analyze(moves,18,65,searchmoves=['8i7g','5g5f','1g1f','3g3f'],stop_after=55,multipv=4)
 finally:e.close()
 out.append(dict(name=name,moves=moves,analysis=a));(p/'comparison.json').write_text(json.dumps(out,indent=2)+'\n');print(name,[(c['pv'][0],c['score'],c['depth'],c['pv'][:8]) for c in a['candidates']],flush=True)
