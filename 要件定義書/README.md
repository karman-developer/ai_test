# 製品メンテナンス・不具合情報 承認および公開システム

FastAPI + SQLAlchemy + SQLite の API と React + TypeScript + Vite の画面です。

## 動作環境

- Python 3.11 以上（確認済み: Python 3.13.14）
- Node.js 20 以上（確認済み: Node.js 25.8.1）

## 初回セットアップ

PowerShell をプロジェクトルートで開きます。

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python seed.py
```

別の PowerShell でフロントエンドの依存を入れます。

```powershell
cd frontend
npm install
```

## 起動

バックエンド（プロジェクトルートから実行）:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

フロントエンド（別の PowerShell）:

```powershell
cd frontend
npm run dev
```

- 公開画面: <http://localhost:5173/>
- 管理画面: <http://localhost:5173/admin>
- API ドキュメント: <http://localhost:8000/docs>
- ヘルスチェック: <http://localhost:8000/api/health>

ローカル確認用の管理者トークンは `local-admin-token`、同期 API キーは `local-system-api-key` です。管理画面のログイン画面で管理者トークンを入力してください。本番環境では必ず環境変数で長くランダムな値に置き換えてください。

## テストとデータ

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pytest
```

デモデータは `python seed.py` で投入します。何度実行してもサンプル5件を重複登録しません（pending 3件、approved 2件）。SQLite ファイル `backend/maintenance.db` は起動時に自動作成されます。

同期 API は `POST /api/system/sync` に JSON 配列を送り、`X-API-Key: local-system-api-key` ヘッダーで認証します。承認済みの既存レコードは同期で上書きせず、pending のレコードだけ更新します。

## 画面

- 公開画面では承認済みのお知らせだけを表示し、製品名・型番で絞り込めます。
- 管理画面は Bearer トークン認証を行います。ステータス別フィルター、社内メモとコストの確認、承認・差戻し操作ができます。
- 公開 API の Pydantic レスポンスモデルには社内限定項目を定義していません。
