"""
重新计算所有体测记录的分数
使用新的 ScoreCalculationService 确保与前端计算一致
"""

import sys
import os
import argparse
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models import PhysicalTest
from services.score_calculation_service import ScoreCalculationService


def recalculate_all_scores(dry_run: bool = False, verbose: bool = False):
    """
    重新计算所有体测记录的分数
    
    Args:
        dry_run: 如果为True，只预览不实际更新
        verbose: 是否显示详细信息
    """
    print("=" * 60)
    print("体测分数重算脚本")
    print(f"模式: {'预览' if dry_run else '执行'}")
    print(f"时间: {datetime.now().isoformat()}")
    print("=" * 60)
    
    db = SessionLocal()
    try:
        service = ScoreCalculationService(db)
        
        # 获取所有体测记录
        tests = db.query(PhysicalTest).all()
        total = len(tests)
        print(f"\n找到 {total} 条体测记录")
        
        # 统计变更
        updated_count = 0
        error_count = 0
        grade_distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
        score_changes = []
        
        for i, test in enumerate(tests, 1):
            try:
                # 计算新分数
                result = service.calculate_all_scores(test)
                
                # 记录变更
                old_composite = test.composite_score or 0
                new_composite = result.total_score
                
                if abs(old_composite - new_composite) > 0.1:
                    # 有变更
                    score_changes.append({
                        'id': test.id,
                        'old_score': old_composite,
                        'new_score': new_composite,
                        'old_grade': test.grade,
                        'new_grade': result.grade,
                        'diff': new_composite - old_composite
                    })
                
                if not dry_run:
                    # 更新数据库
                    test.total_score = result.standard_score
                    test.bonus_score = result.bonus_score
                    test.composite_score = result.total_score
                    test.grade = result.grade
                
                grade_distribution[result.grade] = grade_distribution.get(result.grade, 0) + 1
                updated_count += 1
                
                if verbose and i % 100 == 0:
                    print(f"  处理进度: {i}/{total}")
                
            except Exception as e:
                error_count += 1
                print(f"  ✗ 记录 {test.id} 处理失败: {str(e)}")
        
        if not dry_run:
            db.commit()
            print("\n✓ 数据库已更新")
        
        # 输出统计
        print("\n" + "=" * 60)
        print("统计结果")
        print("=" * 60)
        
        print(f"\n总记录数: {total}")
        print(f"处理成功: {updated_count}")
        print(f"处理失败: {error_count}")
        
        print(f"\n等级分布 (重算后):")
        for grade, count in sorted(grade_distribution.items()):
            pct = count / total * 100 if total > 0 else 0
            print(f"  {grade}: {count} 人 ({pct:.1f}%)")
        
        excellent_count = grade_distribution.get('A', 0)
        excellent_rate = excellent_count / total * 100 if total > 0 else 0
        print(f"\n优秀率: {excellent_rate:.2f}% ({excellent_count}/{total})")
        
        # 显示分数变更统计
        if score_changes:
            print(f"\n分数变更统计:")
            print(f"  有变更的记录: {len(score_changes)}")
            
            positive_changes = [c for c in score_changes if c['diff'] > 0]
            negative_changes = [c for c in score_changes if c['diff'] < 0]
            
            print(f"  分数上升: {len(positive_changes)}")
            print(f"  分数下降: {len(negative_changes)}")
            
            if positive_changes:
                avg_increase = sum(c['diff'] for c in positive_changes) / len(positive_changes)
                print(f"  平均上升幅度: {avg_increase:.1f} 分")
            
            if verbose and len(score_changes) <= 20:
                print("\n分数变更明细:")
                for c in score_changes[:20]:
                    print(f"  ID {c['id']}: {c['old_score']:.1f} -> {c['new_score']:.1f} ({c['diff']:+.1f})")
        
        print("\n" + "=" * 60)
        if dry_run:
            print("预览完成。使用 --execute 参数执行实际更新。")
        else:
            print("重算完成！")
        print("=" * 60)
        
        return {
            'total': total,
            'updated': updated_count,
            'errors': error_count,
            'grade_distribution': grade_distribution,
            'excellent_rate': excellent_rate
        }
        
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description='重新计算体测分数')
    parser.add_argument('--dry-run', action='store_true', 
                        help='预览模式，不实际更新数据库')
    parser.add_argument('--execute', action='store_true',
                        help='执行模式，更新数据库')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='显示详细信息')
    
    args = parser.parse_args()
    
    if not args.execute and not args.dry_run:
        print("请指定运行模式:")
        print("  --dry-run  预览变更（不更新数据库）")
        print("  --execute  执行更新")
        return
    
    dry_run = args.dry_run or not args.execute
    
    if args.execute:
        print("\n⚠️  警告：即将更新数据库！")
        print("请确保已备份数据库。")
        confirm = input("输入 'yes' 继续: ")
        if confirm.lower() != 'yes':
            print("已取消")
            return
    
    recalculate_all_scores(dry_run=dry_run, verbose=args.verbose)


if __name__ == '__main__':
    main()
