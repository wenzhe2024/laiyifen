"""
场景7：AI返图审核 - Mock数据
"""

MOCK_STORE_PHOTO_AUDIT = {
    "results": [
        {
            "filename": "store1.jpg",
            "audit_type": "陈列规范",
            "status": "fail",
            "issues": [
                "商品未按品类分区",
                "存在货架空缺",
                "商品标签不清晰"
            ],
            "details": "陈列存在多处问题，需要立即整改"
        },
        {
            "filename": "store2.jpg",
            "audit_type": "物料齐全",
            "status": "pass",
            "issues": [],
            "details": "所有物料齐全，符合标准"
        }
    ]
}

