import json,re,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from tools.analysis.paired_selfplay import UsiEngine
p=Path('results/black-silver67-first')
code=Path('results/early-silver68-review/prepare.py').read_text();exec(code[code.index('labels='):code.index('arms=[];')])
variants=[('early-right','６七銀から右銀・金を優先する順','17６七銀・19３八銀・21４六歩・23４七銀・25５八金・27３六歩・29３七桂・31２九飛を指定。相手と32手目以降は自由探索。39手目には左銀が６七から５六へ進み、41手目に６六角。５六歩は指していません。',17),('baseline','実戦の手順','実戦43手目まで。17３八銀・19６七銀・21１六歩・25３七桂・27２九飛・29５六歩・33５八金・43２七銀。',17)]
e=UsiEngine(Path('results/main-black-20261201-one/runtime/bin/match'),True,False,1,64,None,0)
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
  file=Path('results/main-black-20261201-one.json') if name=='baseline' else p/(name+'.json');g=json.loads(file.read_text());g=g['games'][0] if name=='baseline' else g;moves=g['moves'][:43] if name=='baseline' else g['moves'];states=[]
  for n in range(start-1,len(moves)+1):
   s=snap(moves[:n]);label='分岐前'
   if n>=start:
    m=moves[n-1];piece=labels[m[0]] if m[1]=='*' else next(z['label'] for z in states[-1]['pieces'] if z['file']==int(m[0]) and z['rank']==ord(m[1])-96)
    label=('▲' if n%2 else '△')+m[2]+'一二三四五六七八九'[ord(m[3])-97]+piece+('打' if m[1]=='*' else '')+('成' if m.endswith('+') else '')
   states.append(dict(s,ply=n,label=label,specified=name!='baseline' and n in [17,19,21,23,25,27,29,31]))
  games.append(dict(title=title,note=note,states=states));histories.append(moves)
finally:e.close()
for name in ['early-right']:
 g=json.loads((p/(name+'.json')).read_text())
 for r in g['records']:
  assert all(c['depth']==18 for c in r['analysis']['candidates'])
  histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in r['analysis']['candidates'])
  if r.get('comparison'):
   assert all(c['depth']==18 for c in r['comparison']['candidates'])
   histories.extend(g['moves'][:r['ply']-1]+c['pv'] for c in r['comparison']['candidates'])
for row in json.loads((p/'comparison.json').read_text()):
 cs=row['analysis']['candidates'];assert all(c['depth']==18 and c['score_type']=='cp' and 'bound' not in c.get('raw','') for c in cs);histories.extend(row['moves']+c['pv'] for c in cs)
r=subprocess.run(['results/legal-entry-tools/native-test','bin/params.bin'],input=''.join('moves '+' '.join(m)+'\n' for m in histories),text=True,capture_output=True);assert r.returncode==0,r.stderr
(p/'legality.json').write_text(json.dumps(dict(validated_histories=len(histories)),indent=2)+'\n')
old=Path('results/current-100-review/review.html').read_text();a=old.index('function svg(');svg=old[a:old.index('function show(',a)]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>６七銀を先に、４七銀・５八金を急ぐ</title><style>body{font-family:system-ui;max-width:1000px;margin:auto;padding:20px;background:#faf9f6}svg{width:100%;max-width:540px}button,select{padding:10px;margin:5px}p{line-height:1.7}</style><h1>６七銀を先に、４七銀・５八金を急ぐ</h1><p>先手新米長玉／後手通常、mainc82e321、深さ18・定跡OFF・1スレッド・Hash512MB。候補の先手17〜31手目を指定。相手の応手と32手目以降は自由探索。定跡変更なし。</p><p>17手目６七銀は３八銀より12cp低い比較結果。以後の指定手は、最初の探索で別の手が選ばれた場合にその２手を同じ条件で比較し、今回は指定手が同評価以上でした。短い検証であり、棋力向上を示すものではありません。</p><select id="select" onchange="choose(+this.value)"></select><p id="note"></p><button onclick="show(0)">分岐前</button><button onclick="show(n-1)">←１手</button><button onclick="show(n+1)">１手→</button><button onclick="show(99)">最後</button><h2 id="ply"></h2><p id="specified"></p><div id="board"></div><p id="moves"></p><script>const games=DATA;let selected=0,n=0;SVG
games.forEach((g,i)=>{const o=document.createElement('option');o.value=i;o.textContent=g.title;document.getElementById('select').appendChild(o)});
function choose(i){selected=i;show(0)}function show(i){const g=games[selected];n=Math.max(0,Math.min(g.states.length-1,i));const s=g.states[n];document.getElementById('note').textContent=g.note;document.getElementById('ply').textContent=s.ply+'手目 '+s.label;document.getElementById('specified').textContent=s.specified?'比較のために指定した手です':'';document.getElementById('board').innerHTML=svg(s);document.getElementById('moves').textContent=g.states.slice(1,n+1).map(x=>x.ply+' '+x.label).join(' → ')}show(0);</script>'''
html=html.replace('DATA',json.dumps(games,ensure_ascii=False)).replace('SVG',svg);(p/'review.html').write_text(html);(p/'viewer-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(p/'states.json').write_text(json.dumps(games,ensure_ascii=False)+'\n');print('Validated histories',len(histories))
