#!/usr/bin/env python3
"""
单独测试Master Plot生成循环的脚本
此脚本将测试Master Plot的生成和验证循环
"""

import os
import json
import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from crewai import Crew
from src.core.manager import StateManager
from src.agents.roles import NarrativeAgents
from src.agents.tasks import NarrativeTasks


def test_master_plot_generation():
    """测试Master Plot生成循环"""
    print("开始测试Master Plot生成循环...")

    # 使用测试数据目录
    test_data_dir = Path(__file__).parent.parent / "dump"
    test_data_dir.mkdir(exist_ok=True)

    # 初始化状态管理器
    state_manager = StateManager(storage_dir=str(test_data_dir))
    state = state_manager.load_state()

    # 初始化代理和任务
    agents_factory = NarrativeAgents(state)
    tasks_factory = NarrativeTasks()

    # 获取代理
    director = agents_factory.director()
    architect = agents_factory.architect()

    # 设置测试参数
    total_chapters = 3
    max_retries = 3

    print(f"开始生成包含{total_chapters}章的Master Plot...")

    feedback = ""
    master_plot = ""

    for attempt in range(max_retries + 1):
        print(f"\n--- 尝试 {attempt + 1}/{max_retries + 1} ---")

        # Director生成Master Plot
        print("  Director正在生成Master Plot...")
        task_mp = tasks_factory.master_plot_task(director, total_chapters, feedback)
        crew_mp = Crew(agents=[director], tasks=[task_mp], verbose=True)
        master_plot = str(crew_mp.kickoff())

        print(f"\n  生成的Master Plot:\n{master_plot[:500]}...")  # 只显示前500字符

        # Architect审查Master Plot
        print("  Architect正在审查Master Plot...")
        task_review = tasks_factory.master_plot_review_task(
            architect, master_plot, total_chapters
        )
        crew_review = Crew(agents=[architect], tasks=[task_review], verbose=True)
        review_result = str(crew_review.kickoff())

        print(f"  审查结果: {review_result}")

        approved = False
        try:
            parsed = json.loads(review_result)
            approved = parsed.get("status") == "APPROVE"
        except Exception:
            approved = "APPROVE" in review_result

        if approved:
            print("\n  Master Plot获得批准!")
            break
        else:
            print("  Master Plot未获批准，需要修改...")
            feedback = review_result

            if attempt == max_retries:
                print("\n  达到最大尝试次数，使用最后一次生成的Master Plot")

    # 保存最终结果
    master_plot_path = test_data_dir / "master_plot_test.txt"
    with open(master_plot_path, "w", encoding="utf-8") as f:
        f.write(master_plot)

    print(f"\nMaster Plot已保存至: {master_plot_path}")
    print(f"最终Master Plot长度: {len(master_plot)} 字符")

    return master_plot


if __name__ == "__main__":
    # 设置环境变量
    if os.getenv("API_KEY"):
        os.environ["OPENAI_API_KEY"] = os.getenv("API_KEY")
    if os.getenv("API_BASE_URL"):
        base_url = os.getenv("API_BASE_URL")
        if not base_url.endswith("/v1") and not base_url.endswith("/v1/"):
            if base_url.endswith("/"):
                base_url += "v1"
            else:
                base_url += "/v1"
        os.environ["OPENAI_API_BASE"] = base_url

    # 运行测试
    result = test_master_plot_generation()
    print("\nMaster Plot生成循环测试完成!")
