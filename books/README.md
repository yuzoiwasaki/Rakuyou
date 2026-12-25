# 新米長玉定跡

使用する定跡は [shin-yonenaga-book-v1.txt](shin-yonenaga-book-v1.txt) の1つです。
先手112局面・後手58局面に、計172候補手を収録しています。
生成元は [shin-yonenaga-book.json](shin-yonenaga-book.json) です。

## 使用設定

OwnBookをON、BookMaxPlyを52にし、ShinBookFileに`shin-yonenaga-book-v1.txt`を指定します。
ビルド時に定跡ファイルを`bin/`へコピーします。設定の変更後はエンジンを再起動してください。

盤面・持駒・手番が一致すれば手順前後でも使用し、未登録局面は探索します。
対局開始時に右玉とひねり飛車を等確率で選び、先手では選んだ系統と共通の定跡を使います。対応する手がなければ探索に任せ、系統は切り替えません。新しい対局では選び直します。
通常定跡での補完はありません。初手▲4八玉／△6二玉はエンジン側の機能です。

## 再生成・確認

```sh
python3 tools/books/build_operational_shin_book.py --check
```

生成元を編集した場合は、`--check`を外して正式txtを再生成します。
生成元の`route`が`right_king`または`hineri`の手は、その系統だけで使います。省略した手は共通です。
同じ局面には系統ごとに１手だけ登録できます。系統は`usinewgame`で抽選し、`isready`では保持します。`usinewgame`が省略された場合は、エンジン起動時の抽選結果を使います。

合法性・定跡命中・系統選択は次の手順で確認できます。

```sh
make release match shin-book-test
python3 -m unittest discover -s test/books -t .
```
