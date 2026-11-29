import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-knight77-silver57');rows=[]
for source,ply,pool in [('pawn75-free-plan',43,['5g5f','1g1f','6h5i']),('pawn75-free-plan',45,['6h5g','7e7d','1g1f']),('silver64-rook76-plan',43,['5g5f','3g3f','1g1f'])]:
 moves=json.load(open(p/(source+'.json')))['moves'][:ply-1];e=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,3,True)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=3)
 finally:e.close()
 rows.append(dict(name=source,ply=ply,moves=moves,analysis=a));print(source,ply,[(c['pv'][0],c['score'],c['depth']) for c in a['candidates']],flush=True)
(p/'steps.json').write_text(json.dumps(rows,indent=2)+'\n')
