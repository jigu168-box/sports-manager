# 体育管理模块 - V2增强版
# 包含体测系统、运动会系统、数据同步功能和国家标准版本管理

from fastapi import APIRouter
from . import tests, data_sync, meets, registrations, schedules, results, standards, reports, dashboard, live, broadcasts

# 创建体育模块主路由
router = APIRouter()

# 包含子路由
router.include_router(tests.router, prefix="/tests", tags=["体测管理"])
router.include_router(data_sync.router, prefix="/data-sync", tags=["数据同步"])

# 国家标准版本管理路由 (移除重复前缀)
router.include_router(standards.router, prefix="", tags=["国家标准版本管理"])

# 运动会系统路由
router.include_router(meets.router, prefix="/meets", tags=["运动会管理"])
router.include_router(registrations.router, prefix="/registrations", tags=["报名管理"])
router.include_router(schedules.router, prefix="/schedules", tags=["赛程管理"])
router.include_router(results.router, prefix="/results", tags=["成绩管理"])
router.include_router(reports.router, prefix="/reports", tags=["报表管理"])
router.include_router(dashboard.router, prefix="/dashboard", tags=["赛事指挥舱"])
router.include_router(live.router, prefix="/live", tags=["赛事直播(对外)"])
router.include_router(broadcasts.router, prefix="/broadcasts", tags=["广播公告"])