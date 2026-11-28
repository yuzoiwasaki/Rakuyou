import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/white-gold-keep62');g=json.load(open('results/white-gold-family/continuation.json'));out=[]
for ply,pool in [(36,['6b5b','3c3d','4c4d','2b1c','8a4a','7b8c','5c4b','2c2d']),(38,['3c3d','4c4d','2b1c','8a4a','7b8c','5c4b','2c2d'])]:
 moves=g['moves'][:ply-1]
 v=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(moves+[m])+'\n' for m in pool),text=True,capture_output=True);assert v.returncode==0,v.stderr
 e=Engine(Path('results/defense-preference-shadow-one/runtime/bin/match'),1,512,len(pool),True)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=len(pool))
 finally:e.close()
 out.append(dict(ply=ply,moves=moves,pool=pool,analysis=a));(p/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 print(ply,[(c['pv'][0],c['score'],c['depth']) for c in a['candidates']],flush=True)
