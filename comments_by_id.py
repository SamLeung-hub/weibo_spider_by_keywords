##微博评论
##数据包地址：https://weibo.com/ajax/log/action?type=pic&uicode=20000390&fid=232150&act_code=4288&ext=module%3A01&t=1738869258563
import os
import sys
import requests
#导入csv模块
import csv


# ====================== 从外部文件读取 cookie ======================
# 将 cookie 抽离到 cookie.txt，避免分享代码时泄露登录凭证
COOKIE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cookie.txt')

def load_cookie(path):
    """从外部文件读取 cookie 字符串；忽略以 # 开头的注释行和空行"""
    if not os.path.exists(path):
        print(f"[错误] 未找到 cookie 文件：{path}")
        print("请参考 cookie.txt.example，新建 cookie.txt 并写入你的微博 cookie 后重试。")
        sys.exit(1)
    with open(path, 'r', encoding='utf-8') as fp:
        lines = [line.strip() for line in fp.readlines()]
    # 过滤注释和空行，拼接剩余内容为单行 cookie
    cookie_lines = [line for line in lines if line and not line.startswith('#')]
    cookie_str = ''.join(cookie_lines).strip()
    if not cookie_str:
        print(f"[错误] cookie 文件内容为空：{path}")
        sys.exit(1)
    return cookie_str

COOKIE = load_cookie(COOKIE_FILE)
# =====================================================================


#创建关键文件对象
f = open(file='data.csv', mode='w', encoding='utf-8-sig', newline='')
#字典写入方法
csv_writer = csv.DictWriter(f,fieldnames=[
    '昵称',
    '性别',
    '地区',
    '点赞',
    '回复',
    '评论',
    '时间'
])
# 写入表头
csv_writer.writeheader()
def GetContent(MaxId):
    #第一步 发送请求
    #模拟浏览器--请求标头
    headers = {
        'cookie': COOKIE,
        'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36'
    }
    #cookie是用来检验是否有账号的
    #user-agent 用户代理 表示浏览器/设备基本身份信息

    #请求网址
    url = 'https://weibo.com/ajax/statuses/buildComments'
    #查询参数
    data = {
        'flow': '0',
        'is_reload': '1',
        'id': '5117194482748026', # （微博id）
        'is_show_bulletin': '2',
        'is_mix': '0',
        'max_id': MaxId,
        'count': '10',
        'uid': '',
        'fetch_level': '0',
        'locale': 'zh-CN',
    }
    #发送请求
    response = requests.get(url=url, params=data, headers=headers)

    ##""获取数据""
    #获取响应的json数据
    json_data = response.json()

    ##""解析数据""
    #提取评论内容所在列表
    data_list = json_data['data']
    ##for循环遍历
    for index in data_list:
        try:
            city = index['source'].replace('来自','')
        except:
            city = '未知'
        ##提取数据评论相关数据
        name = index['user']['screen_name'] #昵称
        city = index['user']['location'] #地区
        text_raw = index['text_raw'] #评论
        gender = index['user']['gender'] #f->女 m->男
        like_counts = index['like_counts']#点赞
        total_number = index['total_number'] #回复数量
        time = index['created_at'] #评论时间
        if gender == 'f':
            sex = '女'
        elif gender == 'm':
            sex = '男'
        else:
            sex = '保密'
    #把数据保存到字典中
        dit = {
             '昵称': name,
             '性别': sex,
             '地区': city,
             '点赞': like_counts,
             '回复': total_number,
             '评论': text_raw,
             '时间': time
        }
        #写入数据
        csv_writer.writerow(dit)
        print(dit)
        #提取下一页max_id参数
    max_id = json_data['max_id']
    print(max_id,type(max_id))

    return max_id

#第一页 传入一个空的进去
max_id = ''
#采集50页
for page in range(1,51):
    print(f'正在采集第{page}页的数据内容')
    max_id = GetContent(MaxId=max_id)
    print(page)
    if max_id == 0: #采集完了
        break
