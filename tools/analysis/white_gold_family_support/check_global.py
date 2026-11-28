import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/white-gold-family');rows=json.loads((p/'comparison.json').read_text());out=[]
for r in rows:
 if not r['passes_screen'] or r['id'].startswith('pawn46') or r['id']=='early_gold72':continue
 e=Engine(Path('results/defense-preference-shadow-one/runtime/bin/match'),1,512,1,True)
 try:g=e.analyze(r['moves'],18,65,stop_after=55)
 finally:e.close()
 best=g['candidates'][0]['pv'][0]
 r['unrestricted']=g
 if best not in r['pool']:
  pool=r['pool']+[best];e=Engine(Path('results/defense-preference-shadow-one/runtime/bin/match'),1,512,len(pool),True)
  try:a=e.analyze(r['moves'],18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
  finally:e.close()
  cs=a['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs)
  scores={c['pv'][0]:int(c['score']) for c in cs};assert set(scores)==set(pool)
  r['expanded']=a;r['gap']=max(scores.values())-scores[r['target']];r['passes_screen']=r['gap']<=50
 out.append(r);(p/'screened.json').write_text(json.dumps(out,indent=2)+'\n');print(r['id'],best,r['gap'],r['passes_screen'],flush=True)
