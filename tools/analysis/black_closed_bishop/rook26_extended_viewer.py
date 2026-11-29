import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-closed-bishop-before-pawn76')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
out=p/'rook26-extended'
variants=[('rook26-extended','11手目２六飛から47手目まで','−235','47手目着手前の探索評価（先手視点）。31３九玉〜33２八玉、35２七銀、37３八金、43３七桂。角は保持し、左側の６八銀・７八金は未展開。')]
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
 for folder,title,score,note in variants:
  g=json.loads((p/folder/'continuation.json').read_text());start=10;states=[]
  for n in range(start,len(g['moves'])+1):
   s=snap(g['moves'][:n]);label='分岐前'
   if n>start:
    m=g['moves'][n-1];piece=labels[m[0]] if m[1]=='*' else next(z['label'] for z in states[-1]['pieces'] if z['file']==int(m[0]) and z['rank']==ord(m[1])-96)
    label=('▲' if n%2 else '△')+m[2]+'一二三四五六七八九'[ord(m[3])-97]+piece+('打' if m[1]=='*' else '')+('成' if m.endswith('+') else '')
   states.append(dict(s,ply=n,label=label))
  games.append(dict(title=title,score=score,note=note,states=states));histories.append(g['moves'])
  for r in g['records']:histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in r['analysis']['candidates'])
finally:e.close()
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(out/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>２六飛案：47手目までの指し継ぎ</title><style>body{font-family:system-ui;max-width:950px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}pre{white-space:pre-wrap}</style><h1>２六飛案：47手目までの指し継ぎ</h1><p>11手目２六飛を指定した前回の23手目までの続きを、さらに24手探索しました。以後の指し手はすべて深さ18・定跡OFFの探索です。先手が新米長玉、後手が通常版。main138368a、1スレッド、Hash512MB。短い形の比較で、勝率の検証ではありません。定跡は変更していません。</p><p>47手目まで角交換なし。玉は４八から２八へ移り、右側に金銀と桂を配置しました。左銀・左金の整備はこれからです。６八銀・７八金を含め、形を確認するための短い試行です。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.title+'／探索評価 '+g.score+'。'+g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(out/'review.html').write_text(html);(out/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(out/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
