def validate_title(title):
    """验证任务名称，去除首尾空格，并返回有效的名称。"""

    # 删除任务名称首尾的空白字符
    title = title.strip()

    # 不允许空任务名称
    if len(title) == 0:
        raise ValueError("任务名称不能为空")

    # 任务名称最多允许100个字符
    if len(title) > 100:
        raise ValueError("任务名称不能超过100个字符")
    
    # 返回已经通过验证的名称
    return title

    
   
