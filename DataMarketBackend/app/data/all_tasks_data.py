allTasks = [
    {
        "id": "20260121H011",
        "uid": "task_001",
        "name": "双臂分拣任务",
        "desc": "商品识别→抓取→放置",
        "duration": 60,
        "operation_type": "two_hand",
        "demand_count": 500,
        "image": "tasks/arm_sort.png",
        "status": 1,
        "l1l2Ids": ["物流仓储/分拣"],
        "tags": ["双臂", "平动夹爪"],
        "operate_steps": [{"step": 1, "desc": "识别商品"}, {"step": 2, "desc": "抓取商品"}, {"step": 3, "desc": "放置到指定位置"}]
    },
    {
        "id": "20260121H012",
        "uid": "task_002",
        "name": "单臂装配任务",
        "desc": "零件拾取→定位→装配",
        "duration": 90,
        "operation_type": "single_hand",
        "demand_count": 300,
        "image": "tasks/arm_assemble.png",
        "status": 1,
        "l1l2Ids": ["制造业/装配"],
        "tags": ["单臂", "非平动夹爪"],
        "operate_steps": [{"step": 1, "desc": "拾取零件"}, {"step": 2, "desc": "定位"}, {"step": 3, "desc": "装配"}]
    },
    {
        "id": "20260121H013",
        "uid": "task_003",
        "name": "头箍相机巡检",
        "desc": "设备检查→拍照记录→生成报告",
        "duration": 120,
        "operation_type": "camera",
        "demand_count": 200,
        "image": "tasks/camera_inspect.png",
        "status": 1,
        "l1l2Ids": ["安防监控/巡检"],
        "tags": ["头箍相机"],
        "operate_steps": [{"step": 1, "desc": "设备检查"}, {"step": 2, "desc": "拍照记录"}, {"step": 3, "desc": "生成报告"}]
    },
    {
        "id": "20260121H014",
        "uid": "task_004",
        "name": "背包采集任务",
        "desc": "数据采集→上传→分析",
        "duration": 180,
        "operation_type": "backpack",
        "demand_count": 150,
        "image": "tasks/backpack_collect.png",
        "status": 0,
        "l1l2Ids": ["数据采集/户外"],
        "tags": ["背包"],
        "operate_steps": [{"step": 1, "desc": "数据采集"}, {"step": 2, "desc": "上传数据"}, {"step": 3, "desc": "数据分析"}]
    }
]
