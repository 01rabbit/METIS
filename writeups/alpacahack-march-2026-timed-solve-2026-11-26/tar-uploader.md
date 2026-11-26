# tar-uploader

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | tar-uploader |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:53 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/tar-uploader.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, tar, symlink, file-upload, python |
| 問題URL | https://alpacahack.com/daily/challenges/tar-uploader |
| METIS run | `a966913d7fd54ae0a9a0c4de4f2caa91` |

## 概要

Python 3.13 でフィルタなしの TarFile.extractall は絶対パスのシンボリックリンクもそのまま作る。flag -> /flag.txt というリンクだけを入れた tar をアップロードし、/static/<uuid>/flag から flag を読んだ。

## 解析

web/app.py の POST /upload（multipart の file フィールド）は static/<uuid4>/ を作り、filter= を付けずに TarFile(fileobj=uploaded_file).extractall(destination) を実行する。イメージは python:3.13.12-slim-trixie で、3.12/3.13 ではフィルタ未指定が fully_trusted 扱い（DeprecationWarning が出るだけ）なので、絶対パスを指すシンボリックリンクがそのまま作られる。data フィルタが既定になるのは3.14から。Flask の /static/<uuid>/<name> は send_from_directory で配信され、safe_join はパス文字列しか見ないので、static 配下のリンクをたどる。flag は nobody が読める /flag.txt にある。

## 解法

make_tar.py で flag -> /flag.txt のシンボリックリンク1つだけを入れた payload.tar を作った（ln -s /flag.txt flag && tar cf payload.tar flag と同じ）。インスタンスを起動し、この tar を multipart で包んだ本文を taru.hex として用意して、metis web request の --data-hex で POST /upload に送った。応答の Successfully uploaded to <UUID> から UUID を取り、GET /static/<UUID>/flag の本文が flag だった。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [make_tar.py](files/tar-uploader/make_tar.py)
- [payload.tar](files/tar-uploader/payload.tar)
- [taru.hex](files/tar-uploader/taru.hex)

## 学び・再利用できる手法

Python 3.14 より前の tarfile は extractall に filter= がないと fully_trusted で、シンボリックリンクが展開先の外を指せる。Flask の静的配信は static 配下のリンクをたどる。

- **フィルタなしの tar 展開に絶対パスのシンボリックリンクを仕込む**（web）: シンボリックリンクだけを入れた tar を展開させ、公開ディレクトリに置かれたリンク経由で任意のファイルを読む。
  - 適用条件: サーバーがアップロードされた tar を filter なし（Python 3.13 以前の既定）で公開ディレクトリに展開し、配信がリンクをたどる場合。

## 参考

- https://alpacahack.com/daily/challenges/tar-uploader

## METISの記録

- 期間: 2026-11-26 17:07 JST 〜 2026-11-26 17:53 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×2, scoped_web_requests ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:53 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-11-26 17:08 JST | proposed | Unfiltered TarFile.extractall (py3.13 default fully_trusted) keeps absolute symlink; /static/<uuid>/flag -> /flag.txt | app.py extractall without filter; local test on py3.12 extracted absolute symlink and read target |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 394,875 | `4fa1451f3b09b738a6b2899d91feecc055fa8e1115a4b6dd0ea07de22d532ae8` |
| 01-00-tar-uploader.tar.gz | 1,927 | `ff49e8c737f75a062030a94332269d3d2ea527304f1949d8c19f52fe202a8b86` |
| .metis-web/09363b31ffa740db8b605b738e34e4e2.bin | 1,635 | `c2c5c69ae94a2d7eb29f94c81e91faf0bf412dfcbaf6cc936b246d15f9c92bab` |
| .metis-web/349caa41e30448fbae829cebb44466b5.bin | 47 | `c643190c86079e07e28be9133b54bca6d3ee289acc41476797d5ace3fca9cd3f` |

<sub>METIS writeup — 更新: 2026-11-26 18:07 JST</sub>
