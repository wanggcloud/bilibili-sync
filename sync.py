import requests
import datetime
import os
import time

# 从 GitHub Secrets 中读取配置
BILI_UID = os.getenv("BILI_UID")
FEISHU_APP_ID = os.getenv("FEISHU_APP_ID")
FEISHU_APP_SECRET = os.getenv("FEISHU_APP_SECRET")
APP_TOKEN = os.getenv("APP_TOKEN")
TABLE_ID = os.getenv("TABLE_ID")

def run():
    print(f"开始执行... 目标 B站 UID: {BILI_UID}")
    
    # --- 1. 获取B站数据 (增加伪装头部) ---
    bili_url = f"https://api.bilibili.com/x/relation/stat?vmid={BILI_UID}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Referer": f"https://space.bilibili.com/{BILI_UID}"
    }
    
    try:
        response = requests.get(bili_url, headers=headers, timeout=10)
        res_json = response.json()
        if res_json.get('code') != 0:
            print(f"❌ B站返回错误: {res_json.get('message')}")
            return
        fans = res_json['data']['follower']
        print(f"✅ 成功获取粉丝数: {fans}")
    except Exception as e:
        print(f"❌ 获取B站数据失败，原因: {e}")
        print(f"收到的原始响应内容: {response.text[:100]}") # 打印前100个字符方便排查
        return

    # --- 2. 获取飞书令牌 ---
    print("正在申请飞书访问权限...")
    token_url = "https://open.feishu.cn/open-apis/auth/v3/app_access_token/internal"
    token_res = requests.post(token_url, json={"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET}).json()
    token = token_res.get("app_access_token")
    
    if not token:
        print("❌ 飞书权限申请失败，请检查 App ID 和 Secret 是否填反了")
        return

    # --- 3. 写入飞书表格 ---
    print("正在写入飞书表格...")
    write_url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records"
    # 注意：这里的列名必须和飞书里完全一样
    payload = {
        "fields": {
            "日期": int(datetime.datetime.now().timestamp() * 1000), 
            "粉丝数": fans, 
            "播放量": 0 # 暂时填0
        }
    }
    headers_fs = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    fs_res = requests.post(write_url, headers=headers_fs, json=payload).json()
    
    if fs_res.get("code") == 0:
        print("🎉 同步成功！快去飞书表格看看吧。")
    else:
        print(f"❌ 写入失败，飞书报错: {fs_res.get('msg')}")
        print("检查建议：1. 多维表格是否添加了该应用？ 2. 列名是不是'日期'、'粉丝数'？")

if __name__ == "__main__":
    run()
