# 学年管理优先迁移策略 - 重新整理版

## 🎯 核心问题分析

### 📊 当前系统的关键问题
1. **体测数据依赖危机** - 体测记录的学年字段不一致，影响数据归档
2. **数据关联性混乱** - 班级、学生、体测记录的学年信息不匹配
3. **业务逻辑缺失** - 缺乏统一的学年管理机制和自动化处理

### 🚨 立即行动的理由
- **体测系统强依赖** - 你提到需要保留每一年的体测数据
- **数据完整性风险** - 现有数据存在学年不一致问题
- **业务连续性需求** - 学年切换季节即将到来

### 📊 依赖关系分析

基于代码分析和用户需求，学年管理是整个系统的**基础架构层**，具有以下关键依赖关系：

```mermaid
graph TD
    A[学年管理 Academic Year] --> B[班级管理 Classes]
    A --> C[学生管理 Students] 
    A --> D[体测系统 Physical Test]
    A --> E[成绩管理 Scores]
    A --> F[统计报表 Statistics]
    
    B --> G[学生-班级关联]
    C --> G
    D --> H[体测数据归档]
    D --> I[年度体测报告]
    D --> J[多年度数据对比]
    E --> K[学期成绩管理]
    F --> L[按学年统计分析]
    
    style A fill:#ff6b6b,stroke:#333,stroke-width:4px
    style D fill:#4ecdc4,stroke:#333,stroke-width:2px
```

### 🏥 体测系统对学年的强依赖

#### 1. **数据归档需求**
```sql
-- 体测数据按学年归档的典型查询
SELECT 
    academic_year,
    COUNT(*) as total_tests,
    AVG(total_score) as avg_score,
    COUNT(CASE WHEN grade_level = 'excellent' THEN 1 END) as excellent_count
FROM physical_test_records 
WHERE academic_year IN ('2023-2024', '2024-2025', '2025-2026')
GROUP BY academic_year
ORDER BY academic_year DESC;
```

#### 2. **多年度数据对比**
- 学生体质健康发展趋势分析
- 班级体测成绩年度对比
- 学校整体体测水平变化
- 国家标准达标率年度统计

#### 3. **数据完整性要求**
```python
# 体测记录模型（当前实现）
class PhysicalTestRecord:
    id: int
    student_id: int
    academic_year: str  # 关键字段！
    test_date: datetime
    grade: str
    class_name: str
    total_score: float
    grade_level: str  # 优秀/良好/及格/不及格
    test_items: dict  # 各项测试成绩
```

### ⚠️ 当前系统的学年管理问题

#### 1. **数据不一致**
通过代码分析发现：
- 班级表中的`academic_year`字段存在空值和不一致
- 体测记录中的学年信息可能与班级学年不匹配
- 前端显示的学年字段名称不统一（`school_year` vs `academic_year`）

#### 2. **业务逻辑缺失**
- 缺乏统一的学年管理机制
- 新建班级时学年需要手动输入，容易出错
- 学年切换时没有自动化处理流程

#### 3. **体测数据风险**
- 体测数据可能因学年信息错误而无法正确归档
- 多年度数据对比功能受影响
- 统计报表的准确性存在问题

## 🚀 学年优先迁移策略

### 阶段0: 学年管理基础架构 (优先级：🔥 CRITICAL)

#### Day 1-2: 学年管理核心实现

##### 1. 统一学年数据模型
```python
# backend/models/academic_year.py
"""
学年管理核心模型
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import re

Base = declarative_base()

class AcademicYear(Base):
    """学年管理模型"""
    __tablename__ = "academic_years"
    
    id = Column(Integer, primary_key=True)
    year_code = Column(String(20), unique=True, nullable=False)  # 2025-2026
    year_name = Column(String(50), nullable=False)  # 2025-2026学年
    start_date = Column(DateTime, nullable=False)  # 2025-09-01
    end_date = Column(DateTime, nullable=False)    # 2026-07-31
    is_current = Column(Boolean, default=False)    # 是否当前学年
    is_active = Column(Boolean, default=True)      # 是否启用
    description = Column(Text)                     # 描述信息
    
    # 系统字段
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(Integer)
    updated_by = Column(Integer)
    
    # 索引
    __table_args__ = (
        Index('idx_academic_year_current', 'is_current'),
        Index('idx_academic_year_active', 'is_active'),
        Index('idx_academic_year_dates', 'start_date', 'end_date'),
    )
    
    @classmethod
    def get_current_year(cls, db_session):
        """获取当前学年"""
        return db_session.query(cls).filter(
            cls.is_current == True,
            cls.is_active == True
        ).first()
    
    @classmethod
    def generate_year_code(cls, start_year: int = None):
        """生成学年编码"""
        if start_year is None:
            current_year = datetime.now().year
            current_month = datetime.now().month
            # 9月开始新学年
            start_year = current_year if current_month >= 9 else current_year - 1
        
        end_year = start_year + 1
        return f"{start_year}-{end_year}"
    
    @classmethod
    def validate_year_code(cls, year_code: str) -> bool:
        """验证学年编码格式"""
        pattern = r'^\d{4}-\d{4}$'
        if not re.match(pattern, year_code):
            return False
        
        start_year, end_year = map(int, year_code.split('-'))
        return end_year == start_year + 1
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'year_code': self.year_code,
            'year_name': self.year_name,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'is_current': self.is_current,
            'is_active': self.is_active,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class SystemSetting(Base):
    """系统设置模型（扩展）"""
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True)
    setting_key = Column(String(100), unique=True, nullable=False)
    setting_value = Column(Text, nullable=False)
    setting_type = Column(String(20), default='string')  # string/int/float/bool/json
    category = Column(String(50), default='general')     # academic/system/ui
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @classmethod
    def get_current_academic_year(cls, db_session):
        """获取当前学年设置"""
        setting = db_session.query(cls).filter(
            cls.setting_key == 'current_academic_year',
            cls.is_active == True
        ).first()
        
        if setting:
            return setting.setting_value
        
        # 降级处理：自动生成当前学年
        return AcademicYear.generate_year_code()
    
    @classmethod
    def set_current_academic_year(cls, db_session, year_code: str, user_id: int = None):
        """设置当前学年"""
        if not AcademicYear.validate_year_code(year_code):
            raise ValueError(f"无效的学年格式: {year_code}")
        
        setting = db_session.query(cls).filter(
            cls.setting_key == 'current_academic_year'
        ).first()
        
        if setting:
            setting.setting_value = year_code
            setting.updated_at = datetime.utcnow()
        else:
            setting = cls(
                setting_key='current_academic_year',
                setting_value=year_code,
                setting_type='string',
                category='academic',
                description='当前学年设置'
            )
            db_session.add(setting)
        
        db_session.commit()
        return setting
```

##### 2. 学年管理服务层
```python
# backend/services/academic_year_service.py
"""
学年管理服务
"""

from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from datetime import datetime, date
from models.academic_year import AcademicYear, SystemSetting

class AcademicYearService:
    """学年管理服务"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def get_current_academic_year(self) -> Dict:
        """获取当前学年"""
        # 1. 从学年表获取
        current_year = AcademicYear.get_current_year(self.db)
        if current_year:
            return {
                'current_academic_year': current_year.year_code,
                'year_name': current_year.year_name,
                'start_date': current_year.start_date,
                'end_date': current_year.end_date,
                'is_default': False,
                'source': 'academic_years_table'
            }
        
        # 2. 从系统设置获取
        year_code = SystemSetting.get_current_academic_year(self.db)
        return {
            'current_academic_year': year_code,
            'year_name': f'{year_code}学年',
            'start_date': None,
            'end_date': None,
            'is_default': True,
            'source': 'system_settings'
        }
    
    def set_current_academic_year(self, year_code: str, user_id: int = None) -> Dict:
        """设置当前学年"""
        # 1. 验证格式
        if not AcademicYear.validate_year_code(year_code):
            raise ValueError(f"无效的学年格式: {year_code}")
        
        # 2. 更新系统设置
        SystemSetting.set_current_academic_year(self.db, year_code, user_id)
        
        # 3. 更新学年表（如果存在）
        # 先取消所有当前学年标记
        self.db.query(AcademicYear).update({'is_current': False})
        
        # 查找或创建对应学年记录
        academic_year = self.db.query(AcademicYear).filter(
            AcademicYear.year_code == year_code
        ).first()
        
        if not academic_year:
            # 创建新的学年记录
            start_year = int(year_code.split('-')[0])
            academic_year = AcademicYear(
                year_code=year_code,
                year_name=f'{year_code}学年',
                start_date=datetime(start_year, 9, 1),
                end_date=datetime(start_year + 1, 7, 31),
                is_current=True,
                is_active=True,
                created_by=user_id
            )
            self.db.add(academic_year)
        else:
            academic_year.is_current = True
            academic_year.updated_at = datetime.utcnow()
            academic_year.updated_by = user_id
        
        self.db.commit()
        
        return {
            'success': True,
            'current_academic_year': year_code,
            'message': f'学年已更新为 {year_code}'
        }
    
    def list_academic_years(self, include_inactive: bool = False) -> List[Dict]:
        """列出所有学年"""
        query = self.db.query(AcademicYear)
        
        if not include_inactive:
            query = query.filter(AcademicYear.is_active == True)
        
        years = query.order_by(AcademicYear.year_code.desc()).all()
        return [year.to_dict() for year in years]
    
    def create_academic_year(self, year_code: str, description: str = None, user_id: int = None) -> Dict:
        """创建新学年"""
        if not AcademicYear.validate_year_code(year_code):
            raise ValueError(f"无效的学年格式: {year_code}")
        
        # 检查是否已存在
        existing = self.db.query(AcademicYear).filter(
            AcademicYear.year_code == year_code
        ).first()
        
        if existing:
            raise ValueError(f"学年 {year_code} 已存在")
        
        start_year = int(year_code.split('-')[0])
        academic_year = AcademicYear(
            year_code=year_code,
            year_name=f'{year_code}学年',
            start_date=datetime(start_year, 9, 1),
            end_date=datetime(start_year + 1, 7, 31),
            is_current=False,
            is_active=True,
            description=description,
            created_by=user_id
        )
        
        self.db.add(academic_year)
        self.db.commit()
        
        return academic_year.to_dict()
    
    def migrate_existing_data(self) -> Dict:
        """迁移现有数据的学年信息"""
        migration_result = {
            'success': False,
            'classes_updated': 0,
            'students_updated': 0,
            'physical_tests_updated': 0,
            'errors': []
        }
        
        try:
            current_year = self.get_current_academic_year()['current_academic_year']
            
            # 1. 更新班级表中的空学年
            classes_updated = self.db.execute("""
                UPDATE classes 
                SET academic_year = :year_code 
                WHERE academic_year IS NULL OR academic_year = ''
            """, {'year_code': current_year}).rowcount
            
            migration_result['classes_updated'] = classes_updated
            
            # 2. 更新学生-班级关联表中的空学年
            relations_updated = self.db.execute("""
                UPDATE student_class_relations 
                SET academic_year = :year_code 
                WHERE academic_year IS NULL OR academic_year = ''
            """, {'year_code': current_year}).rowcount
            
            # 3. 更新体测记录中的空学年（如果表存在）
            try:
                physical_tests_updated = self.db.execute("""
                    UPDATE physical_test_records 
                    SET academic_year = :year_code 
                    WHERE academic_year IS NULL OR academic_year = ''
                """, {'year_code': current_year}).rowcount
                
                migration_result['physical_tests_updated'] = physical_tests_updated
            except Exception as e:
                migration_result['errors'].append(f"体测记录更新失败: {str(e)}")
            
            self.db.commit()
            migration_result['success'] = True
            
        except Exception as e:
            self.db.rollback()
            migration_result['errors'].append(f"迁移失败: {str(e)}")
        
        return migration_result
```

##### 3. API接口实现
```python
# backend/routes/v2/admin/academic_year.py
"""
学年管理API接口
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict
from pydantic import BaseModel

from database import get_db
from auth import get_current_user, require_admin
from services.academic_year_service import AcademicYearService

router = APIRouter(prefix="/academic-year", tags=["学年管理"])

class AcademicYearCreate(BaseModel):
    year_code: str
    description: str = None

class AcademicYearUpdate(BaseModel):
    year_code: str

@router.get("/current")
async def get_current_academic_year(db: Session = Depends(get_db)):
    """获取当前学年（公开接口）"""
    service = AcademicYearService(db)
    return service.get_current_academic_year()

@router.put("/current")
async def set_current_academic_year(
    data: AcademicYearUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """设置当前学年（管理员）"""
    service = AcademicYearService(db)
    try:
        return service.set_current_academic_year(data.year_code, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/list")
async def list_academic_years(
    include_inactive: bool = False,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """列出所有学年"""
    service = AcademicYearService(db)
    return service.list_academic_years(include_inactive)

@router.post("/create")
async def create_academic_year(
    data: AcademicYearCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """创建新学年（管理员）"""
    service = AcademicYearService(db)
    try:
        return service.create_academic_year(
            data.year_code, 
            data.description, 
            current_user.id
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/migrate-data")
async def migrate_existing_data(
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """迁移现有数据的学年信息（管理员）"""
    service = AcademicYearService(db)
    return service.migrate_existing_data()
```

#### Day 3: 前端学年管理集成

##### 1. 学年管理服务
```javascript
// frontend/src/services/academicYearService.js
/**
 * 学年管理服务
 */

import apiV2 from './apiV2';

export const academicYearService = {
  // 获取当前学年（公开接口）
  getCurrentYear: async () => {
    const response = await apiV2.get('/admin/academic-year/current');
    return response.data;
  },

  // 设置当前学年（管理员）
  setCurrentYear: async (yearCode) => {
    const response = await apiV2.put('/admin/academic-year/current', {
      year_code: yearCode
    });
    return response.data;
  },

  // 列出所有学年
  listYears: async (includeInactive = false) => {
    const response = await apiV2.get('/admin/academic-year/list', {
      params: { include_inactive: includeInactive }
    });
    return response.data;
  },

  // 创建新学年（管理员）
  createYear: async (yearCode, description = null) => {
    const response = await apiV2.post('/admin/academic-year/create', {
      year_code: yearCode,
      description
    });
    return response.data;
  },

  // 迁移现有数据（管理员）
  migrateData: async () => {
    const response = await apiV2.post('/admin/academic-year/migrate-data');
    return response.data;
  },

  // 工具函数
  utils: {
    // 生成学年选项
    generateYearOptions: (currentYear = null) => {
      const now = new Date();
      const currentYearNum = now.getFullYear();
      const currentMonth = now.getMonth() + 1;
      
      // 根据月份判断当前学年
      const baseYear = currentMonth >= 9 ? currentYearNum : currentYearNum - 1;
      
      const options = [];
      for (let i = -2; i <= 3; i++) {
        const startYear = baseYear + i;
        const endYear = startYear + 1;
        const yearCode = `${startYear}-${endYear}`;
        
        options.push({
          value: yearCode,
          label: `${yearCode}学年`,
          isCurrent: yearCode === currentYear,
          isRecommended: i === 0
        });
      }
      
      return options;
    },

    // 验证学年格式
    validateYearCode: (yearCode) => {
      const pattern = /^\d{4}-\d{4}$/;
      if (!pattern.test(yearCode)) {
        return { valid: false, message: '学年格式应为 YYYY-YYYY' };
      }
      
      const [startYear, endYear] = yearCode.split('-').map(Number);
      if (endYear !== startYear + 1) {
        return { valid: false, message: '学年应为连续两年' };
      }
      
      const currentYear = new Date().getFullYear();
      if (startYear < currentYear - 5 || startYear > currentYear + 5) {
        return { valid: false, message: '学年范围应在当前年份前后5年内' };
      }
      
      return { valid: true, message: '学年格式正确' };
    }
  }
};
```

##### 2. 学年管理组件
```javascript
// frontend/src/components/AcademicYear/AcademicYearManager.jsx
/**
 * 学年管理组件
 */

import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Form, 
  Select, 
  Button, 
  Alert, 
  Table, 
  Space, 
  Tag, 
  Modal,
  message,
  Divider
} from 'antd';
import { 
  CalendarOutlined, 
  SettingOutlined, 
  SyncOutlined,
  PlusOutlined,
  ExclamationCircleOutlined
} from '@ant-design/icons';

import { academicYearService } from '../../services/academicYearService';

const AcademicYearManager = () => {
  const [currentYear, setCurrentYear] = useState(null);
  const [yearOptions, setYearOptions] = useState([]);
  const [allYears, setAllYears] = useState([]);
  const [loading, setLoading] = useState(false);
  const [migrating, setMigrating] = useState(false);

  // 获取当前学年
  const fetchCurrentYear = async () => {
    try {
      const response = await academicYearService.getCurrentYear();
      setCurrentYear(response.current_academic_year);
      
      // 生成年份选项
      const options = academicYearService.utils.generateYearOptions(
        response.current_academic_year
      );
      setYearOptions(options);
      
    } catch (error) {
      message.error('获取当前学年失败');
    }
  };

  // 获取所有学年
  const fetchAllYears = async () => {
    try {
      const years = await academicYearService.listYears(true);
      setAllYears(years);
    } catch (error) {
      message.error('获取学年列表失败');
    }
  };

  // 设置当前学年
  const handleSetCurrentYear = async (yearCode) => {
    setLoading(true);
    try {
      await academicYearService.setCurrentYear(yearCode);
      message.success(`学年已更新为 ${yearCode}`);
      await fetchCurrentYear();
      await fetchAllYears();
    } catch (error) {
      message.error('设置学年失败');
    } finally {
      setLoading(false);
    }
  };

  // 迁移现有数据
  const handleMigrateData = () => {
    Modal.confirm({
      title: '确认迁移数据',
      icon: <ExclamationCircleOutlined />,
      content: (
        <div>
          <p>此操作将：</p>
          <ul>
            <li>更新所有空学年字段为当前学年</li>
            <li>影响班级、学生关联、体测记录等数据</li>
            <li>操作不可逆，建议先备份数据</li>
          </ul>
          <p>确定要继续吗？</p>
        </div>
      ),
      onOk: async () => {
        setMigrating(true);
        try {
          const result = await academicYearService.migrateData();
          
          if (result.success) {
            message.success(
              `迁移完成：班级 ${result.classes_updated} 条，体测记录 ${result.physical_tests_updated} 条`
            );
          } else {
            message.error(`迁移失败：${result.errors.join(', ')}`);
          }
          
        } catch (error) {
          message.error('数据迁移失败');
        } finally {
          setMigrating(false);
        }
      }
    });
  };

  useEffect(() => {
    fetchCurrentYear();
    fetchAllYears();
  }, []);

  // 表格列定义
  const columns = [
    {
      title: '学年编码',
      dataIndex: 'year_code',
      key: 'year_code',
      render: (text, record) => (
        <Space>
          {text}
          {record.is_current && <Tag color="green">当前</Tag>}
        </Space>
      )
    },
    {
      title: '学年名称',
      dataIndex: 'year_name',
      key: 'year_name'
    },
    {
      title: '开始日期',
      dataIndex: 'start_date',
      key: 'start_date',
      render: (date) => date ? new Date(date).toLocaleDateString() : '-'
    },
    {
      title: '结束日期',
      dataIndex: 'end_date',
      key: 'end_date',
      render: (date) => date ? new Date(date).toLocaleDateString() : '-'
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (active) => (
        <Tag color={active ? 'green' : 'red'}>
          {active ? '启用' : '禁用'}
        </Tag>
      )
    }
  ];

  return (
    <div style={{ padding: '24px' }}>
      <Card 
        title={
          <Space>
            <CalendarOutlined />
            学年管理
          </Space>
        }
        extra={
          <Button 
            type="primary" 
            icon={<SyncOutlined />}
            loading={migrating}
            onClick={handleMigrateData}
          >
            迁移现有数据
          </Button>
        }
      >
        {/* 当前学年设置 */}
        <Alert
          message="当前学年设置"
          description={
            <div style={{ marginTop: '12px' }}>
              <Form layout="inline">
                <Form.Item label="当前学年">
                  <Select
                    value={currentYear}
                    style={{ width: 200 }}
                    loading={loading}
                    onChange={handleSetCurrentYear}
                    placeholder="选择学年"
                  >
                    {yearOptions.map(option => (
                      <Select.Option 
                        key={option.value} 
                        value={option.value}
                      >
                        <Space>
                          {option.label}
                          {option.isRecommended && <Tag color="blue">推荐</Tag>}
                        </Space>
                      </Select.Option>
                    ))}
                  </Select>
                </Form.Item>
              </Form>
              
              <div style={{ marginTop: '8px', fontSize: '12px', color: '#666' }}>
                学年设置将影响所有新建的班级和数据记录
              </div>
            </div>
          }
          type="info"
          showIcon
        />

        <Divider />

        {/* 学年列表 */}
        <div>
          <h3>学年列表</h3>
          <Table
            columns={columns}
            dataSource={allYears}
            rowKey="id"
            size="small"
            pagination={false}
          />
        </div>
      </Card>
    </div>
  );
};

export default AcademicYearManager;
```

### 阶段1: 数据迁移和验证 (Day 4-5)

#### 1. 学年数据迁移脚本
```python
# scripts/migrate_academic_year_data.py
"""
学年数据迁移脚本
"""

import sys
sys.path.append('backend')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from services.academic_year_service import AcademicYearService
from backup_manager import BackupManager
from data_validator import DataValidator

def migrate_academic_year_data():
    """执行学年数据迁移"""
    print("🚀 开始学年数据迁移...")
    
    # 1. 创建备份
    backup_manager = BackupManager()
    backup_path = backup_manager.backup_before_operation("academic_year_migration")
    print(f"📦 备份已创建: {backup_path}")
    
    # 2. 数据验证
    validator = DataValidator()
    validation_result = validator.validate_all_data()
    print(f"📊 数据质量评分: {validation_result['quality_score']:.2f}")
    
    if validation_result['quality_score'] < 0.8:
        print("⚠️ 数据质量较低，执行自动修复...")
        repair_result = validator.auto_repair_data()
        print(f"🔧 修复结果: {repair_result}")
    
    # 3. 执行学年迁移
    engine = create_engine("sqlite:///sports_teaching.db")
    Session = sessionmaker(bind=engine)
    db_session = Session()
    
    try:
        service = AcademicYearService(db_session)
        
        # 获取或设置当前学年
        current_year_info = service.get_current_academic_year()
        print(f"📅 当前学年: {current_year_info['current_academic_year']}")
        
        # 迁移现有数据
        migration_result = service.migrate_existing_data()
        
        if migration_result['success']:
            print("✅ 学年数据迁移成功:")
            print(f"   - 班级更新: {migration_result['classes_updated']} 条")
            print(f"   - 体测记录更新: {migration_result['physical_tests_updated']} 条")
        else:
            print("❌ 学年数据迁移失败:")
            for error in migration_result['errors']:
                print(f"   - {error}")
        
        return migration_result
        
    except Exception as e:
        print(f"❌ 迁移过程出错: {str(e)}")
        return {'success': False, 'error': str(e)}
    finally:
        db_session.close()

if __name__ == "__main__":
    result = migrate_academic_year_data()
    if result['success']:
        print("\n🎉 学年数据迁移完成！")
    else:
        print("\n💥 学年数据迁移失败！")
        sys.exit(1)
```

#### 2. 体测数据学年关联验证
```python
# scripts/validate_physical_test_academic_year.py
"""
验证体测数据的学年关联
"""

import sys
sys.path.append('backend')

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def validate_physical_test_academic_year():
    """验证体测数据学年关联"""
    print("🔍 验证体测数据学年关联...")
    
    engine = create_engine("sqlite:///sports_teaching.db")
    Session = sessionmaker(bind=engine)
    db_session = Session()
    
    try:
        # 1. 检查体测记录表是否存在
        result = db_session.execute(text("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='physical_test_records'
        """)).fetchone()
        
        if not result:
            print("ℹ️ 体测记录表不存在，跳过验证")
            return {'success': True, 'message': '体测记录表不存在'}
        
        # 2. 统计体测记录的学年分布
        year_distribution = db_session.execute(text("""
            SELECT 
                academic_year,
                COUNT(*) as record_count,
                COUNT(DISTINCT student_id) as student_count
            FROM physical_test_records 
            GROUP BY academic_year
            ORDER BY academic_year DESC
        """)).fetchall()
        
        print("📊 体测记录学年分布:")
        for row in year_distribution:
            academic_year, record_count, student_count = row
            year_display = academic_year if academic_year else "空值"
            print(f"   {year_display}: {record_count} 条记录, {student_count} 个学生")
        
        # 3. 检查空学年的记录
        empty_year_count = db_session.execute(text("""
            SELECT COUNT(*) FROM physical_test_records 
            WHERE academic_year IS NULL OR academic_year = ''
        """)).scalar()
        
        if empty_year_count > 0:
            print(f"⚠️ 发现 {empty_year_count} 条体测记录的学年为空")
            
            # 获取当前学年
            current_year = db_session.execute(text("""
                SELECT setting_value FROM system_settings 
                WHERE setting_key = 'current_academic_year' AND is_active = 1
            """)).scalar()
            
            if current_year:
                print(f"🔧 建议将空学年记录更新为当前学年: {current_year}")
            
        # 4. 检查学年格式
        invalid_format_records = db_session.execute(text("""
            SELECT DISTINCT academic_year, COUNT(*) as count
            FROM physical_test_records 
            WHERE academic_year IS NOT NULL 
            AND academic_year != ''
            AND academic_year NOT LIKE '____-____'
            GROUP BY academic_year
        """)).fetchall()
        
        if invalid_format_records:
            print("⚠️ 发现格式不正确的学年:")
            for row in invalid_format_records:
                academic_year, count = row
                print(f"   {academic_year}: {count} 条记录")
        
        # 5. 与班级学年对比
        class_year_comparison = db_session.execute(text("""
            SELECT 
                ptr.academic_year as test_year,
                c.academic_year as class_year,
                COUNT(*) as mismatch_count
            FROM physical_test_records ptr
            JOIN students s ON ptr.student_id = s.id
            JOIN student_class_relations scr ON s.id = scr.student_id AND scr.is_current = 1
            JOIN classes c ON scr.class_id = c.id
            WHERE ptr.academic_year != c.academic_year
            GROUP BY ptr.academic_year, c.academic_year
        """)).fetchall()
        
        if class_year_comparison:
            print("⚠️ 发现体测记录与班级学年不匹配:")
            for row in class_year_comparison:
                test_year, class_year, count = row
                print(f"   体测学年: {test_year}, 班级学年: {class_year}, 不匹配记录: {count} 条")
        
        return {
            'success': True,
            'year_distribution': year_distribution,
            'empty_year_count': empty_year_count,
            'invalid_format_count': len(invalid_format_records),
            'mismatch_count': len(class_year_comparison)
        }
        
    except Exception as e:
        print(f"❌ 验证过程出错: {str(e)}")
        return {'success': False, 'error': str(e)}
    finally:
        db_session.close()

if __name__ == "__main__":
    result = validate_physical_test_academic_year()
    if result['success']:
        print("\n✅ 体测数据学年关联验证完成")
    else:
        print(f"\n❌ 验证失败: {result['error']}")
```

### 阶段2: 体测系统学年集成 (Day 6-7)

#### 1. 体测数据模型扩展
```python
# backend/models/physical_test.py
"""
体测数据模型（学年集成版）
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Float, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class PhysicalTestRecord(Base):
    """体测记录模型"""
    __tablename__ = "physical_test_records"
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    academic_year = Column(String(20), nullable=False, index=True)  # 关键字段！
    
    # 测试基本信息
    test_date = Column(DateTime, nullable=False)
    test_type = Column(String(50), default='annual')  # annual/mid_term/makeup
    grade = Column(String(20), nullable=False)
    class_name = Column(String(100))
    
    # 学生基本信息（冗余存储，便于查询）
    student_name = Column(String(100), nullable=False)
    student_no = Column(String(50))
    gender = Column(String(10), nullable=False)
    birth_date = Column(DateTime)
    age = Column(Integer)
    
    # 身体基本指标
    height = Column(Float)  # 身高(cm)
    weight = Column(Float)  # 体重(kg)
    bmi = Column(Float)     # BMI指数
    
    # 测试成绩（JSON存储，灵活支持不同项目）
    test_scores = Column(JSON)  # {"50m": 8.5, "sit_up": 45, "long_jump": 180}
    
    # 综合评价
    total_score = Column(Float)  # 总分
    grade_level = Column(String(20))  # 等级：excellent/good/pass/fail
    
    # 状态信息
    is_approved = Column(Boolean, default=False)  # 是否审核通过
    is_makeup = Column(Boolean, default=False)    # 是否补测
    is_exempt = Column(Boolean, default=False)    # 是否免测
    exempt_reason = Column(Text)                  # 免测原因
    
    # 系统字段
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(Integer)
    updated_by = Column(Integer)
    
    # 关联关系
    student = relationship("Student", back_populates="physical_test_records")
    
    # 索引
    __table_args__ = (
        Index('idx_physical_test_academic_year', 'academic_year'),
        Index('idx_physical_test_student_year', 'student_id', 'academic_year'),
        Index('idx_physical_test_grade_year', 'grade', 'academic_year'),
        Index('idx_physical_test_date', 'test_date'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'academic_year': self.academic_year,
            'test_date': self.test_date.isoformat() if self.test_date else None,
            'test_type': self.test_type,
            'grade': self.grade,
            'class_name': self.class_name,
            'student_name': self.student_name,
            'student_no': self.student_no,
            'gender': self.gender,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'age': self.age,
            'height': self.height,
            'weight': self.weight,
            'bmi': self.bmi,
            'test_scores': self.test_scores,
            'total_score': self.total_score,
            'grade_level': self.grade_level,
            'is_approved': self.is_approved,
            'is_makeup': self.is_makeup,
            'is_exempt': self.is_exempt,
            'exempt_reason': self.exempt_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class PhysicalTestStatistics(Base):
    """体测统计数据模型"""
    __tablename__ = "physical_test_statistics"
    
    id = Column(Integer, primary_key=True)
    academic_year = Column(String(20), nullable=False, index=True)
    grade = Column(String(20), index=True)
    class_name = Column(String(100), index=True)
    gender = Column(String(10), index=True)
    
    # 统计数据
    total_students = Column(Integer, default=0)      # 总学生数
    tested_students = Column(Integer, default=0)     # 参测学生数
    exempt_students = Column(Integer, default=0)     # 免测学生数
    
    # 成绩统计
    avg_score = Column(Float)                        # 平均分
    excellent_count = Column(Integer, default=0)     # 优秀人数
    good_count = Column(Integer, default=0)          # 良好人数
    pass_count = Column(Integer, default=0)          # 及格人数
    fail_count = Column(Integer, default=0)          # 不及格人数
    
    # 各项目平均分
    item_averages = Column(JSON)  # {"50m": 8.2, "sit_up": 42.5}
    
    # 系统字段
    calculated_at = Column(DateTime, default=datetime.utcnow)
    is_current = Column(Boolean, default=True)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'academic_year': self.academic_year,
            'grade': self.grade,
            'class_name': self.class_name,
            'gender': self.gender,
            'total_students': self.total_students,
            'tested_students': self.tested_students,
            'exempt_students': self.exempt_students,
            'avg_score': self.avg_score,
            'excellent_count': self.excellent_count,
            'good_count': self.good_count,
            'pass_count': self.pass_count,
            'fail_count': self.fail_count,
            'item_averages': self.item_averages,
            'calculated_at': self.calculated_at.isoformat() if self.calculated_at else None,
            'is_current': self.is_current
        }
```

## 🎯 优先迁移的理由总结

### 1. **架构依赖性**
- 学年是所有业务数据的基础维度
- 体测系统强依赖学年进行数据归档和分析
- 班级管理、学生管理都需要学年信息

### 2. **数据完整性**
- 当前系统存在学年数据不一致问题
- 体测数据可能因学年错误而无法正确归档
- 多年度数据对比功能受影响

### 3. **业务连续性**
- 体测数据需要按学年保存，支持历史查询
- 学年切换时需要自动化处理流程
- 统计报表需要按学年维度分析

### 4. **用户体验**
- 统一的学年管理减少用户输入错误
- 自动学年判断提高操作效率
- 管理员可以集中管理学年设置

## 📋 实施建议

**建议立即开始学年优先迁移**：

1. **第一周**: 完成学年管理基础架构（Day 1-3）
2. **第二周**: 数据迁移和体测系统集成（Day 4-7）
3. **第三周**: 其他模块集成和测试验证

这样可以确保：
- 体测系统有稳固的学年基础
- 数据关联性问题得到根本解决
- 为后续V2迁移奠定坚实基础

你觉得这个优先迁移策略如何？需要我立即开始实施吗？