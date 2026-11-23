# unheard

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | unheard |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:34 JST） |
| Flag | `⟦answer:alpacahack-daily/unheard.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | jail, python, audit-hook, sys.modules, file-descriptor |
| 問題URL | https://alpacahack.com/daily/challenges/unheard |
| METIS run | `3e93622826d94c95993e3d5f10f73520` |

## 概要

Python jail で exec/compile 以外の監査イベントを sys.addaudithook により遮断する構成。フラグファイルは監査フック設定前に開かれて fd として残るため、監査対象外の os.read で残存 fd を読み出して回収する。

## 解析

jail.py は起動時に flag.txt を os.open で開いて fd を保持し、その後 os を del して sys.addaudithook で compile と exec 以外の全イベントを PermissionError にする。監査フックは Python から削除できないが、(1) 既に開いた fd は監査の対象外、(2) del os は名前を消すだけで sys.modules['os'] は残る、(3) sys は exec のグローバルに渡されている、の3点から、sys.modules 経由で os.read を呼べばフックに触れずにファイル内容を読める。

## 解法

1) 入力は input() の1行なので、exec("...\n...") の1行ペイロードを送る。2) ペイロード内で o=sys.modules['os'] を取得し、for f in range(0,16) で o.read(f,300) を試行、OSError は無視。3) 残存 fd のうちフラグファイルの fd が出力に現れ、その行からフラグ形式の文字列を抽出する。ローカル再現（sandbox で監査フック付き jail を実行）では fd 3 の内容として出力されることを確認済み。

## 使用したスクリプト

- [unheard-solver.py](files/unheard/unheard-solver.py)

## 学び・再利用できる手法

- 監査フックは削除不可でも、既存の fd や sys.modules 経由の参照は監査されない
- exec を許可すると、許可されたコードが任意のモジュール属性へ到達できる

- **監査フック付き Python サンドボックスの既存 fd 読み出し**（misc）: sys.addaudithook で制限された Python 環境でも、フック設定前に開いた fd は os.read で読める。モジュールは sys.modules 経由で取得する。
  - 適用条件: 入力を exec/compile 相当で実行でき、秘密ファイルが監査フック設定前に fd として開かれている場合
- **del で隠した名前は sys.modules から再取得可能**（misc）: del os は名前空間からの削除にすぎず、sys.modules['os'] から同じモジュールに到達できる。
  - 適用条件: sys や __builtins__ など、モジュールへの参照経路が残っている場合

## METISの記録

- 期間: 2026-11-23 19:58 JST 〜 2026-11-23 20:34 JST
- 使用アクション数: 16（official_flag_submission_browser ×1, read_only_artifact_analysis ×10, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:34 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,629 | `93847833cf7391693652492bb8d347502adf5029f607de8a20a589ccb99c373f` |
| 01-00-unheard.tar.gz | 1,263 | `3d337c0a5c9bf8df51fe8c5d791f7e8f0c8473e4176a426a8e9e9f8a59a72b8f` |
| .metis-derived/00dd70f98d5d4b90a535fe8643a0761b.bin | 10,240 | `9ff6516bc846a543cdb1d31d811d08a8fb1183fac951dffdaf8c805fe9804bc1` |
| .metis-derived/a2701358d0274e0fa9c3b90389ca14cc.bin | 1,124 | `b7030043e90fe50e22d9771bb4ee42e3a195179d863465dbfda59f55ad090462` |
| .metis-derived/91d63816f3eb403ba9da28410449592e.bin | 25 | `3941a4c6dd4b7d22fca05013da3d97ae4f2689f66224d8773b7031f3577dede3` |
| .metis-remote/9619e075e6874d82a2983b0c258f752c.recv | 2 | `ec4f8e3d1f7cafbdb86e908b6ad83e407ac36a9b3efabd8e24b56d80228be429` |
| .metis-derived/559fb538d73a49b3970d2de6cc18b8e7.bin | 10,240 | `9ff6516bc846a543cdb1d31d811d08a8fb1183fac951dffdaf8c805fe9804bc1` |
| .metis-remote/16da1d2018254e8b86e0af1f64d132f9.recv | 47 | `f316098ab3a772e9196be5f1e563434441539160cf3e80f991d1876ca35a9a78` |

### 接続先

- 34.170.146.252:17053

<sub>METIS writeup — 更新: 2026-11-23 20:34 JST</sub>
