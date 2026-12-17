from pathlib import Path
import pandas as pd

# 1. 路径配置
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_DIR
    / "output"
    / "ai_jobs_market_analysis.csv"
)

OUTPUT_PATH = (
    PROJECT_DIR
    / "output"
    / "ai_jobs_market_analysis.csv"
)

# 2. 读取数据
# ==========================================

df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

print("=" * 60)
print("薪资及招聘需求特征加工")
print("=" * 60)

print(f"职位数量：{len(df)}")
print(f"原始字段数量：{len(df.columns)}")

# 3. 检查必要字段
# ==========================================

required_columns = [
    "年薪_美元",
    "市场需求评分",
    "AI技能薪资溢价百分比"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(f"缺少必要字段：{missing_columns}")

df["年薪_美元"] = pd.to_numeric(
    df["年薪_美元"],
    errors="coerce"
)

# 4. 构造薪资水平分组
# ==========================================

salary_bins = [
    float("-inf"),
    100000,
    150000,
    200000,
    300000,
    float("inf")
]

salary_labels = [
    "低薪",
    "中低薪",
    "中等薪资",
    "中高薪",
    "高薪"
]

df["薪资水平分组"] = pd.cut(
    df["年薪_美元"],
    bins=salary_bins,
    labels=salary_labels,
    right=False
)

# 5. 构造是否高薪岗位
# ==========================================

salary_median = df["年薪_美元"].median()

df["是否高薪岗位"] = (
    df["年薪_美元"] >= salary_median
).astype("Int64")

print("\n【高薪岗位判断标准】")
print(f"样本年薪中位数：{salary_median:,.2f} 美元")

# 6. 薪资分组统计
# ==========================================

print("\n【薪资水平分组统计】")

salary_distribution = (
    df["薪资水平分组"]
    .value_counts(sort=False)
)

for group, count in salary_distribution.items():
    percentage = count / len(df) * 100

    print(
        f"{group}：{count} 个职位，"
        f"占比 {percentage:.2f}%"
    )


print("\n【是否高薪岗位统计】")

high_salary_distribution = (
    df["是否高薪岗位"]
    .value_counts()
    .sort_index()
)

for value, count in high_salary_distribution.items():
    label = "高薪岗位" if value == 1 else "非高薪岗位"

    print(
        f"{label}：{count} 个职位，"
        f"占比 {count / len(df) * 100:.2f}%"
    )

# 7. 检查需求评分和技能薪资溢价分布
# ==========================================

analysis_columns = [
    "市场需求评分",
    "AI技能薪资溢价百分比"
]

for col in analysis_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

print("\n【招聘需求及技能溢价分布】")

for col in analysis_columns:
    print(f"\n{col}：")

    print(
        df[col]
        .describe(
            percentiles=[0.25, 0.5, 0.75]
        )
        .round(2)
        .to_string()
    )

# 8. 数据检查
# ==========================================

print("\n【特征工程质量检查】")

print(
    "薪资水平分组缺失值：",
    df["薪资水平分组"].isna().sum()
)

print(
    "是否高薪岗位缺失值：",
    df["是否高薪岗位"].isna().sum()
)

print(
    "职位数量是否保持不变：",
    len(df) == 1500
)

print(
    "当前字段数量：",
    len(df.columns)
)


# ==========================================
# 8. 特征字段结构与分类变量分析
# ==========================================

print("\n" + "=" * 60)
print("特征字段结构与分类变量分析")
print("=" * 60)

# 1. 字段结构统计
print("\n【字段类型统计】")
print(df.dtypes.value_counts().to_string())

print(f"\n当前总字段数：{len(df.columns)}")

# 2. 逐个查看字段名称和数据类型
print("\n【全部字段信息】")

for index, col in enumerate(df.columns, start=1):
    print(
        f"{index:02d}. {col:<30} "
        f"数据类型：{df[col].dtype} "
        f"不同取值数：{df[col].nunique(dropna=True)} "
        f"缺失值：{df[col].isna().sum()}"
    )

# 3. 自动识别文本型字段
text_columns = df.select_dtypes(
    include=["object", "category"]
).columns.tolist()

print("\n【分类字段分布】")

for col in text_columns:
    unique_count = df[col].nunique(dropna=True)

    print(f"\n字段：{col}")
    print(f"不同取值数量：{unique_count}")

    # 只展示前15种，避免控制台输出过长
    print(
        df[col]
        .value_counts(dropna=False)
        .head(15)
        .to_string()
    )

# 4. 数值字段统计
numeric_columns = df.select_dtypes(
    include=["number"]
).columns.tolist()

print("\n【数值字段统计】")

print(
    df[numeric_columns]
    .describe()
    .round(2)
    .to_string()
)

# 5. 日期字段检查
date_columns = df.select_dtypes(
    include=["datetime64"]
).columns.tolist()

print("\n【日期字段检查】")

for col in date_columns:
    print(
        f"{col}："
        f"最早日期={df[col].min()}，"
        f"最晚日期={df[col].max()}"
    )

# ============================================================
# 第三轮特征工程：市场需求等级与AI技能薪资溢价等级
# ============================================================

print("\n========== 第三轮特征工程 ==========")

# ------------------------------------------------------------
# 1. 市场需求评分分组
# ------------------------------------------------------------

# 确保字段为数值类型
df["市场需求评分"] = pd.to_numeric(
    df["市场需求评分"],
    errors="coerce"
)

# 计算四分位数
demand_q1 = df["市场需求评分"].quantile(0.25)
demand_q2 = df["市场需求评分"].quantile(0.50)
demand_q3 = df["市场需求评分"].quantile(0.75)

# 检查分位数是否存在重复
demand_bins = [
    float("-inf"),
    demand_q1,
    demand_q2,
    demand_q3,
    float("inf")
]

if len(set(demand_bins)) != 5:
    raise ValueError("市场需求评分的四分位数存在重复，无法正常划分四个等级。")

# 划分市场需求等级
df["市场需求等级"] = pd.cut(
    df["市场需求评分"],
    bins=demand_bins,
    labels=["低需求", "中低需求", "中高需求", "高需求"],
    right=True,
    include_lowest=True
)

print("\n【市场需求评分分组阈值】")
print(f"Q1：{demand_q1}")
print(f"Q2：{demand_q2}")
print(f"Q3：{demand_q3}")

print("\n【市场需求等级分布】")
print(df["市场需求等级"].value_counts().sort_index())


# ------------------------------------------------------------
# 2. AI技能薪资溢价分组
# ------------------------------------------------------------

# 确保字段为数值类型
df["AI技能薪资溢价百分比"] = pd.to_numeric(
    df["AI技能薪资溢价百分比"],
    errors="coerce"
)

# 计算四分位数
premium_q1 = df["AI技能薪资溢价百分比"].quantile(0.25)
premium_q2 = df["AI技能薪资溢价百分比"].quantile(0.50)
premium_q3 = df["AI技能薪资溢价百分比"].quantile(0.75)

# 构建分组边界
premium_bins = [
    float("-inf"),
    premium_q1,
    premium_q2,
    premium_q3,
    float("inf")
]

if len(set(premium_bins)) != 5:
    raise ValueError("AI技能薪资溢价的四分位数存在重复，无法正常划分四个等级。")

# 划分技能薪资溢价等级
df["AI技能薪资溢价等级"] = pd.cut(
    df["AI技能薪资溢价百分比"],
    bins=premium_bins,
    labels=["低溢价", "中低溢价", "中高溢价", "高溢价"],
    right=True,
    include_lowest=True
)

print("\n【AI技能薪资溢价分组阈值】")
print(f"Q1：{premium_q1}")
print(f"Q2：{premium_q2}")
print(f"Q3：{premium_q3}")

print("\n【AI技能薪资溢价等级分布】")
print(df["AI技能薪资溢价等级"].value_counts().sort_index())


# ------------------------------------------------------------
# 3. 检查新增字段
# ------------------------------------------------------------

new_features = [
    "市场需求等级",
    "AI技能薪资溢价等级"
]

print("\n【新增特征检查】")

for column in new_features:
    print(f"\n字段：{column}")
    print(f"数据类型：{df[column].dtype}")
    print(f"缺失值数量：{df[column].isnull().sum()}")
    print(f"不同取值数量：{df[column].nunique()}")


print("\n【当前数据集信息】")
print(f"职位数量：{len(df)}")
print(f"字段总数：{len(df.columns)}")

# ==========================================
# 9. 保存分析数据
# ==========================================



# 9. 保存分析数据
# ==========================================

df.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 60)
print("薪资及招聘需求特征加工完成")
print("=" * 60)

print(f"输出文件：{OUTPUT_PATH}")
