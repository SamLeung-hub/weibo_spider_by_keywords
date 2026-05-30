from bs4 import BeautifulSoup
import requests
import csv
import time
import random
import os
import sys

################################# 关键参数设置 ########################################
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

# 一、设置请求头
cookie_str = load_cookie(COOKIE_FILE)

# 从 cookie 中提取 XSRF-TOKEN
def extract_xsrf_token(cookie):
    for item in cookie.split(';'):
        item = item.strip()
        if item.startswith('XSRF-TOKEN='):
            return item.split('=', 1)[1]
    return ''

xsrf_token = extract_xsrf_token(cookie_str)

headers = {
    'cookie': cookie_str,
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36 Edg/148.0.0.0',
    'X-XSRF-TOKEN': xsrf_token,
    'Referer': 'https://weibo.com/',
    'Accept': 'application/json, text/plain, */*',
}

# 二、构造关键词列表
keywords = ['AI大模型']

# 设置数量阈值
MAX_COMMENTS_COUNT = 10  # 每个关键词最大评论数量阈值
MAX_ARTICLE_PAGE = 2      # 检索文章最大页数，不能设置过大，过大会出现不相关内容（建议先手动检索一下确定页数）
MAX_COM_PAGE = 1          # 每个微博评论的最大页数

# 搜索设置
timescope = '2026-01-01:2026-05-26'  # 时间范围
xsort = 'hot'  # 热门排序

########################################################################################

# 采集文章评论(1条)，返回值是下条评论的索引
def GetContent(writer, MaxId='', mid='5131891252658824', text='', text_link='', text_time='', comments_count=0):
    #请求网址
    url = 'https://weibo.com/ajax/statuses/buildComments'
    #查询参数
    params = {
        'flow': '0',
        'is_reload': '1',
        'id': mid,
        'is_show_bulletin': '2',
        'is_mix': '0',
        'max_id': MaxId,
        'count': '10',
        'uid': '',
        'fetch_level': '0',
        'locale': 'zh-CN',
    }
    #发送请求
    try:
        response = requests.get(url=url, params=params, headers=headers, timeout=15)
    except requests.RequestException as e:
        print(f"请求异常: {e}")
        return '', comments_count

    # 检查HTTP状态码
    if response.status_code != 200:
        print(f"HTTP状态码异常: {response.status_code}")
        return '', comments_count

    # 解析JSON，增加容错
    try:
        json_data = response.json()
    except Exception as e:
        print(f"JSON解析失败: {e}")
        return '', comments_count

    # 检查API返回状态
    if json_data.get('ok') == 0:
        msg = json_data.get('msg', '未知错误')
        print(f"API返回错误: {msg}")
        return '', comments_count

    # 安全获取 data 列表
    data_list = json_data.get('data')
    if data_list is None:
        print(f"API响应中无data字段, 返回内容: {list(json_data.keys())}")
        return '', comments_count

    if not data_list:
        print("当前文章无评论")
        return '', comments_count

    # for循环遍历评论
    for index in data_list:
        try:
            city = index['source'].replace('来自', '')
        except:
            city = '未知'
        # 提取评论相关数据
        name = index['user']['screen_name']
        city = index['user']['location']
        text_raw = index['text_raw']
        gender = index['user']['gender']
        like_counts = index['like_counts']
        total_number = index['total_number']
        time_c = index['created_at']
        if gender == 'f':
            sex = '女'
        elif gender == 'm':
            sex = '男'
        else:
            sex = '保密'
        # 把数据保存到字典中
        dit = {
            '文章id': mid,
            '文章内容': text,
            '文章时间': text_time,
            '文章链接': text_link,
            '昵称': name,
            '性别': sex,
            '地区': city,
            '点赞': like_counts,
            '回复': total_number,
            '评论': text_raw,
            '时间': time_c
        }
        # 写入数据
        csv_writer.writerow(dit)
        comments_count += 1
        print(dit)
        time.sleep(random.randrange(0, 100) * 0.001)

    # 安全获取下一页 max_id
    max_id = json_data.get('max_id', '')
    return max_id, comments_count

article_count = 0

for keyword in keywords:
    print(f"开始检索【{keyword}】文章")
    comments_count = 0
    # 创建保存文章（若 result 目录不存在则自动创建）
    os.makedirs('result', exist_ok=True)
    f = open(file=f'result/{keyword}_data.csv', mode='w', encoding='utf-8-sig', newline='')
    csv_writer = csv.DictWriter(f, fieldnames=[
        '文章id',
        '文章内容',
        '文章时间',
        '文章链接',
        '昵称',
        '性别',
        '地区',
        '点赞',
        '回复',
        '评论',
        '时间'
    ])
    csv_writer.writeheader()

    # 一、遍历关键词，获取关键词对应的文章(包括文章内容和id)
    article_url = 'https://s.weibo.com/weibo'
    for article_page in range(1, MAX_ARTICLE_PAGE + 1):
        if comments_count > MAX_COMMENTS_COUNT:
            print(f"当前关键词{keyword}已采集评论数量{comments_count},采集评论数量已经超过阈值，停止采集")
            break
        article_data = {
            'q': keyword,
            'xsort': xsort,
            'suball': '1',
            'timescope': f'custom:{timescope}',
            'Refer': 'g',
            'page': article_page,
        }
        article_response = requests.get(headers=headers, params=article_data, url=article_url, timeout=15)
        if article_response.status_code != 200:
            print("code:", article_response.status_code)
            continue
        soup = BeautifulSoup(article_response.text, 'html.parser')
        target_div = soup.select('div.card-wrap[action-type="feed_list_item"]')
        mid = ''
        text = ''
        text_link = ''
        text_time = ''
        for i in range(len(target_div)):
            try:
                mid = target_div[i]['mid'] if target_div[0] else None

                text = ""

                text_link = 'http:' + target_div[i].select_one('.from > a')['href']

                text_time = target_div[i].select_one('.from > a').text.strip()
                print(f'正在采集文章：{mid} {text_link} {text_time}')
                article_count += 1
            except Exception as e:
                print(e)
                print("采集文章信息失败，跳过当前文章信息采集")
                if mid != '':
                    print("尝试采集文章的评论")
                else:
                    print("采集下一篇文章")
                    continue
            max_id = ''

            # 二、采集文章评论
            for page in range(1, MAX_COM_PAGE + 1):
                print(f'正在采集第{page}页的数据内容')
                try:
                    max_id, comments_count = GetContent(csv_writer, MaxId=max_id, mid=mid, text=text, text_link=text_link, text_time=text_time, comments_count=comments_count)
                    if not max_id or max_id == 0:
                        print("当前文章的评论已经采集完成")
                        break
                except Exception as e:
                    print("错误：", e)
                    print("评论数据采集失败，跳到下一页评论")
                    continue

print("总共采集关键词数量：", len(keywords))
print("总共采集文章数量：", article_count)
print("总共采集评论数量：", comments_count)
