#!/bin/bash
# 数据库备份脚本

set -e

# 配置变量
DB_HOST="postgres"
DB_NAME="${POSTGRES_DB:-sports_db}"
DB_USER="${POSTGRES_USER:-sports_user}"
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/backup_${DB_NAME}_${DATE}.sql"
LOG_FILE="${BACKUP_DIR}/backup.log"

# 创建备份目录
mkdir -p ${BACKUP_DIR}

# 记录开始时间
echo "$(date): 开始备份数据库 ${DB_NAME}" >> ${LOG_FILE}

# 执行备份
pg_dump -h ${DB_HOST} -U ${DB_USER} -d ${DB_NAME} \
    --verbose \
    --clean \
    --no-owner \
    --no-privileges \
    --format=custom \
    --file=${BACKUP_FILE}.custom

# 同时创建SQL格式备份
pg_dump -h ${DB_HOST} -U ${DB_USER} -d ${DB_NAME} \
    --verbose \
    --clean \
    --no-owner \
    --no-privileges \
    --format=plain \
    --file=${BACKUP_FILE}

# 压缩备份文件
gzip ${BACKUP_FILE}

# 记录完成时间
echo "$(date): 备份完成 ${BACKUP_FILE}.gz" >> ${LOG_FILE}

# 清理7天前的备份文件
find ${BACKUP_DIR} -name "backup_*.sql.gz" -mtime +7 -delete
find ${BACKUP_DIR} -name "backup_*.custom" -mtime +7 -delete

echo "$(date): 清理完成旧备份文件" >> ${LOG_FILE}

# 验证备份文件
if [ -f "${BACKUP_FILE}.gz" ]; then
    SIZE=$(stat -f%z "${BACKUP_FILE}.gz" 2>/dev/null || stat -c%s "${BACKUP_FILE}.gz")
    if [ ${SIZE} -gt 1024 ]; then
        echo "$(date): 备份验证成功，文件大小: ${SIZE} bytes" >> ${LOG_FILE}
    else
        echo "$(date): 警告：备份文件过小，可能备份失败" >> ${LOG_FILE}
        exit 1
    fi
else
    echo "$(date): 错误：备份文件不存在" >> ${LOG_FILE}
    exit 1
fi

echo "$(date): 数据库备份任务完成" >> ${LOG_FILE}