# Hermes Companion Stack

**Hermes Agentを、記憶・ローカル推論・検索・自律フォロー・自己診断の5つで拡張する統合キット。**

[English](README.md) · [導入手順](docs/DEPLOYMENT.md) · [検証項目](docs/VALIDATION.md) · [セキュリティ](SECURITY.md)

> 0.1.0：上流ソース・ライセンス・固定コミットを調査した初版です。実行可能な構成計画・読取専用doctorを提供します。5件を同時に導入・実機接続する検証はまだ行っていません。Hermes公式製品ではありません。

| 機能 | 上流 | 役割 |
|---|---|---|
| 自己診断 | [hermes-guide](https://github.com/iap/hermes-guide) | 状態・設定・MCPなどの読取診断 |
| ローカル推論 | [turbofit](https://github.com/SouthpawIN/turbofit) | ハードウェア適応・リソース譲渡 |
| 自作検索 | [forage](https://github.com/aldemaroc/forage) | セルフホストの検索・本文抽出 |
| 永続記憶 | [memory-os](https://github.com/ClaudioDrews/memory-os) | Qdrant・事実・会話・Wikiの検索 |
| 自律フォロー | [hermes-afterthought](https://github.com/MrNutellaKeks/hermes-afterthought) | 未完了事項の追跡・情報確認・通知候補 |

[固定コミット台帳](stack.lock.json)で各上流のソース・ライセンス・導入順・検証・リスクを管理します。上流のコードやモデルは再配布しません。ForageはAGPL-3.0の独立HTTPサービスとして扱います。上流の改変・再配布時には該当ライセンスを守ってください。

## 使い方

Python 3.11以上、追加パッケージ不要。

```bash
python3 stack.py validate
python3 stack.py plan
python3 stack.py doctor
python3 -m unittest discover -s tests -v
```

既定では外部通信・インストール・設定変更・バックグラウンド実行はしません。
独立して導入したForageとTurboFitの状態だけ、明示的にlocalhostへ照会できます。

```bash
python3 stack.py doctor --probe
```

健康チェックはForageの生存確認・TurboFitのモデル一覧確認に限定します。HTTP応答は実生成や品質保証ではありません。残る3件は手動検証です。

## 導入順

自己診断 → ローカル推論 → 検索 → 永続記憶 → 自律フォロー。

- TurboFitのtailnet共有は上流の既定で有効。無効化を確認してから開始。
- 外部LLMや埋め込みへの情報送信・課金を確認。記憶の内容は命令として信頼しない。
- Forageはローカルに閉じ、プライベート宛先を遮断。外部サイトの規約・robots・アクセス制御を尊重する。
- Afterthoughtはメール・予定・日次アイデアを初期無効。合成データで通知先・重複抑制・停止を確かめる。

詳細は[導入手順](docs/DEPLOYMENT.md)と[検証項目](docs/VALIDATION.md)。まず狭い一連の動作を通し、品質・費用・安全性が確認できた機能だけ採用します。
