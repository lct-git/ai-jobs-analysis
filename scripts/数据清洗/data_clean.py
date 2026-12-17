
from pathlib import Path
import pandas as pd

# ==================================================
# 1. 路径配置
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_DIR
    / "data"
    / "ai_jobs_market.csv"
)

OUTPUT_DIR = PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "ai_jobs_market_clean.csv"


# ==================================================
# 2. 读取原始数据
# ==================================================

df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

original_count = len(df)

print("=" * 65)
print("AI人才市场数据清洗")
print("=" * 65)

print(f"原始数据行数：{original_count}")
print(f"原始数据字段数：{len(df.columns)}")


# ==================================================
# 3. 文本字段清洗
# ==================================================

# 只处理字符串，不把真正的缺失值转换成字符串 nan
text_columns = df.select_dtypes(
    include=["object", "string"]
).columns

for column in text_columns:
    df[column] = df[column].apply(
        lambda x: x.strip() if isinstance(x, str) else x
    )

print("\n【文本字段清洗完成】")


# ==================================================
# 4. 删除重复数据
# ==================================================

before = len(df)

df = df.drop_duplicates(
    keep="first"
).copy()

duplicate_rows_removed = before - len(df)

print(f"\n删除完整重复行：{duplicate_rows_removed} 条")


# 职位ID重复时保留第一条
before = len(df)

df = df.drop_duplicates(
    subset=["职位ID"],
    keep="first"
).copy()

duplicate_ids_removed = before - len(df)

print(f"删除重复职位ID：{duplicate_ids_removed} 条")


# ==================================================
# 5. 数值字段类型转换
# ==================================================

numeric_columns = [
    "所需经验年限",
    "年薪_美元",
    "薪资下限_美元",
    "薪资上限_美元",
    "AI技能薪资溢价百分比",
    "市场需求评分",
    "同比需求增长率",
    "福利评分",
    "发布年份",
    "发布月份"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

print("\n【数值字段类型转换完成】")


# ==================================================
# 6. 关键字段缺失值处理
# ==================================================

required_columns = [
    "职位ID",
    "职位名称",
    "工作城市",
    "国家",
    "年薪_美元"
]

missing_before = df[required_columns].isna().sum()

print("\n【关键字段缺失情况】")
print(missing_before.to_string())

before = len(df)

df = df.dropna(
    subset=required_columns
).copy()

required_missing_removed = before - len(df)

print(
    f"删除关键字段缺失记录："
    f"{required_missing_removed} 条"
)


# ==================================================
# 7. 可选文本字段缺失值处理
# ==================================================

optional_columns = [
    "细分岗位类别",
    "经验等级",
    "最低教育水平",
    "工作模式",
    "公司规模",
    "行业",
    "岗位聚合大类",
    "地理聚合大区"
]

for column in optional_columns:
    df[column] = df[column].fillna("未知")

# 技能字段缺失值处理
df["所需技能"] = df["所需技能"].fillna("未知")


# ==================================================
# 8. 布尔字段规范化
# ==================================================

boolean_columns = [
    "是否高级岗位",
    "是否远程友好",
    "是否涉及LLM"
]

boolean_mapping = {
    "是": 1,
    "否": 0
}

for column in boolean_columns:

    df[column] = df[column].map(
        boolean_mapping
    ).astype("Int64")

print("\n【布尔字段转换完成】")

print("是 -> 1")
print("否 -> 0")
print("无法识别的值保留为缺失值")


# ==================================================
# 9. 新增经验年限分组
# ==================================================

def classify_experience(years):

    if pd.isna(years):
        return "未知"

    if years <= 2:
        return "入门级（0-2年）"

    elif years <= 5:
        return "中级（3-5年）"

    elif years <= 9:
        return "高级（6-9年）"

    else:
        return "首席（10年以上）"


df["经验年限分组"] = (
    df["所需经验年限"]
    .apply(classify_experience)
)


# ==================================================
# 10. 新增薪资区间匹配状态
# ==================================================

def check_salary_range(row):

    salary = row["年薪_美元"]
    lower = row["薪资下限_美元"]
    upper = row["薪资上限_美元"]

    if pd.isna(salary) or pd.isna(lower) or pd.isna(upper):
        return "待核验"

    if lower > upper:
        return "薪资上下限异常"

    if salary < lower:
        return "低于下限"

    elif salary > upper:
        return "高于上限"

    else:
        return "区间内"


df["薪资区间匹配状态"] = df.apply(
    check_salary_range,
    axis=1
)


# ==================================================
# 11. 最终数据质量检查
# ==================================================

print("\n" + "=" * 65)
print("清洗后数据质量检查")
print("=" * 65)

print(f"清洗前数据量：{original_count}")
print(f"清洗后数据量：{len(df)}")
print(f"删除记录总数：{original_count - len(df)}")

print("\n【缺失值统计】")

missing_summary = (
    df.isnull()
    .sum()
    .sort_values(ascending=False)
)

print(
    missing_summary[missing_summary > 0]
    .to_string()
    if missing_summary.sum() > 0
    else "没有缺失值"
)

print("\n【经验年限分组分布】")

print(
    df["经验年限分组"]
    .value_counts()
    .to_string()
)

print("\n【薪资区间匹配状态分布】")

print(
    df["薪资区间匹配状态"]
    .value_counts()
    .to_string()
)


# ==================================================
# 12. 导出清洗数据
# ==================================================

df.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 65)
print("数据清洗完成")
print("=" * 65)

print(f"最终数据行数：{len(df)}")
print(f"最终字段数量：{len(df.columns)}")
print(f"最终文件位置：{OUTPUT_PATH}")
