#!/usr/bin/env python3
"""
数据导出工具模块
支持Excel、PDF、CSV格式的数据导出
"""

import io
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import pandas as pd
from sqlalchemy.orm import Session

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

class DataExporter:
    """数据导出器"""
    
    def __init__(self):
        self.export_dir = Path("exports")
        self.export_dir.mkdir(exist_ok=True)
        
        # 注册中文字体（如果有的话）
        if REPORTLAB_AVAILABLE:
            try:
                # 尝试注册系统中文字体
                font_paths = [
                    "C:/Windows/Fonts/simsun.ttc",  # Windows 宋体
                    "C:/Windows/Fonts/msyh.ttc",    # Windows 微软雅黑
                    "/System/Library/Fonts/PingFang.ttc",  # macOS 苹方
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux
                ]
                
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        pdfmetrics.registerFont(TTFont('Chinese', font_path))
                        break
            except Exception:
                pass  # 如果字体注册失败，使用默认字体
    
    def export_students_to_excel(self, students: List[Dict], filename: str = None) -> str:
        """导出学生数据到Excel"""
        if not filename:
            filename = f"students_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = self.export_dir / filename
        
        # 准备数据
        data = []
        for student in students:
            data.append({
                "学号": student.get("student_no", ""),
                "姓名": student.get("real_name", ""),
                "性别": student.get("gender", ""),
                "出生日期": student.get("birth_date", ""),
                "民族": student.get("ethnicity", ""),
                "身份证号": student.get("id_card", ""),
                "班级": student.get("class_name", ""),
                "年级": student.get("grade", ""),
                "联系电话": student.get("phone", ""),
                "家庭住址": student.get("home_address", ""),
                "创建时间": student.get("created_at", ""),
                "更新时间": student.get("updated_at", "")
            })
        
        # 创建DataFrame并导出
        df = pd.DataFrame(data)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='学生信息', index=False)
            
            # 设置列宽
            worksheet = writer.sheets['学生信息']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return str(filepath)
    
    def export_classes_to_excel(self, classes: List[Dict], filename: str = None) -> str:
        """导出班级数据到Excel"""
        if not filename:
            filename = f"classes_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = self.export_dir / filename
        
        # 准备数据
        data = []
        for class_info in classes:
            data.append({
                "班级编码": class_info.get("class_code", ""),
                "班级名称": class_info.get("class_name", ""),
                "年级": class_info.get("grade", ""),
                "学段": class_info.get("grade_level", ""),
                "学年": class_info.get("academic_year", ""),
                "班主任": class_info.get("class_teacher_name", ""),
                "学生人数": class_info.get("student_count", 0),
                "创建时间": class_info.get("created_at", ""),
                "更新时间": class_info.get("updated_at", "")
            })
        
        # 创建DataFrame并导出
        df = pd.DataFrame(data)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='班级信息', index=False)
            
            # 设置列宽
            worksheet = writer.sheets['班级信息']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return str(filepath)
    
    def export_physical_tests_to_excel(self, tests: List[Dict], filename: str = None) -> str:
        """导出体测数据到Excel"""
        if not filename:
            filename = f"physical_tests_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = self.export_dir / filename
        
        # 准备数据
        data = []
        for test in tests:
            data.append({
                "学号": test.get("student_no", ""),
                "姓名": test.get("student_name", ""),
                "班级": test.get("class_name", ""),
                "测试日期": test.get("test_date", ""),
                "身高(cm)": test.get("height", ""),
                "体重(kg)": test.get("weight", ""),
                "肺活量(ml)": test.get("vital_capacity", ""),
                "50米跑(秒)": test.get("run_50m", ""),
                "坐位体前屈(cm)": test.get("sit_and_reach", ""),
                "立定跳远(cm)": test.get("standing_long_jump", ""),
                "引体向上(次)": test.get("pull_up", ""),
                "仰卧起坐(次)": test.get("sit_up", ""),
                "800米跑(秒)": test.get("run_800m", ""),
                "1000米跑(秒)": test.get("run_1000m", ""),
                "总分": test.get("total_score", ""),
                "等级": test.get("grade", ""),
                "创建时间": test.get("created_at", ""),
                "更新时间": test.get("updated_at", "")
            })
        
        # 创建DataFrame并导出
        df = pd.DataFrame(data)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='体测数据', index=False)
            
            # 设置列宽
            worksheet = writer.sheets['体测数据']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 30)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return str(filepath)
    
    def export_to_csv(self, data: List[Dict], filename: str, headers: List[str] = None) -> str:
        """导出数据到CSV"""
        filepath = self.export_dir / filename
        
        df = pd.DataFrame(data)
        if headers:
            df.columns = headers
        
        df.to_csv(filepath, index=False, encoding='utf-8-sig')  # 使用utf-8-sig编码支持中文
        
        return str(filepath)
    
    def export_to_pdf(self, data: List[Dict], filename: str, title: str = "数据报告") -> str:
        """导出数据到PDF"""
        if not REPORTLAB_AVAILABLE:
            raise ImportError("需要安装 reportlab 库才能导出PDF: pip install reportlab")
        
        filepath = self.export_dir / filename
        
        # 创建PDF文档
        doc = SimpleDocTemplate(str(filepath), pagesize=A4)
        story = []
        
        # 样式
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=1  # 居中
        )
        
        # 添加标题
        story.append(Paragraph(title, title_style))
        story.append(Spacer(1, 12))
        
        if data:
            # 准备表格数据
            headers = list(data[0].keys())
            table_data = [headers]
            
            for row in data:
                table_data.append([str(row.get(key, "")) for key in headers])
            
            # 创建表格
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(table)
        
        # 添加生成时间
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        
        # 构建PDF
        doc.build(story)
        
        return str(filepath)
    
    def create_student_import_template(self, filename: str = None) -> str:
        """创建学生导入模板"""
        if not filename:
            filename = f"student_import_template_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        filepath = self.export_dir / filename
        
        # 模板数据
        template_data = {
            "学号": ["2024001", "2024002"],
            "姓名": ["张三", "李四"],
            "性别": ["男", "女"],
            "出生日期": ["2010-01-01", "2010-02-01"],
            "民族": ["汉族", "汉族"],
            "身份证号": ["110101201001010001", "110101201002010002"],
            "班级编码": ["110101", "110101"],
            "联系电话": ["13800138001", "13800138002"],
            "家庭住址": ["北京市朝阳区", "北京市海淀区"],
            "备注": ["", ""]
        }
        
        df = pd.DataFrame(template_data)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='学生信息模板', index=False)
            
            # 添加说明sheet
            instructions = pd.DataFrame({
                "字段说明": [
                    "学号: 学生唯一标识，不能重复",
                    "姓名: 学生真实姓名",
                    "性别: 男/女",
                    "出生日期: YYYY-MM-DD格式",
                    "民族: 如汉族、蒙古族等",
                    "身份证号: 18位身份证号码",
                    "班级编码: 6位班级编码，如110101",
                    "联系电话: 11位手机号码",
                    "家庭住址: 详细地址",
                    "备注: 其他说明信息"
                ]
            })
            instructions.to_excel(writer, sheet_name='填写说明', index=False)
        
        return str(filepath)
    
    def cleanup_old_exports(self, days: int = 7):
        """清理旧的导出文件"""
        cutoff_time = datetime.now().timestamp() - (days * 24 * 60 * 60)
        
        for file_path in self.export_dir.iterdir():
            if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
                try:
                    file_path.unlink()
                except Exception:
                    pass  # 忽略删除失败的文件

# 全局导出器实例
exporter = DataExporter()