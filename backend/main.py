"""
FastAPI主应用
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional
import logging
import os
from pathlib import Path
import asyncio

# 导入场景服务
from scenarios.scenario1_new_product_proposal.service import NewProductProposalService, file_storage
from scenarios.scenario1_new_product_proposal.mock_data import MOCK_REPORT
from scenarios.scenario2_selling_points.service import SellingPointsGenerator, file_storage_scenario2
from scenarios.scenario2_selling_points.mock_data import MOCK_SELLING_POINTS
from scenarios.scenario3_product_spec.service import ProductSpecService
from scenarios.scenario3_product_spec.mock_data import MOCK_PRODUCT_SPEC
from scenarios.scenario4_image_generation.service import ImageGenerationService, file_storage_scenario4
from scenarios.scenario4_image_generation.mock_data import MOCK_IMAGE_GENERATION
from scenarios.scenario5_image_audit.service import ImageAuditService
from scenarios.scenario5_image_audit.mock_data import MOCK_IMAGE_AUDIT
from scenarios.scenario6_store_tour.service import StoreTourService
from scenarios.scenario7_store_photo_audit.service import StorePhotoAuditService
from scenarios.scenario7_store_photo_audit.mock_data import MOCK_STORE_PHOTO_AUDIT
from scenarios.scenario8_store_evaluation.service import StoreEvaluationService

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="来伊份智能招标系统API",
    description="提供8个应用场景的AI能力",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载scenario4的tmp目录为静态文件服务
from pathlib import Path
scenario4_tmp_dir = Path(__file__).parent / "scenarios" / "scenario4_image_generation" / "tmp"
scenario4_tmp_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static/scenario4/tmp", StaticFiles(directory=str(scenario4_tmp_dir)), name="scenario4_tmp")

# 创建上传目录
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# ============= 数据模型 =============

class BaseResponse(BaseModel):
    """基础响应模型"""
    success: bool
    message: str
    data: Optional[dict] = None

class TaskStatusResponse(BaseModel):
    """任务状态响应"""
    task_id: str
    status: str  # pending, processing, completed, failed
    progress: int  # 0-100
    result: Optional[dict] = None

# 任务存储（实际应该用Redis）
tasks_storage = {}

# ============= 工具函数 =============

async def save_upload_file(upload_file: UploadFile) -> str:
    """保存上传文件"""
    file_path = UPLOAD_DIR / upload_file.filename
    with open(file_path, "wb") as f:
        content = await upload_file.read()
        f.write(content)
    return str(file_path)

async def read_file_content(file_path: str) -> str:
    """读取文件内容（简化版）"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except:
        # 如果是二进制文件，返回文件名
        return f"文件: {Path(file_path).name}"

# ============= 健康检查 =============

@app.get("/")
async def root():
    """根路径"""
    return {"message": "来伊份智能招标系统API", "version": "1.0.0", "status": "running"}

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}

# ============= 场景1: 新品提案报告 =============

@app.post("/api/scenario1/generate-report")
async def generate_new_product_report(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    use_mock: bool = False
):
    """
    生成新品提案报告（异步）
    
    - files: 上传的供应商资料文件
    - use_mock: 是否使用Mock数据（Demo模式）
    """
    try:
        import uuid
        task_id = str(uuid.uuid4())
        
        # 初始化任务状态
        tasks_storage[task_id] = {
            "status": "pending",
            "progress": 0,
            "result": None
        }
        
        if use_mock:
            # 使用Mock数据快速返回
            tasks_storage[task_id] = {
                "status": "completed",
                "progress": 100,
                "result": MOCK_REPORT
            }
        else:
            # 后台异步处理
            background_tasks.add_task(
                process_new_product_report,
                task_id,
                files
            )
        
        return BaseResponse(
            success=True,
            message="任务已创建",
            data={"task_id": task_id}
        )
        
    except Exception as e:
        logger.error(f"创建报告生成任务失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

async def process_new_product_report(task_id: str, files: List[UploadFile]):
    """处理新品提案报告生成（后台任务）"""
    try:
        tasks_storage[task_id]["status"] = "processing"
        tasks_storage[task_id]["progress"] = 10
        
        # 保存文件
        file_paths = []
        for file in files:
            path = await save_upload_file(file)
            file_paths.append(path)
        
        tasks_storage[task_id]["progress"] = 30
        
        # 调用AI服务生成报告（使用文件路径，不是文件内容）
        service = NewProductProposalService()
        result = await service.generate_report(
            file_paths=file_paths,
            use_deep_research=True  # 启用Deep Research
        )
        
        tasks_storage[task_id]["progress"] = 100
        tasks_storage[task_id]["status"] = "completed"
        tasks_storage[task_id]["result"] = result
        
    except Exception as e:
        logger.error(f"处理新品提案报告失败: {str(e)}")
        logger.error(f"错误详情: ", exc_info=True)  # 记录完整的错误栈
        tasks_storage[task_id]["status"] = "failed"
        tasks_storage[task_id]["error"] = str(e)

@app.get("/api/scenario1/task-status/{task_id}")
async def get_task_status(task_id: str):
    """查询任务状态"""
    if task_id not in tasks_storage:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    task = tasks_storage[task_id]
    response_data = {
        "task_id": task_id,
        "status": task["status"],
        "progress": task["progress"],
        "result": task.get("result")
    }
    
    # 如果任务失败，包含错误信息
    if task["status"] == "failed" and "error" in task:
        response_data["error"] = task["error"]
    
    return response_data


# ============= 场景1 V2: 新品提案报告（基于内存存储）=============

@app.post("/api/scenario1/v2/upload")
async def upload_files_v2(files: List[UploadFile] = File(...)):
    """
    上传文件到tmp文件夹
    
    返回文件ID列表，前端需要保存这些ID
    """
    try:
        service = NewProductProposalService()
        file_ids = []
        
        for file in files:
            # 读取文件内容
            content = await file.read()
            
            # 保存到tmp文件夹
            file_id = await service.save_uploaded_file(content, file.filename)
            file_ids.append({
                "file_id": file_id,
                "filename": file.filename,
                "size": len(content)
            })
        
        return BaseResponse(
            success=True,
            message=f"成功上传 {len(files)} 个文件",
            data={"files": file_ids}
        )
        
    except Exception as e:
        logger.error(f"文件上传失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


class AnalyzeRequestV2(BaseModel):
    file_ids: List[str]
    use_mock: bool = False


@app.post("/api/scenario1/v2/analyze")
async def analyze_products_v2(request: AnalyzeRequestV2):
    """
    从tmp文件夹读取文件并分析产品，生成报告
    
    - file_ids: 文件ID列表（从上传接口获取）
    - use_mock: 是否使用Mock数据
    """
    try:
        if request.use_mock:
            # 使用Mock数据
            return BaseResponse(
                success=True,
                message="分析完成（Mock数据）",
                data=MOCK_REPORT
            )
        
        # 使用真实的分析服务
        service = NewProductProposalService()
        result = await service.analyze_from_file_ids(request.file_ids)
        
        return BaseResponse(
            success=True,
            message="分析完成",
            data=result
        )
        
    except Exception as e:
        logger.error(f"分析失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/scenario1/v2/file/{file_id}")
async def delete_file_v2(file_id: str):
    """删除tmp文件夹中的文件"""
    try:
        success = file_storage.delete_file(file_id)
        if success:
            return BaseResponse(
                success=True,
                message="文件已删除"
            )
        else:
            raise HTTPException(status_code=404, detail="文件不存在")
    except Exception as e:
        logger.error(f"删除文件失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= 场景1 Deep Research: 深度研究代理 =============

class DeepResearchRequest(BaseModel):
    question: str


@app.post("/api/scenario1/deep-research")
async def deep_research_scenario1(request: DeepResearchRequest):
    """
    深度研究代理接口（Scenario1）
    
    基于用户问题进行全网深度研究：
    1. 制定研究计划
    2. 使用Tavily API搜索全网数据
    3. 迭代收集和分析信息
    4. 生成完整研究报告
    
    Args:
        question: 用户提出的研究问题
        
    Returns:
        完整的研究报告及相关信息
    """
    try:
        from scenarios.scenario1_new_product_proposal.deep_research_agent import DeepResearchAgent
        
        # Tavily API Key
        tavily_api_key = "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"
        
        logger.info(f"收到深度研究请求: {request.question}")
        
        # 创建深度研究代理
        agent = DeepResearchAgent(tavily_api_key)
        
        # 执行研究
        result = await agent.research(request.question)
        
        if result["status"] == "success":
            logger.info(f"深度研究完成: {result['sources_count']} 个信息源，{result['iterations']} 次迭代")
            
            return BaseResponse(
                success=True,
                message=f"研究完成，共收集 {result['sources_count']} 个信息源",
                data=result
            )
        else:
            logger.error(f"深度研究失败: {result.get('error')}")
            raise HTTPException(status_code=500, detail=result.get("error", "研究失败"))
        
    except Exception as e:
        logger.error(f"深度研究失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# ============= 场景2: 商品卖点生成 =============

@app.post("/api/scenario2/generate-selling-points")
async def generate_selling_points(
    files: List[UploadFile] = File(...),
    use_mock: bool = False
):
    """
    生成商品卖点（旧版接口，建议使用V2接口）
    
    - files: 上传的商品资料文件
    - use_mock: 是否使用Mock数据
    """
    try:
        # 旧接口暂时只返回mock数据
        return BaseResponse(
            success=True,
            message="卖点生成成功（请使用V2接口获取实际分析）",
            data=MOCK_SELLING_POINTS
        )
        
    except Exception as e:
        logger.error(f"生成卖点失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= 场景2 V2: 商品卖点生成（文件系统存储） =============

@app.post("/api/scenario2/v2/upload")
async def upload_files_scenario2(files: List[UploadFile] = File(...)):
    """
    上传文件到scenario2的tmp文件夹
    
    返回文件ID列表，前端需要保存这些ID
    """
    try:
        file_ids = []
        
        for file in files:
            # 读取文件内容
            content = await file.read()
            
            # 保存到tmp文件夹
            file_id = await file_storage_scenario2.save_file(content, file.filename)
            file_ids.append({
                "file_id": file_id,
                "filename": file.filename,
                "size": len(content)
            })
        
        return BaseResponse(
            success=True,
            message=f"成功上传 {len(files)} 个文件",
            data={
                "files": file_ids
            }
        )
    except Exception as e:
        logger.error(f"上传文件失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


class Scenario2AnalyzeRequest(BaseModel):
    file_ids: List[str]
    use_mock: bool = False


@app.post("/api/scenario2/v2/analyze")
async def analyze_selling_points(request: Scenario2AnalyzeRequest):
    """
    从tmp文件夹读取文件并生成商品卖点
    
    - file_ids: 文件ID列表（从上传接口获取）
    - use_mock: 是否使用Mock数据
    """
    try:
        if request.use_mock:
            # 使用Mock数据
            return BaseResponse(
                success=True,
                message="卖点生成成功（Mock数据）",
                data=MOCK_SELLING_POINTS
            )
        
        # 调用服务生成卖点
        service = SellingPointsGenerator()
        result = await service.generate_selling_points(request.file_ids)
        
        logger.info(f"商品卖点生成成功")
        
        return BaseResponse(
            success=True,
            message="商品卖点生成成功",
            data=result
        )
        
    except Exception as e:
        logger.error(f"生成卖点失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= 场景3: 商品规格书编写 =============

@app.post("/api/scenario3/generate-spec")
async def generate_product_spec(
    files: List[UploadFile] = File(...),
    use_mock: bool = False
):
    """生成商品规格书（旧版接口，建议使用V2接口）"""
    try:
        if use_mock:
            return BaseResponse(success=True, message="规格书生成成功", data=MOCK_PRODUCT_SPEC)
        
        # 保存和读取文件
        files_content = []
        for file in files:
            path = await save_upload_file(file)
            content = await read_file_content(path)
            files_content.append(content)
        
        # 调用服务
        service = ProductSpecService()
        result = await service.generate_spec(files_content)
        
        return BaseResponse(success=True, message="规格书生成成功", data=result)
        
    except Exception as e:
        logger.error(f"生成规格书失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= 场景3 V2: 商品规格书编写（基于文件系统）=============

@app.post("/api/scenario3/v2/upload")
async def upload_files_scenario3(files: List[UploadFile] = File(...)):
    """
    上传文件到scenario3的tmp文件夹
    
    返回文件ID列表，前端需要保存这些ID
    """
    try:
        from scenarios.scenario3_product_spec.service import file_storage_scenario3
        
        file_ids = []
        
        for file in files:
            # 读取文件内容
            content = await file.read()
            
            # 保存到tmp文件夹
            file_id = await file_storage_scenario3.save_file(content, file.filename)
            file_ids.append({
                "file_id": file_id,
                "filename": file.filename,
                "size": len(content)
            })
        
        return BaseResponse(
            success=True,
            message=f"成功上传 {len(files)} 个文件",
            data={
                "files": file_ids
            }
        )
    except Exception as e:
        logger.error(f"上传文件失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


class Scenario3GenerateRequest(BaseModel):
    file_ids: List[str]


@app.post("/api/scenario3/v2/generate")
async def generate_product_excel(request: Scenario3GenerateRequest):
    """
    从tmp文件夹读取文件并生成产品信息登记表Excel
    
    - file_ids: 文件ID列表（从上传接口获取）
    """
    try:
        # 调用服务生成Excel
        service = ProductSpecService()
        result = await service.generate_excel(request.file_ids)
        
        logger.info(f"产品信息登记表生成成功: {result['file_id']}")
        
        return BaseResponse(
            success=True,
            message="产品信息登记表生成成功",
            data=result
        )
        
    except Exception as e:
        logger.error(f"生成Excel失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/scenario3/v2/download/{file_id}")
async def download_excel(file_id: str):
    """
    下载生成的Excel文件
    
    - file_id: Excel文件ID
    """
    try:
        service = ProductSpecService()
        file_path = service.get_excel_path(file_id)
        
        return FileResponse(
            path=file_path,
            filename="新品引进产品信息登记表_已填充.xls",
            media_type="application/vnd.ms-excel"
        )
        
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="文件不存在")
    except Exception as e:
        logger.error(f"下载文件失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= 场景4: 商品图片制作 =============

@app.post("/api/scenario4/upload")
async def upload_scenario4_image(file: UploadFile = File(...)):
    """
    上传单个图片到scenario4的tmp目录
    
    - file: 上传的图片文件（单个）
    """
    try:
        from scenarios.scenario4_image_generation.service import file_storage_scenario4
        
        logger.info(f"收到文件上传: {file.filename}")
        
        # 读取文件内容
        content = await file.read()
        
        # 保存文件
        file_id = await file_storage_scenario4.save_file(content, file.filename)
        
        return BaseResponse(
            success=True,
            message="文件上传成功",
            data={
                "files": [{
                    "file_id": file_id,
                    "filename": file.filename,
                    "size": len(content)
                }]
            }
        )
    except Exception as e:
        logger.error(f"上传失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


class Scenario4GenerateRequest(BaseModel):
    """图片生成请求"""
    product_image_id: str
    package_image_id: str
    product_features: str
    scenes: List[str]
    audiences: List[str]


@app.post("/api/scenario4/generate")
async def generate_scenario4_images(request: Scenario4GenerateRequest):
    """
    生成6张商品图片
    
    - product_image_id: 产品白底图ID
    - package_image_id: 包装白底图ID
    - product_features: 产品特性描述
    - scenes: 场景类别列表
    - audiences: 人群分类列表
    """
    try:
        logger.info(f"开始生成图片，产品特性: {request.product_features[:50]}...")
        
        # 创建服务实例
        service = ImageGenerationService()
        
        # 生成图片
        result = await service.generate_images(
            product_image_id=request.product_image_id,
            package_image_id=request.package_image_id,
            product_features=request.product_features,
            scenes=request.scenes,
            audiences=request.audiences
        )
        
        logger.info("图片生成完成")
        
        return BaseResponse(
            success=True,
            message="图片生成成功",
            data=result
        )
        
    except Exception as e:
        logger.error(f"生成图片失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= 场景5: 商品图片审核 =============

@app.post("/api/scenario5/audit-images")
async def audit_product_images(
    files: List[UploadFile] = File(...),
    use_mock: bool = False
):
    """审核商品图片"""
    try:
        if use_mock:
            import random
            results = []
            for file in files:
                is_pass = random.choice([True, True, False])
                result = {
                    "filename": file.filename,
                    "status": "pass" if is_pass else "fail",
                    "issues": [] if is_pass else [
                        "图片分辨率不足800x800",
                        "主体占比未达到70%标准",
                        "缺少品牌标识"
                    ]
                }
                results.append(result)
            
            return BaseResponse(
                success=True,
                message="图片审核完成",
                data={"results": results}
            )
        
        # 调用真实服务
        service = ImageAuditService()
        result = await service.audit_images(files)
        
        return BaseResponse(
            success=True,
            message="图片审核完成",
            data=result
        )
        
    except Exception as e:
        logger.error(f"图片审核失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= 场景6: AI巡店计划 =============

from scenarios.scenario6_store_tour.service import store_tour_service

@app.get("/api/scenario6/stores")
async def get_all_stores():
    """获取所有门店列表"""
    try:
        stores = store_tour_service.get_all_stores()
        return BaseResponse(
            success=True,
            message=f"获取到 {len(stores)} 家门店",
            data={"stores": stores}
        )
    except Exception as e:
        logger.error(f"获取门店列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


class FilterStoresRequest(BaseModel):
    """门店筛选请求"""
    revenue_range: Optional[str] = None  # "<500", "500-1000", "1000-2000", ">2000"
    store_level: Optional[str] = None  # A/B/C/D
    decoration_style: Optional[str] = None  # 现代简约/传统中式/温馨家居/时尚潮流


@app.post("/api/scenario6/filter-stores")
async def filter_stores(request: FilterStoresRequest):
    """根据条件筛选门店"""
    try:
        stores = store_tour_service.filter_stores(
            revenue_range=request.revenue_range,
            store_level=request.store_level,
            decoration_style=request.decoration_style
        )
        return BaseResponse(
            success=True,
            message=f"筛选到 {len(stores)} 家门店",
            data={"stores": stores}
        )
    except Exception as e:
        logger.error(f"筛选门店失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


class SimpleTourPlanRequest(BaseModel):
    """简化的巡店计划请求"""
    store_ids: List[int]  # 选中的门店ID列表
    start_store_id: int  # 出发门店ID
    start_time: str  # 出发时间（如"09:00"）
    total_duration: int  # 巡检总时长（分钟）
    duration_per_store: int  # 每店停留时长（分钟）


@app.post("/api/scenario6/generate-simple-plan")
async def generate_simple_tour_plan(request: SimpleTourPlanRequest):
    """根据选中的门店生成简化的巡店规划"""
    try:
        # 获取指定的门店信息
        all_stores = store_tour_service.get_all_stores()
        selected_stores = [s for s in all_stores if s['id'] in request.store_ids]
        
        if not selected_stores:
            raise HTTPException(status_code=400, detail="未找到选中的门店")
        
        # 查找出发门店
        start_store = next((s for s in all_stores if s['id'] == request.start_store_id), None)
        if not start_store:
            raise HTTPException(status_code=400, detail="未找到出发门店")
        
        # 生成巡店计划
        plan_text = store_tour_service.generate_simple_tour_plan(
            stores=selected_stores,
            start_store=start_store,
            start_time=request.start_time,
            total_duration=request.total_duration,
            duration_per_store=request.duration_per_store
        )
        
        # 获取路径规划详情用于地图展示
        route = store_tour_service.plan_tour_route(
            start_store=start_store,
            candidate_stores=selected_stores,
            total_duration=request.total_duration,
            duration_per_store=request.duration_per_store
        )
        
        # 构建地图路径点
        map_points = []
        
        # 添加出发点
        if start_store.get('location'):
            lng, lat = start_store['location'].split(',')
            map_points.append({
                "type": "start",
                "name": start_store['name'],
                "address": start_store['address'],
                "lng": float(lng),
                "lat": float(lat),
                "order": 0
            })
        
        # 添加经过的门店
        for i, leg in enumerate(route, 1):
            store = leg['store']
            if store.get('location'):
                lng, lat = store['location'].split(',')
                map_points.append({
                    "type": "waypoint" if i < len(route) else "end",
                    "name": store['name'],
                    "address": store['address'],
                    "lng": float(lng),
                    "lat": float(lat),
                    "order": i,
                    "stay_time": leg['stay_time'] // 60  # 分钟
                })
        
        return BaseResponse(
            success=True,
            message="巡店规划生成成功",
            data={
                "plan": plan_text,
                "stores": selected_stores,
                "start_store": start_store,
                "map_points": map_points,
                "route_count": len(route)
            }
        )
        
    except Exception as e:
        logger.error(f"生成巡店规划失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= 场景7: AI返图审核 =============

@app.post("/api/scenario7/audit-store-photos")
async def audit_store_photos(
    files: List[UploadFile] = File(...),
    use_mock: bool = False
):
    """审核门店照片"""
    try:
        if use_mock:
            import random
            results = []
            audit_types = ["陈列规范", "物料齐全", "环境卫生"]
            
            for idx, file in enumerate(files):
                audit_type = audit_types[idx % len(audit_types)]
                is_pass = random.choice([True, False])
                
                result = {
                    "filename": file.filename,
                    "audit_type": audit_type,
                    "status": "pass" if is_pass else "fail",
                    "issues": [] if is_pass else [
                        "商品未按品类分区",
                        "存在货架空缺",
                        "商品标签不清晰"
                    ]
                }
                results.append(result)
            
            return BaseResponse(
                success=True,
                message="门店照片审核完成",
                data={"results": results}
            )
        
        # 调用真实服务
        service = StorePhotoAuditService()
        result = await service.audit_store_photos(files)
        
        return BaseResponse(
            success=True,
            message="门店照片审核完成",
            data=result
        )
        
    except Exception as e:
        logger.error(f"门店照片审核失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= 场景8: AI门店评价 =============

# 初始化门店评价服务
store_evaluation_service = StoreEvaluationService()

@app.get("/api/scenario8/stores")
async def get_stores_list():
    """获取门店列表（概览）"""
    try:
        stores = store_evaluation_service.get_stores_list()
        
        return BaseResponse(
            success=True,
            message="获取成功",
            data={"stores": stores}
        )
    except Exception as e:
        logger.error(f"获取门店列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/scenario8/store/{store_id}")
async def get_store_detail_endpoint(store_id: int):
    """获取门店详细信息（不包含AI建议）"""
    try:
        detail = store_evaluation_service.get_store_detail(store_id)
        
        if not detail:
            raise HTTPException(status_code=404, detail="门店不存在")
        
        return BaseResponse(
            success=True,
            message="获取成功",
            data=detail
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取门店详情失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/scenario8/evaluate/{store_id}")
async def evaluate_store_endpoint(store_id: int, use_mock: bool = False):
    """生成门店评价和经营建议"""
    try:
        result = await store_evaluation_service.evaluate_store(store_id, use_mock=use_mock)
        
        return BaseResponse(
            success=True,
            message="评价生成成功",
            data=result
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"门店评价失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/scenario8/statistics")
async def get_statistics():
    """获取门店评价统计信息"""
    try:
        stats = store_evaluation_service.get_statistics()
        
        return BaseResponse(
            success=True,
            message="获取成功",
            data=stats
        )
    except Exception as e:
        logger.error(f"获取统计信息失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= 启动应用 =============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

