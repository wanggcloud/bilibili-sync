import requests, datetime, os

# 配置区（从环境变量读取，更安全）
BILI_UID = os.getenv("BILI_UID")
FEISHU_APP_ID = os.getenv("FEISHU_APP_ID")
FEISHU_APP_SECRET = os.getenv("FEISHU_APP_SECRET")
APP_TOKEN = os.getenv("APP_TOKEN")
TABLE_ID = os.getenv("TABLE_ID")

def run():
    # 1. 获取B站数据
    res = requests.get(f"https://api.bilibili.com/x/relation/stat?vmid={BILI_UID}").json()
    fans = res['data']['follower']
    
    # 2. 获取飞书鉴权
    token_res = requests.post("https://open.feishu.cn/open-apis/auth/v3/app_access_token/internal", 
                              json={"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET}).json()
    token = token_res.get("app_access_token")
    
    # 3. 写入飞书
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records"
    data = {"fields": {"日期": int(datetime.datetime.now().timestamp() * 1000), "粉丝数": fans, "播放量": 0}} # 播放量需要Cookie暂设为0
    requests.post(url, headers={"Authorization": f"Bearer {token}"}, json=data)
    print("同步成功！")

if __name__ == "__main__":
    run()
