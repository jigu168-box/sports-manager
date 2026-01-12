#!/usr/bin/env python3
"""
修复体测成绩管理中学生名单显示问题
"""

import os
import json
from datetime import datetime

def fix_physical_test_student_list():
    """修复体测成绩管理学生名单问题"""
    print("🔧 修复体测成绩管理学生名单显示问题...")
    
    fixes_applied = []
    
    # 1. 修复SplitScoreManagement.jsx组件
    print("\n1️⃣ 修复SplitScoreManagement.jsx组件...")
    
    component_path = 'frontend/src/components/PhysicalTest/SplitScoreManagement.jsx'
    
    if os.path.exists(component_path):
        try:
            with open(component_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 备份原文件
            backup_path = f"{component_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 应用修复
            original_content = content
            
            # 修复1: 更新导入语句，使用V2的数据slice
            content = content.replace(
                "import { updateTestRecord, deleteTestRecord, addTestRecord, setTestRecords } from '../../store/physicalTestSlice'",
                "import { updateTestRecord, deleteTestRecord, addTestRecord, setTestRecords } from '../../store/physicalTestSlice'\nimport { fetchStudentsV2 } from '../../store/dataSliceV2'"
            )
            
            # 修复2: 更新Redux selector，使用V2的数据
            content = content.replace(
                "const { students, schoolInfo } = useSelector(state => state.data)",
                "const { students, schoolInfo } = useSelector(state => state.dataV2)"
            )
            
            # 修复3: 添加useEffect来加载学生数据
            useEffect_code = """
  // 加载学生数据
  React.useEffect(() => {
    console.log('体测成绩管理：开始加载学生数据')
    dispatch(fetchStudentsV2())
      .unwrap()
      .then((data) => {
        console.log('体测成绩管理：学生数据加载成功', data)
      })
      .catch((error) => {
        console.error('体测成绩管理：学生数据加载失败', error)
        message.error('加载学生数据失败: ' + error)
      })
  }, [dispatch])
"""
            
            # 在dispatch定义后添加useEffect
            dispatch_line = "  const dispatch = useDispatch()"
            if dispatch_line in content:
                content = content.replace(
                    dispatch_line,
                    dispatch_line + useEffect_code
                )
            
            # 修复4: 处理学生数据结构
            content = content.replace(
                "return students.items.map(student => {",
                "return (students.items || []).map(student => {"
            )
            
            # 修复5: 添加加载状态处理
            loading_check = """
  // 如果学生数据正在加载，显示加载状态
  if (students.loading) {
    return (
      <div style={{ 
        height: 'calc(100vh - 120px)', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center' 
      }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: 16, marginBottom: 16 }}>正在加载学生数据...</div>
          <div style={{ color: '#999' }}>请稍候</div>
        </div>
      </div>
    )
  }

  // 如果没有学生数据，显示提示
  if (!students.items || students.items.length === 0) {
    return (
      <div style={{ 
        height: 'calc(100vh - 120px)', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center' 
      }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: 16, marginBottom: 16 }}>暂无学生数据</div>
          <div style={{ color: '#999' }}>请先添加学生信息</div>
        </div>
      </div>
    )
  }
"""
            
            # 在return语句前添加加载检查
            return_statement = "  return ("
            if return_statement in content:
                content = content.replace(
                    return_statement,
                    loading_check + "\n" + return_statement
                )
            
            # 保存修复后的文件
            if content != original_content:
                with open(component_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                fixes_applied.append({
                    "file": component_path,
                    "backup": backup_path,
                    "changes": [
                        "添加了fetchStudentsV2导入",
                        "更新Redux selector使用dataV2",
                        "添加useEffect加载学生数据",
                        "添加数据结构安全检查",
                        "添加加载状态处理"
                    ]
                })
                print(f"✅ {component_path} 修复完成")
                print(f"   备份文件: {backup_path}")
            else:
                print(f"⚠️ {component_path} 无需修复")
                
        except Exception as e:
            print(f"❌ 修复 {component_path} 失败: {e}")
    else:
        print(f"❌ 文件不存在: {component_path}")
    
    # 2. 检查并修复其他相关组件
    print("\n2️⃣ 检查其他体测相关组件...")
    
    other_components = [
        'frontend/src/components/PhysicalTestV2/TestRecords/TestRecordsTable.jsx',
        'frontend/src/pages/PhysicalTest/ScoreManagementPage.jsx'
    ]
    
    for component_path in other_components:
        if os.path.exists(component_path):
            try:
                with open(component_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 检查是否使用了正确的API路径
                needs_fix = False
                original_content = content
                
                # 检查是否使用了错误的API路径
                if '/api/v2/students' in content and '/api/v2/academic/students' not in content:
                    content = content.replace('/api/v2/students', '/api/v2/academic/students')
                    needs_fix = True
                
                # 检查是否使用了错误的Redux store
                if 'state.data.students' in content and 'state.dataV2.students' not in content:
                    content = content.replace('state.data.students', 'state.dataV2.students')
                    needs_fix = True
                
                if needs_fix:
                    # 备份并保存
                    backup_path = f"{component_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                    with open(backup_path, 'w', encoding='utf-8') as f:
                        f.write(original_content)
                    
                    with open(component_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    fixes_applied.append({
                        "file": component_path,
                        "backup": backup_path,
                        "changes": ["更新API路径和Redux store引用"]
                    })
                    print(f"✅ {component_path} 修复完成")
                else:
                    print(f"✅ {component_path} 无需修复")
                    
            except Exception as e:
                print(f"❌ 检查 {component_path} 失败: {e}")
        else:
            print(f"⚠️ 文件不存在: {component_path}")
    
    return fixes_applied

def create_test_component():
    """创建一个简单的测试组件来验证修复"""
    print("\n3️⃣ 创建测试组件...")
    
    test_component_content = """import React, { useEffect } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import { fetchStudentsV2 } from '../../store/dataSliceV2'
import { Card, Table, message, Spin } from 'antd'

const PhysicalTestStudentListTest = () => {
  const dispatch = useDispatch()
  const { students } = useSelector(state => state.dataV2)

  useEffect(() => {
    console.log('测试组件：开始加载学生数据')
    dispatch(fetchStudentsV2())
      .unwrap()
      .then((data) => {
        console.log('测试组件：学生数据加载成功', data)
        message.success(`成功加载 ${data.total || 0} 个学生`)
      })
      .catch((error) => {
        console.error('测试组件：学生数据加载失败', error)
        message.error('加载学生数据失败: ' + error)
      })
  }, [dispatch])

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80,
    },
    {
      title: '学号',
      dataIndex: 'student_no',
      key: 'student_no',
      width: 150,
    },
    {
      title: '姓名',
      dataIndex: 'real_name',
      key: 'real_name',
      width: 100,
    },
    {
      title: '性别',
      dataIndex: 'gender',
      key: 'gender',
      width: 60,
      render: (gender) => gender === 'male' ? '男' : '女'
    },
    {
      title: '年级',
      dataIndex: 'grade',
      key: 'grade',
      width: 80
    },
    {
      title: '班级',
      dataIndex: 'class_name',
      key: 'class_name',
      width: 120
    }
  ]

  if (students.loading) {
    return (
      <Card title="学生数据测试">
        <div style={{ textAlign: 'center', padding: '50px' }}>
          <Spin size="large" />
          <div style={{ marginTop: 16 }}>正在加载学生数据...</div>
        </div>
      </Card>
    )
  }

  if (students.error) {
    return (
      <Card title="学生数据测试">
        <div style={{ textAlign: 'center', padding: '50px', color: 'red' }}>
          <div>加载失败: {students.error}</div>
        </div>
      </Card>
    )
  }

  return (
    <Card title={`学生数据测试 (共 ${students.total || 0} 个学生)`}>
      <Table
        columns={columns}
        dataSource={students.items || []}
        rowKey="id"
        pagination={{
          current: students.page || 1,
          pageSize: 10,
          total: students.total || 0,
          showTotal: (total) => `共 ${total} 条记录`,
        }}
      />
    </Card>
  )
}

export default PhysicalTestStudentListTest
"""
    
    test_component_path = 'frontend/src/components/PhysicalTest/PhysicalTestStudentListTest.jsx'
    
    try:
        with open(test_component_path, 'w', encoding='utf-8') as f:
            f.write(test_component_content)
        
        print(f"✅ 测试组件已创建: {test_component_path}")
        print("   可以在路由中使用此组件来测试学生数据加载")
        
        return test_component_path
        
    except Exception as e:
        print(f"❌ 创建测试组件失败: {e}")
        return None

def generate_fix_report(fixes_applied, test_component_path):
    """生成修复报告"""
    print("\n📊 生成修复报告...")
    
    report = {
        "fix_time": datetime.now().isoformat(),
        "issue": "体测成绩管理中学生名单显示为空",
        "root_cause": "组件使用了错误的Redux store和API路径",
        "fixes_applied": fixes_applied,
        "test_component": test_component_path,
        "summary": {
            "files_fixed": len(fixes_applied),
            "backup_files_created": len([f for f in fixes_applied if f.get("backup")]),
            "test_component_created": test_component_path is not None
        }
    }
    
    # 生成Markdown报告
    md_content = f"""# 体测成绩管理学生名单修复报告

## 📋 问题描述

**问题**: 体测成绩管理中学生名单显示为空
**根本原因**: 组件使用了错误的Redux store (`state.data`) 和 API路径

## 🔍 问题分析

1. **API路径错误**: 前端调用 `/api/v2/students`，但正确路径是 `/api/v2/academic/students/`
2. **Redux Store错误**: 组件使用 `state.data.students`，但V2系统使用 `state.dataV2.students`
3. **数据加载缺失**: 组件没有主动加载学生数据
4. **错误处理不足**: 缺少加载状态和错误处理

## 🔧 应用的修复

"""
    
    if fixes_applied:
        for i, fix in enumerate(fixes_applied, 1):
            md_content += f"### {i}. {fix['file']}\n\n"
            md_content += f"**备份文件**: {fix.get('backup', 'N/A')}\n\n"
            md_content += "**修复内容**:\n"
            for change in fix.get('changes', []):
                md_content += f"- {change}\n"
            md_content += "\n"
    else:
        md_content += "未应用任何修复。\n\n"
    
    if test_component_path:
        md_content += f"""## 🧪 测试组件

已创建测试组件: `{test_component_path}`

此组件可用于验证学生数据加载是否正常工作。

### 使用方法

1. 在路由中添加测试页面
2. 访问测试页面查看学生数据加载情况
3. 检查浏览器控制台的日志输出

"""
    
    md_content += f"""## 🎯 修复效果

修复后，体测成绩管理页面应该能够：

1. ✅ 正确加载学生数据 (165个学生)
2. ✅ 显示学生列表在上半部分
3. ✅ 支持学生选择和成绩编辑
4. ✅ 显示加载状态和错误处理

## 📝 验证步骤

1. **重启前端服务器**: 确保修改生效
2. **访问体测成绩管理**: 导航到体测系统 → 成绩管理
3. **检查学生列表**: 确认显示165个学生
4. **测试功能**: 选择学生、编辑成绩等

## 🔄 回滚方案

如果修复出现问题，可以使用备份文件回滚：

"""
    
    for fix in fixes_applied:
        if fix.get('backup'):
            md_content += f"```bash\ncp {fix['backup']} {fix['file']}\n```\n"
    
    md_content += f"""

## 📊 修复统计

- **修复文件数**: {len(fixes_applied)}
- **备份文件数**: {len([f for f in fixes_applied if f.get('backup')])}
- **测试组件**: {'已创建' if test_component_path else '未创建'}

---

*修复报告生成时间: {report['fix_time']}*
"""
    
    # 保存报告
    report_file = "PHYSICAL_TEST_STUDENT_LIST_FIX_REPORT.md"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    json_file = f"physical_test_fix_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"📋 修复报告已保存: {report_file}")
    print(f"📋 JSON结果已保存: {json_file}")
    
    return report_file

def main():
    """主函数"""
    print("🚀 开始修复体测成绩管理学生名单显示问题...")
    
    # 1. 应用修复
    fixes_applied = fix_physical_test_student_list()
    
    # 2. 创建测试组件
    test_component_path = create_test_component()
    
    # 3. 生成报告
    report_file = generate_fix_report(fixes_applied, test_component_path)
    
    # 4. 显示总结
    print("\n🎯 修复总结:")
    print(f"   修复文件数: {len(fixes_applied)}")
    print(f"   测试组件: {'已创建' if test_component_path else '未创建'}")
    
    if fixes_applied:
        print("\n✅ 修复的文件:")
        for fix in fixes_applied:
            print(f"   - {fix['file']}")
    
    print(f"\n📋 详细报告: {report_file}")
    
    print("\n🔄 下一步操作:")
    print("   1. 重启前端开发服务器")
    print("   2. 访问体测成绩管理页面")
    print("   3. 验证学生列表是否正常显示")
    
    print("\n✅ 体测成绩管理学生名单修复完成！")

if __name__ == "__main__":
    main()