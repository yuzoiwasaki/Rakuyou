import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-move45-bishop53')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
variants=[('bishop53','45手目すぐ５三角打','−358','47手目７五角成で馬を作る。相手の銀に対応して49手目１六飛へ回り、低い金銀配置を保つが、６七銀は残ったまま。'),('pawn65','45手目６五歩を先にする','−230','45手目６五歩だけ指定。51手目５三角打・53手目９七角成は探索。９七馬で８七を支えた後、自分の飛車と相手の角を交換し、57手目５八銀と引く。飛車同士の交換ではない。'),('baseline','前回の45手目１六歩','−249','前回の自由探索手順。飛車先交換後51手目５八金、角打ちで飛車を追われる展開。')]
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
 for name,title,score,note in variants:
  file=Path('results/black-plan-priority/king39-73.json') if name=='baseline' else p/(name+'.json');g=json.loads(file.read_text());moves=g['moves'][:57];states=[]
  for n in range(44,len(moves)+1):
   s=snap(moves[:n]);label='分岐前'
   if n>=45:
    m=moves[n-1];piece=labels[m[0]] if m[1]=='*' else next(z['label'] for z in states[-1]['pieces'] if z['file']==int(m[0]) and z['rank']==ord(m[1])-96)
    label=('▲' if n%2 else '△')+m[2]+'一二三四五六七八九'[ord(m[3])-97]+piece+('打' if m[1]=='*' else '')+('成' if m.endswith('+') else '')
   states.append(dict(s,ply=n,label=label,specified=n==45 and name!='baseline'))
  games.append(dict(title=title,score=score,note=note,states=states));histories.append(moves)
  if name!='baseline':
   for r in g['records']:histories.extend(moves[:r['ply']-1]+c['pv'] for c in r['analysis']['candidates'])
finally:e.close()
row=json.loads((p/'comparison.json').read_text());cs=row['analysis']['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs);histories.extend(row['moves']+c['pv'] for c in cs)
# These are legal explanatory variations only, not played or searched best replies.
hypotheses=[json.loads((p/'pawn65.json').read_text())['moves'][:53]+['4e6g+','7h6g','8b8g+','9g8g'],json.loads((p/'bishop53.json').read_text())['moves'][:45]+['8e8f','5c8f+','8b8f','8g8f']]
histories+=hypotheses
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n');(p/'hypothetical-explanations.json').write_text(json.dumps(hypotheses,indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>１六歩の代わりに５三角を使う構想</title><style>body{font-family:system-ui;max-width:1000px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}</style><h1>45手目１六歩の代案</h1><p>対象は角交換後の45手目。先手新米長玉／後手通常、main138368a、深さ18・定跡OFF・1スレッド・Hash512MB。各案の最初の１手だけ指定し、その後12手は自由探索。定跡変更なし。</p><p>同時比較（先手視点）：６五歩−230／１六歩−249／５三角打−358／２六飛−365／５六歩−435／６五桂−529。短い形の検証であり、勝率や棋力の検証ではありません。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(7)">51手目</button><button onclick="show(9)">53手目</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><p id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.title+'／評価 '+g.score+'。'+g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'比較のために指定した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(p/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
