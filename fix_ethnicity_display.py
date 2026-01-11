#!/usr/bin/env python3
"""
修复民族字段显示问题
将数据库中的民族代码转换为中文显示
"""

import sys
import os
from pathlib import Path

# 添加backend目录到路径
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

try:
    from sqlalchemy.orm import Session
    from database import SessionLocal, engine
    from models import Student
    import logging

    # 设置日志
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    # 民族代码映射表
    ETHNICITY_MAP = {
        # 常见的民族代码映射
        '01': '汉族',
        '02': '蒙古族',
        '03': '回族',
        '04': '藏族',
        '05': '维吾尔族',
        '06': '苗族',
        '07': '彝族',
        '08': '壮族',
        '09': '布依族',
        '10': '朝鲜族',
        '11': '满族',
        '12': '侗族',
        '13': '瑶族',
        '14': '白族',
        '15': '土家族',
        '16': '哈尼族',
        '17': '哈萨克族',
        '18': '傣族',
        '19': '黎族',
        '20': '傈僳族',
        '21': '佤族',
        '22': '畲族',
        '23': '高山族',
        '24': '拉祜族',
        '25': '水族',
        '26': '东乡族',
        '27': '纳西族',
        '28': '景颇族',
        '29': '柯尔克孜族',
        '30': '土族',
        '31': '达斡尔族',
        '32': '仫佬族',
        '33': '羌族',
        '34': '布朗族',
        '35': '撒拉族',
        '36': '毛南族',
        '37': '仡佬族',
        '38': '锡伯族',
        '39': '阿昌族',
        '40': '普米族',
        '41': '塔吉克族',
        '42': '怒族',
        '43': '乌孜别克族',
        '44': '俄罗斯族',
        '45': '鄂温克族',
        '46': '德昂族',
        '47': '保安族',
        '48': '裕固族',
        '49': '京族',
        '50': '塔塔尔族',
        '51': '独龙族',
        '52': '鄂伦春族',
        '53': '赫哲族',
        '54': '门巴族',
        '55': '珞巴族',
        '56': '基诺族',
        # 英文代码映射
        'han': '汉族',
        'mongol': '蒙古族',
        'hui': '回族',
        'tibetan': '藏族',
        'uygur': '维吾尔族',
        # 其他可能的代码
        'null': '汉族',
        'none': '汉族',
        '': '汉族'
    }

    def check_ethnicity_data():
        """检查当前数据库中的民族数据"""
        db = SessionLocal()
        try:
            students = db.query(Student).all()
            logger.info(f"📊 检查 {len(students)} 个学生的民族数据:")
            
            ethnicity_stats = {}
            for student in students:
                ethnicity = student.ethnicity or 'null'
                if ethnicity in ethnicity_stats:
                    ethnicity_stats[ethnicity] += 1
                else:
                    ethnicity_stats[ethnicity] = 1
                
                logger.info(f"  学生 {student.real_name}: 民族 = '{ethnicity}'")
            
            logger.info(f"\n📈 民族数据统计:")
            for ethnicity, count in ethnicity_stats.items():
                logger.info(f"  '{ethnicity}': {count} 人")
            
            return ethnicity_stats
            
        finally:
            db.close()

    def fix_ethnicity_data():
        """修复民族数据"""
        db = SessionLocal()
        try:
            students = db.query(Student).all()
            updated_count = 0
            
            logger.info(f"🔧 开始修复 {len(students)} 个学生的民族数据...")
            
            for student in students:
                original_ethnicity = student.ethnicity or 'null'
                
                # 转换民族代码为中文
                if original_ethnicity.lower() in ETHNICITY_MAP:
                    new_ethnicity = ETHNICITY_MAP[original_ethnicity.lower()]
                elif original_ethnicity in ETHNICITY_MAP:
                    new_ethnicity = ETHNICITY_MAP[original_ethnicity]
                elif original_ethnicity in ['汉族', '蒙古族', '回族', '藏族', '维吾尔族', '苗族', '彝族', '壮族']:
                    # 已经是中文，不需要转换
                    new_ethnicity = original_ethnicity
                else:
                    # 未知代码，默认为汉族
                    new_ethnicity = '汉族'
                
                if student.ethnicity != new_ethnicity:
                    logger.info(f"  更新学生 {student.real_name}: '{original_ethnicity}' -> '{new_ethnicity}'")
                    student.ethnicity = new_ethnicity
                    updated_count += 1
            
            if updated_count > 0:
                db.commit()
                logger.info(f"✅ 成功更新了 {updated_count} 个学生的民族数据")
            else:
                logger.info(f"ℹ️  所有学生的民族数据都已经是正确的中文格式")
            
            return updated_count
            
        except Exception as e:
            db.rollback()
            logger.error(f"❌ 修复民族数据失败: {e}")
            raise
        finally:
            db.close()

    def verify_fix():
        """验证修复结果"""
        db = SessionLocal()
        try:
            students = db.query(Student).all()
            logger.info(f"\n🔍 验证修复结果:")
            
            all_correct = True
            for student in students:
                ethnicity = student.ethnicity or '汉族'
                is_chinese = all('\u4e00' <= char <= '\u9fff' for char in ethnicity if char.strip())
                
                if not is_chinese:
                    logger.warning(f"  ⚠️  学生 {student.real_name}: 民族 '{ethnicity}' 不是中文")
                    all_correct = False
                else:
                    logger.info(f"  ✅ 学生 {student.real_name}: 民族 '{ethnicity}' 正确")
            
            if all_correct:
                logger.info(f"\n🎉 所有学生的民族数据都已正确显示为中文!")
            else:
                logger.warning(f"\n⚠️  仍有部分学生的民族数据需要手动检查")
            
            return all_correct
            
        finally:
            db.close()

    def main():
        """主函数"""
        logger.info("=" * 60)
        logger.info("🔧 民族字段显示修复工具")
        logger.info("=" * 60)
        
        try:
            # 1. 检查当前数据
            logger.info("\n📊 步骤1: 检查当前民族数据")
            ethnicity_stats = check_ethnicity_data()
            
            # 2. 修复数据
            logger.info("\n🔧 步骤2: 修复民族数据")
            updated_count = fix_ethnicity_data()
            
            # 3. 验证结果
            logger.info("\n🔍 步骤3: 验证修复结果")
            verify_fix()
            
            logger.info("\n" + "=" * 60)
            logger.info("✅ 民族字段修复完成!")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"❌ 修复过程中发生错误: {e}")
            return False
        
        return True

    if __name__ == "__main__":
        success = main()
        sys.exit(0 if success else 1)

except ImportError as e:
    print(f"❌ 导入模块失败: {e}")
    print("请确保在正确的Python环境中运行此脚本")
    sys.exit(1)