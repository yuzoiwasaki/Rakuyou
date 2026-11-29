import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.analyze_positions import Engine
p=Path('results/black-pawn75-support');base=json.load(open('results/black-plan-priority/king39-extended.json'))['moves'][:36];binary=Path('results/main-black-20261129-one/runtime/bin/match');out=[]
for name,extra,pool,n in [('white38',['7f7e'],None,3),('black39-after-silver64',['7f7e','5c6d'],['3f7f','8i7g','6g6f','3f2f'],4),('white40-after-rook76',['7f7e','5c6d','3f7f'],None,3),('black41-after-silver65',['7f7e','5c6d','3f7f','6d6e'],None,3)]:
 moves=base+extra
 r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input='moves '+' '.join(moves)+'\n',capture_output=True,text=True);assert r.returncode==0,r.stderr
 e=Engine(binary,1,512,n,len(moves)%2==0)
 try:a=e.analyze(moves,18,65,searchmoves=pool,stop_after=55,multipv=n)
 finally:e.close()
 out.append(dict(name=name,moves=moves,analysis=a));(p/'follow.json').write_text(json.dumps(out,indent=2)+'\n')
 print(name,[(c['score'],c['depth'],c['pv'][:10]) for c in a['candidates']],flush=True)
