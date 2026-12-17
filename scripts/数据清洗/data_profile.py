
from pathlib import Path
import pandas as pd

# ==========================
# 1. 项目路径配置
# ==========================

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_DIR / "data" / "ai_jobs_market.csv"

OUTPUT_DIR = PROJECT_DIR / "output" / "数据概况"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================
# 2. 读取数据
# ==========================

df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

print("=" * 60)
print("AI 人才市场招聘数据概况")
print("=" * 60)

print(f"数据行数：{df.shape[0]}")
print(f"数据列数：{df.shape[1]}")
print(f"重复记录数：{df.duplicated().sum()}")

if "职位ID" in df.columns:
    print(f"重复职位ID数：{df['职位ID'].duplicated().sum()}")

print("\n原始字段：")
print(df.columns.tolist())


# ==========================
# 3. 生成字段概况表
# ==========================

profile = pd.DataFrame({
    "字段名称": df.columns,
    "数据类型": df.dtypes.astype(str).values,
    "非空数量": df.notna().sum().values,
    "缺失数量": df.isna().sum().values,
    "缺失率": df.isna().mean().values,
    "唯一值数量": df.nunique(dropna=False).values,
    "示例值": [
        "、".join(
            df[col].dropna().astype(str).unique()[:5]
        )
        for col in df.columns
    ]
})

profile["缺失率"] = (
    profile["缺失率"] * 100
).round(2)

profile.to_csv(
    OUTPUT_DIR / "字段概况.csv",
    index=False,
    encoding="utf-8-sig"
)


# ==========================
# 4. 检查重复数据
# ==========================

duplicate_info = pd.DataFrame({
    "检查项目": [
        "完全重复记录",
        "重复职位ID"
    ],
    "检查数量": [
        int(df.duplicated().sum()),
        int(df["职位ID"].duplicated().sum())
        if "职位ID" in df.columns else 0
    ]
})

duplicate_info.to_csv(
    OUTPUT_DIR / "重复数据检查.csv",
    index=False,
    encoding="utf-8-sig"
)


# ==========================
# 5. 数值字段统计
# ==========================

numeric_df = df.select_dtypes(
    include=["number"]
)

if not numeric_df.empty:
    numeric_stats = numeric_df.describe().T

    numeric_stats.to_csv(
        OUTPUT_DIR / "数值字段统计.csv",
        encoding="utf-8-sig"
    )


# ==========================
# 6. 分类字段分布
# ==========================

category_cols = df.select_dtypes(
    include=["object"]
).columns

category_results = []

for col in category_cols:

    value_counts = (
        df[col]
        .fillna("缺失")
        .value_counts()
        .head(20)
    )

    for value, count in value_counts.items():

        category_results.append({
            "字段名称": col,
            "字段取值": value,
            "记录数量": int(count),
            "占比": round(
                count / len(df) * 100, 2
            )
        })

category_df = pd.DataFrame(category_results)

category_df.to_csv(
    OUTPUT_DIR / "分类字段分布.csv",
    index=False,
    encoding="utf-8-sig"
)


# ==========================
# 7. 输出检查结果
# ==========================

print("\n字段缺失情况：")
print(df.isna().sum())

print("\n数值字段统计：")
print(numeric_df.describe().round(2))

print("\n数据概况报告已生成：")
print(OUTPUT_DIR)

print("\n第一阶段数据摸底完成！")
