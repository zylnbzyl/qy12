# 一次性链接生成器 — Render 云端部署指南

## 目标
把「一次性访问链接生成器」部署到 Render 免费层，实现 **7×24 在线，你电脑关机也能生成链接、别人也能访问**。

## 前置准备
- 一个 GitHub 账号（如果没有，去 https://github.com 注册，免费）
- 本机已装 git（确认：命令行输 `git --version` 有版本号即可，本机已确认有）

---

## 第 1 步：在 GitHub 创建仓库（3 分钟）

1. 打开 https://github.com/new
2. 填写：
   - **Repository name**：`onetime-link`（或任意名字）
   - **Description**：一次性链接生成器
   - 选 **Private**（私有，只有你能看）或 Public 都行
   - **不要**勾选 "Add a README file"
3. 点 **Create repository**
4. 创建后会看到仓库地址，形如：
   ```
   https://github.com/你的用户名/onetime-link.git
   ```
   复制它，下一步要用。

---

## 第 2 步：把代码推送到 GitHub（2 分钟）

打开 **PowerShell**（或 Git Bash），依次执行：

```powershell
# 进入项目目录
cd "G:\诚海\Work Buddy\2026-07-19-19-56-07\onetime-link"

# 初始化 git 仓库
git init
git branch -M main

# 添加所有文件
git add .

# 提交
git commit -m "一次性链接生成器"

# 关联远程仓库（把下面的 URL 换成你第 1 步复制的地址）
git remote add origin https://github.com/你的用户名/onetime-link.git

# 推送
git push -u origin main
```

> 第一次推送时会弹出登录框，按提示用浏览器登录 GitHub 即可。
>
> 推送完成后，刷新 GitHub 仓库页面，应能看到 `server.py`、`index.html`、`expired.html`、`render.yaml` 等文件。

**如果你不想用命令行**：也可以在 GitHub 仓库页面点 `Add file → Upload files`，把 `onetime-link` 文件夹里的所有文件拖进去提交。效果一样。

---

## 第 3 步：在 Render 创建 Web Service（3 分钟）

1. 打开 https://render.com，点右上角 **Sign Up**，选 **GitHub** 登录（一键授权）
2. 登录后，点右上角 **New +** → 选 **Web Service**
3. 选 **Build and deploy from a Git repository**
4. 找到并选中你刚创建的 `onetime-link` 仓库（首次需点 `Configure account` 授权 Render 访问你的 GitHub 仓库）
5. 填写配置：
   - **Name**：`onetime-link-cleanmaster`（或任意，会成为 URL 的一部分）
   - **Runtime**：Python 3（Render 会自动检测）
   - **Build Command**：`pip install -r requirements.txt`
   - **Start Command**：`python server.py`
   - **Instance Type**：Free
6. 点 **Create Web Service**
7. 等待构建（约 1-3 分钟），状态会从 `Building` → `Live`
8. Live 后，页面顶部会显示你的公网链接，形如：
   ```
   https://onetime-link-cleanmaster.onrender.com
   ```
   **这就是你的生成器链接**，发给自己用。

---

## 第 4 步：验证

1. 打开你的 Render 链接，应看到高端生成器页面
2. 点「生成一次性链接」，得到 `https://你的域名.onrender.com/go/xxxxx`
3. 复制链接，在另一个浏览器/无痕窗口打开 → 应跳转到 CleanMaster 下载页
4. 再用第三个设备打开同一个链接 → 应显示「链接已失效」

---

## 重要的使用须知

### ✅ Render 免费层能做到的
- 7×24 在线，关机也能用
- 真正的一次性链接（首个访问者跳转，其他人失效）
- 每月 750 小时免费额度（单服务常驻够用）

### ⚠️ 免费层的两个限制
1. **休眠冷启动**：15 分钟无请求，服务会休眠。下次访问需等 30-60 秒"唤醒"。
   - 影响：第一个打开链接的人可能要多等半分钟
   - 应对：可接受就忽略；或花 $7/月升级 Starter
2. **重启后 token 清空**：服务重新部署或休眠重启时，已生成但未消费的 token 会丢失（访问返回"已失效"）。
   - 影响：生成了链接但对方还没打开，此时服务重启，对方会看到失效页
   - 应对：生成链接后尽快让对方打开；重要场景可升级到带持久磁盘的方案

### 想要更稳的持久化？
把 tokens.json 换成 Render PostgreSQL（免费层 90 天）。需要的话告诉我，我帮你改代码。

---

## 部署后更新代码怎么办？
本地改完文件后：
```powershell
cd "G:\诚海\Work Buddy\2026-07-19-19-56-07\onetime-link"
git add .
git commit -m "更新说明"
git push
```
Render 检测到 push 会自动重新部署，1-2 分钟后生效。

---

## 文件清单
```
onetime-link/
├── server.py          ← Python 后端（标准库，零依赖）
├── index.html         ← 生成器页面（高端深色金调）
├── expired.html      ← 链接失效页
├── render.yaml       ← Render 部署配置（blueprint）
├── requirements.txt  ← Python 依赖（空，仅标准库）
├── Procfile          ← 启动命令（备用）
├── 启动服务.bat       ← 本地方案备用（可选，不影响云端）
└── tools/            ← 本地隧道工具（云端部署用不到）
```

部署到 Render 时，`tools/` 目录和 `启动服务.bat` 不会被使用，但留着也无妨。

---

## 卡住了？
- GitHub 推送失败 → 检查是否登录、仓库地址是否正确
- Render 构建失败 → 看 Render 服务的 Logs 标签页
- 部署成功但访问 502 → 等 1 分钟再试（冷启动）
- 其他问题 → 把 Render 的 Logs 发给我看
