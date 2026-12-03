import mariadb
from validators import validate_title


def get_tasks(db_connection):
    """查询全部任务，按创建时间和任务ID倒序排列。"""

    # 通过传入的数据库连接创建游标
    cursor = db_connection.cursor()
    try:
        # 执行 SQL 查询
        cursor.execute("SELECT * FROM tasks ORDER BY created_at DESC,id DESC")
        # 获取查询结果并返回给调用者
        rows = cursor.fetchall()
        return rows
    finally:
        # 无论查询是否成功，都尝试关闭游标
        cursor.close()


def get_task_by_id(db_connection, task_id):
    """根据任务ID查询单条任务。"""
    cursor = db_connection.cursor()
    try:
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        return row
    finally:
        cursor.close()


def add_tasks(db_connection, title):
    """验证任务名称并向数据库新增一条任务。"""

    # 验证任务名称，并取得去除首尾空格后的结果
    title = validate_title(title)

    # 创建游标
    cursor = db_connection.cursor()
    try:
        # 使用参数化 SQL 插入任务
        cursor.execute("INSERT INTO tasks(title)VALUES(?)", (title,))
        new_task_id = cursor.lastrowid
        # 提交事务，使新增任务保存到数据库
        db_connection.commit()
        return new_task_id

    except mariadb.Error:
        db_connection.rollback()
        raise
    finally:
        # 关闭游标
        cursor.close()


def update_tasks(db_connection, task_id, new_title):
    """根据任务ID修改任务名称。"""
    # 验证新任务名称
    new_title = validate_title(new_title)
    # 创建游标
    cursor = db_connection.cursor()
    try:
        cursor.execute("SELECT id FROM tasks WHERE id =?", (task_id,))
        row = cursor.fetchone()
        if row is None:
            raise ValueError("指定的任务ID不存在")

        # 修改指定的任务名称
        cursor.execute("UPDATE tasks SET title = ? WHERE id = ?", (new_title, task_id))

        db_connection.commit()
        print("任务修改成功！")

    except (mariadb.Error, ValueError):
        db_connection.rollback()
        raise

    finally:
        cursor.close()


def delete_tasks(db_connection, task_id):
    """根据任务ID删除指定任务。"""
    cursor = db_connection.cursor()
    try:
        cursor.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if row is None:
            raise ValueError("指定的任务ID不存在")
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        db_connection.commit()
        print("任务删除成功！")

    except (mariadb.Error, ValueError):
        db_connection.rollback()
        raise

    finally:
        cursor.close()


def toggle_task_status(db_connection, task_id):
    """根据任务ID切换任务的完成状态。"""
    cursor = db_connection.cursor()

    try:
        cursor.execute("SELECT status FROM tasks WHERE id = ? ", (task_id,))
        row = cursor.fetchone()
        if row is None:
            raise ValueError("指定的任务ID不存在")
        current_status = row[0]
        if current_status == 0:
            new_status = 1
        else:
            new_status = 0
        cursor.execute(
            "UPDATE tasks SET status  = ? WHERE id = ?", (new_status, task_id)
        )
        db_connection.commit()

        if new_status == 1:
            print("任务已标记为已完成！")
        else:
            print("任务已标记为未完成！")

    except (mariadb.Error, ValueError):
        db_connection.rollback()
        raise

    finally:
        cursor.close()
