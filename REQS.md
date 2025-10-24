# 要求定義書 — Health Care Voice to SOAP

作成者: （あなた）
日付: 2025-10-21

この文書は、Django を用いたオンプレミス音声→文字起こし→LLMでSOAP分類システムの要求定義書です。
対象ユーザは保健所の医師です。システムはこのPC上で動作し、外部公開しません。

---

## 1. 概要

医師が音声入力（MP3）で記録を作成し、システムは音声認識（STT）でテキスト化、続いてローカルLLM（Gemma / gpt-oss）でSOAP（Subjective, Objective, Assessment, Plan）に自動分類します。生成されたSOAPは保存され、一覧・詳細で確認、編集、再分類、エクスポート（Word / PDF）が可能です。ログインは Django 標準認証を使用します。

---

## 2. 前提・決定事項（ユーザ指定）

- デプロイ: このPC のオンプレミスのみ。外部公開しない。
- LLM: ローカル運用（Gemma および gpt-oss を使用予定）。
- STT: Japanese を主要ターゲット言語。faster-whisper の `turbo` モデルを使用する想定。
- 音声保存: 長期保存（音声ファイルも同時に保存）。
- 認証: Django 標準認証を使用（ログイン機能あり）。
- 同時処理量: 数台の端末から同時アクセスの可能性あり（同時ジョブを想定）。
- エクスポート: Word (.docx) と PDF を選択可能にする。

---

## 3. 主要機能要件

### 3.1 ユーザ管理
- Django の標準ユーザ（username, email, password）でログイン/ログアウト
- ロール: 医師（基本権限）、管理者（ユーザ管理、監査ログ参照）

### 3.2 音声登録
- ブラウザからの MP3 ファイルアップロード（multipart/form-data）
- `record/` フォルダなどローカルの既存ファイルを取り込める（ファイル名指定または最新ファイル）
- アップロード時にファイルサイズ上限のバリデーション

### 3.3 音声前処理
- ffmpeg を用いた変換（Vosk 用に 16kHz, mono, PCM WAV へ、faster-whisper は元MP3でも可）

### 3.4 STT（文字起こし）
- faster-whisper (model=`turbo`) を使用して日本語を文字起こし
- 各処理の実行時間（秒）を測定し、Record に保存（`stt_time_sec`）
- STT の出力の信頼度/スコアが取得可能なら保存

### 3.5 LLM による SOAP 分類
- ローカルLLM（Gemma / gpt-oss）を実行して SOAP を抽出
- LLM 実行時間を測定し保存（`llm_time_sec`）
- 出力は JSON スキーマで検証して保存
- 医師が編集可能な UI を提供（誤り修正は必須ワークフロー）

### 3.6 記録管理（Record）
- 保存データ: 音声ファイルパス、transcription_text、SOAP（S/O/A/P 各箇所）、STT/LLM 実行時間、モデル名/バージョン、作成者、作成日時、更新日時、ステータス（pending/processing/done/failed）、削除フラグ
- 一覧表示（ページング）、検索（キーワード、日付範囲、作成者、タグ）
- 詳細表示に音声プレーヤ、原文、SOAP 各セクション、編集機能
- 再分類（transcription 編集後に LLM を再実行するボタン）

### 3.7 エクスポート
- レコードを Word（.docx）または PDF で出力する機能
- エクスポートには SOAP 各セクション、メタデータ、作成者情報を含める

### 3.8 監査ログ
- Record の作成・編集・削除・再分類などの履歴を AuditLog として永続化
- 各ログに: user, action, timestamp, details を保存

---

## 4. 非機能要件

- セキュリティ: ローカル運用でも HTTPS（自己署名可）で通信を保護することを推奨（将来的に公開する可能性を考慮）
- データ保護: ディスク上の音声ファイル・データベースは OS 標準の暗号化を利用（必要ならアプリ内暗号化）
- プライバシー: LLM/外部APIを使う場合は PHI 非送信が原則だが、本仕様はローカルLLMを前提
- パフォーマンス: 同時に数端末からジョブ投入されることを想定するので、ジョブ処理は非同期ワーカー（Celery + Redis など）で行うことを推奨
- ロギング: 処理時間、エラー、モデルバージョンをログに記録

---

## 5. データモデル（Django モデル案）

### User
- Django 標準 User

### Record
- id: UUID (primary key)
- title: CharField (nullable)
- created_by: ForeignKey(User)
- created_at: DateTimeField(auto_now_add=True)
- updated_at: DateTimeField(auto_now=True)
- audio_file: FileField (保存パス)
- audio_format: CharField (mp3/wav/...) 
- audio_duration_sec: FloatField (nullable)
- sample_rate: IntegerField (nullable)
- channels: IntegerField (nullable)
- language: CharField (default="ja")
- transcription_text: TextField (nullable)
- stt_engine: CharField (例: "faster-whisper:turbo")
- stt_model_version: CharField (nullable)
- stt_time_sec: FloatField (nullable)
- llm_engine: CharField (例: "gemma", "gpt-oss")
- llm_model_version: CharField (nullable)
- llm_time_sec: FloatField (nullable)
- soap_s: TextField (nullable)
- soap_o: TextField (nullable)
- soap_a: TextField (nullable)
- soap_p: TextField (nullable)
- tags: JSONField / ManyToMany(Tag) (任意)
- patient_identifier: CharField (nullable)  # 患者ID等、必要なら保存（運用ルールに注意）
- status: CharField(choices=(pending, processing, done, failed), default='pending')
- deleted: BooleanField(default=False)

### AuditLog
- id: Auto
- record: ForeignKey(Record, nullable=True)
- user: ForeignKey(User, nullable=True)
- action: CharField (create/update/delete/reclassify/export)
- timestamp: DateTimeField(auto_now_add=True)
- details: JSONField

---

## 6. API（主要エンドポイント）

- `POST /api/upload/` — ファイルアップロードと Record 作成（同期またはジョブID を返す）
  - Request: multipart/form-data { file: mp3, title?, patient_identifier? }
  - Response: { record_id, job_id (if async), status }

- `GET /api/records/` — レコード一覧（paging, filter params）
- `GET /api/records/{id}/` — レコード詳細（SOAP, timings, audio URL）
- `PUT /api/records/{id}/` — レコード更新（transcription_textの編集やタグ）
- `POST /api/records/{id}/reclassify/` — LLM により再分類（編集後に呼び出す）
- `GET /api/records/{id}/export?format=pdf|docx` — エクスポート
- `POST /api/auth/login/` — Django 標準ログインエンドポイント

---

## 7. UI 要求（簡潔）

1. ログイン画面（Django auth）
2. 音声アップロード画面: ファイル選択 / タイトル / 患者ID / アップロードボタン
3. 一覧画面: 検索バー（日付, キーワード, 作成者, タグ）、一覧（title, date, status, actions）
4. 詳細画面: 音声プレーヤ、原文表示（編集可能）、SOAP 各ブロック（編集可能）、再分類ボタン、エクスポートボタン
5. アップロード後は処理キューの状態（pending/processing/done/failed）を表示

---

## 8. 実装上の注意 / 技術選択

- フロント: Django templates（小規模なら）または React/Vue を選択可能（ただし単独PC運用なら Django templates で十分）
- 非同期: Celery + Redis を推奨（同一PC上に Redis を構築）
- DB: SQLite でも開発は可能だが、本番的に安定させたいなら PostgreSQL を推奨
- ファイル保存: プロジェクト下の `media/` に保存。将来 S3 等に切り替えられる設計にする
- LLM 実行: Gemma / gpt-oss の実行方法により HTTP API ラッパーを作る（Worker プロセスから呼ぶ）
- モデルバージョン管理: stt_model_version, llm_model_version を各 Record に保存する

---

## 9. ロギング・監査

- AuditLog を用意し、レコード操作や再分類などを記録
- エラー・例外はサーバログに出力し、ユーザへは分かりやすいエラーメッセージを返す

---

## 10. 受け入れ基準

- 医師がログインできる
- MP3 をアップロードして Record が作成され、`done` になり SOAP が保存される
- SOAP 各セクションを編集できる
- レコードを Word または PDF で出力できる
- 同時に数端末からアップロードしても、ジョブは処理される

---

## 11. 保存するメタデータ（推奨一覧）

- file_name
- file_path
- file_size_bytes
- audio_duration_sec
- sample_rate
- channels
- language
- uploaded_by (user)
- uploaded_at
- stt_engine, stt_model_version, stt_time_sec
- llm_engine, llm_model_version, llm_time_sec
- transcription_text
- soap_s, soap_o, soap_a, soap_p
- tags
- patient_identifier
- status
- audit log references

---

## 12. 次のタスク（実装の最短順）

1. Django プロジェクトとユーザ認証の scaffold
2. Record モデルとアップロード API / フォーム（media 保存）
3. 非同期ジョブ基盤（Redis + Celery）と Worker の骨組み
4. STT の統合（faster-whisper:turbo） — Worker 実装
5. LLM ラッパー（Gemma / gpt-oss）と SOAP 分類 — Worker 実装
6. UI（一覧 / 詳細 / 編集）とエクスポート（docx/pdf）
7. 監査ログ実装とセキュリティチェック

---

### 付記: 確認してほしいこと
- `transcription`→`SOAP` に使う LLM の入力長（transcript サイズ）や prompt 設計の方針
- 同時ジョブ数に対する Worker 数やメモリ見積もり（このPCのリソースを教えてください）



---

以上。修正や追加項目があれば言ってください。ファイルは `/Users/hakata/git/health_care_check/REQS.md` に保存しました。
