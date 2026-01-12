"""
Deep Research Agent - 深度研究代理
使用Tavily API进行全网搜索和信息收集
"""
import logging
import json
from typing import List, Dict, Any, Optional
import requests
from openai import OpenAI
import yaml
from pathlib import Path

logger = logging.getLogger(__name__)

def get_config():
    """读取配置文件"""
    config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


class TavilySearchClient:
    """Tavily搜索客户端"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.tavily.com/search"
        logger.info("TavilySearchClient初始化完成")
    
    def search(self, query: str, max_results: int = 5, search_depth: str = "advanced") -> Dict[str, Any]:
        """
        执行搜索
        
        Args:
            query: 搜索查询
            max_results: 最大结果数量
            search_depth: 搜索深度 (basic/advanced)
            
        Returns:
            搜索结果
        """
        try:
            headers = {
                "Content-Type": "application/json"
            }
            
            payload = {
                "api_key": self.api_key,
                "query": query,
                "max_results": max_results,
                "search_depth": search_depth,
                "include_answer": True,
                "include_raw_content": False
            }
            
            logger.info(f"执行Tavily搜索: {query}")
            response = requests.post(self.base_url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"搜索成功，返回 {len(result.get('results', []))} 条结果")
            
            return result
            
        except Exception as e:
            logger.error(f"Tavily搜索失败: {e}")
            return {
                "results": [],
                "answer": "",
                "error": str(e)
            }


class DeepResearchAgent:
    """深度研究代理"""
    
    def __init__(self, tavily_api_key: str):
        # 初始化Tavily客户端
        self.tavily_client = TavilySearchClient(tavily_api_key)
        
        # 初始化OpenAI客户端
        config = get_config()
        gpt_config = config.get('ai_services', {}).get('gpt', {})
        api_key = gpt_config.get('api_key')
        
        if not api_key:
            raise ValueError("配置文件中未找到GPT API key")
        
        self.openai_client = OpenAI(api_key=api_key)
        self.model = "gpt-4o"
        
        # 研究配置
        self.max_iterations = 3  # 最大迭代次数
        self.min_sources = 5     # 最小信息源数量
        
        logger.info(f"DeepResearchAgent初始化完成，使用模型: {self.model}")
    
    async def research(self, question: str) -> Dict[str, Any]:
        """
        执行深度研究
        
        Args:
            question: 用户问题
            
        Returns:
            研究报告
        """
        logger.info(f"开始深度研究: {question}")
        
        # 记录研究过程
        research_log = []
        all_sources = []
        iteration = 0
        
        try:
            # 步骤1: 制定研究计划
            logger.info("步骤1: 制定研究计划")
            research_plan = self._create_research_plan(question)
            research_log.append({
                "step": "planning",
                "content": research_plan
            })
            
            # 步骤2: 迭代搜索和分析
            search_queries = research_plan.get("search_queries", [question])
            sufficient_info = False
            
            while iteration < self.max_iterations and not sufficient_info:
                iteration += 1
                logger.info(f"步骤2.{iteration}: 执行搜索和收集信息")
                
                # 执行搜索
                iteration_sources = []
                for query in search_queries:
                    search_result = self.tavily_client.search(query, max_results=5)
                    
                    if search_result.get("results"):
                        iteration_sources.extend(search_result["results"])
                        all_sources.extend(search_result["results"])
                
                research_log.append({
                    "step": f"search_iteration_{iteration}",
                    "queries": search_queries,
                    "sources_found": len(iteration_sources)
                })
                
                # 分析收集的信息是否充分
                if len(all_sources) >= self.min_sources:
                    analysis = self._analyze_information_sufficiency(
                        question, 
                        all_sources, 
                        iteration
                    )
                    
                    sufficient_info = analysis["is_sufficient"]
                    
                    research_log.append({
                        "step": f"analysis_iteration_{iteration}",
                        "is_sufficient": sufficient_info,
                        "reason": analysis.get("reason", "")
                    })
                    
                    # 如果信息不足，生成新的搜索查询
                    if not sufficient_info and iteration < self.max_iterations:
                        search_queries = analysis.get("additional_queries", [])
                        logger.info(f"信息不足，生成新的搜索查询: {search_queries}")
                else:
                    logger.info(f"信息源数量不足 ({len(all_sources)}/{self.min_sources})，继续搜索")
            
            # 步骤3: 生成最终报告
            logger.info("步骤3: 生成最终研究报告")
            final_report = self._generate_final_report(question, all_sources, research_log)
            
            return {
                "status": "success",
                "question": question,
                "report": final_report,
                "sources_count": len(all_sources),
                "iterations": iteration,
                "research_log": research_log,
                "sources": self._format_sources(all_sources)
            }
            
        except Exception as e:
            logger.error(f"深度研究失败: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "status": "error",
                "question": question,
                "error": str(e),
                "research_log": research_log
            }
    
    def _create_research_plan(self, question: str) -> Dict[str, Any]:
        """制定研究计划"""
        try:
            prompt = f"""作为一个专业的研究助手，请为以下问题制定一个研究计划。

问题: {question}

请生成3-5个具体的搜索查询，这些查询应该：
1. 覆盖问题的不同方面
2. 使用不同的关键词和角度
3. 有助于获得全面的信息

以JSON格式返回，包含以下字段：
{{
  "main_topics": ["主题1", "主题2", ...],
  "search_queries": ["查询1", "查询2", ...],
  "key_aspects": ["关键方面1", "关键方面2", ...]
}}

只返回JSON，不要其他说明。"""
            
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的研究规划助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # 提取JSON
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            plan = json.loads(result_text)
            logger.info(f"研究计划生成成功: {len(plan.get('search_queries', []))} 个查询")
            
            return plan
            
        except Exception as e:
            logger.error(f"生成研究计划失败: {e}")
            # 返回默认计划
            return {
                "main_topics": [question],
                "search_queries": [question],
                "key_aspects": []
            }
    
    def _analyze_information_sufficiency(
        self, 
        question: str, 
        sources: List[Dict], 
        iteration: int
    ) -> Dict[str, Any]:
        """分析信息是否充分"""
        try:
            # 提取信息摘要
            sources_summary = []
            for i, source in enumerate(sources[:10], 1):  # 只取前10个
                sources_summary.append(
                    f"{i}. {source.get('title', 'N/A')}: {source.get('content', '')[:200]}"
                )
            
            sources_text = "\n".join(sources_summary)
            
            prompt = f"""作为研究分析师，请评估当前收集的信息是否足够回答问题。

问题: {question}

当前信息源数量: {len(sources)}
当前迭代次数: {iteration}/{self.max_iterations}

信息摘要:
{sources_text}

请分析：
1. 当前信息是否足够充分和全面？
2. 是否还有重要的方面没有覆盖？
3. 如果信息不足，需要搜索什么？

以JSON格式返回：
{{
  "is_sufficient": true/false,
  "reason": "分析原因",
  "coverage_score": 0-100,
  "additional_queries": ["如果需要，列出新的搜索查询"]
}}

只返回JSON，不要其他说明。"""
            
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的信息分析师。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # 提取JSON
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            analysis = json.loads(result_text)
            
            return analysis
            
        except Exception as e:
            logger.error(f"信息充分性分析失败: {e}")
            # 如果达到最大迭代次数，认为信息充分
            return {
                "is_sufficient": iteration >= self.max_iterations,
                "reason": "分析失败或达到最大迭代次数",
                "coverage_score": 70,
                "additional_queries": []
            }
    
    def _generate_final_report(
        self, 
        question: str, 
        sources: List[Dict],
        research_log: List[Dict]
    ) -> str:
        """生成最终研究报告"""
        try:
            # 整理所有信息源
            sources_text = []
            for i, source in enumerate(sources, 1):
                title = source.get('title', 'N/A')
                url = source.get('url', 'N/A')
                content = source.get('content', '')[:500]  # 限制长度
                
                sources_text.append(f"[{i}] {title}\nURL: {url}\n摘要: {content}\n")
            
            all_sources = "\n".join(sources_text[:15])  # 最多使用15个信息源
            
            prompt = f"""作为专业的研究报告撰写者，请基于收集的信息生成一份完整的研究报告。

研究问题: {question}

收集的信息源数量: {len(sources)}
研究迭代次数: {len([log for log in research_log if 'search_iteration' in log.get('step', '')])}

主要信息源:
{all_sources}

请生成一份专业的研究报告，包含：
1. **执行摘要** - 简要概述主要发现
2. **详细分析** - 深入分析各个方面
3. **关键发现** - 列出重要的发现点
4. **结论和建议** - 总结并提供建议
5. **参考信息源** - 列出主要参考来源

报告应该：
- 结构清晰，逻辑严谨
- 基于事实和数据
- 客观中立
- 易于理解
- 使用Markdown格式

请生成完整的研究报告："""
            
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的研究报告撰写专家。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=3000
            )
            
            report = response.choices[0].message.content.strip()
            logger.info("最终研究报告生成成功")
            
            return report
            
        except Exception as e:
            logger.error(f"生成最终报告失败: {e}")
            return f"# 研究报告生成失败\n\n错误: {str(e)}\n\n但我们收集了 {len(sources)} 个信息源供您参考。"
    
    def _format_sources(self, sources: List[Dict]) -> List[Dict]:
        """格式化信息源"""
        formatted = []
        for source in sources:
            formatted.append({
                "title": source.get("title", "N/A"),
                "url": source.get("url", "N/A"),
                "content": source.get("content", "")[:300],  # 截取前300字符
                "score": source.get("score", 0)
            })
        return formatted

