#!/bin/bash
# 体育教学辅助系统 - 生产环境部署脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查必要的工具
check_requirements() {
    log_info "检查部署环境..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi
    
    log_success "环境检查通过"
}

# 检查环境变量文件
check_env_file() {
    log_info "检查环境变量配置..."
    
    if [ ! -f ".env" ]; then
        log_warning ".env 文件不存在，从模板创建..."
        cp .env.example .env
        log_error "请编辑 .env 文件并设置正确的环境变量，然后重新运行部署脚本"
        exit 1
    fi
    
    # 检查关键环境变量
    source .env
    
    if [ "$SECRET_KEY" = "your-super-secure-secret-key-here-32-chars-minimum" ]; then
        log_error "请在 .env 文件中设置安全的 SECRET_KEY"
        exit 1
    fi
    
    if [ -z "$POSTGRES_PASSWORD" ]; then
        log_error "请在 .env 文件中设置 POSTGRES_PASSWORD"
        exit 1
    fi
    
    log_success "环境变量检查通过"
}

# 创建必要的目录
create_directories() {
    log_info "创建必要的目录..."
    
    mkdir -p backups
    mkdir -p nginx/logs
    mkdir -p sports-api/logs
    mkdir -p sports-api/uploads
    mkdir -p monitoring/grafana/dashboards
    mkdir -p monitoring/grafana/datasources
    
    log_success "目录创建完成"
}

# 生成SSL证书（自签名，用于测试）
generate_ssl_cert() {
    log_info "生成SSL证书..."
    
    mkdir -p nginx/ssl
    
    if [ ! -f "nginx/ssl/cert.pem" ]; then
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout nginx/ssl/key.pem \
            -out nginx/ssl/cert.pem \
            -subj "/C=CN/ST=State/L=City/O=Organization/CN=localhost"
        
        log_success "SSL证书生成完成"
    else
        log_info "SSL证书已存在，跳过生成"
    fi
}

# 构建和启动服务
deploy_services() {
    log_info "构建和启动服务..."
    
    # 停止现有服务
    docker-compose -f docker-compose.production.yml down
    
    # 构建镜像
    log_info "构建Docker镜像..."
    docker-compose -f docker-compose.production.yml build --no-cache
    
    # 启动基础服务
    log_info "启动基础服务..."
    docker-compose -f docker-compose.production.yml up -d postgres redis
    
    # 等待数据库启动
    log_info "等待数据库启动..."
    sleep 30
    
    # 启动应用服务
    log_info "启动应用服务..."
    docker-compose -f docker-compose.production.yml up -d backend frontend nginx
    
    # 等待服务启动
    log_info "等待服务启动..."
    sleep 20
    
    log_success "服务启动完成"
}

# 初始化数据库
init_database() {
    log_info "初始化数据库..."
    
    # 运行数据库初始化
    docker-compose -f docker-compose.production.yml exec -T backend python init_db.py
    
    log_success "数据库初始化完成"
}

# 健康检查
health_check() {
    log_info "执行健康检查..."
    
    # 检查后端服务
    if curl -f http://localhost/api/v1/auth/health &> /dev/null; then
        log_success "后端服务健康检查通过"
    else
        log_error "后端服务健康检查失败"
        return 1
    fi
    
    # 检查前端服务
    if curl -f http://localhost/health &> /dev/null; then
        log_success "前端服务健康检查通过"
    else
        log_error "前端服务健康检查失败"
        return 1
    fi
    
    log_success "所有服务健康检查通过"
}

# 启动监控服务（可选）
start_monitoring() {
    read -p "是否启动监控服务 (Prometheus + Grafana)? [y/N]: " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        log_info "启动监控服务..."
        docker-compose -f docker-compose.production.yml --profile monitoring up -d
        log_success "监控服务启动完成"
        log_info "Grafana访问地址: http://localhost:3001"
        log_info "Prometheus访问地址: http://localhost:9090"
    fi
}

# 显示部署信息
show_deployment_info() {
    log_success "部署完成！"
    echo
    echo "==================================="
    echo "  体育教学辅助系统部署信息"
    echo "==================================="
    echo "前端应用: http://localhost"
    echo "后端API: http://localhost/api"
    echo "API文档: http://localhost/docs (仅开发环境)"
    echo "健康检查: http://localhost/health"
    echo
    echo "默认管理员账户:"
    echo "用户名: admin"
    echo "密码: admin123"
    echo
    log_warning "请立即修改默认密码！"
    echo
    echo "日志查看:"
    echo "docker-compose -f docker-compose.production.yml logs -f"
    echo
    echo "服务管理:"
    echo "停止: docker-compose -f docker-compose.production.yml down"
    echo "重启: docker-compose -f docker-compose.production.yml restart"
    echo "==================================="
}

# 主函数
main() {
    log_info "开始部署体育教学辅助系统..."
    
    check_requirements
    check_env_file
    create_directories
    generate_ssl_cert
    deploy_services
    init_database
    
    if health_check; then
        start_monitoring
        show_deployment_info
    else
        log_error "部署失败，请检查日志"
        docker-compose -f docker-compose.production.yml logs
        exit 1
    fi
}

# 脚本参数处理
case "${1:-}" in
    "stop")
        log_info "停止所有服务..."
        docker-compose -f docker-compose.production.yml down
        log_success "服务已停止"
        ;;
    "restart")
        log_info "重启服务..."
        docker-compose -f docker-compose.production.yml restart
        log_success "服务已重启"
        ;;
    "logs")
        docker-compose -f docker-compose.production.yml logs -f
        ;;
    "backup")
        log_info "执行数据库备份..."
        docker-compose -f docker-compose.production.yml exec postgres /backup.sh
        log_success "备份完成"
        ;;
    *)
        main
        ;;
esac