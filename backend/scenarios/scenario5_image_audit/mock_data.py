"""
场景5：商品图片审核 - Mock数据
"""

MOCK_IMAGE_AUDIT = {
    "results": [
        {
            "filename": "product1.jpg",
            "status": "pass",
            "issues": [],
            "details": "图片符合所有审核标准"
        },
        {
            "filename": "product2.jpg",
            "status": "fail",
            "issues": [
                "图片分辨率不足800x800",
                "主体占比未达到70%标准",
                "缺少品牌标识"
            ],
            "details": "图片存在多处不符合规范的问题"
        }
    ]
}

