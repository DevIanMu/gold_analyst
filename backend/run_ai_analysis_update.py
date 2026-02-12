import sys
from datetime import datetime
from app.tasks.technical_analysis_task import run_technical_analysis_task
from app.tasks.capital_analysis_task import run_capital_analysis_task
from app.tasks.fundamental_analysis_task import run_fundamental_analysis_task

def main():
    print(f"[{datetime.now()}] 开始更新AI分析报告...")
    print("=" * 60)
    
    tasks = [
        ("技术面分析", run_technical_analysis_task),
        ("资金面分析", run_capital_analysis_task),
        ("基本面分析", run_fundamental_analysis_task),
    ]
    
    results = {}
    for task_name, task_func in tasks:
        print(f"\n[{datetime.now()}] 正在执行: {task_name}")
        print("-" * 60)
        try:
            result = task_func()
            if result.get('success'):
                results[task_name] = "成功"
                if 'zh_report_id' in result:
                    print(f"中文报告ID: {result['zh_report_id']}")
                if 'en_report_id' in result:
                    print(f"英文报告ID: {result['en_report_id']}")
            else:
                results[task_name] = f"失败: {result.get('message', '未知错误')}"
        except Exception as e:
            print(f"[{datetime.now()}] {task_name}执行出错: {str(e)}")
            import traceback
            traceback.print_exc()
            results[task_name] = f"错误: {str(e)}"
    
    print("\n" + "=" * 60)
    print(f"[{datetime.now()}] AI分析报告更新完成!")
    print("=" * 60)
    print("\n执行结果汇总:")
    for task_name, result in results.items():
        print(f"  {task_name}: {result}")
    print("=" * 60)

if __name__ == "__main__":
    main()
