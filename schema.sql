-- MyTask V2.0
-- データベース初期化SQL

-- データベースの作成
CREATE DATABASE IF NOT EXISTS mytask_db
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- 使用するデータベースの指定
USE mytask_db;

-- タスクテーブルの作成
CREATE TABLE IF NOT EXISTS tasks (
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