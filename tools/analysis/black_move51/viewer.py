import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-move51-alternatives')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
variants=[('pawn56','51手目５六歩','−443','52４四銀、53６八角打に54８九角打。55５八金とした後、７八金を角で取られる展開。',51),('pawn65','51手目６五歩','−393','52４五角打が飛車と６七銀を狙う。53２六飛、54６七角成、55同金で７八金が離れ、56８七飛成と侵入される。',51),('rook26','51手目２六飛','−611','52３五角打、53３六飛、54５七角成と進み、55２八玉へ。',51),('knight65','51手目６五桂','−558','７五歩から攻めるが、57３三飛成で飛車を銀と交換し、59７一銀打へ進む。',51),('baseline','前回の51手目５八金','−189','前回の自由探索手順の59手目まで。後に銀交換を支えたが、角打ちで飛車を追われる点はユーザーの懸念。',51),('early-pawn65','参考：43手目から６五歩','−236','別の局面の比較値（６七銀−183との差53）。44４五角打に45７九金とし、46３六角・47同歩で自分の飛車と相手の角を交換。低い配置を保つが、飛車同士の交換ではない。',43)]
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
 for name,title,score,note,start in variants:
  file=Path('results/black-plan-priority/king39-73.json') if name=='baseline' else p/(name+'.json')
  g=json.loads(file.read_text());moves=g['moves'][:59] if name=='baseline' else g['moves'];states=[]
  for n in range(start-1,len(moves)+1):
   s=snap(moves[:n]);label='分岐前'
   if n>=start:
    m=moves[n-1];piece=labels[m[0]] if m[1]=='*' else next(z['label'] for z in states[-1]['pieces'] if z['file']==int(m[0]) and z['rank']==ord(m[1])-96)
    label=('▲' if n%2 else '△')+m[2]+'一二三四五六七八九'[ord(m[3])-97]+piece+('打' if m[1]=='*' else '')+('成' if m.endswith('+') else '')
   states.append(dict(s,ply=n,label=label,specified=n==start and name!='baseline'))
  games.append(dict(title=title,note=note,score=score,states=states));histories.append(moves)
  if name!='baseline':
   for r in g['records']:histories.extend(moves[:r['ply']-1]+c['pv'] for c in r['analysis']['candidates'])
finally:e.close()
for file in ['compare51.json','compare43.json']:
 row=json.loads((p/file).read_text());cs=row['analysis']['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs)
 histories.extend(row['moves']+c['pv'] for c in cs)
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>５八金の代案と、早い６五歩の比較</title><style>body{font-family:system-ui;max-width:1000px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}</style><h1>５八金の代案を比較</h1><p>先手新米長玉／後手通常、main138368a、深さ18・定跡OFF・1スレッド・Hash512MB。51手目の候補を１手だけ指定し、その後８手を自由探索。参考の43手目６五歩は、その後12手を探索しました。定跡変更なし。</p><p>51手目の同時比較（先手視点）：５八金−189／６五歩−393／５六歩−443／６五桂−558／２六飛−611。43手目の比較値は別局面のため、この順位には混ぜません。短い形の確認で、勝敗や棋力を検証したものではありません。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><p id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.title+'／評価 '+g.score+'。'+g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'比較のために指定した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(p/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
