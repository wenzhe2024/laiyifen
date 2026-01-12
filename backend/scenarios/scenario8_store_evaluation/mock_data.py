"""
场景8: AI门店评价 Mock数据
"""

STORE_EVALUATIONS = [
    {"id": 1, "name": "南京东路旗舰店", "score": 92, "level": "A", "metrics": [95, 90, 88, 85, 94, 96]},
    {"id": 2, "name": "陆家嘴店", "score": 88, "level": "A", "metrics": [90, 85, 92, 80, 88, 90]},
    {"id": 3, "name": "人民广场店", "score": 78, "level": "B", "metrics": [75, 80, 85, 70, 78, 82]},
    {"id": 4, "name": "徐家汇店", "score": 90, "level": "A", "metrics": [92, 88, 90, 88, 91, 89]},
    {"id": 5, "name": "静安寺店", "score": 75, "level": "B", "metrics": [72, 78, 80, 68, 75, 76]},
    {"id": 6, "name": "五角场店", "score": 82, "level": "B", "metrics": [80, 85, 78, 75, 84, 83]},
    {"id": 7, "name": "西湖店", "score": 91, "level": "A", "metrics": [93, 89, 90, 88, 92, 94]},
    {"id": 8, "name": "武林广场店", "score": 79, "level": "B", "metrics": [76, 82, 78, 72, 80, 81]},
    {"id": 9, "name": "观前街店", "score": 89, "level": "A", "metrics": [88, 90, 87, 86, 91, 90]},
    {"id": 10, "name": "金鸡湖店", "score": 80, "level": "B", "metrics": [78, 82, 85, 75, 79, 81]},
    {"id": 11, "name": "七宝老街店", "score": 68, "level": "C", "metrics": [65, 70, 72, 60, 68, 73]},
    {"id": 12, "name": "虹桥天地店", "score": 93, "level": "A", "metrics": [95, 91, 92, 90, 94, 95]}
]

def get_store_detail(store_id: int):
    """获取门店详情"""
    store = next((s for s in STORE_EVALUATIONS if s["id"] == store_id), None)
    
    if not store:
        return None
    
    # 生成经营建议
    score = store["score"]
    if score >= 90:
        suggestion = f"{store['name']}表现优异，各项指标均衡发展。建议：继续保持当前运营水平，可作为标杆门店；建议承接新品首发测试任务；可组织其他门店参观学习；考虑扩大经营面积或增加品类。"
    elif score >= 80:
        suggestion = f"{store['name']}运营良好，仍有提升空间。建议：重点关注评分较低的指标，制定改进计划；加强员工培训，提升服务质量；优化商品结构，提高坪效；增加会员营销活动，提升复购率。"
    elif score >= 70:
        suggestion = f"{store['name']}需要重点关注和改进。建议：立即排查低分指标原因，制定整改方案；加强门店巡检频次；评估人员配置是否合理；分析周边竞争环境，调整经营策略。"
    else:
        suggestion = f"{store['name']}存在较大经营风险，需紧急干预。建议：总部派驻专人进行诊断和帮扶；全面审查运营流程和成本结构；评估是否需要调整选址或重新装修；考虑暂停部分低效品类，聚焦优势产品。"
    
    return {
        **store,
        "suggestion": suggestion,
        "metric_labels": ["巡检记录", "盈利状况", "店铺评分", "租金成本", "运营效率", "位置优势"]
    }

