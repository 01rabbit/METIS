# ブルーチーム系（ログ解析・SIEM・インシデント対応）の解法の型

対象: 2015〜2026 年の BOTS v1〜v3、CyberDefenders、HTB Sherlocks、BTLO、TryHackMe（SOC 系）、LetsDefend、Magnet CTF などの writeup から、初級〜中級で繰り返し出る型をまとめた。2026-11-29 の防衛省 U-25 大会（運営は VLC セキュリティアリーナ / CYBERGYM）向け。当日は Splunk がない前提なので、SPL には grep / awk / jq / Python 標準ライブラリでの書き方を併記した。

既存カードと重ならないようにした:「evtx を事象 ID で絞る」「evtx を Python で読む」「レジストリのハイブ」「MAC 時刻のタイムライン」「Volatility」「難読化 PowerShell」「olevba」「pcap 上のログイン総当たり」「DNS の問い合わせ名に分割したデータ」の各カード。以下のカードはそれらの続きとして使う。

## 共通の下ごしらえ（カードには数えない）

- evtx を XML / JSON にする: `evtx_dump.py Security.evtx > sec.xml`（python-evtx）、`evtx_dump -o jsonl Security.evtx > sec.jsonl`（Rust 製の omerbenamram/evtx）、Windows なら `wevtutil qe Security.evtx /lf:true /f:xml > sec.xml`。chainsaw の `chainsaw search -t 'Event.System.EventID: =4624' Security.evtx` も使える。
- XML の要点: `<System><EventID>`、`<TimeCreated SystemTime="...Z">`（UTC）、`<EventRecordID>`、`<Computer>`。本文は `<EventData><Data Name="TargetUserName">...</Data>`。名前空間は `http://schemas.microsoft.com/win/2004/08/events/event`。
- Python（標準ライブラリだけ）の雛形。evtx_dump.py の出力は `<Event>` が並ぶだけでルート要素がないので、包んでから読む:

```python
import sys, re, xml.etree.ElementTree as ET
NS = {'e': 'http://schemas.microsoft.com/win/2004/08/events/event'}
raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
raw = re.sub(r'<\?xml[^>]*\?>', '', raw)
root = ET.fromstring('<Events>' + raw + '</Events>')
def events(eid=None):
    for ev in root.iter('{%s}Event' % NS['e']):
        sid = ev.find('e:System/e:EventID', NS).text
        if eid and sid not in eid: continue
        t = ev.find('e:System/e:TimeCreated', NS).get('SystemTime')
        d = {x.get('Name'): (x.text or '') for x in ev.findall('e:EventData/e:Data', NS)}
        yield sid, t, d
```

- jsonl なら: `jq -c 'select(.Event.System.EventID==4624) | .Event.EventData' sec.jsonl`（EventID が `{"#text":..}` の形のときがあるので、先に 1 行 `head -1 | jq .` で構造を見る）。
- Web のログ（Combined Log Format）の列: `$1` IP、`$4` 時刻、`$6` メソッド、`$7` URI、`$9` ステータス、`$10` サイズ。User-Agent は `awk -F'"' '{print $6}'`。

---

### [Forensics] Web のアクセスログで攻撃元 IP とフェーズ（偵察 → 攻撃 → 侵入後）を分ける
- 見分け方: access.log / ssl_access.log / IIS の u_ex*.log が配られ、「攻撃者の IP は」「使ったスキャナは」「最初に成功したのはいつか」と聞かれる。
- 解法: IP ごとの件数と 404 の割合を数え、極端に多い IP を候補にする。その IP の User-Agent で道具（Nikto、gobuster、sqlmap、Acunetix、WPScan、Hydra）を特定する。404 が並ぶ区間を偵察、POST や特殊文字が並ぶ区間を攻撃、200 に変わった直後を侵入とみて境目の時刻を出す。
- コマンドの要点:
  - `awk '{print $1}' access.log | sort | uniq -c | sort -rn | head`
  - `awk '$9==404{print $1}' access.log | sort | uniq -c | sort -rn | head`
  - `awk -F'"' '{print $6}' access.log | sort | uniq -c | sort -rn | head -20`
  - `grep '^203.0.113.5 ' access.log | awk '{print $4,$6,$7,$9,$10}' | less`
  - IIS は先頭の `#Fields:` 行で列の順番が決まる。`grep -m1 '^#Fields' u_ex*.log` で列番号を確かめてから awk に渡す。
  - SPL: `index=web | stats count by clientip | sort -count`。`| stats dc(uri) by clientip` は、awk で IP と URI の組の重複を除いてから IP ごとに数えるのと同じ。
- 落とし穴: リバースプロキシの裏では `$1` がプロキシの IP になる。そのときは X-Forwarded-For の列を見る。攻撃が 2 つの IP に分かれることがある（BOTS v1 では総当たりの IP とログイン後に操作した IP が別だった）。User-Agent は偽装できるので、答えは道具の名前か、UA の文字列そのものかを設問で確かめる。
- 出典: BOTS v1（2016）の writeup https://velog.io/@woounnan/Splunk-Boss-Of-The-SoC-Version-1-Part-2 / CyberDefenders Hammered https://0xmedhat.gitbook.io/whoami/writesup/hammered-cyberdefenders / RACTF 2021 Log Analysis https://ctftime.org/writeup/30795

### [Forensics] アクセスログに残ったブラインド SQLi のペイロードから、抜かれたデータを組み立て直す
- 見分け方: URI に `SUBSTRING(` / `MID(` / `ORD(` / `ASCII(` / `SLEEP(` / `IF(` と、1 ずつ増える位置の番号が大量に並ぶ。UA に sqlmap が出ることもある。「攻撃者が盗んだ値（パスワード・flag）は何か」と聞かれる。
- 解法: URL デコードしてから、位置 N と比較値 M と比較の種類（`>`、`=`、`!=`）を正規表現で取る。真偽はレスポンスのサイズやステータスで分かれるので、2 群に分かれるサイズを見つける。二分探索なら、位置 N の文字は「`>M` が偽になる最小の M」。sqlmap は最後に `!=` で確かめることが多いので、その行の M が答えの文字になる。
- コマンドの要点:
  - `python3 -c "import sys,urllib.parse as u;[print(u.unquote_plus(l),end='') for l in sys.stdin]" < access.log > dec.log`
  - `grep -oiE "(mid|substr(ing)?)\(.*,[0-9]+,1\)\)?(>|=|!=)[0-9]+" dec.log | head`
  - Python（標準ライブラリ）:
    ```python
    import re, collections
    pat = re.compile(r'(?:MID|SUBSTR(?:ING)?)\(.*?,(\d+),1\)\)?\s*(>|!=|=)\s*(\d+).*?" (\d{3}) (\d+)', re.I)
    res = collections.defaultdict(list)
    for l in open('dec.log'):
        m = pat.search(l)
        if m: res[int(m[1])].append((m[2], int(m[3]), int(m[5])))
    # 真のときのサイズ TRUE_SIZE を目で決めて、位置ごとに「>M が偽になる最小の M」を取る
    ```
  - 時間差型のブラインド SQLi は Combined 形式に応答時間が残らない。`%D` / `%T` 付きの形式か、pcap か DB 側のログで時間を見る。
- 落とし穴: `+` と `%20`、二重エンコードを先に戻す。同じ位置を何度も試す（再送、別の表）ので、表名や列名ごとに分けて組み立てる。真偽をサイズで見分けるときは、真偽で同じサイズになる行がないか確かめる。
- 出典: Sequel Dump の writeup https://swammers8.github.io/assets/sequel/writeup / ctftime Exfil（pcap から時間差型を復元）https://ctftime.org/writeup/26250 / LetsDefend Investigate Web Attack https://jjeuribe.github.io/posts/letsdefend-investigate-web-attack/

### [Forensics] Web のログイン総当たりの中から、成功した 1 回をサイズ・ステータス・直後の遷移で見つける
- 見分け方: 同じ IP から `POST /login`、`/wp-login.php`、`/administrator/index.php` が数百回ある。「正しいパスワードは」「何回試したか」「最初に試したパスワードは」と聞かれる。
- 解法: POST の本文が残る形式（Splunk の stream:http、WAF のログ、pcap）なら passwd 系の値を全部取り、件数とユニーク数を出す。成功の 1 回は、レスポンスのサイズやステータスが違う（302 で /admin に飛ぶ、サイズが大きい）か、直後に別 IP からそのパスワードでログイン後のページに入っている行で決める。
- コマンドの要点:
  - 本文がない access.log: `grep 'POST /wp-login.php' access.log | awk '{print $9,$10}' | sort | uniq -c`。1 件だけの組が成功の候補。
  - その後の遷移: `grep -n 'wp-admin' access.log | head` で最初に管理画面に入った時刻を出す。
  - SPL（BOTS v1）: `sourcetype=stream:http form_data=*passwd* | rex field=form_data "passwd=(?<p>[^&]+)" | stats count dc(p)`
  - 同じことを Python で（stream を JSON に書き出してある場合）:
    ```python
    import json, re
    pw = [re.search(r'passwd=([^&]+)', json.loads(l).get('form_data','')) for l in open('http.json')]
    pw = [m[1] for m in pw if m]; print(len(pw), len(set(pw)), pw[0])
    ```
- 落とし穴: 「平均の長さ」「最初の 1 件」は時刻順に並べてから数える（Splunk の既定の表示は新しい順）。URL エンコードされたパスワードは戻してから長さを数える。
- 出典: BOTS v1（2016）https://faresbltagy.gitbook.io/footprintinglabs/cyberdefenders/boss-of-the-soc-v1-lab / BOTS v1 https://velog.io/@woounnan/Splunk-Boss-Of-The-SoC-Version-1-Part-2

### [Forensics] Web shell の特定（アップロードの成功 → 同じパスへの繰り返しのアクセス）
- 見分け方: `upload.php` への POST の後、`/uploads/` や `/images/` の下の `.php`、`.jsp`、`.aspx` に GET や POST が続く。パラメータが `cmd=`、`c=`、`exec=`、China Chopper 系なら POST の本文が `z0=` と Base64。
- 解法: アップロードの応答が 403 から 200 に変わった行を探し、そのファイル名（`image.jpg.php` のような二重拡張子）を取る。そのパスへのアクセスを時刻順に並べ、クエリやレスポンスのサイズから実行したコマンドを読む。ディスクがあるなら Web のルートで最近更新された実行ファイルと、`eval(`、`base64_decode(`、`system(` を grep する。
- コマンドの要点:
  - `grep -E 'POST .*upload' access.log | awk '{print $1,$4,$7,$9}'`
  - `grep -E '/(uploads?|images|files)/[^ ]+\.(php[0-9]?|phtml|jsp|aspx?)' access.log`
  - `grep -oE 'cmd=[^ &"]+' access.log | python3 -c "import sys,urllib.parse as u;[print(u.unquote_plus(l.strip())) for l in sys.stdin]"`
  - ディスク: `find /var/www -newer /var/www/index.php -type f -name '*.php'`、`grep -rlE 'eval\(|assert\(|base64_decode\(|system\(|passthru\(|shell_exec\(' /var/www`
  - Windows の IIS なら、w3wp.exe の子の cmd.exe / powershell.exe（Sysmon 1 の ParentImage）も web shell の証拠になる。
- 落とし穴: 最初に試して失敗したファイル名と、成功したファイル名を混同しない。リバースシェル型の web shell は 1 回のアクセスで終わるので、出ていく通信（宛先 IP とポート）を pcap や Sysmon 3 で見る。
- 出典: CyberDefenders WebStrike（2024）https://zakaria-elomari.github.io/posts/cyberdefenders-webstrike-network-forensics/ / CyberDefenders Tomcat Takeover https://zakaria-elomari.github.io/posts/cyberdefenders-tomcat-takeover-network-forensics/

### [Forensics] アクセスログに残ったセッション ID・トークン・Basic 認証を使って、別の利用者になりすます
- 見分け方: ログに `?sid=`、`PHPSESSID=`、`token=`、`Authorization: Basic` が出る。独自形式で Cookie 列が残っている。admin の操作の行がある。防衛省の大会で出た「アクセスログからのセッション偽造」はこの型。
- 解法: 管理者や特定の利用者の行を探し、その行のセッション値をそのまま Cookie に入れて送る。セッション値が規則的なら（連番、`md5(ユーザー名+時刻)`、Base64 の JSON）、ログの時刻とユーザー名から作り直して、まだ有効な値を作る。
- コマンドの要点:
  - `grep -oE '(PHPSESSID|sid|session|token)=[A-Za-z0-9%._-]+' access.log | sort | uniq -c`
  - `grep -E 'admin|/manage|role=' access.log | grep -oE 'sid=[^ &"]+'`
  - 値の形を見る: `echo VAL | base64 -d`、長さ 32 の 16 進なら MD5 の候補として `echo -n 'admin1700000000' | md5sum` を時刻の前後で回す。
  - 送る: `curl -s -b 'PHPSESSID=VAL' https://target/admin`
  - Basic 認証: `grep -oE 'Basic [A-Za-z0-9+/=]+' log | awk '{print $2}' | base64 -d`
- 落とし穴: ログの時刻はタイムゾーン付き（`+0900`）なので、epoch に直すときに注意する。値を作るときは、秒、ミリ秒、ゼロ埋めなどの書式の違いも試す。接続先は大会で許可されたサーバーだけにする。
- 出典: 防衛省サイバーコンテストの過去問の紹介 https://www.mod.go.jp/j/approach/defense/cyber/c_contest/previous_exam.html / HTB Holmes CTF 2025 The Card（access.log と WAF のログの照合）https://thienguen.gitbook.io/ctf-writeups/ctf/2025/holmes-ctf/the-card

### [Forensics] Linux の auth.log と wtmp で SSH の総当たり・成功・セッションの長さを出す
- 見分け方: auth.log（Debian 系）、secure（RHEL 系）、wtmp / btmp / lastlog が配られる。
- 解法: `Failed password` を IP ごとに数えて攻撃元を決め、同じ IP の `Accepted password` / `Accepted publickey` で成功の時刻とアカウントを取る。セッションの開始と終了は wtmp（`last`）か、auth.log の `session opened` / `session closed` と sshd の PID で対応させる。
- コマンドの要点:
  - `grep 'Failed password' auth.log | grep -oE 'from [0-9.]+' | sort | uniq -c | sort -rn`
  - `grep -E 'Accepted (password|publickey)' auth.log`
  - `grep 'sshd\[2491\]' auth.log`（PID で 1 つのセッションを追う）
  - `last -F -f wtmp`、`utmpdump wtmp`、`lastb -f btmp`
  - Python で wtmp を読む（Linux の x86_64、1 レコード 384 バイト）:
    ```python
    import struct, datetime
    d = open('wtmp','rb').read()
    for i in range(0, len(d), 384):
        r = d[i:i+384]
        typ, pid, line, id_, user, host = struct.unpack('<hxxi32s4s32s256s', r[:332])
        sec, usec = struct.unpack('<ii', r[340:348])
        print(typ, pid, user.strip(b'\0').decode(), host.strip(b'\0').decode(),
              datetime.datetime.utcfromtimestamp(sec))
    ```
- 落とし穴: auth.log の時刻には年がなく、ローカル時刻で書かれている。wtmp は UTC の epoch なので、1 秒ずれることがある（Brutus では auth.log と wtmp で 1 秒違い、設問は wtmp の値）。`Invalid user` と `Failed password for invalid user` は二重に数えない。
- 出典: HTB Sherlock Brutus（2024）https://0xdf.gitlab.io/2024/04/09/htb-sherlock-brutus.html / CyberDefenders Hammered https://0xmedhat.gitbook.io/whoami/writesup/hammered-cyberdefenders

### [Forensics] 侵入後の操作を auth.log の useradd / sudo と .bash_history でたどる
- 見分け方: 「攻撃者が作ったユーザーは」「sudo で実行したコマンドは」「ダウンロードしたスクリプトは」と聞かれる。
- 解法: auth.log の `useradd`、`usermod -aG sudo`、`passwd`、`sudo: ... COMMAND=` を時刻順に並べる。各ユーザーのホームの `.bash_history` を読み、`wget` / `curl` の URL、`chmod +x`、消去（`rm`、`history -c`、`unset HISTFILE`）を拾う。
- コマンドの要点:
  - `grep -E 'useradd|usermod|groupadd|passwd\[|new user|new group' auth.log`
  - `grep 'COMMAND=' auth.log | sed 's/.*COMMAND=//' `
  - `cat /home/*/.bash_history /root/.bash_history | grep -nE 'wget|curl|chmod|nc |bash -i|base64|crontab|ssh-keygen'`
  - `HISTTIMEFORMAT` が設定されていると `#1700000000` の行が挟まる: `awk '/^#[0-9]+$/{t=substr($0,2); next}{print strftime("%F %T",t), $0}' .bash_history`（gawk）
  - `/etc/passwd` で UID 0 の別名や、後から足された行: `awk -F: '$3==0' passwd`、`tail passwd`
  - dpkg.log / apt の history.log で入れられた道具（nmap など）も見る。
- 落とし穴: .bash_history には通常は時刻がない。時刻は auth.log の sudo や wtmp のセッションから推定する。ユーザーの作成は sudo を通すと `COMMAND=/usr/sbin/useradd` と `useradd[PID]: new user` の 2 行になる。
- 出典: CyberDefenders Hacked https://0xmedhat.gitbook.io/whoami/writesup/hacked-cyberdefenders / HTB Sherlock Brutus https://0xdf.gitlab.io/2024/04/09/htb-sherlock-brutus.html

### [Forensics] Linux の永続化（cron、systemd、authorized_keys、.bashrc、rc.local）
- 見分け方: ディスクイメージかトリアージの収集物があり、「再起動後も残る仕組みは」「バックドアの実行ファイルのパスは」と聞かれる。
- 解法: 決まった場所を順に見る。`/etc/crontab`、`/etc/cron.*/`、`/var/spool/cron/crontabs/*`、`/etc/systemd/system/*.service` と `*.timer`、`~/.ssh/authorized_keys`、`~/.bashrc` / `~/.profile`、`/etc/rc.local`、`/etc/ld.so.preload`、`/etc/profile.d/`。syslog の `CRON[...]: (user) CMD (...)` で実際に動いた記録も取る。
- コマンドの要点:
  - `ls -la --time-style=full-iso etc/cron* var/spool/cron/crontabs/ etc/systemd/system/`
  - `grep -rhE 'ExecStart' etc/systemd/system/ lib/systemd/system/ | sort | uniq -c | sort -n | head`（数の少ないものが怪しい）
  - `grep 'CRON\[' syslog | grep CMD | sed 's/.*CMD //' | sort | uniq -c`
  - `cat root/.ssh/authorized_keys home/*/.ssh/authorized_keys`（コメント欄の `user@host` が攻撃者の手がかりになる）
  - `find . -newermt '2024-03-06' ! -newermt '2024-03-07' -type f 2>/dev/null | grep -vE '^./(proc|sys)'`
- 落とし穴: 正規のパッケージのサービスに紛れた名前（`systemd-network-check.service` など）に注意する。SSH 鍵による永続化は auth.log では `Accepted publickey` として出る。MITRE の ID は cron が T1053.003、systemd が T1543.002、SSH の鍵が T1098.004。
- 出典: CyberDefenders Exfiltrated https://cyberdefenders.org/walkthroughs/exfiltrated/ / Elastic の Linux 永続化の解説 https://www.elastic.co/security-labs/primer-on-persistence-mechanisms

### [Forensics] Windows のログオン 4624 を LogonType と TargetLogonId で読み、RDP・ネットワーク・Pass-the-Hash を分ける
- 見分け方: Security.evtx から「攻撃者がログオンした方法は」「RDP の接続元 IP は」「そのセッションでの操作は」と聞かれる。
- 解法: 4624 の LogonType で手段を分ける（2 対話、3 ネットワーク（SMB、PsExec）、5 サービス、7 ロック解除、9 NewCredentials（runas /netonly、mimikatz の sekurlsa::pth）、10 RDP、11 キャッシュ）。成功したログオンの TargetLogonId を、4634 / 4647（ログオフ）、4672（特権の付与）、4688 の SubjectLogonId と結んで、そのセッションの操作を集める。RDP は TerminalServices-RemoteConnectionManager の 1149 と LocalSessionManager の 21 / 24 / 25 でも裏を取る。
- コマンドの要点:
  - evtx の XML の要点: `TargetUserName`、`TargetDomainName`、`LogonType`、`IpAddress`、`WorkstationName`、`TargetLogonId`、`LogonProcessName`（`User32` は RDP / 対話、`NtLmSsp` はネットワーク、`seclogo` は type 9）、`AuthenticationPackageName`。
  - 雛形の `events` を使って:
    ```python
    for eid,t,d in events({'4624'}):
        if d['LogonType'] in ('3','9','10'):
            print(t, d['LogonType'], d['TargetUserName'], d['IpAddress'], d['TargetLogonId'], d['LogonProcessName'])
    ```
  - 4625 の失敗の理由: `SubStatus` が 0xC000006A は誤ったパスワード、0xC0000064 は存在しないユーザー、0xC0000234 はロックアウト。パスワードスプレーは、1 つの IP から多くのユーザー名に少ない回数ずつ失敗する形になる。
  - SPL: `EventCode=4624 Logon_Type=10 | stats count by src_ip, user`。grep で済ませるなら `evtx_dump -o jsonl | jq -r 'select(.Event.System.EventID==4624 and .Event.EventData.LogonType==10) | [.Event.EventData.IpAddress,.Event.EventData.TargetUserName]|@tsv' | sort | uniq -c`
- 落とし穴: NLA が有効な RDP では、type 10 の前に type 3 の 4624 が出る。PtH は type 9 か、type 3 で NTLM になる。マシンアカウント（`$` で終わる名前）と `ANONYMOUS LOGON` を先に除く。
- 出典: HTB Sherlock Logjammer（2024）https://0xdf.gitlab.io/2024/05/16/htb-sherlock-logjammer.html / HTB Sherlock Latus（RDP の痕跡）https://jaybird1291.github.io/blog-cyber/posts/latus

### [Forensics] アカウントの作成と特権グループへの追加（4720 / 4722 / 4724 / 4732 / 4728）
- 見分け方: 「攻撃者が作ったアカウントは」「どのグループに入れたか」「誰が作ったか」と聞かれる。
- 解法: 4720（作成）の TargetUserName が新しいアカウント、SubjectUserName が作った側。続く 4722（有効化）、4724（パスワードのリセット）、4732（ローカルグループへの追加、Administrators や Remote Desktop Users）、4728 / 4756（ドメインのグローバル / ユニバーサルグループへの追加）を時刻順に並べる。4688 / Sysmon 1 の `net user X /add`、`net localgroup administrators X /add` と照らし合わせる。
- コマンドの要点:
  - `for eid,t,d in events({'4720','4722','4724','4726','4732','4728','4756'}): print(t,eid,d.get('SubjectUserName'),d.get('TargetUserName'),d.get('MemberSid'),d.get('MemberName'))`
  - Linux 側: `grep -E 'net(1)?(\.exe)? (user|localgroup|group)' cmdlines.txt`
  - SPL: `EventCode IN (4720,4732) | table _time EventCode SubjectUserName TargetUserName MemberSid`
- 落とし穴: 4732 / 4728 の TargetUserName はグループ名で、追加されたアカウントは MemberSid（または MemberName）に入る。SID しかないときは、4720 の TargetSid と突き合わせて名前に戻す。消したアカウントは 4726。
- 出典: HTB Sherlock Logjammer https://0xdf.gitlab.io/2024/05/16/htb-sherlock-logjammer.html / CyberDefenders Hammered（Linux 版の useradd の照合）https://chickenloner.github.io/Write_It_UP/CyberDefenders/CyberDefenders%20-%20CyberRange/%5BCyberDefenders%20Write-up%5D%20Hammered.html

### [Forensics] プロセス作成（4688 / Sysmon 1）の親子関係と CommandLine から、最初の実行を見つける
- 見分け方: Sysmon の evtx（Microsoft-Windows-Sysmon/Operational）か、4688 が有効な Security.evtx がある。「マルウェアの実行ファイルは」「親プロセスは」「ハッシュは」と聞かれる。
- 解法: 怪しい親子の組（`WINWORD.EXE → powershell.exe`、`w3wp.exe → cmd.exe`、`explorer.exe → ダウンロードフォルダの exe`、`wmiprvse.exe → powershell.exe`）を探す。見つけたら ProcessGuid / ParentProcessGuid でつなげて木にし、その下の子孫を全部挙げる。Sysmon 1 の Hashes 列から SHA256 / MD5 / IMPHASH を取る。
- コマンドの要点:
  - Sysmon 1 の XML の要点: `Image`、`CommandLine`、`ParentImage`、`ParentCommandLine`、`User`、`ProcessGuid`、`ParentProcessGuid`、`Hashes`（`SHA256=...,MD5=...,IMPHASH=...`）、`CurrentDirectory`。
  - 4688 の要点: `NewProcessName`、`CommandLine`（ポリシーで有効なときだけ）、`ParentProcessName`（Win10 以降）、`SubjectLogonId`。
  - 木にする:
    ```python
    import collections
    kids = collections.defaultdict(list); info = {}
    for eid,t,d in events({'1'}):
        info[d['ProcessGuid']] = (t, d['Image'], d['CommandLine'])
        kids[d['ParentProcessGuid']].append(d['ProcessGuid'])
    def tree(g, n=0):
        print('  '*n, *info.get(g, ('?',g,'')))
        for k in kids[g]: tree(k, n+1)
    ```
  - 珍しい実行ファイルを数える: `jq -r 'select(.Event.System.EventID==1)|.Event.EventData.Image' sysmon.jsonl | sort | uniq -c | sort -n | head`
  - SPL: `EventCode=1 | stats count by ParentImage Image | sort count`
- 落とし穴: PID は使い回されるので、つなぐのは ProcessGuid にする。Sysmon 5（プロセスの終了）や Sysmon 2（ファイルの作成時刻の変更、タイムストンプ）も同じ Image で出る。Unit42 では偽の UltraVNC が自分の作成時刻を書き換えていた。
- 出典: HTB Sherlock Unit42（2024）https://0xdf.gitlab.io/2024/04/11/htb-sherlock-unit42.html / Unit42 の jq での解法 https://kinjih.github.io/en/posts/htb+sherlock+unit42+writeup/ / BOTS v3 https://0xv1n.github.io/posts/botsv3

### [Network] Sysmon 3 / 22 と DNS のログから、プロセスごとの通信先・C2 のドメイン・DNS トンネルを出す
- 見分け方: 「マルウェアが接続した IP は」「解決したドメインは」と聞かれる。pcap がなくても Sysmon 3（ネットワーク接続）と 22（DNS の問い合わせ）が残っている。BOTS v2 では stream:dns から DNS 経由の持ち出しを探す問題が出た。
- 解法: 怪しいプロセスの Image で 3 と 22 を絞り、DestinationIp / DestinationPort と QueryName / QueryResults を取る。DNS ログ全体では、親ドメインごとにユニークなサブドメインの数と、サブドメインの長さの最大値を数え、外れ値をトンネルの候補にする。中身の組み立ては既存の「DNS の問い合わせ名に分割したデータ」のカードに進む。
- コマンドの要点:
  - Sysmon 3 の要点: `Image`、`DestinationIp`、`DestinationPort`、`DestinationHostname`、`Initiated`、`SourceIp`。Sysmon 22 の要点: `QueryName`、`QueryResults`（`type: 5 cname;::ffff:1.2.3.4;` の形）、`Image`。
  - `for eid,t,d in events({'3','22'}): print(t,eid,d['Image'],d.get('DestinationIp') or d.get('QueryName'),d.get('DestinationPort',''))`
  - Zeek の dns.log で外れ値を出す:
    ```bash
    zeek-cut query < dns.log | awk -F. 'NF>2{d=$(NF-1)"."$NF; s=substr($0,1,length($0)-length(d)-1); n[d]++; if(length(s)>m[d])m[d]=length(s)} END{for(d in n) print n[d], m[d], d}' | sort -rn | head
    ```
  - SPL（BOTS v2）: `sourcetype=stream:dns | eval len=len(query) | stats dc(query) max(len) by src_ip`。
- 落とし穴: Sysmon 22 は DNS をキャッシュから返したときにも出るが、Sysmon 3 は設定（構成ファイル）で除外されていることが多い。ブラウザのプロセスの通信は正常なものが多いので、Image でまず絞る。
- 出典: HTB Sherlock Unit42 https://0xdf.gitlab.io/2024/04/11/htb-sherlock-unit42.html / BOTS v2（2017）https://samsclass.info/50/proj/botsv2.htm / Splunk の DNS 持ち出しの探索（BOTS v1 のデータ）https://www.splunk.com/en_us/blog/security/detect-hunt-dns-exfiltration.html

### [Forensics] Sysmon 11 / 15 と Zone.Identifier で、落とされたファイルとダウンロード元の URL を出す
- 見分け方: 「マルウェアはどこから来たか（Dropbox、Google Drive など）」「最初に作られたファイルは」と聞かれる。
- 解法: Sysmon 11（FileCreate）の TargetFilename と Image で、ブラウザやメールのプロセスが作ったファイルを挙げる。Sysmon 15（FileCreateStreamHash）の Contents に Zone.Identifier の ADS の中身が入り、`HostUrl=` と `ReferrerUrl=` からダウンロード元が分かる。ディスクがあるなら `ファイル名:Zone.Identifier` の ADS を直接読む。
- コマンドの要点:
  - `for eid,t,d in events({'11','15'}): print(t,eid,d['Image'],d['TargetFilename'],d.get('Contents',''))`
  - `jq -r 'select(.Event.System.EventID==15)|.Event.EventData|[.TargetFilename,.Contents]|@tsv' sysmon.jsonl`
  - ADS: `fls -r image.dd | grep Zone.Identifier` → `icat image.dd INODE-128-4`、Windows では `Get-Content file.exe -Stream Zone.Identifier`
  - ZoneId=3 はインターネット由来。ブラウザの履歴（既存の「ブラウザの履歴（SQLite）を読む」カード）で照合する。
- 落とし穴: Sysmon 11 はファイルを上書きしたときには出ないことがある。ダウンロード中は `.crdownload` / `.part` の名前で作られ、後から改名されるので、改名後の名前も追う。
- 出典: HTB Sherlock Unit42（Dropbox 由来）https://krypten.github.io/ctf-workbook/htb/sherlock/very_easy/unit42.html / HTB Sherlock Unit42 https://0xdf.gitlab.io/2024/04/11/htb-sherlock-unit42.html

### [Forensics] PowerShell のログ（4104 / 4103 / 400 / ConsoleHost_history）から実行したコマンドを集めて、-enc をデコードする
- 見分け方: Microsoft-Windows-PowerShell/Operational.evtx、Windows PowerShell.evtx、`ConsoleHost_history.txt` がある。Sysmon 1 の CommandLine に `-enc`、`-e`、`-EncodedCommand` と長い Base64 がある。
- 解法: 4104 の ScriptBlockText を時刻順に並べる。長いスクリプトは ScriptBlockId が同じで MessageNumber / MessageTotal に分かれるので、番号順につなぐ。400 の HostApplication には起動時のコマンドラインが丸ごと残る。`-enc` の値は UTF-16LE を Base64 にしたものなので、デコード後に UTF-16LE として読む。さらに中の難読化をはがすのは既存の「難読化スクリプト」カードの手順で。
- コマンドの要点:
  - `echo 'SQBFAFgA...' | base64 -d | iconv -f UTF-16LE -t UTF-8`
  - Python: `base64.b64decode(s).decode('utf-16-le')`
  - 4104 をつなぐ:
    ```python
    import collections
    blk = collections.defaultdict(dict); first = {}
    for eid,t,d in events({'4104'}):
        bid = d['ScriptBlockId']; blk[bid][int(d['MessageNumber'])] = d['ScriptBlockText']; first.setdefault(bid, t)
    for bid in sorted(blk, key=first.get):
        print('==', first[bid], bid); print(''.join(blk[bid][k] for k in sorted(blk[bid])))
    ```
  - 全部の Base64 らしい塊を拾う: `grep -oE '[A-Za-z0-9+/]{40,}={0,2}' ps.xml | sort -u`
  - 履歴: `%APPDATA%\Microsoft\Windows\PowerShell\PSReadLine\ConsoleHost_history.txt`（時刻はなく、上から古い順）
  - SPL: `EventCode=4104 | table _time ScriptBlockText`。Splunk の検出ルールと同じことを grep でやるなら `grep -iE '\-(e|en|enc|enco|encodedcommand)\s+[A-Za-z0-9+/=]{20,}'`
- 落とし穴: `-e`、`-ec`、`-encod` など、前方一致の短縮形がすべて有効。Base64 の文字列にエスケープ（`^`）や改行が混ざっていたら取り除いてからデコードする。4104 の Warning レベルの記録は、自動で「怪しい」と判定されたものだけなので、Verbose の記録も見る。
- 出典: TryHackMe Boogeyman 1（2023）https://kimbakis.github.io/writeups/tryhackme/boogeyman1.html / TryHackMe Boogeyman 3 https://aisha-x.github.io/posts/Boogeyman-3 / TryHackMe PS Eclipse（Splunk）https://chickenloner.github.io/Write_It_UP/TryHackMe/THM%20Blue%20Teaming/%5BTHM%20Write-up%5D%20PS%20Eclipse.html

### [Forensics] Windows の永続化をイベントログで見つける（7045 / 4697 サービス、4698 タスク、Sysmon 13 の Run キー）
- 見分け方: 「攻撃者が作ったスケジュールタスクの名前は」「サービスのパスは」「再起動後に動く仕組みは」と聞かれる。
- 解法: System.evtx の 7045（サービスのインストール）の ServiceName / ImagePath、Security の 4697、4698（タスクの作成）の TaskName と TaskContent、4699（タスクの削除）、TaskScheduler/Operational の 106 / 200 / 201 を見る。レジストリの Run キーは Sysmon 13（値の設定）の TargetObject と Details で取る。ハイブ本体を読むのは既存の「レジストリのハイブ」カードで。
- コマンドの要点:
  - 7045 の要点: `ServiceName`、`ImagePath`、`ServiceType`、`StartType`、`AccountName`。PsExec は `PSEXESVC`、Cobalt Strike の既定はランダムな 7 文字に `\\127.0.0.1\ADMIN$\xxx.exe` や `%COMSPEC% /b /c start /b /min powershell -nop -w hidden -encodedcommand`。
  - 4698 の TaskContent はタスクの XML がエスケープされて入っているので、`html.unescape` してから `<Command>` と `<Arguments>` を取る:
    ```python
    import html, re
    for eid,t,d in events({'4698','4702'}):
        x = html.unescape(d['TaskContent'])
        print(t, d['TaskName'], re.findall(r'<Command>(.*?)</Command>', x), re.findall(r'<Arguments>(.*?)</Arguments>', x))
    ```
  - `for eid,t,d in events({'13'}): ` で `TargetObject` に `\CurrentVersion\Run` / `RunOnce` / `Winlogon\Shell` / `Userinit` / `Image File Execution Options` を含むものを出す。
  - SPL: `EventCode=7045 | table _time ServiceName ImagePath`、`EventCode=4698 | rex field=TaskContent "<Command>(?<cmd>[^<]+)"`
- 落とし穴: タスクは作った後に消されることがあるので、4698 と 4699 の両方を見る。ServiceName と表示名（DisplayName）は違うことがあり、設問がどちらを聞いているか確かめる。MITRE は 4698 が T1053.005、7045 が T1543.003、Run キーが T1547.001。
- 出典: HTB Sherlock GhostTrace https://dev.to/aynura_agamirzayeva/hack-the-box-sherlock-ghosttrace-1lip / HTB Sherlock Logjammer https://0xdf.gitlab.io/2024/05/16/htb-sherlock-logjammer.html / HTB Holmes CTF 2025 The Enduring Echo https://josephelbert.github.io/posts/htb-holmes-ctf-2025-the-enduring-echo

### [Forensics] 認証情報の窃取（LSASS のダンプ、mimikatz、SAM / NTDS のコピー）の痕跡
- 見分け方: 「LSASS をダンプしたプロセスは」「ダンプの出力先は」「使った道具は」と聞かれる。
- 解法: Sysmon 10（ProcessAccess）で TargetImage が lsass.exe のものを出し、SourceImage と GrantedAccess（0x1010、0x1410、0x1FFFFF など）を見る。Sysmon 1 / 4688 で `procdump -ma lsass`、`rundll32 comsvcs.dll, MiniDump`、`sekurlsa::logonpasswords`、`privilege::debug`、`reg save HKLM\SAM`、`ntdsutil "ac i ntds" ifm`、`vssadmin create shadow` を探す。Sysmon 11 で `.dmp` の作成先を取る。ダンプのファイルそのものがあれば pypykatz で中身を読む。
- コマンドの要点:
  - `for eid,t,d in events({'10'}): ` で `d['TargetImage'].lower().endswith('lsass.exe')` のものの `SourceImage`、`GrantedAccess`、`CallTrace` を出す（CallTrace に `dbghelp.dll` / `dbgcore.dll` / `UNKNOWN` があるとダンプの可能性が高い）。
  - `grep -iE 'sekurlsa|lsadump|privilege::debug|comsvcs|MiniDump|procdump|ntdsutil|reg(\.exe)? save' cmdlines.txt`
  - DCSync: 4662 で Properties に `1131f6aa-9c07-11d1-f79f-00c04fc2dcd2` / `1131f6ad-9c07-11d1-f79f-00c04fc2dcd2` があり、SubjectUserName が DC 以外のアカウント。
  - ダンプがある: `pypykatz lsa minidump lsass.DMP`（サンドボックス内で）
  - SPL: `EventCode=10 TargetImage=*lsass.exe | stats count by SourceImage GrantedAccess`
- 落とし穴: セキュリティ製品や svchost.exe も LSASS を正常に開くので、SourceImage の一覧から正常なものを除く。mimikatz の実行ファイルは名前を変えられていることが多いので、ファイル名でなくコマンドの文字列とハッシュで見る。4663 はオブジェクトの監査（SACL）を設定しないと出ない。
- 出典: HTB Windows Event Logs & Finding Evil の演習 https://jjeuribe.github.io/posts/hackthebox-windows-event-logs-and-finding-evil-skill-assessment/ / TryHackMe Detecting LSASS Memory Dumping https://tryhackme.com/room/detectinglsassmemorydumping / Splunk の LSASS アクセスの探索 https://www.splunk.com/en_us/blog/security/you-bet-your-lsass-hunting-lsass-access.html

### [Forensics] Kerberoasting（4769 の RC4）と AS-REP Roasting（4768 の事前認証なし）を DC のログで見つける
- 見分け方: DC の Security.evtx がある。「Kerberoasting された SPN は」「攻撃元の IP は」と聞かれる。
- 解法: 4769 のうち TicketEncryptionType が 0x17（RC4）、Status が 0x0、ServiceName が `krbtgt` でも `$` で終わる名前でもないものを残す。同じ IP から短い時間に多数の SPN を要求していれば確定。AS-REP Roasting は 4768 の PreAuthType が 0。
- コマンドの要点:
  - ```python
    for eid,t,d in events({'4769'}):
        if d['TicketEncryptionType']=='0x17' and d['Status']=='0x0' and not d['ServiceName'].endswith('$') and d['ServiceName']!='krbtgt':
            print(t, d['TargetUserName'], d['ServiceName'], d['IpAddress'])
    ```
  - `jq -r 'select(.Event.System.EventID==4769)|.Event.EventData|select(.TicketEncryptionType=="0x17")|[.ServiceName,.IpAddress]|@tsv' sec.jsonl | sort | uniq -c`
  - SPL: `EventCode=4769 Ticket_Encryption_Type=0x17 Service_Name!="*$" | stats count by src_ip Service_Name`
  - 同じ端末の PowerShell ログに `Invoke-Kerberoast`、`Rubeus kerberoast`、`GetUserSPNs` が残ることが多い（Campfire-1 は DC のログと端末のログの 2 つが配られた）。
- 落とし穴: IpAddress は `::ffff:172.17.79.129` の形なので、`::ffff:` を外して答える。4769 の TargetUserName は「チケットを要求したアカウント」で、狙われたのは ServiceName の方。
- 出典: HTB Sherlock Campfire-1（2024）https://j1ndosh.github.io/Hack-The-Box/Sherlocks/DFIR/Campfire-1 / Campfire-1 https://05t3.github.io/posts/Campfire-1/ / HTB の Kerberoasting の検知の解説 https://www.hackthebox.com/blog/kerberoasting-attack-detection

### [Forensics] ログの消去（1102 / 104）と、消された区間の推定
- 見分け方: 「攻撃者がログを消した時刻は」「消したアカウントは」と聞かれる。evtx の期間が途中で途切れている。
- 解法: Security の 1102（監査ログの消去）と System の 104（ほかのチャネルの消去）を探し、SubjectUserName と時刻を取る。4688 / Sysmon 1 の `wevtutil cl`、`Clear-EventLog`、`Remove-EventLog` と照合する。EventRecordID の飛びや、最初の記録の時刻から、消された区間を推定する。
- コマンドの要点:
  - `for eid,t,d in events({'1102','104'}): print(t,eid,d)`（1102 は UserData の下に `LogFileCleared` として入るので、EventData でなく `UserData` の子を読む必要がある。XML を `grep -A8 '<EventID>1102'` で直接見るのが早い）
  - `grep -iE 'wevtutil(\.exe)? +cl|Clear-EventLog|Remove-EventLog|auditpol' cmdlines.txt`
  - EventRecordID の飛び: `grep -oE '<EventRecordID>[0-9]+' sec.xml | cut -d'>' -f2 | awk 'NR>1 && $1!=p+1{print p" -> "$1} {p=$1}'`
  - Linux 版: `wc -l`、`last` の空白、`utmpdump` で 0 のレコード、`.bash_history` が `/dev/null` へのシンボリックリンク。
- 落とし穴: 1102 は消した直後の新しいログの先頭に残るので、消された後のファイルの最初の記録になる。Sysmon のログは別に残っていることが多いので、消されたのが Security だけならほかのチャネルで続きを追う。MITRE は T1070.001。
- 出典: HTB Sherlock Logjammer https://g0ldf15h.github.io/posts/htb/sherlock/logjammer / HTB Sherlock Logjammer https://0xdf.gitlab.io/2024/05/16/htb-sherlock-logjammer.html

### [Forensics] メールの Received ヘッダを下から読んで、本当の送信元 IP と経路を出す
- 見分け方: `.eml` / `.msg` / テキストのヘッダが配られ、「送信元の IP は」「最初のメールサーバーは」「何台を経由したか」と聞かれる。防衛省の大会で出た型。
- 解法: Received は通るたびに上に足されるので、下から上へ読む。一番下の `from 名前 (helo) [IP]` が送信元に近い。各段の `by` が次の段の `from` と一致するかを見て、つながらない段（偽造された Received）を見つける。X-Originating-IP、X-Sender-IP、X-Mailer、Message-ID のドメインも記録する。
- コマンドの要点:
  - Python（標準ライブラリ）:
    ```python
    import email, email.policy, re
    m = email.message_from_binary_file(open('mail.eml','rb'), policy=email.policy.default)
    for i, r in enumerate(reversed(m.get_all('Received', []))):
        r = ' '.join(r.split())
        print(i, re.findall(r'\[(\d+\.\d+\.\d+\.\d+|[0-9a-f:]+)\]', r), r[:200])
    for h in ('From','Return-Path','Reply-To','Sender','Message-ID','X-Originating-IP','X-Mailer','Date'): print(h, m.get(h))
    ```
  - ヘッダだけ取る: `sed '/^$/q' mail.eml`、折り返し行をつなぐ: `awk '/^[ \t]/{printf " %s",$0;next}{printf "\n%s",$0}' mail.eml | grep -i '^Received'`
  - `.msg` は `msgconvert` / `extract_msg` で eml にする。
- 落とし穴: 一番下の Received も送信者が書けるので、受信側の組織が自分で付けた最初の段（MX の `by`）から下へ 1 段だけが信頼できる。プライベート IP（10.x、192.168.x）は社内の段なので、外の IP は 1 段上を見る。時刻のタイムゾーンが段ごとに違うので UTC に直して並べる。
- 出典: LetsDefend Phishing Email Analysis https://medium.com/@auelgen/letsdefend-phishing-email-analysis-13b68a0fb3ae / HTB のフィッシングのヘッダ解析の解説 https://www.hackthebox.com/blog/how-phishing-bypasses-segs-forensic-analysis / CyberDefenders GrabThePhisher / PhishStrike https://cyberdefenders.org/walkthroughs/phishstrike/

### [Forensics] SPF / DKIM / DMARC の結果と、From・Return-Path・Reply-To の食い違いでなりすましを判定する
- 見分け方: 「SPF の結果は」「DKIM で署名したドメインは」「返信先は」「なりすましか」と聞かれる。
- 解法: Authentication-Results の `spf=`、`dkim=`、`dmarc=` と、`smtp.mailfrom=`、`header.d=`、`header.from=` を読む。Received-SPF の `client-ip=` が送信元の IP の裏付けになる。From の表示名と実アドレス、Return-Path（エンベロープの送信者）、Reply-To（返信先）のドメインがずれていれば、なりすましや詐欺の誘導の証拠になる。
- コマンドの要点:
  - `grep -iE '^(Authentication-Results|Received-SPF|DKIM-Signature|ARC-Authentication-Results|From|Return-Path|Reply-To):' -A3 mail.eml`
  - DKIM-Signature の `d=`（署名したドメイン）と `s=`（セレクタ）を取る。公開鍵は `s._domainkey.d` の TXT にある（当日はオフラインの可能性が高いので、配られた情報で判断する）。
  - 表示名の偽装: `From: "PayPal Support" <x@evil.example>` のように、表示名と実アドレスを分けて答える。`email.utils.parseaddr(m['From'])` で分かれる。
  - 似たドメイン（ホモグラフ、`rn` と `m`）は `python3 -c "print('ドメイン'.encode('idna'))"` で punycode にして確かめる。
- 落とし穴: SPF が pass でも、攻撃者が自分のドメインで送っていれば pass になる。DMARC は From のドメインとの一致（alignment）まで見る。Authentication-Results は複数あることがあり、受信した組織自身が付けたもの（authserv-id が自組織）を使う。
- 出典: CyberDefenders PhishStrike https://cyberdefenders.org/walkthroughs/phishstrike/ / GrabThePhisher の解析 https://sites.google.com/view/cybportdal/projects/malware-analysis/phishing-lab-1 / LetsDefend Phishing Email Analysis https://medium.com/@auelgen/letsdefend-phishing-email-analysis-13b68a0fb3ae

### [Forensics] メールの添付（MIME の Base64）を取り出し、ISO・LNK・HTML スマグリング・暗号化 zip を読む
- 見分け方: eml に `Content-Transfer-Encoding: base64` の添付があり、`.iso`、`.img`、`.lnk`、`.html`、`.one`、パスワード付き zip（本文にパスワード）が入っている。マクロ付きの Office は既存の olevba のカードで扱う。
- 解法: MIME をたどって添付を保存し、ハッシュを取る（IOC の設問のため）。ISO / IMG は 7z で開いて中の LNK / DLL / バッチを出す。LNK は対象のパスと引数（多くは `cmd.exe /c` や `powershell -w hidden`）を読む。HTML は `atob(`、`Blob`、`msSaveOrOpenBlob`、長い Base64 を探して中のファイルを復元する。
- コマンドの要点:
  - 添付を保存:
    ```python
    import email, email.policy, hashlib
    m = email.message_from_binary_file(open('mail.eml','rb'), policy=email.policy.default)
    for p in m.walk():
        fn = p.get_filename()
        if fn:
            b = p.get_payload(decode=True); open('out_'+fn,'wb').write(b)
            print(fn, len(b), hashlib.md5(b).hexdigest(), hashlib.sha256(b).hexdigest())
    ```
  - `7z l file.iso`、`7z x file.iso -oiso/`
  - LNK: `lnkparse file.lnk`（LnkParse3）、道具がなければ `strings -el file.lnk; strings file.lnk`（引数は UTF-16LE で入る）
  - HTML スマグリング: `grep -oE '[A-Za-z0-9+/]{200,}={0,2}' a.html | head -1 | base64 -d > blob.bin; file blob.bin`
  - zip のパスワードが本文にある: `7z x -p'Invoice2023' att.zip`
- 落とし穴: 添付のファイル名が RFC 2047（`=?UTF-8?B?...?=`）でエンコードされていることがある（`policy=default` なら自動で戻る）。中身は実行せず、静的に読む。動かす必要があれば `metis sandbox` の中だけで動かす。
- 出典: TryHackMe Boogeyman 1（暗号化された添付の LNK）https://kimbakis.github.io/writeups/tryhackme/boogeyman1.html / ctftime（eml の Base64 の HTML）https://ctftime.org/writeup/39092 / Splunk の LNK フィッシングの解析 https://www.splunk.com/en_us/blog/security/lnk-phishing-analysis-simulation.html

### [Network] Zeek のログ（conn / http / dns / files / ssl）を zeek-cut か awk で集計する
- 見分け方: タブ区切りで `#fields` の行から始まる `conn.log`、`http.log` などが配られる。JSON 形式の Zeek ログのこともある。
- 解法: conn.log で通信の多い組、長い通信、送信バイトの大きい通信を出し、http.log で Host / URI / User-Agent、dns.log で問い合わせ、files.log でハッシュと MIME 型、ssl.log で SNI を見る。uid で各ログを結ぶ。
- コマンドの要点:
  - `zeek-cut id.orig_h id.resp_h id.resp_p proto service duration orig_bytes resp_bytes < conn.log | sort -k6 -rn | head`
  - zeek-cut がないとき: `awk -F'\t' '/^#fields/{for(i=2;i<=NF;i++)c[$i]=i-1;next} /^#/{next} {print $c["id.orig_h"],$c["id.resp_h"],$c["duration"]}' conn.log`
  - `zeek-cut host uri user_agent < http.log | sort | uniq -c | sort -rn | head`
  - `zeek-cut mime_type md5 sha1 filename < files.log`、`zeek-cut server_name < ssl.log | sort | uniq -c | sort -rn`
  - JSON の Zeek: `jq -r 'select(.["id.resp_p"]==443) | [."id.orig_h", ."id.resp_h", .duration] | @tsv' conn.log`
  - pcap からログを作る（サンドボックス内で）: `zeek -C -r trace.pcap`、notice.log と weird.log も見る。
- 落とし穴: 値がないところは `-` なので、数値として並べるときに除く。conn.log の duration は 1 つの接続の長さで、セッション全体の長さではない。時刻は epoch なので `date -u -d @1700000000` で変換する。
- 出典: TryHackMe Zeek Exercises https://www.jalblas.com/blog/tryhackme-zeek-exercises-soc-level-1/ / TryHackMe Zeek Exercises https://dev.to/ismael_forest/zeek-exercises-tryhackme-walkthrough-2377

### [Network] Suricata の eve.json / fast.log を jq で集計し、検知のシグネチャから攻撃を特定する
- 見分け方: `eve.json`（1 行 1 つの JSON）や `fast.log` が配られ、「検知されたシグネチャ名は」「SID は」「攻撃元は」と聞かれる。
- 解法: event_type が alert のものをシグネチャ名ごとに数え、件数の少ない重い検知（severity 1）から見る。同じ flow_id を持つ http / fileinfo / dns のイベントを集めると、検知の前後の中身（URL、ファイル名、ハッシュ）が分かる。
- コマンドの要点:
  - `jq -r 'select(.event_type=="alert") | [.alert.severity,.alert.signature_id,.alert.signature] | @tsv' eve.json | sort | uniq -c | sort -rn`
  - `jq -r 'select(.event_type=="alert") | [.timestamp,.src_ip,.src_port,.dest_ip,.dest_port,.alert.signature] | @tsv' eve.json | head`
  - flow_id で結ぶ: `jq -c 'select(.flow_id==1234567890123456)' eve.json`
  - `jq -r 'select(.event_type=="fileinfo") | [.fileinfo.filename,.fileinfo.sha256,.http.hostname] | @tsv' eve.json`
  - fast.log: `awk -F'\\[\\*\\*\\]' '{print $2}' fast.log | sort | uniq -c | sort -rn`
  - jq がなければ Python の `json.loads` で 1 行ずつ読む。
- 落とし穴: ルールは誤検知もするので、シグネチャ名だけで答えを決めず、http の中身で裏を取る。eve.json の timestamp にはタイムゾーンの表記（`+0000`）がある。
- 出典: Suricata の eve.json の形式（公式文書）https://docs.suricata.io/en/latest/output/eve/eve-json-format.html / Wazuh と Suricata によるマルウェア通信の解析 https://hexpysya.github.io/blue_team/wazuh+suricata-malware-traffic/

### [Network] プロキシのログ（Squid など）で、外への通信・初めて見るドメイン・大きな送信を探す
- 見分け方: Squid の access.log（先頭が `1700000000.123` の epoch）や、Web フィルタの CSV が配られる。「感染した端末は」「マルウェアのダウンロード元は」「データを送った先は」と聞かれる。
- 解法: Squid の標準形式は `時刻 処理時間 クライアント 結果/ステータス バイト数 メソッド URL ユーザー 階層/接続先 MIME型`。クライアントごと・ドメインごとに数え、件数の少ないドメイン、`.exe` / `.ps1` / `.hta` のダウンロード、大きな POST / CONNECT を探す。HTTPS は CONNECT のホスト名しか残らない。
- コマンドの要点:
  - `awk '{print $3}' access.log | sort | uniq -c | sort -rn`
  - ドメインごと: `awk '{u=$7; sub(/^[a-z]+:\/\//,"",u); sub(/[\/:].*/,"",u); print u}' access.log | sort | uniq -c | sort -n | head -30`
  - ダウンロード: `grep -E '\.(exe|dll|ps1|hta|vbs|zip|iso)( |\?)' access.log`
  - 大きな送信: `awk '$6=="POST"||$6=="CONNECT"{print $5,$3,$7}' access.log | sort -rn | head`
  - 時刻: `awk '{ "date -u -d @"int($1)" +%FT%T" | getline t; print t, $0 }' access.log | head`（遅いので必要な行だけに）
- 落とし穴: Squid のバイト数は応答のサイズなので、送信の大きさは分からないことがある（その場合は処理時間や別のログで見る）。`TCP_DENIED` は届いていない。社内のプロキシの IP と端末の IP を混同しない。
- 出典: WolvCTF 2024 Log Analysis（ctftime の転載）https://ctftime.org/writeup/38813 / Hands-On Network Forensics の Squid のログの調査 https://www.oreilly.com/library/view/hands-on-network-forensics/9781789344523/62c810ea-cea8-476f-b958-bf8f0566e530.xhtml

### [Network] C2 のビーコンを通信の間隔のそろい方（ゆらぎの小ささ）で見つける
- 見分け方: 「C2 サーバーの IP は」「ビーコンの間隔は何秒か」と聞かれる。conn.log やプロキシのログ、Sysmon 3 に、同じ組の小さい通信が大量にある。
- 解法: 送信元と宛先の組ごとに時刻を並べ、隣との差を取る。差の中央値がビーコンの間隔、標準偏差 / 中央値が小さいほど機械的な通信。サイズもそろっていることが多い。RITA があればビーコンのスコアがそのまま出る。
- コマンドの要点:
  - ```python
    import collections, statistics
    ts = collections.defaultdict(list)
    for l in open('conn.log'):
        if l.startswith('#'): continue
        f = l.rstrip('\n').split('\t')
        ts[(f[2], f[4], f[5])].append(float(f[0]))   # id.orig_h, id.resp_h, id.resp_p
    for k, v in ts.items():
        if len(v) < 20: continue
        v.sort(); d = [b-a for a,b in zip(v, v[1:])]
        med = statistics.median(d); sd = statistics.pstdev(d)
        print(f'{sd/med if med else 9:.3f} {med:.1f}s n={len(v)}', *k)
    ```
    出力を `sort -n | head` で並べる（列番号は `#fields` 行で確かめる）。
  - RITA（サンドボックス内）: `rita import --logs zeek_logs/ --database x`、`rita view x`
  - SPL: `| sort _time | streamstats current=f last(_time) as prev by src dest | eval gap=_time-prev | stats count avg(gap) stdev(gap) by src dest`
- 落とし穴: ジッタ（例: 60 秒 ± 20%）を入れた C2 は標準偏差が大きくなるので、中央値の近くに集まっている割合でも見る。Windows Update や NTP などの正常な定期通信を先に除く。
- 出典: TryHackMe Advent of Cyber 2025 Day 22（RITA）https://kevinovitz.github.io/TryHackMe_Writeups/detecting-c2-with-rita-aoc2025-m9n2b5v8c1/detecting-c2-with-rita-aoc2025-m9n2b5v8c1/ / TryHackMe Network Monitoring with Zeek https://tryhackme.com/room/networkmonitoringwithzeek

### [Forensics] IOC（ハッシュ・ドメイン・IP）を照合する。オフラインでも答えを出せるようにする
- 見分け方: 「マルウェアの SHA256 は」「この IOC 一覧のうち、ログに出たものは」「C2 のドメインを defang して答えよ」と聞かれる。
- 解法: ファイルのハッシュを計算し、配られた IOC 一覧・YARA・脅威情報のレポートと照合する。ログからは IP・ドメイン・ハッシュを正規表現で全部抜き、一覧と集合の積を取る。答えの形式（大文字か小文字か、defang するか）を設問に合わせる。
- コマンドの要点:
  - `md5sum f; sha1sum f; sha256sum f`、ハッシュの長さで種類を見分ける（32 は MD5、40 は SHA1、64 は SHA256）。
  - 抽出: `grep -ohE '\b[a-fA-F0-9]{64}\b' -r logs/ | sort -u > h.txt`、`grep -ohE '\b([0-9]{1,3}\.){3}[0-9]{1,3}\b' -r logs/ | sort -u > ip.txt`
  - 照合: `grep -Fxf ioc.txt h.txt`、`comm -12 <(sort -u ioc.txt) <(sort -u ip.txt)`
  - defang を戻す / 付ける: `sed -e 's/\[\.\]/./g' -e 's/hxxp/http/g'`、逆は `sed -e 's/\./[.]/g' -e 's/http/hxxp/'`
  - YARA があれば `yara -r rules.yar samples/`。Amcache の SHA1 は先頭の `0000` を外すと普通の SHA1 になる。
- 落とし穴: 当日はインターネットにつながらない前提で、VirusTotal や URLhaus に頼らない。ファミリ名を聞かれたら、配られたレポートや文字列（ミューテックス名、PDB のパス、UA）から推定する。ハッシュは展開する前と後で違うので、どのファイルのハッシュを聞いているか確かめる。
- 出典: CyberDefenders PhishStrike（URLhaus などでの IOC の照合）https://cyberdefenders.org/walkthroughs/phishstrike/ / Cynet Incident Response Challenge（2020）https://fareedfauzi.github.io/2020/05/28/Cynet-Writeup.html

### [Forensics] MITRE ATT&CK の手法 ID を答える
- 見分け方: 「この永続化の手法の ATT&CK ID は」「T から始まる ID で答えよ」と聞かれる。HTB Sherlocks や CyberDefenders では、ほぼ毎回 1 問ある。
- 解法: 観察した行為を、戦術（Tactic）ではなく手法（Technique）とサブ手法の ID にする。設問が「サブ手法まで」か「手法まで」かを形式（`T1059` か `T1059.001` か）で見分ける。よく出るものは覚えておき、自信がなければ配られた資料の表で確かめる。
- コマンドの要点（よく出る ID の対応表）:
  - 初期侵入: T1566.001 添付付きのスピアフィッシング、T1566.002 リンク、T1190 公開アプリの悪用、T1078 正規のアカウント、T1133 外部のリモートサービス
  - 実行: T1059.001 PowerShell、T1059.003 cmd、T1059.004 Unix シェル、T1204.002 悪意のあるファイルをユーザーが開く、T1047 WMI
  - 永続化: T1053.005 スケジュールタスク、T1053.003 cron、T1543.003 Windows サービス、T1547.001 Run キー、T1136.001 ローカルアカウントの作成、T1098 アカウントの操作、T1505.003 Web shell、T1098.004 SSH の authorized_keys
  - 権限昇格 / 防御回避: T1548.002 UAC の回避、T1070.001 イベントログの消去、T1070.006 タイムストンプ、T1027 難読化、T1218.011 rundll32、T1562.001 防御ツールの無効化
  - 認証情報: T1110.001 パスワードの推測、T1110.003 パスワードスプレー、T1003.001 LSASS、T1003.002 SAM、T1003.003 NTDS、T1003.006 DCSync、T1558.003 Kerberoasting、T1558.004 AS-REP Roasting、T1550.002 Pass the Hash
  - 横展開 / C2 / 持ち出し / 影響: T1021.001 RDP、T1021.002 SMB / 管理共有、T1570 ツールの横展開、T1071.001 Web の C2、T1071.004 DNS の C2、T1105 ツールの持ち込み、T1041 C2 経由の持ち出し、T1048 別のプロトコルでの持ち出し、T1567.002 クラウドストレージへの持ち出し、T1486 ランサムウェアによる暗号化、T1490 復元の妨害（vssadmin delete shadows）
  - オフラインの CTI として、ATT&CK の enterprise-attack.json（STIX）を事前に落としておけば `jq -r '.objects[]|select(.type=="attack-pattern")|[.external_references[0].external_id,.name]|@tsv' enterprise-attack.json | grep -i 'scheduled'` で引ける（事前に用意すること）。
- 落とし穴: 古い ID は廃止されている（例: PowerShell の旧 ID T1086 は T1059.001 に移った）。writeup が古いと旧 ID が書かれているので、問題の出た年を見る。戦術の ID（TA0003 など）と手法の ID を取り違えない。
- 出典: CyberDefenders Hammered（ATT&CK の手法の付与）https://chickenloner.github.io/Write_It_UP/CyberDefenders/CyberDefenders%20-%20CyberRange/%5BCyberDefenders%20Write-up%5D%20Hammered.html / MITRE ATT&CK T1558.003 https://attack.mitre.org/techniques/T1558/003 / MITRE ATT&CK T1003.001 https://attack.mitre.org/techniques/T1003/001

### [Forensics] 実行の痕跡（Prefetch・Amcache・ShimCache・UserAssist・BAM）で「いつ・何回・どこから実行したか」を出す
- 見分け方: KAPE などのトリアージの収集物か、ディスクイメージがある。「マルウェアを最初に実行した時刻は」「実行回数は」「SHA1 は」と聞かれる。イベントログが消されているときの代わりにもなる。
- 解法: Prefetch（`C:\Windows\Prefetch\名前-ハッシュ.pf`）から実行回数と最後の 8 回の実行時刻、読み込んだファイルの一覧を取る。Amcache.hve の InventoryApplicationFile からパスと SHA1 を取る。ShimCache（SYSTEM の AppCompatCache）、UserAssist（NTUSER.DAT、ROT13）、BAM（SYSTEM）で補う。ハイブの開き方は既存の「レジストリのハイブ」カードで。
- コマンドの要点:
  - `PECmd.exe -d Prefetch --csv out`、`AmcacheParser.exe -f Amcache.hve --csv out`、`AppCompatCacheParser.exe -f SYSTEM --csv out`（Windows 用。Linux なら `python-registry` / `regipy` で読む）
  - Prefetch の名前だけで分かること: `ls Prefetch | grep -iE 'POWERSHELL|PSEXE|MIMI|RCLONE|PROCDUMP|RUNDLL32'`
  - Win10 以降の .pf は先頭が `MAM\x04` の圧縮形式。標準ライブラリだけでは展開できないので、PECmd か libscca（`sccainfo`）を使う。展開したら `strings -el` で読み込んだファイルのパスが出る。
  - UserAssist の名前は ROT13: `python3 -c "import codecs,sys;print(codecs.decode(sys.argv[1],'rot13'))" 'P:\Hfref\...'`
  - Amcache の FileId は `0000` + SHA1 なので、先頭 4 文字を外して答える。
- 落とし穴: ShimCache（Win10 以降）と Amcache は、ファイルが存在した証拠にはなるが、実行の証拠としては弱い。実行の証拠に使うのは Prefetch か、イベントログ（4688 / Sysmon 1）。Prefetch の作成時刻は、初回の実行時刻から約 10 秒遅れることがある。
- 出典: Magnet Virtual Summit 2023 CTF Windows（stark4n6）https://stark4n6.github.io/2023-03-06-magnet-virtual-summit-2023-ctf-windows / Cynet Incident Response Challenge https://fareedfauzi.github.io/2020/05/28/Cynet-Writeup.html / Windows Forensic Artifacts のまとめ https://rootguard.gitbook.io/cyberops/defensive-security/dfir/window-forensics/windows-forensic-artifacts-investigation-workflow-and-cheatsheet

### [Forensics] 複数のログを UTC にそろえて攻撃の時系列を作り、「最初」「最後」「何分後」を答える
- 見分け方: Web のログ・auth.log・evtx・メール・pcap など種類の違う証拠が同時に配られ、「初期侵入から持ち出しまで何分か」「最初の不審な通信は」と聞かれる。
- 解法: 各ログの時刻の書式とタイムゾーンを先に表にする（evtx は UTC の `Z`、Apache は `+0900` 付き、auth.log は年なしのローカル時刻、Zeek / Squid は epoch、メールの Date は送信者のタイムゾーン）。全部 UTC の ISO 8601 に直して 1 本の CSV にし、時刻で並べる。攻撃者の IP・アカウント・ファイル名を軸に、関係する行だけ残す。
- コマンドの要点:
  - ```python
    from datetime import datetime, timezone, timedelta
    apache = lambda s: datetime.strptime(s, '%d/%b/%Y:%H:%M:%S %z').astimezone(timezone.utc)
    authlog = lambda s, year=2024, tz=timezone.utc: datetime.strptime(f'{year} {s}', '%Y %b %d %H:%M:%S').replace(tzinfo=tz)
    def evtx(s):  # '2024-03-06T06:32:45.1234567Z' のような 7 桁の小数を 6 桁に切る
        s = s.rstrip('Z'); head, _, frac = s.partition('.')
        return datetime.fromisoformat(head + ('.' + frac[:6] if frac else '')).replace(tzinfo=timezone.utc)
    epoch = lambda x: datetime.fromtimestamp(float(x), timezone.utc)
    jst = timezone(timedelta(hours=9))
    ```
  - 1 本にまとめて並べる: 各行を `UTC時刻\t出典\t内容` の TSV に書き出し、`sort -t$'\t' -k1,1` で並べる。
  - 差を出す: `(t2 - t1).total_seconds() / 60`
  - SPL: `index=* (src_ip=X OR user=Y) | sort _time | table _time sourcetype _raw`。Splunk は表示のタイムゾーンが利用者の設定になるので、答えの形式に注意する。
- 落とし穴: 設問が UTC か JST か、秒まで要るか、24 時間表記かを先に確かめる。evtx の SystemTime は 7 桁の小数を持つので、Python の `fromisoformat` に入れる前に 6 桁に切る（上の `evtx` の関数）。PC の時計が狂っている問題もあるので、NTP の記録やメールの Received の時刻と比べる。
- 出典: HTB Sherlock Brutus（auth.log と wtmp の時刻の違い）https://0xdf.gitlab.io/2024/04/09/htb-sherlock-brutus.html / CyberDefenders Hammered（Linux のログの時系列）https://zakaria-elomari.github.io/posts/cyberdefenders-hammered-forensics / BOTS v2 https://wind-flow.github.io/splunk/splunk-BOTS-v2-part4

### [Forensics] Splunk の設問（BOTS 型）を、Splunk なしで grep・awk・jq・Python に置き換える
- 見分け方: BOTS 風の「何件か」「何種類か」「最初はいつか」の設問が並び、データは CSV / JSON / 生のログで配られる。当日は Splunk がない前提。
- 解法: よく使う SPL の命令を、手元の道具の決まった形に置き換える。JSON は jq、CSV は Python の csv、生のログは awk で列を取り、`sort | uniq -c` で集計する。
- コマンドの要点（SPL → 置き換え）:
  - `| stats count by f` → `awk '{print $N}' | sort | uniq -c | sort -rn`、JSON なら `jq -r .f | sort | uniq -c | sort -rn`
  - `| stats dc(f)` → `... | sort -u | wc -l`
  - `| stats dc(b) by a` → `awk '{print $A,$B}' | sort -u | awk '{print $1}' | uniq -c`
  - `| stats earliest(_time) latest(_time) by f` → 時刻順に並べた後 `awk '!s[$f]++'`（最初）と `tac | awk '!s[$f]++'`（最後）
  - `| rex field=_raw "x=(?<v>\w+)"` → `grep -oP 'x=\K\w+'`（GNU grep）か `sed -nE 's/.*x=([A-Za-z0-9_]+).*/\1/p'`
  - `| where len(q)>50` → `awk 'length($N)>50'`、`jq 'select((.q|length)>50)'`
  - `| transaction src maxspan=5m` → Python で src ごとに時刻を並べ、5 分を超えて空いたら区切る
  - `| top limit=10 f` → `sort | uniq -c | sort -rn | head`、`| rare f` → `| sort -n | head`
  - CSV（Splunk のエクスポート）: `python3 -c "import csv,sys,collections;r=csv.DictReader(open(sys.argv[1]));print(collections.Counter(x['src_ip'] for x in r).most_common(10))" export.csv`
  - sourcetype ごとの見る場所: stream:http → form_data / uri / http_user_agent、stream:dns → query、XmlWinEventLog:Microsoft-Windows-Sysmon/Operational → EventCode、suricata → alert.signature、fgt_utm（FortiGate）→ srcip / dstip / url
- 落とし穴: Splunk はフィールド名を自動で抽出・改名するので（`Logon_Type`、`src_ip`）、生のログでの名前（`LogonType`、`IpAddress`）に読み替える。Splunk の `count` は 1 イベントを 1 件と数えるので、grep で 1 行に複数回一致するときは `grep -c` と `grep -o | wc -l` の違いに注意する。
- 出典: BOTS v2 の設問とヒント https://samsclass.info/50/proj/botsv2.htm / BOTS v3 https://jamesdeluk.notion.site/BOTSv3-2f83c05e301b436bbdb5f4f006bfcd78 / BOTS v1 https://velog.io/@woounnan/Splunk-Boss-Of-The-SoC-Version-1-Part-2
