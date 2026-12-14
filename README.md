# malum — デジタルフォレンジック演習ラボ macOS 版

[palaestra](https://github.com/Hartmann0314/palaestra) の macOS 対応版です。押収した端末を Windows PC から **業務用 Mac(SATO-MBP、Intel MacBook Pro、macOS 15)** に置き換え、macOS 固有の証拠(統合ログ、Safari の History.db、knowledgeC.db、zsh_history、拡張属性、LaunchAgent、Endpoint Security、QuarantineEventsV2 など)を解析する演習にしています。

VM やツールのインストールなしに、ブラウザだけで動きます。証拠データはページを開いたときに JavaScript で組み立てられ、擬似ターミナルにコマンドを打って解析します。データは外部に送信されません。

## 使い方

`index.html` をブラウザで開くだけで動きます。

- 各演習の手順をターミナルで完了すると、設問に回答できるようになります。
- `help` でコマンド一覧、`hint` で次の手順のヒントを表示します。
- 進捗はブラウザの localStorage(`fdlab-mac-progress-v1`)に保存されます。Windows 版とは別に保存されます。

## シナリオ(事件番号 2026-1120)

研究開発部の社外秘図面「AURORA」の流出疑い。従業員 sato の業務用 Mac を調べます。

| # | 演習 | 主な証拠・ツール(擬似実装) |
|---|---|---|
| 1 | イメージ取得 | lsblk, dmesg, blockdev, dd, dc3dd |
| 2 | 証拠保全 | sha256sum |
| 3 | ファイル解析 | APFS(NXSB / APSB、ファイルシステムツリー)、fsstat, fls -r, istat, icat, file, xxd |
| 4 | 削除ファイル | コピーオンライトで残った古いツリーノード(xid)、fls -d, istat, icat |
| 5 | カービング | sigfind -b 4096, dd, foremost |
| 6 | 統合ログ | `log show` 形式の unifiedlog.txt、grep、date(UTC / JST 変換) |
| 7 | ブラウザ履歴 | Safari の History.db、sqlite3(JOIN、Mac 絶対時刻の変換) |
| 8 | メモリ解析 | Volatility 3(banners.Banners, mac.pslist / pstree / psaux / netstat / lsof) |
| 9 | 操作・実行履歴 | zsh_history(EXTENDED_HISTORY)、knowledgeC.db、mac.list_files、strings |
| 10 | ステガノグラフィ | pngcheck, exiftool, zsteg, xattr(拡張属性) |

調査の途中で外部への不審な通信や不審な実行ファイル(syncagentd)を見つけると、**分岐:マルウェア調査** が始まります。

| # | 演習 | 主な証拠・ツール |
|---|---|---|
| B1 | メール解析 | invoice.eml、emldump.py、sha256sum -c |
| B2 | 添付ファイル | ZIP 内の .app バンドル、plutil(Info.plist)、Mach-O の表層解析 |
| B3 | 実行の痕跡 | Endpoint Security ログ(eslogger 風 JSON)、Gatekeeper の回避、LaunchAgent、QuarantineEventsV2 |
| B4 | C2 通信 | Zeek の conn.log / dns.log / http.log |
| B5 | LOTL 活動 | mac.bash、mac.list_files、strings(dig, ping, smbutil, mount_smbfs, ditto, nc, curl) |

最後に報告書ページで時系列・IOC・結論をまとめます。

## Windows 版との主な対応

| Windows 版 | macOS 版 |
|---|---|
| FAT 風(E5 で削除) | APFS 風(コピーオンライト、古いノードから復元) |
| イベントログ(events.csv) | 統合ログ(unifiedlog.txt) |
| Chrome History(WebKit 時刻) | Safari History.db(Mac 絶対時刻、2 表の JOIN) |
| cmdscan / consoles | zsh_history、Terminal の画面出力(メモリ) |
| shellbags / Shimcache / Amcache | knowledgeC.db、mac.list_files |
| PE(MZ)、二重拡張子 .pdf.exe | Mach-O(CF FA ED FE)、.pdf.app バンドル |
| Sysmon、Run キー | Endpoint Security、LaunchAgent |
| PowerShell -enc | sh + base64 |
| NTFS の ADS | 拡張属性(xattr) |
| robocopy / tar / bitsadmin | cp -Rv / ditto / nc・curl |
| winpmem | memgrab(架空のツール) |

## ファイル構成

```
index.html          ビルド済みの完成版(これを開く)
src/src.html        編集用のソース(画像部分は %%JPG%% という印)
src/blueprint.b64   カービング演習で復元する JPEG(Base64)
build.py            src から index.html を作り直すスクリプト
```

ソースを編集したら、次のコマンドで `index.html` を作り直します。

```bash
python3 build.py
```

主なデータは `src/src.html` 内の配列にまとまっています。

- 設問: `QS` / 手順: `STEPS` / 演習の説明: `MS`
- ディスクイメージ: `FT`(ファイルとディレクトリ)、`buildImage` / `parseAPFS`
- 統合ログ: `EV` / ブラウザ履歴: `HIST` / アプリ利用記録: `KC` / zsh 履歴: `ZSH`
- ミニ SQLite: `DBS`(History.db、knowledgeC.db、QuarantineEventsV2 の表定義)
- メモリの内容: `PROCS`, `NET`, `LFILES`, `BASH`, `CPV`
- Endpoint Security ログ: `mkES` / Zeek ログ: `mkZeek`
- ステガノグラフィで隠す文字列: `STEG_MSG` / 拡張属性: `XATTR`
- 分岐が始まる条件: `checkBranch`

## 注意

- ディスクイメージは APFS 風の簡略版です(ブロック 4096 バイト。オブジェクトマップを省いて APSB にツリーの位置を直接書き、ツリーのレコードを 128 バイト固定長にしています。パーティション表も省略)。実際の Mac の内蔵 SSD は T2 / Apple シリコンで暗号化されていますが、シナリオでは FileVault 無効の Intel Mac としています。ログ形式も教材用に簡略化しています。コマンドは主なオプションのみ対応の擬似実装です。
- `memory.raw` は本物のメモリイメージではなく、Volatility 3 の mac プラグインの出力を模した教材用データです。実際の Mac、特に Apple シリコン搭載機では物理メモリの取得は困難で、取得ツール memgrab は架空のものです。
- マルウェア検体は Mach-O のヘッダと文字列を埋め込んだだけの実行できないダミーです。
- 登場する人物・組織・ドメインは架空です。ドメインは `.example`、IP アドレスは文書用の範囲(192.0.2.0/24、198.51.100.0/24、203.0.113.0/24)のみを使っています。
- ステガノグラフィ演習の画像は「MITRE」の文字を描いただけの代替画像で、実際のロゴではありません。

## ライセンス

MIT License(`LICENSE` を参照)
