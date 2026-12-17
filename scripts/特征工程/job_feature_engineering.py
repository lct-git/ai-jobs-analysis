
from pathlib import Path
import pandas as pd

# ==========================================
# 1. 路径配置
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_DIR / "output" / "ai_jobs_market_clean.csv"

OUTPUT_DIR = PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "ai_jobs_market_analysis.csv"


# ==========================================
# 2. 读取清洗后的数据
# ==========================================

df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

print("=" * 60)
print("职位维度特征工程")
print("=" * 60)

print(f"原始职位数量：{len(df)}")
print(f"原始字段数量：{len(df.columns)}")


# ==========================================
# 3. 检查必要字段
# ==========================================

required_columns = [
    "发布年份",
    "发布月份",
    "年薪_美元",
    "薪资下限_美元",
    "薪资上限_美元"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(f"缺少必要字段：{missing_columns}")


# ==========================================
# 4. 时间特征构造
# ==========================================

df["发布年份"] = pd.to_numeric(
    df["发布年份"], errors="coerce"
)

df["发布月份"] = pd.to_numeric(
    df["发布月份"], errors="coerce"
)

# 构造发布时间，统一使用每月1日作为月份标识
df["发布时间"] = pd.to_datetime(
    {
        "year": df["发布年份"],
        "month": df["发布月份"],
        "day": 1
    },
    errors="coerce"
)

# 年月字段
df["发布年月"] = df["发布时间"].dt.strftime("%Y-%m")

# 季度字段
df["发布季度"] = (
    "Q" + df["发布时间"].dt.quarter.astype("Int64").astype(str)
)

df.loc[df["发布时间"].isna(), "发布季度"] = pd.NA


# ==========================================
# 5. 薪资区间特征构造
# ==========================================

salary_columns = [
    "年薪_美元",
    "薪资下限_美元",
    "薪资上限_美元"
]

for col in salary_columns:
    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

# 薪资区间宽度
df["薪资区间宽度_美元"] = (
    df["薪资上限_美元"] -
    df["薪资下限_美元"]
)

# 薪资区间中点
df["薪资区间中点_美元"] = (
    df["薪资上限_美元"] +
    df["薪资下限_美元"]
) / 2

# 实际年薪与薪资区间中点的差额
df["年薪与区间中点差额_美元"] = (
    df["年薪_美元"] -
    df["薪资区间中点_美元"]
)


# ==========================================
# 6. 特征工程结果检查
# ==========================================

new_columns = [
    "发布时间",
    "发布年月",
    "发布季度",
    "薪资区间宽度_美元",
    "薪资区间中点_美元",
    "年薪与区间中点差额_美元"
]

print("\n【新增特征字段】")

for col in new_columns:
    print(
        f"{col}："
        f"缺失值 {df[col].isna().sum()}"
    )


print("\n【时间特征分布】")

print(
    df["发布年月"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\n【季度职位分布】")

print(
    df["发布季度"]
    .value_counts()
    .sort_index()
    .to_string()
)


print("\n【薪资区间统计】")

print(
    df[
        [
            "薪资区间宽度_美元",
            "薪资区间中点_美元",
            "年薪与区间中点差额_美元"
        ]
    ].describe().round(2).to_string()
)


# ==========================================
# 7. 数据质量检查
# ==========================================

print("\n【特征工程质量检查】")

print(
    "薪资区间宽度为负数：",
    (df["薪资区间宽度_美元"] < 0).sum()
)

print(
    "发布时间缺失：",
    df["发布时间"].isna().sum()
)

print(
    "特征工程后职位数量：",
    len(df)
)

print(
    "特征工程后字段数量：",
    len(df.columns)
)


# ==========================================
# 8. 保存分析数据
# ==========================================

df.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 60)
print("职位维度特征工程完成")
print("=" * 60)

print(f"输出文件：{OUTPUT_PATH}")
