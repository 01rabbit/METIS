# 国内外 CTF の Crypto（初級〜中級）で繰り返し出る型（2020〜2026）

- 対象: picoCTF、DownUnderCTF、ImaginaryCTF、TJCTF、CSAW、SECCON Beginners、WaniCTF、CakeCTF などの easy〜medium。
- 既存カードと同じ型は書いていない。既存カードへの補足は題名に「（補足）」と付けた。
- sage は使えない前提。代わりに使うのは pycryptodome、sympy、gmpy2、z3、cypari2（PARI/GP を Python から呼ぶ。`ellcard`、`elllog`、`znlog`、`zncoppersmith` が sage の代わりになる）、fpylll（LLL）。
- 調べている途中で検索の上限に達したため、出典の一部は解説記事や大会名だけの記載になっている。

---

## RSA

### [Crypto] RSA の e が小さく m^e が n を超えない（整数の e 乗根）
- 見分け方: e = 3（または 5 など）で、パディングがない。c の桁数が n よりかなり少ない。
- 解法: m^e < n なら mod が効いていないので、c の整数 e 乗根がそのまま m になる。m^e が n をわずかに超える場合は、c + k·n（k = 0, 1, 2, …）の e 乗根が整数になる k を総当たりする。
- コードの要点:
  ```python
  import gmpy2
  for k in range(10**6):
      m, exact = gmpy2.iroot(c + k*n, 3)
      if exact: break
  ```
- 落とし穴: float の `c ** (1/3)` は精度が足りず、必ず間違う。`gmpy2.iroot` で exact が True か確認する。
- 出典: picoCTF 2021「Mini RSA」 https://ir0nstone.gitbook.io/notes/writeups/picogym/cryptography/mini-rsa 、同 https://sarmatae685.github.io/PicoCTF-write-ups/Cryptography/Mini-RSA

### [Crypto] 同じ平文を e 個の異なる n で暗号化（Håstad の同報攻撃）
- 見分け方: e = 3 などの小さい e で、(n_i, c_i) の組が e 個以上ある。平文は同じ（「全員に同じ招待状を送った」などの説明）。
- 解法: CRT で c_i を合成すると m^e mod (n_1·n_2·…) が得られる。m^e はこの積より小さいので、整数 e 乗根を取れば m になる。
- コードの要点:
  ```python
  from sympy.ntheory.modular import crt
  x, _ = crt(ns, cs)
  m, ok = gmpy2.iroot(int(x), 3)
  ```
- 落とし穴: n_i どうしが互いに素でないなら、先に gcd で素因数分解できる（既存カード「共通素数」を参照）。組が e 個より多いときは、組み合わせを総当たりする。
- 出典: CyBRICS CTF 2020「Broken Invitation」 https://ctftime.org/writeup/22667 、picoMini by redpwn 2021「college-rowing-team」 https://kur0sh1r0.gitbook.io/ctf-writeups/picoctf/cryptography/picoctf-redpwn-cryptography-college-rowing-team-writeup

### [Crypto] 同じ n、異なる e で同じ平文を暗号化（共通の法）
- 見分け方: n が同じで e1、e2 が異なり、それぞれの c1、c2 が与えられる。gcd(e1, e2) = 1。
- 解法: 拡張ユークリッドで a·e1 + b·e2 = 1 を満たす a、b を求めると、m = c1^a · c2^b mod n。
- コードの要点:
  ```python
  g, a, b = gmpy2.gcdext(e1, e2)
  m = pow(c1, int(a), n) * pow(c2, int(b), n) % n   # 負の指数は Python 3.8+ の pow が逆元で扱う
  ```
- 落とし穴: gcd(e1, e2) = g > 1 の場合は m^g までしか戻らない。そのあと g 乗根を取る（m^g < n なら整数根）。
- 出典: 1337UP LIVE CTF 2022「Equality」 https://ctftime.org/writeup/32460 、ACS 2023「Common RSA」 https://cyber-pearl.github.io/ctf-writeups/acs2023/common-rsa

### [Crypto] e が n と同じくらい大きい（Wiener の攻撃、d が小さい）
- 見分け方: e が 1024 ビット級で、65537 ではない。コードに `d = getPrime(256)` のように小さい d がある。picoCTF 2021「Dachshund Attacks」のように題名が示唆していることもある。
- 解法: d < n^(1/4)/3 なら、e/n の連分数展開の近似分数 k/d から d が出る。各候補について φ = (e·d − 1)/k を計算し、x² − (n − φ + 1)x + n = 0 が整数解を持つか確認する。
- コードの要点:
  ```python
  import owiener            # pip install owiener
  d = owiener.attack(e, n)
  m = pow(c, d, n)
  ```
- 落とし穴: d が n^0.25 より少し大きいと失敗する。その場合は Boneh–Durfee（格子、n^0.292 まで）が必要で、中級以上になる。e が 2 つある変種は SECCON 2020 のように LLL に拡張する。
- 出典: 1337UP LIVE CTF 2023「Really Secure Apparently」 https://ctftime.org/writeup/38224 、SECCON 2020（Wiener の拡張、上級の参考） https://gist.github.com/rekkusu/43193dd3beabcc2df2b172903b9d0598

### [Crypto] p−1 が小さい素数の積（Pollard の p−1 法）
- 見分け方: 素数の生成コードが「小さい素数を掛けて 1 を足し、素数になるまで繰り返す」形になっている。題名に smooth が入る。
- 解法: a = 2^(B!) mod n を少しずつ計算し、gcd(a − 1, n) が 1 でも n でもなくなった時点で p が出る。p+1 が滑らかな場合は Williams の p+1 法を使う。
- コードの要点:
  ```python
  from math import gcd
  a = 2
  for j in range(2, 10**7):
      a = pow(a, j, n)
      if j % 1000 == 0 and (g := gcd(a - 1, n)) > 1: break
  ```
- 落とし穴: g == n になったら、p−1 と q−1 が同時に割り切れている。間隔を細かくして戻り、やり直す。sympy の `pollard_pm1(n, B=...)` や primefac も使える。
- 出典: picoCTF 2022「Very Smooth」 https://nightxade.github.io/ctf-writeups/writeups/1337/picoCTF/cryptography/very-smooth.html 、hxp CTF 2021「f_cktoring」（作者による writeup） https://hxp.io/blog/86

### [Crypto] dp（d mod (p−1)）や d が漏れている
- 見分け方: 出力に `dp`、`dq`、`d`、あるいは φ の倍数が含まれている。
- 解法: e·dp ≡ 1 (mod p−1) なので、e·dp − 1 = k(p−1)（k < e）が成り立つ。k を総当たりし、p = (e·dp − 1)/k + 1 が n を割り切るものを探す。d が分かっている場合は、e·d − 1 が φ の倍数になることを使う確率的分解で p、q が出る。
- コードの要点:
  ```python
  for k in range(1, e):
      if (e*dp - 1) % k == 0 and n % ((p := (e*dp - 1)//k + 1)) == 0: break
  # 別解: p = gcd(pow(2, e*dp, n) - 2, n)
  ```
- 落とし穴: dp の上位ビットだけが漏れる場合は Coppersmith が必要で、中級以上になる。
- 出典: HTB University CTF 2023（dp の上位ビット、中級以上の参考） https://gist.github.com/r98inver/6d9a13b163e3ade44b92f36fc8ce6993 、TeamItaly CTF 2023「Big RSA」（φ の倍数の漏洩から gcd で分解） https://ctftime.org/writeup/37964

### [Crypto] 復号結果の最下位ビットだけを返すオラクル（LSB / parity オラクル）
- 見分け方: サーバが任意の c を復号し、偶奇（`m % 2`）や「末尾が 0 か」だけを返す。
- 解法: c に 2^e を掛けると平文は 2m mod n になる。n は奇数なので、2m mod n の偶奇から m < n/2 か m ≥ n/2 かが分かる。これを n のビット長の回数だけ繰り返して二分探索する。
- コードの要点:
  ```python
  from fractions import Fraction
  lo, hi, f = Fraction(0), Fraction(n), pow(2, e, n)
  for _ in range(n.bit_length()):
      c = c * f % n
      if oracle(c) == 0: hi = (lo + hi) / 2
      else:              lo = (lo + hi) / 2
  m = int(hi)
  ```
- 落とし穴: 整数の切り捨てで計算すると最後の数ビットがずれるので、Fraction で計算するか、最後に m±数個を `pow(m, e, n) == c0` で確かめる。問い合わせ回数の上限が 1024 回程度ある問題が多い。オラクルが最下位バイトを返す場合は、1 回で 8 ビットずつ進められる。
- 出典: TJCTF 2026「Parity Oracle」 https://amiraliu.vercel.app/writeups/tjctf-2026-writeup/parity-oracle 、ImaginaryCTF 2025「leaky rsa」 https://jia.je/ctf-writeups/2025-09-05-imaginary-ctf-2025/leaky-rsa.html 、zer0pts CTF 2020「diysig」 https://ctftime.org/writeup/18678

### [Crypto] n を FactorDB で引く・n の形を先に確かめる（既存「RSA の素因数が簡単に分かる」への補足）
- 見分け方: n が 256 ビット以下の小ささ、既知の問題からの流用、あるいはどの攻撃にも当てはまらない。
- 解法: まず factordb.com で n を引く。ここで `FF`（完全分解済み）と出れば終わり。出なければ alpertron の ECM（数十桁の素因数まで）を試す。それと並行して、n が素数か、平方数か、素数のべき（`sympy.perfect_power`）かを確認する。
- コードの要点:
  ```python
  from factordb.factordb import FactorDB   # pip install factordb-pycli
  f = FactorDB(n); f.connect(); ps = f.get_factor_list()
  ```
- 落とし穴: FactorDB への問い合わせは外部への送信になる。大会のルールと組織の方針を確認する。n が 32 個の素数の積という問題（NahamCon「Raspberry」）もあるため、因数の個数は決め打ちしない。
- 出典: picoCTF 2021「Mind your Ps and Qs」 https://ir0nstone.gitbook.io/notes/writeups/picogym/cryptography/mind-your-ps-and-qs 、同 https://dev.to/dandan/picoctf-2021-mind-your-ps-and-qs-writeup-4m6f 、NahamCon CTF「Raspberry」（多素数） https://ctftime.org/writeup/21494

### [Crypto] n が素数そのもの、または素数のべき（p²、p^k）
- 見分け方: `n = p*p`、`n = getPrime(2048)` のようなコードがある。`isprime(n)` が True になる。`gmpy2.iroot(n, k)` が exact になる。
- 解法: n が素数なら φ = n − 1。n = p^k なら φ = p^(k−1)·(p−1)。あとは通常どおり d = e⁻¹ mod φ で復号する。
- コードの要点:
  ```python
  p, ok = gmpy2.iroot(n, 2)
  phi = p*(p-1) if ok else n-1
  m = pow(c, pow(e, -1, phi), n)
  ```
- 落とし穴: φ を (p−1)² と書く誤りが多い。(p−1)² は p² の φ ではない。
- 出典: ctftime の RSA 初級 writeup に多数。例: https://ctftime.org/writeup/22196

### [Crypto] e と φ が互いに素でない（e 乗根を mod p と mod q で取る）
- 見分け方: `pow(e, -1, phi)` が例外になる。e が偶数、あるいは e | p−1 になるように作られている。
- 解法: c mod p と c mod q のそれぞれで e 乗根をすべて求め（sympy の `nthroot_mod(..., all_roots=True)`）、全組み合わせを CRT で合成して、flag の形式になるものを選ぶ。g = gcd(e, φ) が小さく m^g < n なら、d' = (e/g)⁻¹ mod φ で m^g を出し、整数の g 乗根を取る方が早い。
- コードの要点:
  ```python
  from sympy.ntheory.residue_ntheory import nthroot_mod
  for rp in nthroot_mod(c % p, e, p, all_roots=True):
      for rq in nthroot_mod(c % q, e, q, all_roots=True):
          m = crt([p, q], [rp, rq])[0]
  ```
- 落とし穴: 根の個数は gcd(e, p−1)·gcd(e, q−1) 個になり、e が大きいと膨大になる。sympy で遅い場合は cypari2 の `sqrtn` を使う。
- 出典: DiceCTF 2021「baby-rsa」 https://novafacing.github.io/baby-rsa 、Lag and Crash 2023「broken rsa」 https://jonghan.gitbook.io/ctf-writeups/2023/lag-and-crash-2023/crypto/broken-rsa

### [Crypto] e = 2（Rabin 暗号）
- 見分け方: e = 2。p ≡ q ≡ 3 (mod 4) になるよう素数を選ぶコードがある。
- 解法: p ≡ 3 (mod 4) なら、平方根は c^((p+1)/4) mod p。q についても同様に求め、CRT で合成すると 4 つの候補（±x, ±y）が得られる。その中から flag の形式のものを選ぶ。
- コードの要点:
  ```python
  mp = pow(c, (p+1)//4, p); mq = pow(c, (q+1)//4, q)
  for sp in (mp, p-mp):
      for sq in (mq, q-mq):
          print(long_to_bytes(crt([p, q], [sp, sq])[0]))
  ```
- 落とし穴: p ≡ 1 (mod 4) の場合は Tonelli–Shanks（sympy の `sqrt_mod(c, p, all_roots=True)`）を使う。e = 4、8、16 の場合は平方根を繰り返し取るので、候補が増える。
- 出典: HackCon 2019「AgainAndAgainAndAgain」（2020 年より前、手法の参考） https://cesena.github.io/2019/08/24/againandagainandagain 、Cyber Apocalypse CTF 2022「Down the Rabinhole」 https://dev.to/richardfan1126/cyber-apocalypse-ctf-2022-writeup-down-the-rabinhole-1p74

### [Crypto] 関係のある 2 つの平文を同じ n、e で暗号化（Franklin–Reiter）
- 見分け方: c1 = m^e、c2 = (a·m + b)^e のように、平文の差（パディングや「m // 2」など）が既知になっている。e が小さい（3 や 65537 でも可）。
- 解法: f1(x) = x^e − c1 と f2(x) = (ax + b)^e − c2 は、どちらも x = m を根に持つ。mod n での多項式 GCD を取ると x − m が出る。e = 3、a = 1 の場合には閉じた式がある。
- コードの要点:
  ```python
  # m2 = m1 + r, e = 3 の場合（sage なしの閉じた式）
  num = r * (c2 + 2*c1 - r**3) % n
  den = (c2 - c1 + 2*r**3) % n
  m1 = num * pow(den, -1, n) % n
  ```
- 落とし穴: e が大きい場合の多項式 GCD は自作するか、cypari2 で `Mod` 係数の多項式の gcd を取る。差 r が未知で小さい場合は、Coppersmith の short pad 攻撃と組み合わせる（中級以上）。
- 出典: Cyber Apocalypse CTF 2022「Down the Rabinhole」 https://dev.to/richardfan1126/cyber-apocalypse-ctf-2022-writeup-down-the-rabinhole-1p74 、zer0pts CTF 2021「war(sa)mup」 https://ctftime.org/writeup/26265 、TBTL CTF 2023「baby_shuffle」 https://ctftime.org/writeup/37081

### [Crypto] p の上位ビットが分かっている（Coppersmith の易しい適用）
- 見分け方: `p >> 256` や `hint = p & ~((1<<k)-1)` が出力されている。p の 10 進表記の一部が伏せ字になっている。
- 解法: 未知部分が p のビット長のおよそ半分未満なら、f(x) = p_high + x の mod n での小さい根を Coppersmith 法で求められる。未知部分が 20〜30 ビット程度なら総当たりでもよい。
- コードの要点:
  ```python
  import cypari2; pari = cypari2.Pari()
  X = 2**unknown_bits
  r = pari(f"zncoppersmith({ph} + x, {n}, {X}, {2**(p_bits-1)})")
  p = ph + int(r[0])
  ```
- 落とし穴: 未知部分が中央にある、あるいは複数箇所に分かれている場合は、一変数の Coppersmith では解けない。そのときは多変数の格子（defund/coppersmith など。sage が必要）を使う。
- 出典: KubSTU CTF 2026（p の上位ビット漏洩） https://infosecwriteups.com/kubstu-ctf-2026-writeups-five-challenges-saturday-43d7f2bec403 、「RSA Partial Factorization」（cuso の例を使う） https://jia.je/ctf-writeups/puppeteer/week3/rsa-partial-factorization.html

---

## 古典暗号・エンコード

### [Crypto] 古典暗号の種類を文字の分布で見分ける
- 見分け方: 暗号文が英字だけ、あるいは英字と記号で、空白や句読点の位置が残っている。
- 解法: (1) 文字種を見る。A–Z のみ、2 文字の組（Playfair、Bifid）、数字 1–5 の組（Polybius）、A/B だけ（Bacon）、ADFGVX など。(2) 一致指数（IC）を計算する。0.06〜0.07 なら単一換字か転置、0.04 前後なら多表式（Vigenère など）。(3) 文字の頻度が英語と同じで並び順だけ違う場合は転置（rail fence、列転置）。(4) 単一換字なら quipqiup、Caesar・アフィンなら 26 通り、あるいは 312 通りを総当たりする。
- コードの要点:
  ```python
  from collections import Counter
  t = [ch for ch in s.upper() if ch.isalpha()]
  ic = sum(v*(v-1) for v in Counter(t).values()) / (len(t)*(len(t)-1))
  ```
- 落とし穴: 短い文（100 文字未満）では IC が当てにならない。flag の形式（`picoCTF{`）の位置から既知平文として鍵を逆算する方が早いことが多い。dcode.fr の Cipher Identifier を候補出しに使う。
- 出典: picoCTF 2022「substitution2」 https://ir0nstone.gitbook.io/notes/writeups/picogym/cryptography/substitution2 、picoCTF（quipqiup の利用例） https://ctftime.org/writeup/30032

### [Crypto] Vigenère の鍵長を推定し、列ごとに Caesar として解く
- 見分け方: IC が 0.04〜0.05 で、英字のみ。同じ 3 文字以上の並びが一定の間隔で繰り返している。
- 解法: 鍵長 L の候補ごとに暗号文を L 列に分け、各列の IC の平均が 0.065 に近づく L を選ぶ（Kasiski: 繰り返しの間隔の gcd も手掛かりになる）。各列は Caesar なので、χ² で英語の頻度に最も合うずらし量を選ぶ。
- コードの要点:
  ```python
  for L in range(1, 21):
      cols = [t[i::L] for i in range(L)]
      print(L, sum(ic(c) for c in cols) / L)
  ```
- 落とし穴: 鍵長の倍数も IC が高く出るので、最小の L を採る。英字以外の文字で鍵をずらすかどうかは実装により違う（記号を飛ばすか、鍵を進めるか）。Beaufort や Autokey の変種もある。
- 出典: ctftime の Vigenère writeup（IC での鍵長推定） https://ctftime.org/writeup/4462 （2020 年より前、手法の参考）

### [Crypto] 多段エンコードを文字集合で見分ける（既存「エンコードの重ね掛け」への補足）
- 見分け方: 意味のない英数字の列で、復号しても次の層が出てくる。
- 解法: 層ごとに文字集合で判定する。`0-9a-f` は hex。`A-Z2-7` と `=` は Base32。`A-Za-z0-9+/` と末尾の `=` は Base64（`-_` なら URL-safe）。`0OIl` を含まないなら Base58。`<~ ~>` や記号が多いなら Ascii85/Base85。`!`〜`~` の範囲で読めない文字列なら ROT47。`.-/` は Morse。`%xx` は URL エンコード。CyberChef の Magic（Intensive mode、Crib に flag の接頭辞を指定）で自動判定できる。
- コードの要点:
  ```python
  import base64, re
  while True:
      if re.fullmatch(rb"[0-9a-fA-F]+", s): s = bytes.fromhex(s.decode())
      elif re.fullmatch(rb"[A-Za-z0-9+/]+=*", s): s = base64.b64decode(s)
      else: break
  ```
- 落とし穴: 偶数長の hex は Base64 としても解釈できる。上の順で判定し、結果が印字可能かどうかで分岐を戻す。zlib（`x\x9c`）や gzip（`\x1f\x8b`）の圧縮が混ざる問題もある。
- 出典: picoCTF の Caesar・ROT の例（CyberChef） https://ctftime.org/writeup/33082 、TryHackMe の Crypto 分野の解説 https://tryhackme.com/resources/blog/ctf-category-deep-dive-crypto

---

## XOR

### [Crypto] 繰り返し鍵 XOR の鍵長をハミング距離で推定する（既存 XOR カードへの補足）
- 見分け方: バイナリ（あるいは hex）の暗号文で、鍵は短い繰り返しと書かれているか、そう推測できる。
- 解法: 鍵長 L の候補ごとに、L バイトずつのブロック間のハミング距離を L で割った平均を計算し、小さい L を選ぶ。各列を 1 バイト XOR として 256 通り試し、英語らしさ（空白と e, t, a の頻度）で鍵のバイトを決める。`xortool -c 20` でも同じことができる。
- コードの要点:
  ```python
  hd = lambda a, b: sum(bin(x ^ y).count("1") for x, y in zip(a, b))
  score = {L: sum(hd(ct[i*L:(i+1)*L], ct[(i+1)*L:(i+2)*L]) for i in range(8)) / (8*L)
           for L in range(2, 41)}
  ```
- 落とし穴: 平文が英語でない（PNG や ZIP）場合は頻度の判定が効かない。ファイル先頭のマジックナンバーを既知平文として使う。
- 出典: ctftime（2 つの暗号文の XOR に繰り返しが出て鍵長が分かる例） https://ctftime.org/writeup/22400

### [Crypto] flag の接頭辞を既知平文として XOR の鍵を取り出す
- 見分け方: `ct = xor(flag, key)` で key が短い（あるいは flag より短く繰り返される）。flag の形式（`ctf4b{`、`FLAG{`、`DUCTF{`）が既知。
- 解法: 暗号文の先頭と既知の接頭辞を XOR すると、鍵の先頭が出る。鍵長が接頭辞以下なら鍵の全体が出る。末尾の `}` も既知平文として使える。鍵長が長い場合は、鍵の残りを総当たりして読める位置を伸ばしていく。
- コードの要点:
  ```python
  from pwn import xor
  key = xor(ct[:6], b"ctf4b{")
  print(xor(ct, key))
  ```
- 落とし穴: 鍵が `random.randbytes` の毎回異なる値の場合は、この型ではない（既存の MT カードへ）。鍵が 1 バイトなら 256 通りの総当たりで十分。
- 出典: FwordCTF 2020「Randomness」（`FwordCTF{` を足掛かりにする） https://ctftime.org/writeup/23345 、CakeCTF 2021（`CakeCTF{` から LFSR の鍵ストリームを得る） https://blog-astro-4mg.pages.dev/2021/08/29/cakectf-2021-writeups/en

### [Crypto] 同じ鍵ストリームで複数の平文を XOR している（many-time pad、crib dragging）
- 見分け方: 同じ OTP、同じストリーム鍵、同じ CTR の nonce で、複数の暗号文がある。2 枚の暗号化画像がある。
- 解法: c1 ⊕ c2 = p1 ⊕ p2 で鍵が消える。よく出る単語（` the `、flag の接頭辞）をずらしながら XOR し、他方に読める文字列が出る位置を探す。暗号文が多い場合は、列ごとに「空白と XOR すると英字になる」性質で鍵を推定する。画像の場合は 2 枚を XOR するだけで図柄が浮かぶ。
- コードの要点:
  ```python
  x = bytes(a ^ b for a, b in zip(c1, c2))
  for i in range(len(x) - len(crib)):
      print(i, bytes(a ^ b for a, b in zip(x[i:], crib)))
  ```
- 落とし穴: 鍵ストリームのうち最長の平文より後ろは復元できない。部分的な推測を繰り返し積み上げる作業になるので、対話的なツール（cribdrag.py）があると早い。
- 出典: ctftime（ストリーム暗号の鍵と nonce の再利用への crib dragging） https://ctftime.org/writeup/27832 、H@cktivityCon 2021「N1TP」 https://jayngng.github.io/blog/n1tp-hacktivitycon-2021

---

## AES・ブロック暗号

### [Crypto] 入力の後ろに flag を連結して ECB で暗号化するオラクル（byte-at-a-time）
- 見分け方: サーバが `AES_ECB(input || flag)` を返す。入力の長さを変えると暗号文の長さが 16 バイト単位で変わる。
- 解法: 入力の長さで flag の 1 文字目をブロックの末尾に寄せ、そのブロックを記録する。次に「既知の 15 バイト + 候補 1 文字」を 256 通り送り、ブロックが一致する文字を確定する。これを 1 文字ずつ進める。
- コードの要点:
  ```python
  known = b""
  for i in range(flag_len):
      pad = b"A" * (15 - i % 16); blk = i // 16
      target = enc(pad)[blk*16:(blk+1)*16]
      for ch in range(256):
          if enc(pad + known + bytes([ch]))[blk*16:(blk+1)*16] == target:
              known += bytes([ch]); break
  ```
- 落とし穴: flag の前に固定の接頭辞やランダム長の接頭辞があると位置がずれる。まず接頭辞の長さを特定して埋める。問い合わせが 256 × flag 長の回数になるので、1 回の接続で複数の候補を送れるなら一括にする。
- 出典: CryptoHack「ECB Oracle」 https://onealmond.github.io/ctf/cryptohack/ecb-oracle.html 、Cyber Apocalypse 2022「Three-Eyed Oracle」 https://ctftime.org/writeup/33889 、ApoorvCTF（ECB オラクル） https://hackmd.io/@xtasyyy/B1XjmJ7oJl

### [Crypto] ECB のブロックを切り貼りして role=admin のトークンを作る（cut-and-paste）
- 見分け方: ユーザー名などを含む `user=xxx&role=user` 形式の文字列を ECB で暗号化したものがトークンになっている。トークンを返すとそのまま復号される。
- 解法: ユーザー名の長さを調整して、`admin` に PKCS#7 のパディングを付けた 16 バイトが 1 ブロックに収まる暗号文を作る。別のトークンでは `role=` がブロックの末尾に来るよう調整し、末尾のブロックを先ほどのブロックに差し替える。
- コードの要点:
  ```python
  a = enc_profile("A"*10 + "admin" + "\x0b"*11)   # 2 ブロック目 = E(admin+pad)
  b = enc_profile("A"*13)                           # 末尾が "role=" で揃う
  forged = b[:32] + a[16:32]
  ```
- 落とし穴: 入力の検査で `&` や `=` が消される場合は、ブロックの境界の合わせ方を変える。JSON の場合は区切り文字の位置を数え直す。
- 出典: CTF での ECB 切り貼りの例 https://ctftime.org/writeup/19072 （utCTF 2020）

### [Crypto] CBC の IV や前のブロックを反転して復号結果を書き換える（ビット反転）
- 見分け方: Cookie やトークンが AES-CBC で暗号化されていて、改ざんの検知（MAC）がない。平文の形式（`admin=0`、`{"is_admin": false}`）が分かっている。
- 解法: P_i = D(C_i) ⊕ C_{i−1} なので、C_{i−1} の該当バイトに 旧 ⊕ 新 を XOR すれば P_i を任意に変えられる。先頭ブロックなら IV を変える（IV がトークンに含まれる場合）。
- コードの要点:
  ```python
  iv = bytearray(iv)
  for i, (o, nw) in enumerate(zip(b"admin=0", b"admin=1")):
      iv[off + i] ^= o ^ nw
  ```
- 落とし穴: 先頭ブロック以外を変えると、変えた C_{i−1} のブロックの平文が壊れる。壊れたブロックをサーバが検査しない位置（ユーザー名など）に置く。
- 出典: PatriotCTF 2022（AES-CBC の Cookie で admin を 0 から 1 に） https://ctftime.org/writeup/33613 、SharkyCTF 2020「Backflip in the kitchen」 https://ctftime.org/writeup/21836

### [Crypto] パディングが正しいかどうかだけを返す（CBC パディングオラクル）
- 見分け方: 復号時に「padding error」と「その他のエラー」が区別されて返る（メッセージ、ステータスコード、応答時間のいずれか）。
- 解法: 対象ブロック C_i の前に偽の前ブロック C' を置いて送る。C' の最後のバイトを 256 通り変え、パディングが正しくなる値から D(C_i) の最後のバイトを求める（D = C' ⊕ 0x01）。これを 0x02、0x03 … と 1 バイトずつ進め、P_i = D(C_i) ⊕ C_{i−1} で平文を得る。同じ仕組みで任意の平文を暗号化することもできる。
- コードの要点:
  ```python
  inter = bytearray(16)
  for pos in range(15, -1, -1):
      pad = 16 - pos
      for g in range(256):
          fake = bytes(pos) + bytes([g]) + bytes(b ^ pad for b in inter[pos+1:])
          if oracle(fake + block): inter[pos] = g ^ pad; break
  plain = bytes(a ^ b for a, b in zip(inter, prev))
  ```
- 落とし穴: 最後のバイトの推測で、偶然 `\x02\x02` が成立する偽陽性がある。1 つ手前のバイトを変えて再確認する。問い合わせが 1 ブロックあたり最大 4096 回なので、リモートでは並列化や一括送信を考える。
- 出典: PatriotCTF 2022（パディング攻撃で Cookie を読む） https://ctftime.org/writeup/33613 、NCC Group の Cryptopals 解説 https://nccgroup.com/sg/research-blog/cryptopals-exploiting-cbc-padding-oracles

### [Crypto] CTR モードやストリーム暗号の nonce の再利用
- 見分け方: `AES.new(key, AES.MODE_CTR, nonce=固定値)`、あるいは counter が毎回 0 から始まる。サーバが任意の平文も同じ鍵と nonce で暗号化してくれる。
- 解法: 鍵ストリーム = 既知平文 ⊕ その暗号文。それを flag の暗号文と XOR すれば復号できる。任意の平文を暗号化できるなら、flag と同じ長さの `\x00` を送れば鍵ストリームがそのまま返る。
- コードの要点:
  ```python
  ks = bytes(a ^ b for a, b in zip(enc(b"\x00" * len(ct_flag)), b"\x00" * len(ct_flag)))
  flag = bytes(a ^ b for a, b in zip(ct_flag, ks))
  ```
- 落とし穴: 接続ごとに nonce が変わる場合は、同じ接続の中で両方を取る。GCM も内部は CTR なので、nonce が固定なら同じ手順で平文を復号できる（タグの偽造は次のカード）。
- 出典: Cyber Apocalypse 2025（既知の接頭辞から鍵ストリームを得る） https://karevvv.github.io/writeups/cyberapocalyspe-2025 、SunshineCTF 2025「Plutonian Crypto」 https://blog.osiris.cyber.nyu.edu/sunshinectf-2025-writeup-plutonian-crypto 、DefCamp 2024「ctr」 https://wepfen.github.io/writeups/ctr

### [Crypto] AES-GCM の nonce の再利用で認証タグを偽造する（forbidden attack）
- 見分け方: GCM で nonce が固定、あるいは再利用されていて、改ざんしたメッセージの正しいタグが必要になる（復号だけなら前のカードで足りる）。
- 解法: 同じ nonce の (C, T) の組を 2 つ用意し、両者の GHASH の式の差を取る。それは認証鍵 H についての GF(2^128) 上の多項式になるので、その根から H の候補を得る。H と E_K(J0) が分かれば、任意の暗号文のタグを計算できる。
- コードの要点:
  ```python
  # 既存の実装 nonce-disrespect / Crypton の Attack-Forbidden を使う
  # sage なし: cypari2 の ffgen(2^128) で GF(2^128) を作り polrootsmod / factor で根を求める
  ```
- 落とし穴: GCM のビットの並び順（ブロックを多項式とみなすときのビット反転）を間違えやすい。既存実装を流用する方が安全。中級の上の方。
- 出典: utCTF 2020「Galois」 https://rctcwyvrn.github.io/galois-writeup 、同 https://meowmeowxw.gitlab.io/ctf/utctf-2020-crypto 、手法の解説 https://cocalc.com/github/ashutosh1206/Crypton/blob/master/Authenticated-Encryption/AES-GCM/Attack-Forbidden/README.md

### [Crypto] 鍵空間が小さい二重暗号を中間一致で解く（meet-in-the-middle）
- 見分け方: `E_k2(E_k1(m))` のように 2 回暗号化していて、各鍵は 2^20〜2^28 程度の小ささ。平文と暗号文の組が 1 つ以上ある。
- 解法: 平文を全ての k1 で暗号化して辞書に入れる。暗号文を全ての k2 で復号し、辞書と一致するものを探す。計算量は 2^(2n) ではなく 2·2^n になる。
- コードの要点:
  ```python
  table = {E(k1, pt): k1 for k1 in keys}
  for k2 in keys:
      if (mid := D(k2, ct)) in table: print(table[mid], k2)
  ```
- 落とし穴: 2^24 個の辞書はメモリが数 GB になる。キーを 8 バイトに切り詰めて保存する。一致候補が複数あれば、別の平文と暗号文の組で確かめる。
- 出典: ctftime の meet-in-the-middle の例（ナップサックの変種） https://ctftime.org/writeup/38375

---

## 乱数

### [Crypto] LCG の連続した出力から法・乗数・増分を復元する
- 見分け方: `x = (a*x + c) % m` のコードがあり、出力がいくつか与えられる。m、a、c の一部または全部が未知。
- 解法: 差 t_i = x_{i+1} − x_i を取ると、t_{i+2}·t_i − t_{i+1}² は m の倍数になる。その gcd を何組も取ると m が出る。a = (x_2 − x_1)·(x_1 − x_0)⁻¹ mod m、c = x_1 − a·x_0 mod m。
- コードの要点:
  ```python
  from math import gcd; from functools import reduce
  t = [y - x for x, y in zip(xs, xs[1:])]
  m = abs(reduce(gcd, [t[i+2]*t[i] - t[i+1]**2 for i in range(len(t) - 2)]))
  a = (xs[2] - xs[1]) * pow(xs[1] - xs[0], -1, m) % m
  c = (xs[1] - a*xs[0]) % m
  ```
- 落とし穴: 出力が少ないと m の小さい倍数が残る。出力は 6〜10 個以上使う。差が m と互いに素でない場合は逆元が取れないので、別の組を使う。出力の上位ビットだけが出る（下位ビットを切り捨てる）場合は格子（HNP）の問題になる。
- 出典: FwordCTF 2020「Randomness」 https://ctftime.org/writeup/23345 、DeadSecCTF 2023「LCG」 https://flocto.github.io/writeups/2023/deadsecctf/lcg-writeup/ 、LCG のパラメータ復元の解説 https://jia.je/ctf-writeups/misc/lcg.html

### [Crypto] MT19937 の出力 624 個から内部状態を復元する（既存「Python の random を予測」への補足）
- 見分け方: `random.getrandbits(32)` などの出力が 624 個以上手に入る。
- 解法: tempering の逆変換（untemper）を 624 個に施すと内部状態がそのまま出る。randcrack に 624 個を `submit` すれば、以降の出力を予測できる。出力が 32 ビット未満（`randrange(3)`、`getrandbits(8)` など）の場合は、状態ビットについての GF(2) 上の連立方程式として解く（z3 や gf2bv）。
- コードの要点:
  ```python
  from randcrack import RandCrack
  rc = RandCrack()
  for v in outs[:624]: rc.submit(v)
  nxt = rc.predict_getrandbits(32)
  ```
- 落とし穴: `getrandbits(64)` は 32 ビット 2 個（下位が先）で構成される。`random.random()` は 2 個の出力から 27+26 ビットしか使わないので、randcrack にそのまま渡せない。過去の値（seed）を求める問題では、twist を逆に回す必要がある。
- 出典: zh3ro CTF v2 2021「twist and shout」 https://zeyu2001.gitbook.io/ctfs/2021/zh3ro-ctf-v2/twist-and-shout 、UofTCTF 2026「Gambler's Fallacy」 https://anormalstick.github.io/CTF-Writeups/UofTCTF%202026/Gambler's%20Fallacy/ 、Python random の解析 https://jia.je/ctf-writeups/misc/pyrand.html

### [Crypto] 乱数のシードが時刻（既存「鍵空間が小さいので総当たり」への補足）
- 見分け方: `random.seed(int(time.time()))`、C の `srand(time(NULL))`、ファイルの更新時刻や暗号化の日時が手掛かりとして与えられる。
- 解法: 想定時刻の ±数時間（秒単位なら 1 日でも 86,400 通り）を総当たりし、flag の接頭辞が出るシードを探す。リモートでは HTTP の `Date` ヘッダや、接続した瞬間の時刻を基準にする。C の rand を再現する場合は、Python の ctypes から glibc の `rand` を呼ぶ。
- コードの要点:
  ```python
  import ctypes
  libc = ctypes.CDLL("libc.so.6")       # glibc（Linux / sandbox 内）
  for t in range(t0 - 3600, t0 + 3600):
      libc.srand(t); ks = bytes(libc.rand() & 0xff for _ in range(len(ct)))
  ```
- 落とし穴: macOS の libc の rand は glibc と出力が違うので、Linux（sandbox）上で実行する。`time.time()` をミリ秒単位で使っている実装もある。タイムゾーン（JST と UTC の 9 時間差）の取り違えも多い。
- 出典: Flash CTF「Elliptic Curve Conundrum」（同じ秒に 2 回接続すると nonce が一致） https://metactf.com/blog/flash-ctf-elliptic-curve-conundrum/

---

## ハッシュ

### [Crypto] hash(secret || msg) の MAC への長さ拡張攻撃（既存「Hash Extension Attack」への一般的な補足）
- 見分け方: MAC が `sha256(secret + data)`（MD5、SHA-1、SHA-256、SHA-512）で、HMAC ではない。data に `&admin=1` を付け足すと権限が変わる。
- 解法: 既知のハッシュ値を内部状態として読み込み、元のメッセージにパディングを加えた後ろに任意のデータを追加したメッセージのハッシュを、secret なしで計算する。secret の長さは不明なことが多いので、1〜64 程度を総当たりして送る。
- コードの要点:
  ```python
  import hlextend                       # pure Python。hashpumpy の代わり
  s = hlextend.new("sha256")
  new_msg = s.extend(b"&admin=1", b"user=guest", key_len, known_hex)
  new_mac = s.hexdigest()
  ```
- 落とし穴: 追加したパディングには `\x80` や `\x00` が含まれる。URL やJSON で送るときはエンコードし、サーバ側でバイト列として扱われるか確認する。SHA-3、BLAKE2、HMAC には効かない。
- 出典: SDCTF 2023「SHA256-CTR」 https://hackmd.io/@Arnav-Vora/SkksIyPX1l 、HackDay 2023「Trusted」 https://congkhainguyen.github.io/CTFs/HackDay2023/Cryptography/Trusted 、ctftime（鍵長を総当たりする例） https://ctftime.org/writeup/37270

---

## 楕円曲線・離散対数

### [Crypto] 楕円曲線の位数が小さい素数の積（Pohlig–Hellman）
- 見分け方: 標準でない自作の曲線（p、a、b が与えられる）で、ECDH や「Q = d·P から d を求めよ」という問題。
- 解法: 曲線の位数 N を計算して素因数分解する。各小さい素因数 q^e について、(N/q^e)·P と (N/q^e)·Q の離散対数を BSGS で求め、CRT で d mod N を合成する。PARI の `elllog` はこの処理を自動で行う。
- コードの要点:
  ```python
  import cypari2; pari = cypari2.Pari()
  E = pari.ellinit([a, b], p)
  N = pari.ellcard(E); print(pari.factor(N))
  d = pari.elllog(E, [Qx, Qy], [Px, Py])
  ```
- 落とし穴: N に大きい素因数が 1 つ残る場合でも、d が小さい素因数の積より小さければ、その素因数を除いて解ける。P の位数が N でなく、その約数の場合もある（`ellorder`）。p が合成数なら、p の各素因数上で解いて CRT で合わせる。
- 出典: CryptoHack の CryptoCTF 2021 解説（Tiny ECC など） https://blog.cryptohack.org/cryptoctf2021-hard 、LakeCTF 2023「keysharer」 https://github.com/stellarvector/blog/blob/fc2889aaa22089286f32b909a817fe0f8627a873/_writeups/2023/lakectf/keysharer.md

### [Crypto] 楕円曲線の位数が p と等しい（anomalous、Smart の攻撃）
- 見分け方: `ellcard(E) == p`。
- 解法: 曲線を p 進数体に持ち上げて、P と Q をそれぞれ p 倍する。その点の形式群のパラメータ（−x/y）の比が d mod p になる。writeup の多くは sage の `SmartAttack(P, Q, p)` 関数を使い回している。
- コードの要点:
  ```python
  # sage なし: cypari2 で E を Q_p 上（精度 O(p^2) 以上）に ellinit し、
  # 持ち上げた点を ellmul(E, P, p) で p 倍して、t = -x/y の比を mod p で取る
  ```
- 落とし穴: 持ち上げた曲線が偶然「正準持ち上げ」と一致すると失敗する。そのときは a、b に p の倍数を足して持ち上げ方を変える。先に `ellcard` で必ず判定する。
- 出典: UofTCTF 2024（Smart の攻撃） https://ctftime.org/writeup/38441 、CryptoHack の CryptoCTF 2021 解説 https://blog.cryptohack.org/cryptoctf2021-hard

### [Crypto] 特異な楕円曲線（判別式が 0）の離散対数を加法群・乗法群に移す
- 見分け方: 4a³ + 27b² ≡ 0 (mod p)。b が与えられず点から逆算させる問題では、計算した b がこの条件を満たしていることが多い。
- 解法: 3 次式の重根 x0 を求める。cusp（3 重根、y² = (x−x0)³）なら φ(x, y) = (x − x0)/y で加法群に移り、d = φ(Q)/φ(P) mod p。node（2 重根 x0 と単根 x1）なら、u = x − x0、α² = x0 − x1 とおいて φ = (y + αu)/(y − αu) で乗法群に移る。その後 F_p* 上の離散対数を解く（p−1 が滑らかなら簡単）。
- コードの要点:
  ```python
  # y^2 = x^3 + a x + b で a != 0 のとき: x0 = -3b/(2a), x1 = -2*x0 (mod p)
  u = lambda P: (P[0] - x0) % p
  al = sqrt_mod(x0 - x1, p)
  phi = lambda P: (P[1] + al*u(P)) * pow(P[1] - al*u(P), -1, p) % p
  d = discrete_log(p, phi(Q), phi(P))
  ```
- 落とし穴: α が F_p に無い（x0 − x1 が平方非剰余）場合は F_{p²} に移る。cypari2 の `ffgen` か、ノルムを取る工夫が必要。cusp の場合は単純な割り算になる。
- 出典: WorldWide CTF 2025「Faulty Curve」 https://krypt00.pages.dev/posts/faulty-curve-writeup 、ctftime（cusp と node の分類） https://ctftime.org/writeup/40367

### [Crypto] Diffie–Hellman や ElGamal の p−1 が滑らか（有限体の離散対数）
- 見分け方: 標準でない p（DH の安全素数でない）を使い、`g^x mod p` から x を求めさせる。p の生成が Pollard の p−1 と同じ形をしている。
- 解法: p−1 を素因数分解し、Pohlig–Hellman で x mod (p−1) を求める。sympy の `discrete_log` が自動で処理する。
- コードの要点:
  ```python
  from sympy.ntheory.residue_ntheory import discrete_log
  x = discrete_log(p, A, g)       # 引数の順は (法, 値, 底)
  # 速い代替: pari.znlog(pari.Mod(A, p), pari.Mod(g, p))
  ```
- 落とし穴: g の位数が p−1 の約数のときは、x はその位数を法としてしか決まらない。flag が長ければ候補を足して探す。p−1 の最大素因数が 2^50 を超えると sympy では間に合わない。
- 出典: TJCTF 2023（p−1 が滑らか） https://pseudoleon.github.io/tjctf-23 、BSides Prishtina 2026「Dukagjini DH」 https://amiraliu.vercel.app/writeups/bsides-prishtina-2026-writeup/dukagjini-dh

### [Crypto] ECDSA や DSA の nonce k の再利用（同じ r の 2 つの署名）
- 見分け方: 2 つの署名の r が同じ。k が固定、あるいはメッセージのハッシュや時刻から決まる。
- 解法: s1 − s2 = k⁻¹(z1 − z2) から k = (z1 − z2)/(s1 − s2) mod n。秘密鍵は d = (s1·k − z1)/r mod n。
- コードの要点:
  ```python
  k = (z1 - z2) * pow(s1 - s2, -1, n) % n
  d = (s1 * k - z1) * pow(r, -1, n) % n
  ```
- 落とし穴: z はハッシュを n のビット長に切り詰めた値。s の符号が反転している（low-s 正規化）場合は、s2 を −s2 にした組み合わせも試す。k の上位ビットが偏っているだけの場合は格子（HNP）になり、中級以上。
- 出典: Synack 2021 Open Invitational（MD5 の衝突で nonce を一致させる） https://medium.com/@pberba/synack-2021-open-invitational-ctf-crypto-writeup-d473260a3cd4 、bi0s CTF 2024 https://berliangabriel.github.io/post/bi0s-ctf-2024 、Flash CTF「Elliptic Curve Conundrum」 https://metactf.com/blog/flash-ctf-elliptic-curve-conundrum/

---

## 格子

### [Crypto] 低密度のナップサック（部分和）を LLL で解く
- 見分け方: 公開鍵が数十〜数百個の大きい整数の列で、暗号文は flag のビットが 1 の位置の要素の和（Merkle–Hellman）。密度 n / log2(max a_i) が 0.94 未満。
- 解法: 行 i を (2·e_i, N·a_i)、最後の行を (1, …, 1, N·s) とする格子を作って LLL を掛ける。成分がすべて ±1 で最後の成分が 0 の行を探すと、それがビット列（−1 → 1 に読み替える）になる（CJLOSS の埋め込み）。
- コードの要点:
  ```python
  from fpylll import IntegerMatrix, LLL
  n = len(a); N = 2**40
  M = IntegerMatrix(n + 1, n + 1)
  for i in range(n): M[i, i] = 2; M[i, n] = N * a[i]
  for j in range(n): M[n, j] = 1
  M[n, n] = N * s; LLL.reduction(M)
  ```
- 落とし穴: 解の行は反転（全体 ×−1）していることがある。両方の向きで読む。密度が高い、あるいは次元が 150 を超えると LLL では解けず、BKZ（`fpylll.BKZ`）が必要になる。n が 40 程度以下なら中間一致の方が確実。
- 出典: DantéCTF 2023（低密度攻撃） https://ctftime.org/writeup/37116 、Yauza CTF 2021 https://angmar2722.github.io/CTFwriteups/2021/yauza2021 、1337UP LIVE 2023（LLL で単純化） https://ctftime.org/writeup/38278

---

## 補助資料（手法の解説）
- CryptoHack（RSA、ECC、AES、格子の練習問題と解説）: https://cryptohack.org/
- ctf-wiki（RSA の各種攻撃の一覧）: https://wildwestcybersecurity.github.io/ctf-wiki-ENGLISH/crypto/asymmetric/rsa/rsa_module_attack/
- Cryptopals（ECB オラクル、CBC ビット反転、パディングオラクル、MT の複製）: https://cryptopals.com/sets/3/challenges/23
