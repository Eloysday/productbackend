import sqlite3

# 连接数据库（你现成的文件）
conn = sqlite3.connect("database.sqlite")
cursor = conn.cursor()

# ====================== 你只需要改这里 ======================
TABLE_NAME = "data_market_task"
FIELD_NAME = "videoStatus"  # 例如：file_url   
# ==========================================================

# 执行删除字段
try:
    cursor.execute(f"ALTER TABLE {TABLE_NAME} DROP COLUMN {FIELD_NAME}")
    print(f"✅ 成功删除字段：{TABLE_NAME}.{FIELD_NAME}")
except Exception as e:
    print("❌ 失败：", e)

conn.commit()
conn.close()