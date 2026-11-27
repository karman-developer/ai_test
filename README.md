<img width="45%" alt="テストアプリ管理画面" src="https://github.com/user-attachments/assets/e866ad42-2f04-4707-be9a-d372aa4673a6" />
<img width="45%" alt="テストアプリパワポ表紙" src="https://github.com/user-attachments/assets/32c719ca-c985-4e03-b6c8-e7f457ad293a" />

# ai_test
想定される要件からアプリ開発と提案資料を作成

# AI駆動開発パイプライン検証：要件定義から実装・提案資料作成までの一貫自動化

## 1. プロジェクト概要
打ち合わせの議事録メモ（非構造化データ）から、システム仕様書の策定、関係者合意用の提案資料（PowerPoint）作成、さらに Web アプリケーションの実装・単体テストまでを **生成AIとAIコーディングエージェント（Codex）の協働によって一気通貫で高速化する** 検証プロジェクトです。

### 検証テーマ（サンプル業務シナリオ）
**「製品メンテナンス・不具合情報 承認および公開システム」**
- **課題**：既存基幹システムの情報を外部公開したいが、社内機密情報（想定コスト・内部原因メモ）の誤公開リスクや、確認・転記の手作業負荷が高い。
- **解決策**：基幹システム連携データを「未承認」として取り込み、品質保証部の管理者がWeb上で精査・承認したデータのみを一般向けWebサイトへ自動公開する仕組みを構築。

---

## 2. 実践したAI協働開発フロー（全体像）

```text
[1. 会議の議事録・メモ]
       │  ▼ 生成AIによる要件抽出・構造化
[2. システム仕様書 (SPEC.md)]
       ├──▶ [3-A. 関係者合意用資料 (system_proposal.pptx)]  ※人間向けアウトプット
       └──▶ [3-B. Codex による自動実装・単体テスト]          ※開発AI向けアウトプット
               ├── Backend : Python (FastAPI) + SQLite
               └── Frontend: React + TypeScript
```

1. **要件抽出・仕様書化（`SPEC.md`）**
   - 曖昧な会話メモから、テーブル定義・権限設計・API仕様・不明点リストをMarkdown形式の仕様書として構造化。
2. **提案資料の自動生成（`system_proposal.pptx`）**
   - 仕様書をもとに、業務フロー図や画面イメージを含む関係者説明用の PowerPoint 資料を Python（`python-pptx`）で自動生成。
3. **アプリケーション実装・テスト自動化（Codex）**
   - `SPEC.md` を開発エージェントに読み込ませ、バックエンドAPI・フロントエンド画面・ダミーデータ投入・単体テストの実行までを自動構築。

---

## 3. 技術スタック

| 領域 | 採用技術（ローカル検証環境） | 本番想定（AWS構成） |
| :--- | :--- | :--- |
| **Frontend** | React, TypeScript, Vite | AWS Amplify / S3 + CloudFront |
| **Backend** | Python 3.13, FastAPI, SQLAlchemy | AWS Lambda / ECS |
| **Database** | SQLite | Amazon RDS (PostgreSQL) |
| **Auth（認証）** | トークン認証（モック） | Amazon Cognito |
| **AI / Tools** | Chat AI, Codex (VS Code), `python-pptx` | Azure OpenAI / Amazon Bedrock |

---

## 4. 工夫した点・品質担保のポイント（Human-in-the-Loop）

AIにすべてを丸投げするのではなく、実務を想定して以下のポイントで人間のレビューと設計上のガードを組み込んでいます。

- **APIレベルでの機密情報遮断**
  - フロントエンドで非表示にするだけでなく、バックエンドの公開用API（`GET /api/public/notices`）のレスポンススキーマ定義から社内限定項目（`internal_cause_memo`, `estimated_cost`）を完全に除外し、単体テストで自動検証。
- **ステート管理による公開制御**
  - データは初期状態 `pending`（未承認）で登録され、管理画面で `approved`（承認済み）に変更されたレコードのみが公開画面に表示される設計。
- **技術選定の使い分け視点**
  - 社内完結の定型承認フローであれば **Power Platform（ローコード）** で迅速に構築し、社外公開・大規模アクセス・柔軟なUI制御が必要なケースでは本構成（**AWS + Python + React/TS**）を選択する使い分けを想定。

---

## 5. ディレクトリ構成（予定・構成例）

```text
ai_test/
├── 議事録.md
├── SPEC.md                 # 議事録から生成したシステム仕様書
├── system_proposal.pptx    # 自動生成した関係者説明用プレゼン資料
├── 要件定義書/              # 自動生成した技術仕様書
├── backend/                # FastAPI バックエンド & 単体テスト
└── frontend/               # React + TypeScript フロントエンド（公開画面・管理画面）
```

---

## 6. 今後の拡張予定（Next Step）
- AWS CDK / Terraform によるインフラコード（IaC）の追加
- Amazon Cognito を用いたロールベースアクセス制御（RBAC）の実装
- 実際のスクリーンショットの掲載（公開画面・管理承認画面）
