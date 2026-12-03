import mariadb
import getpass
from database import (
    get_tasks,
    add_tasks,
    update_tasks,
    delete_tasks,
    toggle_task_status,
    get_task_by_id,
)
from validators import validate_title


def show_menu():
    """显示任务管理系统的操作菜单。"""
    print("""\n
===== MyTask 任务管理系统 =====
1. 新增任务
2. 查看任务列表
3. 修改任务名称
4. 删除任务
5. 切换任务完成状态
0. 退出程序
""")


def show_tasks(conn):
    """显示数据库中的全部任务。"""
    # F02：查看任务列表
    # 查询成功但没有任务时，显示提示
    rows = get_tasks(conn)
    if len(rows) == 0:
        print("暂无任务")
    else:
        # 逐条读取任务数据
        for row in rows:
            task_id = row[0]
            title = row[1]
            status = row[2]

            # 将数据库中的数字状态转换为文字
            if status == 0:
                state_text = "未完成"
            else:
                state_text = "已完成"

            # 输出任务编号、名称和状态
            print(f"ID:{task_id}|任务：{title}|状态：{state_text}")

def show_task_detail(conn, task_id):
    """显示指定任务的最新信息。"""
    row = get_task_by_id(conn,task_id)

    if row is None:
        print("未找到指定任务")
        return
    task_id = row[0]
    title = row[1]
    status = row[2]

    if status == 0:
        state_text = "未完成"
    else:
        state_text = "已完成"
    print(f"ID:{task_id}|任务：{title} | 状态：{state_text}")

def add_tasks_ui(conn):
    """接收用户输入并新增任务。"""
    # F01：接收用户输入的新任务名称
    title = input("请输入新任务名称：")

    try:
       # 调用数据库模块中的新增任务函数
       # 如果名称不合法，函数会抛出 ValueError
        new_task_id = add_tasks(conn, title)
        print("任务新增成功！")
        show_task_detail(conn, new_task_id)

    except ValueError as e:
       # 捕获输入验证错误并显示原因
        print(e)
    except mariadb.Error as e:
        print("新增任务时发生数据库错误！")
        print(e)

def edit_task_ui(conn):
    """接收用户输入并修改任务名称。"""
    # F03：输入需要修改的任务ID
    task_id_input = input("请输入需要修改的任务ID：")
    try:
        task_id = int(task_id_input)
    except ValueError:
        print("任务ID必须是整数")
    else:
        if task_id <= 0:
            print("任务ID必须是正整数")
        else:
            print(f"准备修改ID为{task_id}的任务")
            try:
                task = get_task_by_id(conn,task_id)
            except mariadb.Error as e:
                print("查询任务时发生数据库错误！")
                print(e)
                return

            if task is None:
                print("指定的任务ID不存在")
                return
            
            new_title = input("请输入修改后的任务名称：")
            try:
                new_title = validate_title(new_title)
            except ValueError as e:
                print(e)
                return

            while True:
                confirm = input("是否保存修改？(y/n)：").strip().lower()
                if confirm in ("y", "n"):
                    break
                print("输入无效，请输入 y 或 n")

            if confirm == "y":
                try:
                    update_tasks(conn, task_id, new_title)
                    show_task_detail(conn, task_id)

                except ValueError as e:
                    print(e)
                except mariadb.Error as e:
                    print(e)
            elif confirm == "n":
                print("已取消修改")
def delete_task_ui(conn):
    """接收用户输入并删除指定任务。"""
    # F04：删除任务
    delete_id_input = input("请输入需要删除的任务ID：")
    try:
        delete_id = int(delete_id_input)
    except ValueError:
        print("任务ID必须是整数")
    else:
        if delete_id <= 0:
            print("任务ID必须是正整数")
        else:
            # 检查任务ID是否存在
            try:
                task = get_task_by_id(conn, delete_id)
            except mariadb.Error as e:
                print("查询任务时发生数据库错误！")
                print(e)
                return
            if task is None:
                print("指定的任务ID不存在")
                return
            
            print(f"准备删除ID为{delete_id}的任务")
            while True:
                confirm_delete = input("确定要删除这个任务吗？(y/n)：").strip().lower()
                if confirm_delete in ("y", "n"):
                    break
                print("输入无效，请输入 y 或 n")
            if confirm_delete == "y":
                try:
                    delete_tasks(conn, delete_id)
                except ValueError as e:
                    print(e)
                except mariadb.Error as e:
                    print("删除任务时发生数据库错误！")
                    print(e)
            elif confirm_delete == "n":
                print("已取消删除")

def toggle_status_ui(conn):
    """接收任务ID并切换任务完成状态。"""
    # F05:切换任务完成状态
    toggle_id_input = input("请输入需要切换完成状态的任务ID：")
    try:
        toggle_id = int(toggle_id_input)
    except ValueError:
        print("任务ID必须是整数")
    else:
        if toggle_id <= 0:
            print("任务ID必须是正整数")
        else:
            print(f"准备切换ID为{toggle_id}的任务状态")
            try:
                toggle_task_status(conn, toggle_id)
                show_task_detail(conn, toggle_id)
            except ValueError as e:
                print(e)
            except mariadb.Error as e:
                print("切换任务状态时发生数据库错误！")
                print(e)

def main():
    """启动 MyTask 命令行程序。"""
    # 显示程序欢迎信息
    print("Welcome to MyTask!")

    # 获取数据库密码，输入时不显示密码字符
    password = getpass.getpass("请输入数据库密码")
    conn = None

    # 建立与 MariaDB 的连接
    try:
        conn = mariadb.connect(
            host="127.0.0.1",
            port=3306,
            user="mytask_user",
            password=password,
            database="mytask_db",
        )

        print("数据库连接成功！")
        while True:
            show_menu()
            choice = input("请选择操作（0～5）：")
            if choice == "1":
                print("你选择了：新增任务")
                add_tasks_ui(conn)
            elif choice == "2":
                print("你选择了：查看任务列表")
                show_tasks(conn)
            elif choice == "3":
                print("你选择了：修改任务")
                edit_task_ui(conn)
            elif choice == "4":
                print("你选择了：删除任务")
                delete_task_ui(conn)
            elif choice == "5":
                print("你选择了：切换任务完成状态")
                toggle_status_ui(conn)
            elif choice == "0":
                print("退出程序")
                break
            else:
                print("无效选项，请输入0～5")

    except mariadb.Error as e:
        print("数据库连接或查询失败！")
        print(e)

    # 关闭数据库连接
    finally:
        if conn is not None:
            conn.close()
if __name__ == "__main__":
    main()

    

