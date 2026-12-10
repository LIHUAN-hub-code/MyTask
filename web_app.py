import os
import mariadb
from flask import Flask, render_template,request,redirect,url_for
from database import get_tasks,add_tasks,toggle_task_status,update_tasks,delete_tasks
from flask_wtf.csrf import CSRFProtect

# 必要な環境変数の確認
for env_name in ["MYTASK_DB_PASSWORD", "MYTASK_SECRET_KEY"]:
    if not os.getenv(env_name):
        raise RuntimeError(
            f"環境変数 {env_name} が設定されていません。"
        ) 
    
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["MYTASK_SECRET_KEY"]
CSRFProtect(app)

def get_connection():
     """连接 MariaDB 数据库。"""
     return mariadb.connect(
         host = "127.0.0.1",
         port = 3306,
         user = "mytask_user",
         password = os.environ["MYTASK_DB_PASSWORD"],
         database = "mytask_db"

     )

def render_task_page(error=None, status_code=200):
    """读取任务列表并显示页面。"""
    try:
        conn = get_connection()

        try:
            tasks = get_tasks(conn)
        finally:
            conn.close()

    except mariadb.Error:
        app.logger.exception("查询任务失败")
        return "データベースエラーが発生しました。", 500

    return render_template(
        "index.html",
        tasks=tasks,
        error=error
    ), status_code


@app.route("/")
def home():
    """显示任务列表。"""    
    return render_task_page()


@app.route("/add",methods = ["POST"])
def add_task():
    """接收表单数据，新增任务。"""
    title = request.form.get("title", "")
    
    try:
        conn = get_connection()
        try:
            add_tasks(conn,title)

        finally:
            # 关闭数据库连接
            conn.close()
    except ValueError as e:
        if str(e) == "任务名称不能为空":
            error_message = "タスク名を入力してください。"
        elif str(e) == "任务名称不能超过100个字符":
            error_message = "タスク名は100文字以内で入力してください。"
        else:
            error_message = "入力内容を確認してください。"
        
        return render_task_page(
            error = error_message,
            status_code = 400
        )
    except mariadb.Error:
        app.logger.exception("新增任务失败")
        return "データベースエラーが発生しました。", 500
        
    return redirect(url_for("home"))

@app.route("/toggle/<int:task_id>",methods = ["POST"])
def toggle_task(task_id):
    """切换指定任务的完成状态。"""
    try:
        conn = get_connection()
        try:
            toggle_task_status(conn,task_id)
        finally:
            conn.close()
    except ValueError:
        return"指定されたタスクが見つかりません。",404
    except mariadb.Error:
        app.logger.exception("切换任务状态失败")
        return "データベースエラーが発生しました。",500
    return redirect(url_for("home"))

@app.route("/edit/<int:task_id>",methods = ["POST"])
def edit_task(task_id):
    """修改指定任务的名称。"""
    new_title = request.form.get("title","")

    try:
        conn = get_connection()
        try:
            update_tasks(conn,task_id,new_title)
        finally:
            conn.close()
    except ValueError as e:
        if str(e) == "任务名称不能为空":
            error_message = "タスク名を入力してください。"
            status_code = 400
        elif str(e) == "任务名称不能超过100个字符":
            error_message = "タスク名は100文字以内で入力してください。"
            status_code = 400
        elif str(e) == "指定的任务ID不存在":
            error_message = "指定されたタスクが見つかりません。"
            status_code = 404
        else:
            error_message = "入力内容を確認してください。"
            status_code = 400

        return render_task_page(
            error = error_message,
            status_code = status_code
    )
    except mariadb.Error:
        app.logger.exception("修改任务失败")
        return "データベースエラーが発生しました。",500
    return redirect(url_for("home"))

@app.route("/delete/<int:task_id>",methods = ["POST"])
def delete_task(task_id):
    """删除指定任务。"""
    try:
        conn = get_connection()
        try:
             delete_tasks(conn,task_id)
        finally:
             conn.close()
    except ValueError:
        return "指定されたタスクが見つかりません。", 404
    except mariadb.Error:
        app.logger.exception("删除任务失败")
        return "データベースエラーが発生しました。", 500
    return redirect(url_for("home"))

        
    






