import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-before-pawn66')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
variants=[('early-rook26-extended','37手目２六飛を先に入れる','37手目の比較：２六飛−357、元の７七桂−149。初手だけ指定、以後24手を自由探索。６六歩・６七銀を指さず、銀を５九〜４八へ引き付け、３七桂を用意。51手目から飛車は３六に据えたまま。',37),('wait-pawn16','39手目１六歩で待つ','39手目比較：１六歩−189、６六歩−124。その後43手目に６六歩を選ぶ。左銀は６八に残るが、端の応酬と角・銀の交換へ進む。',39),('center-pawn56','39手目５六歩で備える','39手目比較：５六歩−280。後の探索で41６六歩・43６七銀と進み、今回避けたい形に戻る。',39),('baseline','前回の39手目６六歩','前回の手順の51手目まで。角交換・６七銀を経て、51手目５八金へ進む。',39)]
e=UsiEngine(Path('results/main-black-20261129-one/runtime/bin/match'),True,False,1,64,None,0)
def snap(moves):
 e.send('position startpos moves '+' '.join(moves));e.send('d');sf=None
 while True:
  line=e.lines.get(timeout=10);w=line.split()
  if len(w)==4 and '/' in w[0] and w[1] in ('b','w'):sf=' '.join(w[:3])
  if line.startswith('move: '):break
 assert sf
 return dict(state(sf),sfen=sf)
games=[];histories=[]
try:
 for name,title,note,start in variants:
  file=Path('results/black-plan-priority/king39-73.json') if name=='baseline' else p/(name+'.json');g=json.loads(file.read_text());moves=g['moves'][:51] if name=='baseline' else g['moves'];states=[]
  for n in range(start-1,len(moves)+1):
   s=snap(moves[:n]);label='分岐前'
   if n>=start:
    m=moves[n-1];piece=labels[m[0]] if m[1]=='*' else next(z['label'] for z in states[-1]['pieces'] if z['file']==int(m[0]) and z['rank']==ord(m[1])-96)
    label=('▲' if n%2 else '△')+m[2]+'一二三四五六七八九'[ord(m[3])-97]+piece+('打' if m[1]=='*' else '')+('成' if m.endswith('+') else '')
   states.append(dict(s,ply=n,label=label,specified=n==start and name!='baseline'))
  games.append(dict(title=title,note=note,states=states));histories.append(moves)
finally:e.close()
for name in ['early-rook26','early-rook26-extended','wait-pawn16','center-pawn56']:
 g=json.loads((p/(name+'.json')).read_text())
 for r in g['records']:
  assert all(c['depth']==18 for c in r['analysis']['candidates'])
  histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in r['analysis']['candidates'])
for row in json.loads((p/'comparison.json').read_text()):
 cs=row['analysis']['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs);histories.extend(row['moves']+c['pv'] for c in cs)
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>６六歩より前から備える比較</title><style>body{font-family:system-ui;max-width:1000px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}</style><h1>６六歩より前から備える比較</h1><p>先手新米長玉／後手通常、main138368a、深さ18・定跡OFF・1スレッド・Hash512MB。各案の最初の１手だけ指定し、その後は自由探索。定跡変更なし。</p><p>37手目２六飛案は24手、他の新案は12手を指し継ぎました。分岐時点で約200点の評価差があるため、形が好みに近いことと強さの改善は区別します。短い検証で、この先も角交換や飛車追いを避けられる保証ではありません。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><p id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'比較のために指定した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(p/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
