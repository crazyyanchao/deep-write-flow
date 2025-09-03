# 🧠 DeepWriteFlow - 智能深度研究系统

一个基于 CrewAI Flow 的端到端深度研究系统，集成了**智能写作编排器**和**渐进式写作**功能，能够自动化完成从问题分解到最终报告生成的全流程。

## 🚀 核心特性

### 🎯 智能写作编排器
- **知识片段化管理**: 自动将搜索结果转化为200-500字的原子化知识片段
- **渐进式写作**: 不等待所有研究完成，有足够片段即可开始写作章节
- **并行章节创作**: 多个章节可以同时进行写作，提高效率
- **质量检查点**: 每个章节独立质量审查，避免token限制导致的质量下降
- **灵活组装**: 最后统一组装，支持章节顺序调整和优化

### 🔍 端到端任务分解
- **苏格拉底问答法**: 使用逻辑分解将复杂问题拆解为10-15个子问题
- **并行搜索**: 5个专业搜索员同时执行不同维度的搜索任务
- **Manager LLM智能调度**: 自动分配任务和协调执行

### 🧠 双重认知系统
- **快思考 (Fast Thinking)**: 基于直觉和模式识别的快速洞察
- **慢思考 (Slow Thinking)**: 基于逻辑和系统性分析的深度思考
- **协作合成**: 快慢思考结果融合，产生更完整的认知视角

### 📊 强制搜索工具集成
- **DeepSearch工具**: 所有Agent强制使用DeepSearch搜索工具
- **多维度搜索**: 支持实时新闻、特定网站、时间范围等多种搜索模式
- **智能信息过滤**: 自动去重、质量评估和可信度排序

### 📐 麦肯锡标准框架
- **金字塔原理**: 结论先行、以上统下、归类分组、逻辑递进
- **MECE原则**: 相互独立且完全穷尽的内容组织
- **专业报告结构**: 符合顶级咨询公司标准的报告格式

## 🏗️ 系统架构

```
🎯 智能写作编排器
├── 知识片段化 (KnowledgeFragment)
├── 结构化知识库 (StructuredKnowledgeBase)  
├── 写作计划器 (WritingOrchestrator)
└── 渐进式组装 (Progressive Assembly)

🔄 Flow 工作流
├── 初始化 (initialize_research)
├── 任务规划与执行 (task_planning_and_execution_phase)
├── 双重思考合成 (dual_thinking_synthesis_phase)
├── 知识积累 (knowledge_accumulation_phase)
├── 渐进式写作 (progressive_writing_phase)
└── 最终组装 (final_assembly_phase)

👥 7个专业Agent
├── QueryPlanner (问题规划)
├── Searcher1-5 (并行搜索)
├── SourceRanker (信息整合)
├── FastSynthesizer (快思考)
├── SlowSynthesizer (慢思考)
├── CriticReviewer (质量审查)
└── ReportWriter (报告写作)
```

## 📦 安装与配置

### 1. 环境要求
- Python 3.11+
- CrewAI 最新版本
- 相关API密钥配置

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 配置API密钥
在 `config.py` 中配置以下API密钥：
```python
# LLM配置
OPENAI_API_KEY = "your_openai_api_key"
OPENAI_BASE_URL = "https://api.openai.com/v1"
OPENAI_MODEL = "gpt-4o"

# 搜索工具配置
ZHIPU_API_KEY = "your_zhipu_api_key"

# Kimi LLM配置 (可选)
MOONSHOT_API_KEY = "your_moonshot_api_key"
```

## 🚀 使用方法

### 快速开始
```python
from deepresearch.workflow import run_deep_research_flow

# 运行完整的深度研究
result = run_deep_research_flow(
    topic="人工智能在金融科技中的应用",
    max_iterations=3
)

print(f"研究完成！报告字数: {result['report']['word_count']}")
```

### 使用智能写作编排器
```python
from deepresearch.example_progressive_writing import demo_progressive_writing

# 演示渐进式写作功能
demo_progressive_writing()
```

### 分段调试
```python
from deepresearch.test_workflow import WorkflowTester

# 创建测试器
tester = WorkflowTester("区块链技术在供应链管理中的应用")

# 逐个测试每个环节
tester.test_1_agents_initialization()    # Agent初始化
tester.test_2_planning_task()            # 任务规划  
tester.test_3_search_tasks_creation()    # 搜索任务创建
tester.test_4_search_execution()         # 搜索执行
tester.test_5_knowledge_synthesis()      # 知识合成
tester.test_6_writing_orchestrator()     # 写作编排器

# 或运行所有测试
results = tester.run_all_tests()
```

## 🛠️ 故障排除

### ❌ 常见问题1: 文件路径过长错误
**错误信息**: `[WinError 206] 文件名或扩展名太长`

**解决方案**: 已修复！v2.0中简化了Agent名称并禁用了crew memory：
- Agent名称从 `专业搜索员-1（Multi-Searcher）` 简化为 `Searcher1`
- 所有crew的memory设置为False避免路径问题

### ❌ 常见问题2: search_crew.kickoff()无结果  
**错误原因**: ResearchTask参数不匹配

**解决方案**: 已修复！ResearchTask构造参数已更正：
```python
# ✅ 修复后
ResearchTask(
    task_id=1,
    title="研究标题",
    goal="研究目标", 
    query="研究问题？",  # 必需参数
    deliverable="交付物",
    assigned_searcher=1,
    priority=9,
)
```

### 🔧 使用调试工具
```bash
# 快速验证问题是否修复
python deepresearch/quick_test.py

# 详细分段测试
python deepresearch/test_workflow.py

# 查看调试指南
cat deepresearch/workflow_debug_guide.md
```

## 📊 性能优势

### 🎯 智能写作编排器优势
- **避免token限制**: 每次只生成800-1200字，不会超过上下文限制
- **质量更高**: 专注于单一章节，深度和质量更好
- **更快反馈**: 用户可以看到渐进的进展，不需要等待全部完成
- **容错性强**: 某个章节失败不影响整体进度
- **可扩展性**: 轻松支持更长的报告（5000+字）

### 📈 传统优势
- **5倍搜索效率**: 并行多搜索员 vs 单一搜索
- **认知互补**: 快慢思考双重验证确保准确性
- **质量保证**: Manager LLM + 金字塔原理 + MECE合规性
- **结构化**: 端到端任务分解确保逻辑完整

## 📁 项目结构

```
deepresearch/
├── components/
│   ├── agents.py              # 7个专业Agent定义
│   └── tasks.py               # 任务定义(支持渐进式写作)
├── utils/
│   ├── models.py              # Pydantic数据模型  
│   ├── writing_orchestrator.py # 智能写作编排器
│   ├── llm_kimi.py           # Kimi LLM集成
│   └── search_agent.py        # DeepSearch搜索工具
├── workflow.py                # 主工作流程
├── test_workflow.py           # 分段测试工具
├── quick_test.py              # 快速验证脚本
├── example_progressive_writing.py # 渐进式写作演示
├── workflow_debug_guide.md    # 调试指南
└── README.md                  # 本文件
```

## 🔬 技术细节

### 知识片段化模型
```python
class KnowledgeFragment(BaseModel):
    fragment_id: str              # 唯一标识
    fragment_type: str            # 类型: definition/analysis/evidence...
    title: str                    # 片段标题
    content: str                  # 内容(200-500字)
    pyramid_level: int            # 金字塔层级(1-3)
    quality_score: float          # 质量评分
    dependencies: List[str]       # 依赖关系
    references: List[str]         # 引用来源
```

### 写作编排器流程
1. **片段评估**: 检查每个章节的片段数量、字数、质量
2. **写作规划**: 确定写作顺序、优先级、并行组
3. **渐进执行**: 按计划逐批次写作章节
4. **质量检查**: 每批次后进行质量检查点
5. **最终组装**: 整合所有章节为完整报告

### Flow路由逻辑
```python
# 智能路由决策
@router(dual_thinking_synthesis_phase)
def decide_search_continue(self, output) -> str:
    quality_score = self._evaluate_quality()
    if quality_score >= 0.6:
        return "knowledge_accumulation"  # 进入写作流程
    else:
        return "continue_search_loop"    # 继续搜索

@router(knowledge_accumulation_phase) 
def decide_writing_path(self, result) -> str:
    if result == "start_progressive_writing":
        return "start_progressive_writing"
    else:
        return "continue_search_loop"
```

## 🎯 使用场景

### 适用场景
- **商业研究报告**: 市场分析、竞争情报、行业研究
- **学术论文**: 文献综述、研究现状、理论分析  
- **技术调研**: 技术选型、架构设计、解决方案
- **投资分析**: 项目评估、风险分析、可行性研究
- **政策研究**: 政策解读、影响分析、建议制定

### 输出质量
- **字数**: 通常5000-8000字的深度报告
- **结构**: 严格遵循金字塔原理和MECE原则
- **质量**: Manager LLM多重验证确保逻辑严密
- **时效**: 30-60分钟完成完整研究流程

## 🆕 更新日志

### v2.0 - 智能写作编排器版本
- ✅ 新增智能写作编排器和渐进式写作
- ✅ 修复文件路径过长问题(简化Agent名称)
- ✅ 修复search_crew.kickoff()无结果问题
- ✅ 新增分段调试工具和快速验证脚本
- ✅ 强制所有Agent使用DeepSearch工具
- ✅ 优化memory设置避免路径问题
- ✅ 完善调试指南和故障排除文档

### v1.0 - 基础版本
- 端到端任务分解框架
- 双重认知系统(快思考+慢思考)
- 麦肯锡金字塔原理和MECE合规性
- 5个并行搜索员协作

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个系统！

### 开发环境设置
```bash
git clone <repository>
cd deepresearch
pip install -r requirements.txt
python test_workflow.py  # 运行测试验证环境
```

```bash
# -q 参数值为用户问题，-s 参数值为结果保存位置
uv run deep-write-flow -q "人形机器人在公共服务领域中的应用前景" -s 'D:\workspace\ai-agent\deep-write-flow\data'
```

### 调试技巧
1. 使用 `test_workflow.py` 进行分段调试
2. 查看 `workflow_debug_guide.md` 获取详细指导
3. 运行 `quick_test.py` 快速验证核心功能
4. 检查 `config.py` 中的API配置

## 📄 许可证

MIT License - 详见 LICENSE 文件

## 📞 支持

如有问题请：
1. 查看 `workflow_debug_guide.md` 调试指南  
2. 运行分段测试工具定位问题
3. 提交Issue附带测试结果

---

**注意**: 这是一个高级研究工具，需要合理配置API密钥和网络环境。建议先使用测试工具验证环境配置，再进行正式使用。
