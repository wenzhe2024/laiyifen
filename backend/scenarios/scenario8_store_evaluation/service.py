"""
场景8：AI门店评价
"""
import logging
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from openpyxl import load_workbook
from services import ai_manager

logger = logging.getLogger(__name__)

class StoreEvaluationService:
    """门店评价服务"""
    
    def __init__(self):
        self.ai_service = ai_manager.get_service('gpt')
        self.prompt_template = self._load_prompt()
        self.stores_data = self._load_stores_data()
        self.beijing_stores_info = self._load_beijing_stores()
    
    def _load_prompt(self) -> str:
        """加载提示词模板"""
        prompts_file = Path(__file__).parent / "prompts.txt"
        try:
            with open(prompts_file, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.warning(f"加载prompts失败: {e}")
            return ""
    
    def _load_beijing_stores(self) -> Dict:
        """加载北京门店基础信息"""
        stores_file = Path(__file__).parent / "beijing_stores.json"
        try:
            with open(stores_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 创建一个以门店名称为key的字典，方便查找
                stores_dict = {}
                for store in data.get('stores', []):
                    name = store.get('name', '')
                    stores_dict[name] = store
                return stores_dict
        except Exception as e:
            logger.error(f"加载北京门店数据失败: {e}")
            return {}
    
    def _load_stores_data(self) -> List[Dict]:
        """从Excel加载门店评分数据"""
        excel_file = Path(__file__).parent / "store_evaluation_data.xlsx"
        stores = []
        
        try:
            wb = load_workbook(excel_file, read_only=True)
            ws = wb.active
            
            # 读取表头
            headers = []
            for cell in ws[1]:
                headers.append(cell.value)
            
            # 读取数据行
            for row in ws.iter_rows(min_row=2, values_only=True):
                store_data = {}
                for idx, value in enumerate(row):
                    if idx < len(headers):
                        store_data[headers[idx]] = value
                stores.append(store_data)
            
            logger.info(f"成功加载 {len(stores)} 个门店的评分数据")
            return stores
            
        except Exception as e:
            logger.error(f"加载门店数据失败: {e}")
            return []
    
    def get_stores_list(self) -> List[Dict]:
        """
        获取门店列表（概览）
        
        Returns:
            门店列表，包含基本信息和评分
        """
        stores_list = []
        
        for idx, store in enumerate(self.stores_data, 1):
            store_name = store.get('门店名称', '')
            store_info = self.beijing_stores_info.get(store_name, {})
            
            stores_list.append({
                "id": idx,
                "name": store_name,
                "location": store.get('门店位置', ''),
                "score": store.get('综合得分', 0),
                "level": store.get('门店等级', 'C'),
                "address": store_info.get('address', store.get('门店位置', '')),
                "business_area": store_info.get('business_area', ''),
                "adname": store_info.get('adname', ''),
                # 简化的指标数据（用于列表展示）
                "metrics_preview": [
                    store.get('巡检记录得分', 0),
                    store.get('盈利状况得分', 0),
                    store.get('店铺评分得分', 0),
                    store.get('租金成本得分', 0),
                    store.get('运营效率得分', 0),
                    store.get('位置优势得分', 0)
                ]
            })
        
        return stores_list
    
    def get_store_detail(self, store_id: int) -> Optional[Dict]:
        """
        获取门店详细信息
        
        Args:
            store_id: 门店ID（1-based索引）
            
        Returns:
            门店详细信息，包含完整的评分数据
        """
        if store_id < 1 or store_id > len(self.stores_data):
            return None
        
        store = self.stores_data[store_id - 1]
        store_name = store.get('门店名称', '')
        store_info = self.beijing_stores_info.get(store_name, {})
        
        # 获取各维度得分
        metrics_scores = {
            "巡检记录": store.get('巡检记录得分', 0),
            "盈利状况": store.get('盈利状况得分', 0),
            "店铺评分": store.get('店铺评分得分', 0),
            "租金成本": store.get('租金成本得分', 0),
            "运营效率": store.get('运营效率得分', 0),
            "位置优势": store.get('位置优势得分', 0)
        }
        
        # 为每个维度生成评分理由
        metric_reasons = self._generate_metric_reasons(store_name, metrics_scores, store_info)
        
        return {
            "id": store_id,
            "name": store_name,
            "location": store.get('门店位置', ''),
            "address": store_info.get('address', store.get('门店位置', '')),
            "business_area": store_info.get('business_area', ''),
            "adname": store_info.get('adname', ''),
            "score": store.get('综合得分', 0),
            "level": store.get('门店等级', 'C'),
            "metrics": [
                metrics_scores["巡检记录"],
                metrics_scores["盈利状况"],
                metrics_scores["店铺评分"],
                metrics_scores["租金成本"],
                metrics_scores["运营效率"],
                metrics_scores["位置优势"]
            ],
            "metric_labels": ["巡检记录", "盈利状况", "店铺评分", "租金成本", "运营效率", "位置优势"],
            "metric_details": metrics_scores,
            "metric_reasons": metric_reasons  # 新增：每个维度的评分理由
        }
    
    def _generate_metric_reasons(self, store_name: str, metrics: Dict, store_info: Dict) -> Dict:
        """
        为每个评分维度生成文字说明理由
        
        Args:
            store_name: 门店名称
            metrics: 各维度得分
            store_info: 门店基础信息
            
        Returns:
            每个维度的评分理由
        """
        reasons = {}
        business_area = store_info.get('business_area', '商圈')
        
        # 1. 巡检记录
        score = metrics["巡检记录"]
        if score >= 90:
            reasons["巡检记录"] = f"门店巡检表现优秀，各项规范执行到位。商品陈列整齐规范，货架管理井然有序，标价牌清晰准确。卫生状况良好，环境整洁。促销物料摆放规范，无过期商品。员工服务态度积极，着装规范统一。"
        elif score >= 75:
            reasons["巡检记录"] = f"门店巡检表现良好，基本符合规范要求。商品陈列基本规范，货架管理有序。卫生状况尚可，整体环境较为整洁。促销物料基本到位，偶有小问题。建议加强员工培训，提升细节管理。"
        elif score >= 60:
            reasons["巡检记录"] = f"门店巡检存在较多问题，需要改进。商品陈列不够规范，货架管理有待提升。卫生状况一般，部分区域需要加强清洁。促销物料不够齐全或摆放位置不当。建议增加巡检频次，强化现场管理。"
        else:
            reasons["巡检记录"] = f"门店巡检问题严重，急需整改。商品陈列混乱，货架管理不善。卫生状况较差，环境有待改善。促销物料缺失或陈旧。存在过期商品隐患。需要立即进行全面整改，加强日常监督。"
        
        # 2. 盈利状况
        score = metrics["盈利状况"]
        if score >= 90:
            reasons["盈利状况"] = f"门店盈利能力强劲，财务表现优异。月均营业额稳定增长，毛利率维持在健康水平。客单价和客流量均表现良好。商品周转率高，库存管理高效。成本控制得当，利润率在同类门店中处于领先地位。"
        elif score >= 75:
            reasons["盈利状况"] = f"门店盈利状况良好，经营稳健。营业额基本达标，毛利率在合理区间。客单价和客流量稳定。商品周转正常，库存管理较为合理。成本控制有效，利润率符合预期。仍有提升空间。"
        elif score >= 60:
            reasons["盈利状况"] = f"门店盈利能力一般，面临一定压力。营业额增长缓慢或有波动，毛利率偏低。客单价或客流量存在短板。库存周转较慢，占用资金较多。成本控制不够理想，利润率低于预期。需要优化商品结构和营销策略。"
        else:
            reasons["盈利状况"] = f"门店盈利状况堪忧，经营困难。营业额持续下滑，毛利率过低。客流量不足，客单价难以提升。库存积压严重，资金周转困难。成本居高不下，处于亏损边缘或已亏损。需要紧急评估经营策略，考虑调整或优化。"
        
        # 3. 店铺评分
        score = metrics["店铺评分"]
        if score >= 90:
            reasons["店铺评分"] = f"顾客满意度高，口碑优秀。线上评分4.5分以上，好评率超过95%。顾客普遍反馈商品新鲜、种类丰富、服务热情。复购率高，会员活跃度好。在{business_area}地区树立了良好的品牌形象。"
        elif score >= 75:
            reasons["店铺评分"] = f"顾客满意度较好，口碑良好。线上评分在4.0-4.5分之间，好评率在85%-95%。顾客对商品品质和服务基本满意。复购率中等，会员活跃度尚可。在{business_area}地区有一定知名度。"
        elif score >= 60:
            reasons["店铺评分"] = f"顾客满意度一般，口碑有待提升。线上评分在3.5-4.0分之间，好评率在70%-85%。部分顾客反馈商品品质不稳定或服务态度需要改进。复购率偏低，会员流失率较高。需要加强服务质量和商品管理。"
        else:
            reasons["店铺评分"] = f"顾客满意度低，口碑较差。线上评分低于3.5分，好评率不足70%。频繁出现顾客投诉，反馈商品质量问题或服务态度恶劣。复购率很低，会员大量流失。严重影响品牌形象，需要立即整改。"
        
        # 4. 租金成本
        score = metrics["租金成本"]
        if score >= 90:
            reasons["租金成本"] = f"租金成本控制优秀，性价比高。租金占营业额比例低于8%，处于健康水平。{business_area}地区租金相对合理，位置优势明显。租约条款有利，续约成本可控。坪效高，单位面积产出优秀。"
        elif score >= 75:
            reasons["租金成本"] = f"租金成本控制良好，处于合理区间。租金占营业额比例在8%-12%之间，基本可控。{business_area}地区租金适中，位置尚可。租约条款正常，续约风险较小。坪效尚可，有提升空间。"
        elif score >= 60:
            reasons["租金成本"] = f"租金成本压力较大，侵蚀利润。租金占营业额比例在12%-18%之间，偏高。{business_area}地区租金上涨较快，或门店位置不够理想导致坪效偏低。需要评估租约续签条件，或考虑提升营业额降低租金占比。"
        else:
            reasons["租金成本"] = f"租金成本过高，严重影响盈利。租金占营业额比例超过18%，不可持续。{business_area}地区租金过高，或门店面积过大、坪效过低。租约条款不利，续约成本高。需要紧急评估是否调整选址或重新谈判租约。"
        
        # 5. 运营效率
        score = metrics["运营效率"]
        if score >= 90:
            reasons["运营效率"] = f"运营效率高，管理规范。员工配置合理，人效优秀。补货及时，商品新鲜度高。收银快捷，顾客等待时间短。库存管理精准，损耗率低。数字化工具使用熟练，流程优化到位。"
        elif score >= 75:
            reasons["运营效率"] = f"运营效率良好，流程顺畅。员工配置基本合理，人效中等。补货较为及时，商品新鲜度尚可。收银效率正常，顾客等待时间可接受。库存管理基本准确，损耗率在正常范围。仍有优化空间。"
        elif score >= 60:
            reasons["运营效率"] = f"运营效率一般，存在短板。员工配置不够合理，人效偏低。补货不够及时，偶有缺货或积压。收银效率有待提升，高峰期排队较长。库存管理不够精准，损耗率偏高。需要优化流程和加强培训。"
        else:
            reasons["运营效率"] = f"运营效率低下，管理混乱。员工配置不合理，人员流动大。补货混乱，经常缺货或过期。收银效率差，顾客抱怨多。库存管理失控，损耗率高。数字化工具使用不足。需要全面整改运营流程。"
        
        # 6. 位置优势
        score = metrics["位置优势"]
        if score >= 90:
            reasons["位置优势"] = f"位置优势显著，客流量充足。地处{business_area}核心商圈，周边人口密度大。交通便利，地铁、公交可达性强。周边配套完善，商业氛围浓厚。目标客群集中，消费能力强。门店可见性好，易于寻找。"
        elif score >= 75:
            reasons["位置优势"] = f"位置优势良好，客流稳定。位于{business_area}较好位置，周边人口密度中等偏上。交通相对便利，有一定可达性。周边配套较为完善，商业氛围尚可。目标客群覆盖合理，消费潜力不错。"
        elif score >= 60:
            reasons["位置优势"] = f"位置一般，客流有限。{business_area}地区位置不够理想，周边人口密度一般。交通便利性一般，可达性有待提升。周边配套不够完善，商业氛围较弱。目标客群覆盖不足，需要加强营销吸引。"
        else:
            reasons["位置优势"] = f"位置劣势明显，客流不足。{business_area}地区位置偏僻，周边人口稀少。交通不便，可达性差。周边配套缺失，商业氛围薄弱。目标客群覆盖率低，自然客流少。门店可见性差，需要评估是否调整选址。"
        
        return reasons
    
    async def evaluate_store(self, store_id: int, use_mock: bool = False) -> Dict:
        """
        生成门店评价和经营建议
        
        Args:
            store_id: 门店ID
            use_mock: 是否使用Mock数据
            
        Returns:
            包含评价建议的完整门店信息
        """
        try:
            store_detail = self.get_store_detail(store_id)
            if not store_detail:
                raise ValueError(f"门店不存在: {store_id}")
            
            # 如果使用Mock数据，直接返回基于规则的建议
            if use_mock:
                suggestion = self._generate_mock_suggestion(store_detail)
            else:
                # 使用AI生成评价
                suggestion = await self._generate_ai_suggestion(store_detail)
            
            store_detail['suggestion'] = suggestion
            return store_detail
            
        except Exception as e:
            logger.error(f"评价门店失败: {str(e)}")
            raise
    
    def _generate_mock_suggestion(self, store_data: Dict) -> str:
        """生成基于规则的Mock建议"""
        score = store_data['score']
        name = store_data['name']
        
        if score >= 85:
            return f"**整体表现优异**\n\n{name}表现卓越，各项指标均衡发展，综合得分{score}分，达到A级标准。\n\n**优势分析：**\n- 各项运营指标表现出色，门店运营规范\n- 盈利能力强，成本控制得当\n- 位置优势明显，客流量充足\n\n**改进建议：**\n1. 继续保持当前运营水平，可作为标杆门店\n2. 建议承接新品首发测试任务，发挥引领作用\n3. 可组织其他门店参观学习，分享成功经验\n4. 考虑扩大经营面积或增加品类，进一步提升业绩\n5. 加强数字化运营，提升客户体验\n\n**风险提示：**\n注意保持优势，防止因自满导致服务质量下降。"
        elif score >= 70:
            return f"**运营良好，仍有提升空间**\n\n{name}整体运营状况良好，综合得分{score}分，达到B级标准，但仍有进步空间。\n\n**优势分析：**\n- 基础运营指标达标，门店运作正常\n- 在某些维度表现突出，具备成长潜力\n\n**问题分析：**\n- 部分指标存在短板，需要针对性改进\n- 与A级门店相比还有差距\n\n**改进建议：**\n1. 重点关注评分较低的指标，制定专项改进计划\n2. 加强员工培训，提升服务质量和专业能力\n3. 优化商品结构，提高坪效和客单价\n4. 增加会员营销活动，提升复购率和顾客粘性\n5. 向标杆门店学习，借鉴成功经验\n\n**风险提示：**\n如不及时改进，可能面临业绩下滑风险。"
        else:
            return f"**需要重点关注和改进**\n\n{name}当前运营状况需要引起重视，综合得分{score}分，为C级门店，存在明显短板。\n\n**问题分析：**\n- 多项运营指标未达标，门店经营面临挑战\n- 可能存在选址、管理或运营方面的问题\n- 需要总部重点关注和支持\n\n**改进建议：**\n1. 立即排查低分指标原因，制定详细整改方案\n2. 加强门店巡检频次，总部派专人进行诊断和帮扶\n3. 评估人员配置是否合理，必要时调整管理团队\n4. 分析周边竞争环境，调整经营策略和商品组合\n5. 全面审查运营流程和成本结构，寻找优化空间\n\n**风险提示：**\n门店存在较大经营风险，需紧急干预。如短期内无明显改善，建议评估是否需要调整选址、重新装修或考虑关店止损。"
    
    async def _generate_ai_suggestion(self, store_data: Dict) -> str:
        """使用AI生成评价建议"""
        # 构建prompt
        prompt = self.prompt_template
        prompt = prompt.replace('{store_name}', store_data['name'])
        prompt = prompt.replace('{inspection_score}', str(store_data['metrics'][0]))
        prompt = prompt.replace('{profit_score}', str(store_data['metrics'][1]))
        prompt = prompt.replace('{rating_score}', str(store_data['metrics'][2]))
        prompt = prompt.replace('{rent_score}', str(store_data['metrics'][3]))
        prompt = prompt.replace('{operation_score}', str(store_data['metrics'][4]))
        prompt = prompt.replace('{location_score}', str(store_data['metrics'][5]))
        prompt = prompt.replace('{total_score}', str(store_data['score']))
        prompt = prompt.replace('{level}', store_data['level'])
        
        # 生成评价
        suggestion = await self.ai_service.generate_text(prompt, temperature=0.7, max_tokens=800)
        return suggestion
    
    def get_statistics(self) -> Dict:
        """
        获取门店评价统计信息
        
        Returns:
            统计数据
        """
        total = len(self.stores_data)
        a_level = sum(1 for s in self.stores_data if s.get('门店等级') == 'A')
        b_level = sum(1 for s in self.stores_data if s.get('门店等级') == 'B')
        c_level = sum(1 for s in self.stores_data if s.get('门店等级') == 'C')
        avg_score = sum(s.get('综合得分', 0) for s in self.stores_data) / total if total > 0 else 0
        
        return {
            "total_stores": total,
            "a_level_count": a_level,
            "b_level_count": b_level,
            "c_level_count": c_level,
            "a_level_percent": round(a_level / total * 100, 1) if total > 0 else 0,
            "b_level_percent": round(b_level / total * 100, 1) if total > 0 else 0,
            "c_level_percent": round(c_level / total * 100, 1) if total > 0 else 0,
            "average_score": round(avg_score, 1)
        }

