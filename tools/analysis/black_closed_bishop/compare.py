import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-closed-bishop-before-pawn76');g=json.load(open('results/main-black-20261129-one.json'))['games'][0];out=[]
for ply,pool in [(11,['7g7f','6g6f','3i3h','4i5h','1g1f']),(15,['8h3c+','P*8g','6g6f','8h7g','6h7g'])]:
 moves=g['moves'][:ply-1]
 v=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(moves+[m])+'\n' for m in pool),text=True,capture_output=True);assert v.returncode==0,v.stderr
 e=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,len(pool),True)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
 finally:e.close()
 out.append(dict(ply=ply,moves=moves,pool=pool,analysis=a));(p/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 print(ply,[(c['pv'][0],c['score'],c['depth']) for c in a['candidates']],flush=True)
