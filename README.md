# 微博评论采集脚本

一个简易的微博评论数据采集工具，支持两种采集模式：

1. **按微博 ID 采集**（`comments_by_id.py`）：指定单条微博 ID，采集其全部评论。
2. **按关键词采集**（`comments_by_keywords.py`）：根据关键词检索微博文章，再逐篇采集评论。

---

## 目录

- [环境要求](#环境要求)
- [安装依赖](#安装依赖)
- [配置 Cookie（重要）](#配置-cookie重要)
- [使用方法](#使用方法)
  - [模式一：按微博 ID 采集](#模式一按微博-id-采集)
  - [模式二：按关键词采集](#模式二按关键词采集)
- [输出结果](#输出结果)
- [常见问题](#常见问题)
- [安全与免责声明](#安全与免责声明)

---

## 环境要求

- Python 3.7 及以上
- 操作系统：Windows / macOS / Linux 均可

## 安装依赖

```bash
pip install requests beautifulsoup4
```

---

## 配置 Cookie（重要）

### 步骤

1. **复制模板文件**

   将仓库根目录下的 [cookie.txt.example](cookie.txt.example) 复制一份并重命名为 `cookie.txt`：

   ```bash
   # Windows (PowerShell / Git Bash)
   copy cookie.txt.example cookie.txt
   # macOS / Linux
   cp cookie.txt.example cookie.txt
   ```

2. **获取你的微博 Cookie**

   - 使用 Chrome / Edge 浏览器，登录 <https://weibo.com>
   - 按 `F12` 打开开发者工具，切换到 **Network（网络）** 面板
   - 刷新页面，任选一个请求（例如 `buildComments`）
   - 在 **Request Headers（请求标头）** 中找到 `cookie` 字段
   - 复制其**完整值**（一长串以 `;` 分隔的内容）

3. **写入 `cookie.txt`**

   打开 `cookie.txt`，删除示例内容，将复制到的 Cookie 字符串**单行粘贴**进去并保存。
   文件中以 `#` 开头的行会被视为注释，自动忽略。

> ⚠️ **请勿将 `cookie.txt` 上传到公共仓库或发给他人** —— Cookie 等同于你的登录态，泄露后他人可冒用你的账号。

---

## 使用方法

### 模式一：按微博 ID 采集

编辑 [comments_by_id.py](comments_by_id.py)，将 `data` 字典中 `'id'` 字段改为你要采集的微博 ID（即微博详情页 URL 中的那串数字）：

```python
data = {
    ...
    'id': '5117194482748026',   # 改成你要采集的微博 ID
    ...
}
```

如需调整采集页数（默认 50 页），修改文件末尾的 `range(1, 51)`。

运行：

```bash
python comments_by_id.py
```

结果保存为根目录下的 `data.csv`。

---

### 模式二：按关键词采集

编辑 [comments_by_keywords.py](comments_by_keywords.py) 顶部的关键参数：

```python
# 关键词列表（可写多个）
keywords = ['AI大模型']

# 数量阈值
MAX_COMMENTS_COUNT = 10   # 每个关键词最多采集多少条评论
MAX_ARTICLE_PAGE   = 2    # 检索文章的最大页数
MAX_COM_PAGE       = 1    # 每篇微博最多翻多少页评论

# 检索范围
timescope = '2026-01-01:2026-05-26'   # 文章发布时间范围
xsort     = 'hot'                     # 排序：hot=热门，可改为时间排序
```

运行：

```bash
python comments_by_keywords.py
```

结果按关键词分文件保存到 `result/` 目录，例如：`result/AI大模型_data.csv`。

---

## 输出结果

**模式一 `data.csv` 字段：**

| 字段 | 说明           |
| ---- | -------------- |
| 昵称 | 评论者昵称     |
| 性别 | 男 / 女 / 保密 |
| 地区 | IP 归属地      |
| 点赞 | 点赞数         |
| 回复 | 子回复数       |
| 评论 | 评论正文       |
| 时间 | 评论时间       |

**模式二 `result/{keyword}_data.csv` 字段：**

在上表基础上额外包含文章信息：`文章id`、`文章内容`、`文章时间`、`文章链接`。

CSV 编码为 `utf-8-sig`，使用 Excel 直接打开不会乱码。

---

## 常见问题

**Q1：运行时提示 `[错误] 未找到 cookie 文件`**
A：请按 [配置 Cookie](#配置-cookie重要) 一节创建 `cookie.txt`。

**Q2：API 返回 `这里还没有内容` 或 `ok=0`**
A：通常是 Cookie 过期或被风控。重新登录微博、重新复制 Cookie 到 `cookie.txt` 即可。

**Q3：采集到一半被限流**
A：脚本中已有随机休眠 `time.sleep(random.randrange(0, 100) * 0.001)`；如需更稳，可适当调大间隔、减少 `MAX_COM_PAGE` 或更换账号。

**Q4：关键词搜索时部分文章 mid 抓取失败**
A：微博页面结构偶尔变化或某些卡片为广告位，脚本会自动跳过；如大批失败，需更新 BeautifulSoup 选择器。

---

## 安全与免责声明

- 本项目仅供 **学习与个人研究** 使用，请遵守微博的 [服务条款](https://weibo.com/signup/v5/protocol) 及《网络安全法》《个人信息保护法》等相关法规。
- 严禁将采集到的数据用于商业用途、贩卖、骚扰他人或其他违法行为。
- 因使用本项目产生的一切后果由使用者自行承担，作者不承担任何责任。
- 严禁将自己的 `cookie.txt` 公开或分享给他人。
