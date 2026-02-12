import sys
from datetime import datetime
from app.tasks.gold_task import fetch_and_save_gold_price
from app.tasks.gld_task import fetch_and_save_gld_holdings
from app.tasks.iau_task import fetch_and_save_iau_holdings
from app.tasks.cot_task import fetch_and_save_cot_holdings
from app.tasks.gpr_task import fetch_and_save_gpr_data

def main():
    print(f"[{datetime.now()}] 开始更新数据库...")
    print("=" * 60)
    
    tasks = [
        ("黄金价格数据", fetch_and_save_gold_price),
        ("GLD持仓数据", fetch_and_save_gld_holdings),
        ("IAU持仓数据", fetch_and_save_iau_holdings),
        ("COT报告数据", fetch_and_save_cot_holdings),
        ("GPR数据", fetch_and_save_gpr_data),
    ]
    
    results = {}
    for task_name, task_func in tasks:
        print(f"\n[{datetime.now()}] 正在执行: {task_name}")
        print("-" * 60)
        try:
            result = task_func()
            results[task_name] = "成功" if result else "失败"
        except Exception as e:
            print(f"[{datetime.now()}] {task_name}执行出错: {str(e)}")
            import traceback
            traceback.print_exc()
            results[task_name] = f"错误: {str(e)}"
    
    print("\n" + "=" * 60)
    print(f"[{datetime.now()}] 数据库更新完成!")
    print("=" * 60)
    print("\n执行结果汇总:")
    for task_name, result in results.items():
        print(f"  {task_name}: {result}")
    print("=" * 60)

if __name__ == "__main__":
    main()
