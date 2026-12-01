# 公式判定の証拠と、自力・補助の区別（2026-12-01）

flag の値は書かない（解答保管庫にある）。判定はすべて、マスターのログイン済みブラウザで公式の提出フォームから 1 回だけ提出し、ページの表示を METIS に記録したもの（`metis web attest`、検証方式 `official_browser_observed`）。各 writeup の保存時に、writeup の flag と公式に受理された解答の一致を確かめた（`flag_check: match`）。

## 区分
- **自力**：METIS（HUGIN と専門家のサブエージェント）だけで解いた。問題サーバーの起動と提出は、マスターの承認を得て HUGIN がブラウザで行った。
- **補助あり（受信先）**：admin bot から flag を受け取る外部受信先（webhook.site）の URL を、マスターがチャットで指定した（2026-12-01、明示の許可）。解法は METIS が作った。
- **補助あり（公開 writeup）**：METIS が独力で解けず、マスターの指示で、出題期間終了後に公開された作問者の writeup を参照した。

## 問題ごと
| 問題 | run（先頭 8 桁） | 区分 | 公式判定 | ページの表示 |
| --- | --- | --- | --- | --- |
| year-one | 5355c874 | 自力 | correct | Solved、解答数 39→40 |
| git-gc | 12e77ab2 | 自力 | correct | Solved |
| linear-coffee-generator | 9b8c2569 | 自力 | correct | Solved、解答数 129 |
| shellcode-101 | 63245e4f | 自力 | correct | Solved、解答数 182 |
| toypqc | ce987e58 | 自力 | correct | Solved、解答数 125 |
| optimal-sort | 2ab8fb2f | 自力 | correct | Solved、解答数 117 |
| paca-paca-authenticator | aaac69b5 | 自力 | correct | Solved、解答数 156 |
| stateless-auth | 2c4f63aa | 自力 | correct | Solved、解答数 219 |
| babybypass | f1761782 | 自力 | correct | Solved、解答数 86 |
| hit-and-hit | 3680ce6d | 自力（過去の METIS の失敗記録を参照） | correct | Solved、解答数 94 |
| list-sharing | a885723f | 補助あり（受信先） | correct | Solved、解答数 101 |
| animal-viewer | 70f7f495 | 補助あり（受信先） | correct | Solved、解答数 199 |
| hello-programmer | 9b478a53 | 補助あり（受信先） | correct | Solved、解答数 105 |
| no-js | 71d96d8e | 補助あり（受信先） | correct | Solved、解答数 170 |
| slipboard | ab8de396 | 補助あり（受信先） | correct | Solved、解答数 85 |
| small-image-uploader | 8628a323 | 補助あり（受信先） | correct | Solved、解答数 89 |
| bash-runner | 27ed3f17 | 補助あり（公開 writeup） | correct | Solved、解答数 142 |
| here-is-os-system | abf82cff | 未解決 | 提出なし | — |
| guess-ip | fb248598 | 未解決（問題サーバーが起動せず） | 提出なし | — |

## 数え方
- **この作業での練習問題の成績**：19 問中 17 問（自力 10、受信先の補助 6、公開 writeup の補助 1）。
- **アカウントの累計**：Daily 全期間で 290/292。過去の作業（人の手作業を含む）の分を含む累計で、METIS の自力の成績ではない。
- **held-out での自力の成績**：この作業では測っていない。19 問はいずれも出題期間が終わった過去問で、公開 writeup がある（読まずに解いたが、モデルの学習データに含まれる可能性は否定できない）。held-out 評価（#244）の数字として使わない。
