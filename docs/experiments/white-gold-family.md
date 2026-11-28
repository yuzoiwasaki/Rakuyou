# 銀交換形の金配置を局面群として検証

## 範囲と方法

main5ecd314から分離した実験。先手銀が６五の歩を取って５六へ戻った25手目までを共通手順とし、端歩・４六歩・２八玉・８一飛の有無による4通りを列挙した。共通手順と差分は `test/analysis/white_gold_family_positions.json`、展開・候補比較は `tools/analysis/white_gold_family.py`。実行時の部分一致やワイルドカードは追加しない。

後手新米長玉ON/support10/contact10、実験評価係数すべて0、定跡OFF、1スレッド、Hash512MB。各局面は新規プロセスで深さ18のMultiPVを一回実施、停止55秒。今回の候補絞り込みには候補集合内の最高値から50cp以内を暫定基準にした。受け優先ルールの実装とは独立しており、強さや安全性の保証ではない。全合法手のMultiPVではない。

最初の12比較後、追加候補6局面を無制限候補の深さ18探索でも確認。新しい最善候補が出た2局面では、それを含めたMultiPVをやり直し、３二金の早指しを除外した。飛車が８二に残る端歩入り2局面は追加で８一飛を比較した。実験途中で増やした候補は初期の比較と区別して記録している。

## 最初の比較と追加の飛車比較

|局面ID|対象手|候補集合内の最高値との差|
|---|---|---:|
|early_gold72|6a7b|1|
|early_gold32_4g4f|4a3b|34|
|early_gold32_3i2h|4a3b|23|
|pawn46_gold72|6a7b|109|
|pawn46_gold32_3i2h|4a3b|47|
|pawn46_gold32_3g3f|4a3b|64|
|edge_gold72|6a7b|27|
|edge_gold32_4g4f|4a3b|72|
|edge_gold32_3i2h|4a3b|146|
|actual_gold72|6a7b|0|
|actual_gold32_4g4f|4a3b|10|
|actual_gold32_9g9f|4a3b|49|
|edge_rook81_4g4f|8b8a|0|
|edge_rook81_3i2h|8b8a|16|

earlyの３二金2局面は当初34/23点差だったが、無制限探索で８一飛/１四歩が見つかり、それを含めた比較では両方80点差となったので追加しない。pawn46の７二金は今回109点差だったが既存の採用済み局面であり、今回の比較だけで削除しない。この系統の追加３二金も今回は保留した。

## 登録候補

６局面（７二金2・８一飛2・３二金2）を試験ブランチの定跡に追加し、94→100局面。既存94エントリは変更なし。

|局面ID|対象手|最終比較の差|
|---|---|---:|
|edge_gold72|6a7b|16|
|actual_gold72|6a7b|0|
|actual_gold32_4g4f|4a3b|10|
|actual_gold32_9g9f|4a3b|49|
|edge_rook81_4g4f|8b8a|0|
|edge_rook81_3i2h|8b8a|16|

端歩入りで７二金とした後、先手４六歩→後手８一飛→先手２八玉と、先手２八玉→後手８一飛→先手４六歩の両方が、実戦の形の３二金登録局面へ合流する。ネイティブの定跡応答で両ルートを確認。端歩を無視して広く適用するルールは導入していない。

## 指し継ぎと残る課題

今回の実戦31手目から32７二金・33４六歩・34３二金を指定。その後は定跡OFF、深さ18で12手のみ探索した。35９六歩、36５二玉、37４七金、38３四歩、39２二角成、40同金、41３六歩、42３三角打、43７七角打、44３二金、45６六歩打、46１五歩。金配置は作れるが、５二玉や３四歩から角交換する指し回しはユーザーの目指す形として別途確認が必要。勝敗・強さは検証していない。後続を定跡で固定して問題を隠さない。

## 検証と成果物

- 既存の定跡8テストと今回の合流・範囲2テスト、計10テストが成功（skipなし）。100局面すべての合法性、読み込み、応答を確認。
- 早い３二金を登録しなかった局面は従来の探索に戻る。ただしearly＋４六歩は既存の８一飛定跡に合流するので、その挙動を維持する。
- 88本の局面履歴・読み筋をネイティブ検査で確認（打ち歩詰めを含む）。
- ビューア `results/white-gold-family/review.html`。6局面の着手前後と12手の指し継ぎを収録。JavaScript構文確認済み。
- 比較ログ comparison.json / screened.json / rook-comparison.json、指し継ぎ continuation.json、manifest.json は同じresultsディレクトリ。
- 比較・追加候補確認・指し継ぎ・ビューア用スクリプトも同ディレクトリに保存。実験の詳細スクリプトは本ブランチのtools/analysis/white_gold_family_support/にも保存。

```sh
python3 tools/analysis/white_gold_family.py
python3 -m unittest test.books.test_gold_family test.books.test_operational_shin_book
python3 tools/books/build_operational_shin_book.py --check
```

比較用バイナリは前実験の凍結版（全実験係数0）を使用。ソースの採用部分はmainと同一である。ネイティブ検査器は実験ブランチexperiment/defense-preference-within50のlegal-entry-test由来。生成物・バイナリは追跡しない。mainへの統合時には実験専用ランナー・詳細報告を除き、レビューされた定跡と必要な保守テストを残す。
