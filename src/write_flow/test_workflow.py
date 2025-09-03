#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Author: Yc-Ma
Time: 2025-09-03 17:36:00
"""

"""
DeepResearch Workflow 分段测试工具
========================================
将复杂的workflow拆分成可独立测试的函数，方便调试问题
"""

import os
import json
import json_repair
import uuid
from datetime import datetime
from typing import Dict, Any, List

from crewai import Flow, Crew, LLM, Process
from deepresearch.utils.models import (
    ResearchState,
    PlanningOutput,
    ResearchTask,
    MultiSearcherOutput,
    RankingOutput,
    KnowledgeFragment,
    KnowledgeSynthesisOutput,
    StructuredKnowledgeBase,
)
from deepresearch.components.agents import build_agents, get_all_agents
from deepresearch.utils.writing_orchestrator import WritingOrchestrator
from deepresearch.config import (
    OPENAI_MODEL,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    TARGET_ARTICLE_LENGTH,
    EMBEDDER_CONFIG,
)


class WorkflowTester:
    """工作流分段测试器"""
    
    def __init__(self, topic: str = "人工智能在金融科技中的应用"):
        self.topic = topic
        self.state = None
        self.agents = None
        self.planning_result = None
        self.research_tasks = None
        self.search_tasks = None
        self.search_results = None
        
        # 初始化状态
        self._init_state()
        
        print(f"🧪 工作流测试器初始化完成")
        print(f"📋 测试主题: {self.topic}")
        print(f"🆔 测试ID: {self.state.research_id}")
    
    def _init_state(self):
        """初始化研究状态"""
        self.state = ResearchState(
            topic=self.topic,
            research_id=str(uuid.uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
    
    def test_1_agents_initialization(self):
        """测试1: Agent初始化"""
        print("\n" + "="*60)
        print("🔧 测试1: Agent初始化")
        print("="*60)
        
        try:
            # 构建所有agents
            (
                query_planner,
                multi_searchers,
                source_ranker,
                fast_synthesizer,
                slow_synthesizer,
                critic_reviewer,
                report_writer,
            ) = build_agents()
            
            # 获取平铺的agents列表
            all_agents, agent_dict = get_all_agents()
            
            self.agents = {
                'query_planner': query_planner,
                'multi_searchers': multi_searchers,
                'source_ranker': source_ranker,
                'fast_synthesizer': fast_synthesizer,
                'slow_synthesizer': slow_synthesizer,
                'critic_reviewer': critic_reviewer,
                'report_writer': report_writer,
                'all_agents': all_agents,
                'agent_dict': agent_dict
            }
            
            print(f"✅ Agent初始化成功!")
            print(f"   - Query Planner: {type(query_planner).__name__}")
            print(f"   - Multi Searchers: {len(multi_searchers)} 个")
            print(f"   - Source Ranker: {type(source_ranker).__name__}")
            print(f"   - 总Agent数: {len(all_agents)}")
            
            # 检查LLM配置
            manager_llm = LLM(
                model=OPENAI_MODEL,
                api_key=OPENAI_API_KEY,
                base_url=OPENAI_BASE_URL,
                temperature=0.2,
            )
            
            function_calling_llm = LLM(
                model=OPENAI_MODEL,
                api_key=OPENAI_API_KEY,
                base_url=OPENAI_BASE_URL,
                temperature=0.5,
            )
            
            self.manager_llm = manager_llm
            self.function_calling_llm = function_calling_llm
            
            print(f"✅ LLM配置成功!")
            print(f"   - Model: {OPENAI_MODEL}")
            print(f"   - Base URL: {OPENAI_BASE_URL}")
            
            return True
            
        except Exception as e:
            print(f"❌ Agent初始化失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def test_2_planning_task(self):
        """测试2: 任务规划"""
        print("\n" + "="*60)
        print("🎯 测试2: 任务规划")
        print("="*60)
        
        if not self.agents:
            print("❌ 请先运行 test_1_agents_initialization()")
            return False
        
        try:
            from deepresearch.components.tasks import create_enhanced_planning_task
            
            # 创建规划任务
            planning_task = create_enhanced_planning_task(
                self.agents['query_planner'], 
                self.state
            )
            
            print(f"✅ 规划任务创建成功!")
            print(f"   - 任务描述长度: {len(planning_task.description)} 字符")
            print(f"   - Agent: {planning_task.agent}")
            print(f"   - Output类型: {planning_task.output_json}")
            
            # 执行规划任务
            planning_crew = Crew(
                agents=[self.agents['query_planner']],
                tasks=[planning_task],
                manager_llm=self.manager_llm,
                process=Process.hierarchical,
                verbose=True,
                memory=False,  # 禁用crew memory避免路径问题
                function_calling_llm=self.function_calling_llm,
                embedder=EMBEDDER_CONFIG,
            )
            
            print(f"🚀 开始执行规划任务...")
            planning_result_obj = planning_crew.kickoff()
            
            print(f"✅ 规划任务执行完成!")
            print(f"   - 结果类型: {type(planning_result_obj)}")
            print(f"   - Raw结果长度: {len(str(planning_result_obj.raw))} 字符")
            
            # 解析规划结果
            try:
                planning_data = (
                    json_repair.loads(planning_result_obj.raw)
                    if isinstance(planning_result_obj.raw, str)
                    else planning_result_obj.raw
                )
                self.planning_result = PlanningOutput(**planning_data)
                self.research_tasks = self.planning_result.research_tasks
                
                print(f"✅ 规划结果解析成功!")
                print(f"   - 生成任务数: {len(self.research_tasks)}")
                print(f"   - 研究框架: {self.planning_result.research_framework}")
                
                # 显示任务详情
                for i, task in enumerate(self.research_tasks[:3], 1):  # 只显示前3个
                    print(f"   任务{i}: {task.title}")
                    print(f"      查询: {task.query}")
                    print(f"      分配搜索员: {task.assigned_searcher}")
                
                return True
                
            except Exception as parse_e:
                print(f"❌ 规划结果解析失败: {str(parse_e)}")
                print(f"Raw结果: {planning_result_obj.raw[:500]}...")
                return False
            
        except Exception as e:
            print(f"❌ 规划任务执行失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def test_3_search_tasks_creation(self):
        """测试3: 搜索任务创建"""
        print("\n" + "="*60)
        print("🔍 测试3: 搜索任务创建")
        print("="*60)
        
        if not self.research_tasks:
            print("❌ 请先运行 test_2_planning_task()")
            return False
        
        try:
            from deepresearch.components.tasks import (
                create_task_based_search_tasks,
                create_integrated_ranking_task,
            )
            
            # 创建搜索任务
            search_tasks = create_task_based_search_tasks(
                self.agents['multi_searchers'], 
                self.state, 
                self.research_tasks
            )
            
            print(f"✅ 搜索任务创建成功!")
            print(f"   - 搜索任务数: {len(search_tasks)}")
            
            # 检查每个搜索任务
            for i, task in enumerate(search_tasks):
                print(f"   搜索任务{i+1}:")
                print(f"      Agent: {task.agent}")
                print(f"      描述长度: {len(task.description)} 字符")
                print(f"      Output类型: {task.output_json}")
                print(f"      异步执行: {task.async_execution}")
            
            # 创建排序任务
            ranking_task = create_integrated_ranking_task(
                self.agents['source_ranker'], 
                search_tasks
            )
            
            print(f"✅ 排序任务创建成功!")
            print(f"   - Agent: {ranking_task.agent}")
            print(f"   - Context数: {len(ranking_task.context) if ranking_task.context else 0}")
            
            self.search_tasks = search_tasks
            self.ranking_task = ranking_task
            
            return True
            
        except Exception as e:
            print(f"❌ 搜索任务创建失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def test_4_search_execution(self):
        """测试4: 搜索任务执行"""
        print("\n" + "="*60)
        print("🔥 测试4: 搜索任务执行")
        print("="*60)
        
        if not self.search_tasks:
            print("❌ 请先运行 test_3_search_tasks_creation()")
            return False
        
        try:
            # 组合搜索和排序任务
            search_and_rank_tasks = self.search_tasks + [self.ranking_task]
            
            # 创建搜索crew
            search_crew = Crew(
                agents=self.agents['multi_searchers'] + [self.agents['source_ranker']],
                tasks=search_and_rank_tasks,
                manager_llm=self.manager_llm,
                process=Process.hierarchical,
                function_calling_llm=self.function_calling_llm,
                verbose=True,
                memory=False,  # 禁用crew memory避免路径问题
                embedder=EMBEDDER_CONFIG,
            )
            
            print(f"✅ 搜索Crew创建成功!")
            print(f"   - Agent数: {len(search_crew.agents)}")
            print(f"   - 任务数: {len(search_crew.tasks)}")
            print(f"   - 进程模式: {search_crew.process}")
            
            print(f"🚀 开始执行搜索任务...")
            print(f"   - 这可能需要几分钟时间...")
            
            result = search_crew.kickoff()
            
            print(f"✅ 搜索任务执行完成!")
            print(f"   - 结果类型: {type(result)}")
            
            # 处理搜索结果
            if hasattr(result, "tasks_output") and result.tasks_output:
                search_task_outputs = result.tasks_output[:-1]
                ranking_task_output = result.tasks_output[-1]
                
                print(f"   - 搜索任务输出数: {len(search_task_outputs)}")
                print(f"   - 排序任务输出: {type(ranking_task_output)}")
                
                # 处理搜索结果
                total_search_results = 0
                total_insights = 0
                
                for i, task_output in enumerate(search_task_outputs):
                    try:
                        search_data = (
                            json_repair.loads(task_output.raw)
                            if isinstance(task_output.raw, str)
                            else task_output.raw
                        )
                        search_output = MultiSearcherOutput(**search_data)
                        
                        total_search_results += len(search_output.search_results)
                        for search_result in search_output.search_results:
                            self.state.search_results.append(search_result)
                            self.state.key_insights.extend(search_result.insights)
                            total_insights += len(search_result.insights)
                        
                        print(f"   搜索员{i+1}: {len(search_output.search_results)} 个结果")
                        
                    except Exception as e:
                        print(f"   ⚠️ 搜索员{i+1}结果解析失败: {e}")
                
                # 处理排序结果
                try:
                    ranking_data = (
                        json_repair.loads(ranking_task_output.raw)
                        if isinstance(ranking_task_output.raw, str)
                        else ranking_task_output.raw
                    )
                    ranking_output = RankingOutput(**ranking_data)
                    
                    print(f"✅ 排序任务处理成功!")
                    print(f"   - 整合结果数: {len(ranking_output.integrated_results)}")
                    
                    self.search_results = ranking_output
                    
                except Exception as e:
                    print(f"   ⚠️ 排序结果解析失败: {e}")
                
                print(f"\n📊 搜索执行统计:")
                print(f"   - 总搜索结果: {total_search_results}")
                print(f"   - 总洞察数: {total_insights}")
                print(f"   - 状态中结果数: {len(self.state.search_results)}")
                print(f"   - 状态中洞察数: {len(self.state.key_insights)}")
                
                return True
                
            else:
                print(f"❌ 搜索结果为空或格式错误")
                print(f"   - Result类型: {type(result)}")
                print(f"   - Result属性: {dir(result)}")
                return False
            
        except Exception as e:
            print(f"❌ 搜索任务执行失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def test_5_knowledge_synthesis(self):
        """测试5: 知识合成"""
        print("\n" + "="*60)
        print("📚 测试5: 知识合成")
        print("="*60)
        
        if not self.state.search_results:
            print("❌ 请先运行 test_4_search_execution()")
            return False
        
        try:
            from deepresearch.components.tasks import create_knowledge_synthesis_task
            
            # 创建知识合成任务
            synthesis_task = create_knowledge_synthesis_task(
                self.agents['fast_synthesizer'],
                self.state.search_results,
                self.state
            )
            
            print(f"✅ 知识合成任务创建成功!")
            
            # 执行知识合成
            synthesis_crew = Crew(
                agents=[self.agents['fast_synthesizer']],
                tasks=[synthesis_task],
                manager_llm=self.manager_llm,
                process=Process.hierarchical,
                verbose=True,
                memory=False,  # 禁用crew memory避免路径问题
                embedder=EMBEDDER_CONFIG,
            )
            
            print(f"🚀 开始执行知识合成...")
            result = synthesis_crew.kickoff()
            
            # 解析知识合成结果
            try:
                synthesis_data = (
                    json_repair.loads(result.raw)
                    if isinstance(result.raw, str)
                    else result.raw
                )
                knowledge_synthesis = KnowledgeSynthesisOutput(**synthesis_data)
                
                # 添加知识片段到结构化知识库
                fragments_added = 0
                for fragment_data in knowledge_synthesis.knowledge_fragments:
                    try:
                        fragment = KnowledgeFragment(**fragment_data)
                        self.state.structured_knowledge_base.add_fragment(fragment)
                        fragments_added += 1
                    except Exception as e:
                        print(f"   ⚠️ 添加知识片段失败: {e}")
                
                print(f"✅ 知识合成完成!")
                print(f"   - 生成片段数: {len(knowledge_synthesis.knowledge_fragments)}")
                print(f"   - 成功添加: {fragments_added}")
                print(f"   - 合成质量: {knowledge_synthesis.synthesis_quality}")
                print(f"   - 知识库总片段: {self.state.structured_knowledge_base.total_fragments}")
                print(f"   - 知识库总字数: {self.state.structured_knowledge_base.total_words}")
                
                return True
                
            except Exception as parse_e:
                print(f"❌ 知识合成结果解析失败: {str(parse_e)}")
                return False
            
        except Exception as e:
            print(f"❌ 知识合成执行失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def test_6_writing_orchestrator(self):
        """测试6: 智能写作编排器"""
        print("\n" + "="*60)
        print("✍️ 测试6: 智能写作编排器")
        print("="*60)
        
        if self.state.structured_knowledge_base.total_fragments == 0:
            print("❌ 请先运行 test_5_knowledge_synthesis()")
            return False
        
        try:
            # 创建写作编排器
            writing_orchestrator = WritingOrchestrator()
            
            print(f"✅ 写作编排器创建成功!")
            
            # 评估写作准备度
            is_ready = writing_orchestrator.evaluate_writing_readiness(
                self.state.structured_knowledge_base
            )
            
            print(f"📊 写作准备度评估: {'就绪' if is_ready else '未就绪'}")
            
            if is_ready:
                # 规划写作顺序
                writing_plan = writing_orchestrator.plan_writing_sequence(
                    self.state.structured_knowledge_base,
                    self.state.topic
                )
                
                print(f"✅ 写作规划完成!")
                print(f"   - 计划章节数: {len(writing_plan.writing_sequence)}")
                print(f"   - 预估总字数: {writing_plan.estimated_total_words}")
                print(f"   - 质量检查点: {len(writing_plan.quality_checkpoints)}")
                print(f"   - 并行写作组: {len(writing_plan.parallel_sections)}")
                
                # 显示写作计划
                for i, plan in enumerate(writing_plan.writing_sequence[:3], 1):
                    print(f"   章节{i}: {plan.section_title}")
                    print(f"      类型: {plan.section_type}")
                    print(f"      目标字数: {plan.target_word_count}")
                    print(f"      优先级: {plan.priority}")
                
                self.writing_plan = writing_plan
                return True
            else:
                print("⚠️ 写作条件不满足，无法开始写作")
                return False
            
        except Exception as e:
            print(f"❌ 写作编排器测试失败: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        print("🧪 开始运行完整工作流测试...")
        
        tests = [
            ("Agent初始化", self.test_1_agents_initialization),
            ("任务规划", self.test_2_planning_task),
            ("搜索任务创建", self.test_3_search_tasks_creation),
            ("搜索任务执行", self.test_4_search_execution),
            ("知识合成", self.test_5_knowledge_synthesis),
            ("写作编排器", self.test_6_writing_orchestrator),
        ]
        
        results = {}
        
        for test_name, test_func in tests:
            print(f"\n{'='*80}")
            print(f"运行测试: {test_name}")
            print(f"{'='*80}")
            
            try:
                success = test_func()
                results[test_name] = success
                
                if success:
                    print(f"✅ {test_name} 测试通过")
                else:
                    print(f"❌ {test_name} 测试失败")
                    break  # 如果某个测试失败，停止后续测试
                    
            except Exception as e:
                print(f"💥 {test_name} 测试异常: {str(e)}")
                results[test_name] = False
                break
        
        # 输出最终结果
        print(f"\n{'='*80}")
        print("🏁 测试结果总结")
        print(f"{'='*80}")
        
        for test_name, success in results.items():
            status = "✅ 通过" if success else "❌ 失败"
            print(f"   {test_name}: {status}")
        
        passed = sum(results.values())
        total = len(results)
        print(f"\n📊 总体结果: {passed}/{total} 个测试通过")
        
        return results
    
    def save_test_results(self, results: Dict[str, bool]):
        """保存测试结果"""
        test_data = {
            "topic": self.topic,
            "research_id": self.state.research_id,
            "test_time": datetime.now().isoformat(),
            "test_results": results,
            "search_results_count": len(self.state.search_results),
            "insights_count": len(self.state.key_insights),
            "knowledge_fragments": self.state.structured_knowledge_base.total_fragments,
            "knowledge_words": self.state.structured_knowledge_base.total_words,
        }
        
        filename = f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"\n💾 测试结果已保存到: {filename}")
        return filename


def main():
    """主函数 - 演示如何使用测试器"""
    print("🚀 DeepResearch 工作流分段测试工具")
    print("="*60)
    
    # 创建测试器
    tester = WorkflowTester("区块链技术在供应链管理中的应用")
    
    # 运行所有测试
    results = tester.run_all_tests()
    
    # 保存结果
    tester.save_test_results(results)
    
    print("\n🎯 测试完成！")
    print("💡 提示：您可以单独运行任何测试函数来调试特定问题")
    print("例如：tester.test_4_search_execution() 来单独测试搜索执行")


if __name__ == "__main__":
    main() 