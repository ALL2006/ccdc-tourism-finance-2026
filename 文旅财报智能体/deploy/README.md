# 文旅财报智能体 - 服务器部署指南

## 快速部署（推荐）

### 前置条件
- 一台云服务器（阿里云/腾讯云，2核2G即可）
- Ubuntu 22.04 LTS 系统
- 一个LLM API密钥（DeepSeek 或 智谱AI）

---

## 步骤一：购买服务器

### 阿里云轻量应用服务器（推荐）
1. 访问 [阿里云轻量应用服务器](https://www.aliyun.com/product/swas)
2. 选择配置：2核2G，30-50元/月
3. 选择镜像：Ubuntu 22.04 LTS
4. 购买完成后，记录服务器公网IP

### 腾讯云轻量服务器
1. 访问 [腾讯云轻量服务器](https://cloud.tencent.com/product/lighthouse)
2. 选择配置：2核2G，30-50元/月
3. 选择镜像：Ubuntu 22.04 LTS
4. 购买完成后，记录服务器公网IP

---

## 步骤二：连接服务器

### Windows用户
使用 PowerShell 或 Terminal：
```bash
ssh root@您的服务器IP
```

### Mac/Linux用户
```bash
ssh root@您的服务器IP
```

输入密码后即可登录。

---

## 步骤三：上传项目代码

### 方法1：使用 Git（推荐）
```bash
# 在服务器上执行
cd /var/www
git clone 您的仓库地址 tourism-finance
```

### 方法2：使用 SCP 上传
在本地电脑执行：
```bash
# Windows PowerShell
scp -r "e:\ccdc-tourism-finance-2026\文旅财报智能体" root@您的服务器IP:/var/www/tourism-finance

# Mac/Linux
scp -r /path/to/文旅财报智能体 root@您的服务器IP:/var/www/tourism-finance
```

### 方法3：使用 SFTP 工具
推荐使用 FileZilla 或 WinSCP，将整个项目文件夹上传到 `/var/www/tourism-finance`

---

## 步骤四：配置环境变量

```bash
# 在服务器上执行
cd /var/www/tourism-finance/backend
cp ../deploy/env.example .env
nano .env
```

修改 `.env` 文件，填入您的API密钥：
```env
# DeepSeek API（推荐，性价比高）
DEEPSEEK_API_KEY=sk-your-actual-key-here

# 或使用智谱AI
ZHIPUAI_API_KEY=your-actual-key-here
```

按 `Ctrl+O` 保存，`Ctrl+X` 退出。

---

## 步骤五：运行部署脚本

```bash
# 添加执行权限
chmod +x /var/www/tourism-finance/deploy/deploy.sh

# 执行部署脚本
/var/www/tourism-finance/deploy/deploy.sh
```

脚本会自动完成：
- 安装 Node.js 20
- 安装 Python 3.11
- 安装项目依赖
- 构建前端
- 配置 Nginx
- 配置进程守护
- 配置防火墙

---

## 步骤六：验证部署

### 检查服务状态
```bash
# 检查API服务
supervisorctl status tourism-finance-api

# 检查Nginx
systemctl status nginx

# 查看API日志
tail -f /var/log/tourism-finance/api.log
```

### 访问测试
打开浏览器，访问：
- 前端页面：`http://您的服务器IP`
- API文档：`http://您的服务器IP/docs`
- 健康检查：`http://您的服务器IP/health`

---

## 步骤七：配置安全组（重要！）

### 阿里云
1. 进入控制台 → 轻量应用服务器
2. 点击服务器 → 防火墙
3. 添加规则：
   - 端口 80，协议 TCP，允许
   - 端口 443，协议 TCP，允许（如需HTTPS）

### 腾讯云
1. 进入控制台 → 轻量应用服务器
2. 点击服务器 → 防火墙
3. 添加规则：
   - 端口 80，协议 TCP，允许
   - 端口 443，协议 TCP，允许（如需HTTPS）

---

## 常用运维命令

### 服务管理
```bash
# 重启API服务
supervisorctl restart tourism-finance-api

# 停止API服务
supervisorctl stop tourism-finance-api

# 启动API服务
supervisorctl start tourism-finance-api

# 重启Nginx
systemctl restart nginx
```

### 日志查看
```bash
# 查看API日志
tail -f /var/log/tourism-finance/api.log

# 查看Nginx访问日志
tail -f /var/log/nginx/tourism-finance.access.log

# 查看Nginx错误日志
tail -f /var/log/nginx/tourism-finance.error.log
```

### 更新代码
```bash
# 拉取最新代码
cd /var/www/tourism-finance
git pull

# 重新构建前端
cd frontend
npm run build

# 重启后端
supervisorctl restart tourism-finance-api
```

---

## 可选：绑定域名

### 1. 购买域名
在阿里云/腾讯云购买域名，完成实名认证。

### 2. 域名解析
添加A记录，指向服务器IP：
- 主机记录：`@` 或 `www`
- 记录值：您的服务器IP

### 3. 配置Nginx
```bash
nano /etc/nginx/sites-available/tourism-finance
```
修改 `server_name _;` 为 `server_name 您的域名;`

### 4. 配置HTTPS（免费SSL）
```bash
# 安装 Certbot
apt install certbot python3-certbot-nginx

# 获取证书
certbot --nginx -d 您的域名

# 自动续期
certbot renew --dry-run
```

---

## 故障排查

### 无法访问网站
1. 检查安全组是否开放80端口
2. 检查Nginx状态：`systemctl status nginx`
3. 检查防火墙：`ufw status`

### API报错500
1. 查看API日志：`tail -f /var/log/tourism-finance/api.log`
2. 检查环境变量是否正确配置
3. 检查API密钥是否有效

### 前端页面空白
1. 检查前端是否构建成功
2. 检查 `/var/www/tourism-finance/frontend/dist` 目录是否存在
3. 重新构建：`cd /var/www/tourism-finance/frontend && npm run build`

---

## 成本估算

| 项目 | 费用 |
|------|------|
| 云服务器（2核2G） | 30-50元/月 |
| 域名（可选） | 10-50元/年 |
| SSL证书（可选） | 免费（Let's Encrypt） |
| DeepSeek API | 按量计费，约5-20元/月 |

**总计：约35-70元/月**

---

## 技术支持

如有问题，请查看：
- API日志：`/var/log/tourism-finance/api.log`
- Nginx日志：`/var/log/nginx/tourism-finance.error.log`
