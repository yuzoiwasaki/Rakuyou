import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/white-gold-family');rows=json.loads((p/'comparison.json').read_text());out=[]
for old in rows:
 if not old['id'].startswith('edge_gold32'):continue
 f=dict(id=old['id'].replace('gold32','rook81'),moves=old['moves'],target='8b8a',pool=['8b8a','4a3b','4a5b','4c4d'])
 e=Engine(Path('results/defense-preference-shadow-one/runtime/bin/match'),1,512,4,True)
 try:a=e.analyze(f['moves'],18,65,searchmoves=f['pool'],stop_after=55,multipv=4)
 finally:e.close()
 cs=a['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs)
 scores={c['pv'][0]:int(c['score']) for c in cs};gap=max(scores.values())-scores[f['target']]
 out.append(dict(f,analysis=a,gap=gap,passes_screen=gap<=50));print(f['id'],scores,gap,flush=True)
 (p/'rook-comparison.json').write_text(json.dumps(out,indent=2)+'\n')
