import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-before-pawn66');base=json.load(open('results/black-plan-priority/king39-extended.json'))['moves'];out=[]
for ply,pool in [(39,['6g6f','5g5f','4g4f','1g1f','3f2f','3f4f','3f1f']),(37,['8i7g','3f2f','5g5f','4g4f','1g1f'])]:
 moves=base[:ply-1]
 r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(moves+[m])+'\n' for m in pool),text=True,capture_output=True);assert r.returncode==0,r.stderr
 e=Engine(Path('results/main-black-20261129-one/runtime/bin/match'),1,512,len(pool),True)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
 finally:e.close()
 out.append(dict(ply=ply,moves=moves,pool=pool,analysis=a));(p/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 print(ply,[(c['pv'][0],c['score'],c['depth']) for c in a['candidates']],flush=True)
