# MyTask - データベース設計書

- 文書バージョン：1.1
- 対象システム：V2.0（Web版）

## 改訂履歴

| バージョン | 改訂内容 |
| --- | --- |
| 1.0 | 開発前の初期データベース設計 |
| 1.1 | 実際のテーブル定義の反映、作成日時のタイムゾーン仕様の見直しおよび日本語化 |

## 1. データベース概要

MyTaskでは、タスクデータの保存および管理にMariaDBを使用する。

| 項目 | 内容 |
| --- | --- |
| データベース管理システム | MariaDB |
| データベース管理ツール | HeidiSQL |
| バックエンド開発言語 | Python |
| データベース名 | mytask_db |
| テーブル名 | tasks |
| ストレージエンジン | InnoDB |
| 文字セット | utf8mb4 |
| 照合順序 | utf8mb4_unicode_ci |

データベースにtasksテーブルを作成し、タスクのID、名称、完了状態および作成日時を管理する。

## 2. テーブル設計

### 2.1 tasksテーブルの概要

tasksテーブルは、登録されたタスクの情報を保存するためのテーブルである。

| カラム名 | データ型 | NOT NULL | デフォルト値 | 備考 |
| --- | --- | --- | --- | --- |
| id | INT | YES | 自動採番 | 主キー、AUTO_INCREMENT |
| title | VARCHAR(100) | YES | なし | タスク名 |
| status | TINYINT | YES | 0 | 完了状態 |
| created_at | DATETIME(3) | YES | CURRENT_TIMESTAMP(3) | 作成日時 |

### 2.2 id

#### カラム定義

- カラム名：id
- データ型：INT
- 主キー：PRIMARY KEY
- 自動採番：AUTO_INCREMENT
- NULL許容：不可

#### 役割

各タスクを一意に識別するためのIDである。

#### 設計ルール

- タスク登録時にデータベースがIDを自動的に割り当てる。
- ユーザーによるIDの入力は不要とする。
- アプリケーションから新規タスクのIDを手動で指定しない。
- タスクを削除しても、他のタスクのIDは変更されない。
- 通常の登録・削除操作では、割り当て済みのIDを再利用しない。

#### SQL定義

`id INT NOT NULL AUTO_INCREMENT PRIMARY KEY`

### 2.3 title

#### カラム定義

- カラム名：title
- データ型：VARCHAR(100)
- NULL許容：不可
- 最大文字数：100文字
- 重複：許可

#### 役割

タスク名を保存する。

#### 設計ルール

- 空文字または空白文字のみのタスク名は登録できない。
- サーバー側では、タスク名の先頭と末尾の空白文字を除去してから検証する。
- 空白文字の除去後の文字数は100文字以内とする。
- 同一名称のタスクを複数登録できる。
- Pythonによる入力値チェックを行う。
- データベース側でもNOT NULL、VARCHAR(100)およびCHECK制約を設定する。
- CHECK制約により、TRIM関数で前後のスペースを除去した結果が空文字となる値を制限する。

#### SQL定義

`title VARCHAR(100) NOT NULL CHECK (CHAR_LENGTH(TRIM(title)) > 0)`

### 2.4 status

#### カラム定義

- カラム名：status
- データ型：TINYINT
- NULL許容：不可
- デフォルト値：0
- 許容値：0、1

#### 役割

タスクの完了状態を保存する。

#### ステータス定義

| 値 | 状態 |
| --- | --- |
| 0 | 未完了 |
| 1 | 完了 |

#### 設計ルール

- 新規タスクの初期ステータスは0（未完了）とする。
- ステータスは0から1、または1から0に変更できる。
- CHECK制約により、0および1以外の値を制限する。
- ステータスを変更しても、タスクID、タスク名および作成日時は変更されない。

#### SQL定義

`status TINYINT NOT NULL DEFAULT 0 CHECK (status IN (0, 1))`

### 2.5 created_at

#### カラム定義

- カラム名：created_at
- データ型：DATETIME(3)
- NULL許容：不可
- デフォルト値：CURRENT_TIMESTAMP(3)

#### 役割

タスクが登録された日時を保存する。

#### 日時形式

`YYYY-MM-DD HH:MM:SS.sss`

ミリ秒単位で作成日時を記録する。

#### 設計ルール

- タスク登録時にデータベースが作成日時を自動的に記録する。
- 作成日時はデータベースのセッションタイムゾーンに従って記録する。
- 本システムではアプリケーションからタイムゾーンを明示的に設定しない。
- タスク名またはステータスを変更しても、作成日時は変更されない。
- タスク一覧は作成日時の降順で取得する。
- 作成日時が同一の場合は、タスクIDの降順で取得する。

#### SQL定義

`created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3)`

## 3. テーブル作成SQL

```sql
CREATE TABLE tasks (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL
        CHECK (CHAR_LENGTH(TRIM(title)) > 0),
    status TINYINT NOT NULL DEFAULT 0
        CHECK (status IN (0, 1)),
    created_at DATETIME(3) NOT NULL
        DEFAULT CURRENT_TIMESTAMP(3)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci;
```
