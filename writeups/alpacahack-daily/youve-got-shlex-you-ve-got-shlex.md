# You've Got Shlex

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | youve-got-shlex |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/youve-got-shlex-you-ve-got-shlex.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | jail, python-eval, sys-modules, blacklist-bypass |
| 問題URL | https://alpacahack.com/daily/challenges/youve-got-shlex |
| METIS run | `129100cec9ad4d2fb77e1236d5c77507` |

## 概要

eval に渡された入力を、__builtins__ を空にし、shlex だけを公開した名前空間で実行する Python jail。ASCII 制限と '_' 禁止があるが、公開された shlex モジュールが import している sys から sys.modules 経由で os に到達し、シェルでフラグを読めた。

## 解析

jail.py は入力を ASCII 限定、'_' 禁止の検査のあと eval(code, {"shlex": shlex, "__builtins__": {}}) で実行する。builtins は空だが、公開された shlex モジュールは属性として sys を保持している。sys.modules は文字列キーで任意のロード済みモジュールを返すため、'os' を文字列で引けば dunder を使わずに os.system に到達できる。os.system の子プロセスは接続済みの stdout(fd 1) に直接書くので、戻り値を print する仕組みがなくても出力が返る。

## 解法

1. 入力を ASCII のみ、かつ '_' を含まない式にする。
2. モジュール参照の連鎖 shlex.sys.modules["os"].system("cat /flag.txt") を送る。
3. jail 側は eval 結果を表示しないが、os.system の子プロセスが stdout に直接書くため、フラグ行が返る。
ソルバーは入力行を送信し、返ってきた出力から Alpaca{...} 形式の行を抽出する。ローカルでは同じ検査と eval を再現し、/tmp に置いた偽フラグを読めることを確認した。

## 使用したスクリプト

- [youve-got-shlex-solver.py](files/youve-got-sh/youve-got-shlex-solver.py)

## 学び・再利用できる手法

- eval の builtins を空にしても、公開モジュールの属性や sys.modules 経由で到達できる場合がある。
- 文字列キーでの辞書参照は '_' 禁止を回避しない正当な参照経路として扱う必要がある。

- **公開モジュールの sys.modules 経由で os に到達**（misc）: eval 名前空間に公開された標準モジュールが sys を属性として持つ場合、sys.modules["os"] で os を取得し system で任意コマンドを実行する。
  - 適用条件: eval の名前空間に標準モジュール（shlex など）があり、その属性に sys が残っている。'_' や dunder の直接使用が禁止されているが文字列キーは許可されている。
- **os.system の子プロセス出力を接続 stdout から回収**（misc）: eval の戻り値が表示されない jail でも、os.system で起動したコマンドは親プロセスの stdout を継承するため、その出力をそのまま受け取れる。
  - 適用条件: jail プロセスの stdout がネットワーク接続やパイプに接続されている。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 12（official_flag_submission_browser ×1, read_only_artifact_analysis ×8, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,206 | `801a9ba1477778e00cc121b11f9248ef15d55a4f515b90532e7ce28654d22f1e` |
| 01-00-youve-got-shlex.tar.gz | 854 | `2264efcf5d3daf89a79695bb683fc6ffb661a6840ccce653a95f3654a08c98cb` |
| .metis-derived/2e988d54bbed4a26b710626a1a64fcc3.bin | 10,240 | `e7804275baa864632b62cb2651fe55b02a86ccb0cbedfebd67ca87e9dc1f863c` |
| .metis-derived/e0b38dbfbf7c4abe8e4b5f2c8b71da74.bin | 297 | `106d9bc460f3b42496785459a0d3b05c76d7190b232062e3312bf50f49ec0990` |
| .metis-remote/d1dd65d89db04268be6c94da0ff86744.recv | 58 | `a0b8747a2a5afcc2c2370e6ecca4f3550e32fc655968993601d0941dc964ce8d` |

### 接続先

- 34.170.146.252:8811

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
