#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Author: Yc-Ma
Time: 2025-09-03 17:36:00
"""

"""
快速验证脚本 - 专门测试search_crew.kickoff()问题
============================================
这个脚本专门用来验证您报告的search_crew.kickoff()无结果问题是否已修复
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from deepresearch.test_workflow import WorkflowTester


def quick_search_test():
    """快速测试search_crew.kickoff()是否正常工作"""
    print("🚀 快速验证：search_crew.kickoff() 问题修复")
    print("="*60)
    
    # 使用简单的测试主题
    topic = "人工智能在金融风险管理中的应用"
    
    try:
        # 创建测试器
        print(f"📋 测试主题: {topic}")
        tester = WorkflowTester(topic)
        
        # 第1步：Agent初始化
        print("\n🔧 步骤1: 测试Agent初始化...")
        if not tester.test_1_agents_initialization():
            print("❌ Agent初始化失败！请检查config.py中的API配置")
            return False
        print("✅ Agent初始化成功")
        
        # 第2步：任务规划
        print("\n🎯 步骤2: 测试任务规划...")
        if not tester.test_2_planning_task():
            print("❌ 任务规划失败！")
            return False
        print(f"✅ 任务规划成功，生成了 {len(tester.research_tasks)} 个研究任务")
        
        # 第3步：搜索任务创建
        print("\n🔍 步骤3: 测试搜索任务创建...")
        if not tester.test_3_search_tasks_creation():
            print("❌ 搜索任务创建失败！这里可能是ResearchTask参数问题")
            return False
        print(f"✅ 搜索任务创建成功，创建了 {len(tester.search_tasks)} 个搜索任务")
        
        # 第4步：搜索执行（关键测试）
        print("\n🔥 步骤4: 测试搜索执行（这是您报告的关键问题）...")
        print("   注意：这个步骤可能需要2-3分钟时间...")
        
        if not tester.test_4_search_execution():
            print("❌ 搜索执行失败！search_crew.kickoff()仍有问题")
            return False
        
        print("✅ 搜索执行成功！search_crew.kickoff()问题已修复")
        print(f"   - 获得搜索结果: {len(tester.state.search_results)} 个")
        print(f"   - 提取洞察: {len(tester.state.key_insights)} 个")
        
        return True
        
    except Exception as e:
        print(f"💥 测试过程中出现异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("🧪 DeepResearch 快速修复验证")
    print("这个脚本将测试您报告的search_crew.kickoff()问题是否已修复\n")
    
    # 运行快速测试
    success = quick_search_test()
    
    print("\n" + "="*60)
    if success:
        print("🎉 恭喜！search_crew.kickoff()问题已成功修复！")
        print("您现在可以正常使用DeepResearch工作流了。")
        print("\n💡 下一步:")
        print("   - 运行完整的workflow测试: python test_workflow.py")
        print("   - 或者直接使用: python example_progressive_writing.py")
    else:
        print("😞 抱歉，search_crew.kickoff()问题仍未完全解决。")
        print("\n🔍 建议的调试步骤:")
        print("   1. 检查config.py中的API配置")
        print("   2. 运行详细测试: python test_workflow.py")
        print("   3. 查看workflow_debug_guide.md获取更多帮助")
    
    print("="*60)


if __name__ == "__main__":
    main() 