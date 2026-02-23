#!/bin/bash

# ============================================
# 文旅财报智能体 - 一键部署脚本
# 适用于 Ubuntu 22.04 LTS
# ============================================

set -e

echo "=========================================="
echo "  文旅财报智能体 - 服务器部署脚本"
echo "=========================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 打印函数
print_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
print_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then
    print_error "请使用 sudo 运行此脚本"
    exit 1
fi

# ============================================
# 1. 更新系统
# ============================================
print_info "更新系统包..."
apt update && apt upgrade -y

# ============================================
# 2. 安装基础依赖
# ============================================
print_info "安装基础依赖..."
apt install -y curl wget git nginx supervisor

# ============================================
# 3. 安装 Node.js 20
# ============================================
print_info "安装 Node.js 20..."
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt install -y nodejs
node --version
npm --version

# ============================================
# 4. 安装 Python 3.11
# ============================================
print_info "安装 Python 3.11..."
apt install -y python3.11 python3.11-venv python3-pip
python3.11 --version

# 创建虚拟环境
print_info "创建 Python 虚拟环境..."
cd /var/www/tourism-finance/backend
python3.11 -m venv venv
source venv/bin/activate

# 安装 Python 依赖
print_info "安装 Python 依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# ============================================
# 5. 构建前端
# ============================================
print_info "构建前端..."
cd /var/www/tourism-finance/frontend
npm install
npm run build

# ============================================
# 6. 配置 Nginx
# ============================================
print_info "配置 Nginx..."
cp /var/www/tourism-finance/deploy/nginx.conf /etc/nginx/sites-available/tourism-finance
ln -sf /etc/nginx/sites-available/tourism-finance /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl restart nginx

# ============================================
# 7. 配置 Supervisor (进程守护)
# ============================================
print_info "配置 Supervisor..."
cat > /etc/supervisor/conf.d/tourism-finance.conf << 'EOF'
[program:tourism-finance-api]
directory=/var/www/tourism-finance/backend
command=/var/www/tourism-finance/backend/venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000
user=www-data
autostart=true
autorestart=true
startsecs=10
stopwaitsecs=60
redirect_stderr=true
stdout_logfile=/var/log/tourism-finance/api.log
stdout_logfile_maxbytes=50MB
stdout_logfile_backups=10
environment=PYTHONPATH="/var/www/tourism-finance/backend"
EOF

# 创建日志目录
mkdir -p /var/log/tourism-finance
chown -R www-data:www-data /var/log/tourism-finance
chown -R www-data:www-data /var/www/tourism-finance

# 更新 Supervisor
supervisorctl reread
supervisorctl update
supervisorctl restart tourism-finance-api

# ============================================
# 8. 配置防火墙
# ============================================
print_info "配置防火墙..."
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw --force enable

# ============================================
# 完成
# ============================================
echo ""
print_info "=========================================="
print_info "  部署完成！"
print_info "=========================================="
echo ""
print_info "访问地址: http://您的服务器IP"
echo ""
print_info "常用命令:"
print_info "  查看API状态: supervisorctl status tourism-finance-api"
print_info "  重启API: supervisorctl restart tourism-finance-api"
print_info "  查看日志: tail -f /var/log/tourism-finance/api.log"
print_info "  重启Nginx: systemctl restart nginx"
echo ""
print_warn "请记得配置环境变量: /var/www/tourism-finance/backend/.env"
print_warn "需要设置: ZHIPUAI_API_KEY 或 DEEPSEEK_API_KEY"
