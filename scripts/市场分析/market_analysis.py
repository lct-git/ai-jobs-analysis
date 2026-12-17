from pathlib import Path

import pandas as pd
from scipy import stats

# ============================================================
# 1. 路径配置
# ============================================================
PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_DIR / "output" / "ai_jobs_market_analysis.csv"
OUTPUT_DIR = PROJECT_DIR / "output" / "数据分析"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SKILL_BRIDGE_PATH = PROJECT_DIR / "output" / "bridge_job_skills.csv"
SKILL_DIM_PATH = PROJECT_DIR / "output" / "dim_skills.csv"

# ============================================================
# 2. 读取分析数据
# ============================================================
df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

print("=" * 65)
print("AI招聘市场总体概况分析")
print("=" * 65)
print(f"数据记录数：{len(df)}")
print(f"字段数量：{len(df.columns)}")

# ============================================================
# 3. 数据检查与类型处理
# ============================================================
required_columns = [
    "职位ID", "细分岗位类别", "国家", "工作模式",
    "年薪_美元", "市场需求评分", "同比需求增长率",
    "福利评分", "是否高薪岗位",
]

missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    raise ValueError(f"缺少必要字段：{missing_columns}")

if df["职位ID"].isna().any():
    raise ValueError("职位ID存在缺失值，请先检查数据清洗结果。")

numeric_columns = [
    "年薪_美元", "市场需求评分", "同比需求增长率",
    "福利评分", "是否高薪岗位",
]
for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("\n【数据质量检查】")
for col in required_columns:
    print(f"{col}：缺失值 {df[col].isna().sum()}")

job_count = df["职位ID"].nunique()
print(f"\n职位ID去重数量：{job_count}")

# ============================================================
# 4. 招聘市场总体指标
# ============================================================
overall_summary = pd.DataFrame([
    {"分析指标": "职位总数", "指标值": job_count},
    {"分析指标": "细分岗位类别数量", "指标值": df["细分岗位类别"].nunique()},
    {"分析指标": "国家数量", "指标值": df["国家"].nunique()},
    {"分析指标": "工作模式数量", "指标值": df["工作模式"].nunique()},
    {"分析指标": "平均年薪_美元", "指标值": df["年薪_美元"].mean()},
    {"分析指标": "中位数年薪_美元", "指标值": df["年薪_美元"].median()},
    {"分析指标": "平均市场需求评分", "指标值": df["市场需求评分"].mean()},
    {"分析指标": "平均同比需求增长率", "指标值": df["同比需求增长率"].mean()},
    {"分析指标": "平均福利评分", "指标值": df["福利评分"].mean()},
    {"分析指标": "高薪岗位占比", "指标值": df["是否高薪岗位"].mean() * 100},
])

print("\n【招聘市场总体指标】")
print(overall_summary.to_string(index=False))

# ============================================================
# 5. 细分岗位类别 / 国家 / 工作模式分析
# ============================================================
category_analysis = (
    df.groupby("细分岗位类别", dropna=False)
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均需求增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
        高薪岗位占比=("是否高薪岗位", "mean"),
    )
    .reset_index()
)
category_analysis["职位占比"] = category_analysis["职位数量"] / job_count * 100
category_analysis["高薪岗位占比"] *= 100
category_analysis = category_analysis.sort_values("职位数量", ascending=False)

print("\n【细分岗位类别分析】")
print(category_analysis.round(2).to_string(index=False))

country_analysis = (
    df.groupby("国家", dropna=False)
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
    )
    .reset_index()
)
country_analysis["职位占比"] = country_analysis["职位数量"] / job_count * 100
country_analysis = country_analysis.sort_values("职位数量", ascending=False)

print("\n【国家职位分布】")
print(country_analysis.round(2).to_string(index=False))

work_mode_analysis = (
    df.groupby("工作模式", dropna=False)
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
    )
    .reset_index()
)
work_mode_analysis["职位占比"] = work_mode_analysis["职位数量"] / job_count * 100
work_mode_analysis = work_mode_analysis.sort_values("职位数量", ascending=False)

print("\n【工作模式分析】")
print(work_mode_analysis.round(2).to_string(index=False))

# ============================================================
# 6. 薪资分析模块
# ============================================================
print("\n" + "=" * 65)
print("薪资水平分析")
print("=" * 65)


def analyze_salary(data, group_column, analysis_name):
    result = (
        data.groupby(group_column, dropna=False)
        .agg(
            职位数量=("职位ID", "nunique"),
            平均年薪=("年薪_美元", "mean"),
            中位数年薪=("年薪_美元", "median"),
            最低年薪=("年薪_美元", "min"),
            最高年薪=("年薪_美元", "max"),
            薪资Q1=("年薪_美元", lambda x: x.quantile(0.25)),
            薪资Q3=("年薪_美元", lambda x: x.quantile(0.75)),
            高薪岗位占比=("是否高薪岗位", "mean"),
        )
        .reset_index()
    )
    result["高薪岗位占比"] *= 100
    result = result.sort_values("平均年薪", ascending=False)

    print(f"\n【{analysis_name}】")
    print(result.round(2).to_string(index=False))
    return result


salary_by_category = analyze_salary(df, "细分岗位类别", "不同岗位类别薪资分析")
salary_by_experience = analyze_salary(df, "经验年限分组", "不同经验年限薪资分析")
salary_by_education = analyze_salary(df, "最低教育水平", "不同教育水平薪资分析")
salary_by_work_mode = analyze_salary(df, "工作模式", "不同工作模式薪资分析")
salary_by_country = analyze_salary(df, "国家", "不同国家薪资分析")

# 导出薪资分析结果
salary_by_category.to_csv(OUTPUT_DIR / "不同岗位类别薪资分析.csv", index=False, encoding="utf-8-sig")
salary_by_experience.to_csv(OUTPUT_DIR / "不同经验年限薪资分析.csv", index=False, encoding="utf-8-sig")
salary_by_education.to_csv(OUTPUT_DIR / "不同教育水平薪资分析.csv", index=False, encoding="utf-8-sig")
salary_by_work_mode.to_csv(OUTPUT_DIR / "不同工作模式薪资分析.csv", index=False, encoding="utf-8-sig")
salary_by_country.to_csv(OUTPUT_DIR / "不同国家薪资分析.csv", index=False, encoding="utf-8-sig")

# ============================================================
# 7. 招聘需求分析模块
# ============================================================
print("\n" + "=" * 65)
print("招聘需求分析")
print("=" * 65)

demand_summary = pd.DataFrame({
    "分析指标": [
        "职位总数", "平均市场需求评分", "市场需求评分中位数",
        "最高市场需求评分", "最低市场需求评分",
        "平均同比需求增长率", "同比需求增长率中位数",
    ],
    "指标值": [
        df["职位ID"].nunique(),
        df["市场需求评分"].mean(),
        df["市场需求评分"].median(),
        df["市场需求评分"].max(),
        df["市场需求评分"].min(),
        df["同比需求增长率"].mean(),
        df["同比需求增长率"].median(),
    ],
})

print("\n【招聘需求总体指标】")
print(demand_summary.round(2).to_string(index=False))

demand_level_order = ["低需求", "中低需求", "中高需求", "高需求"]
demand_by_level = (
    df.groupby("市场需求等级")
    .agg(
        职位数量=("职位ID", "nunique"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
    )
    .reset_index()
)
demand_by_level["职位占比"] = demand_by_level["职位数量"] / df["职位ID"].nunique() * 100
demand_by_level["排序"] = demand_by_level["市场需求等级"].map(
    {name: i for i, name in enumerate(demand_level_order)}
)
demand_by_level = demand_by_level.sort_values("排序").drop(columns="排序")

print("\n【不同需求等级的职位分布】")
print(demand_by_level.round(2).to_string(index=False))


def analyze_demand(data, group_column, analysis_name):
    result = (
        data.groupby(group_column, dropna=False)
        .agg(
            职位数量=("职位ID", "nunique"),
            平均需求评分=("市场需求评分", "mean"),
            需求评分中位数=("市场需求评分", "median"),
            平均同比增长率=("同比需求增长率", "mean"),
            增长率中位数=("同比需求增长率", "median"),
            平均福利评分=("福利评分", "mean"),
            高需求岗位数量=("市场需求等级", lambda x: (x == "高需求").sum()),
        )
        .reset_index()
    )
    result["高需求岗位占比"] = result["高需求岗位数量"] / result["职位数量"] * 100
    result = result.sort_values("平均需求评分", ascending=False)

    print(f"\n【{analysis_name}】")
    print(result.round(2).to_string(index=False))
    return result


demand_by_category = analyze_demand(df, "细分岗位类别", "不同岗位类别招聘需求分析")
demand_by_country = analyze_demand(df, "国家", "不同国家招聘需求分析")
demand_by_experience = analyze_demand(df, "经验年限分组", "不同经验年限招聘需求分析")
demand_by_work_mode = analyze_demand(df, "工作模式", "不同工作模式招聘需求分析")

demand_summary.to_csv(OUTPUT_DIR / "招聘需求总体指标.csv", index=False, encoding="utf-8-sig")
demand_by_level.to_csv(OUTPUT_DIR / "需求等级分布分析.csv", index=False, encoding="utf-8-sig")
demand_by_category.to_csv(OUTPUT_DIR / "岗位类别招聘需求分析.csv", index=False, encoding="utf-8-sig")
demand_by_country.to_csv(OUTPUT_DIR / "国家招聘需求分析.csv", index=False, encoding="utf-8-sig")
demand_by_experience.to_csv(OUTPUT_DIR / "经验年限招聘需求分析.csv", index=False, encoding="utf-8-sig")
demand_by_work_mode.to_csv(OUTPUT_DIR / "工作模式招聘需求分析.csv", index=False, encoding="utf-8-sig")

# ============================================================
# 8. 技能需求分析模块
# ============================================================
print("\n" + "=" * 65)
print("技能需求分析")
print("=" * 65)

bridge = pd.read_csv(SKILL_BRIDGE_PATH, dtype={"职位ID": str})
skill_dim = pd.read_csv(SKILL_DIM_PATH)

df["职位ID"] = df["职位ID"].astype(str)
bridge["职位ID"] = bridge["职位ID"].astype(str)

print("\n【技能数据检查】")
print(f"职位技能关联数量：{len(bridge)}")
print(f"涉及职位数量：{bridge['职位ID'].nunique()}")
print(f"技能种类数量：{bridge['技能名称'].nunique()}")
print(f"技能类别数量：{skill_dim['技能类别'].nunique()}")

job_skill_data = bridge.merge(
    skill_dim[["技能名称", "技能类别"]],
    on="技能名称", how="left", validate="many_to_one",
)
job_skill_data = job_skill_data.merge(
    df[["职位ID", "细分岗位类别", "岗位聚合大类", "年薪_美元",
        "市场需求评分", "同比需求增长率", "福利评分"]],
    on="职位ID", how="left", validate="many_to_one",
)

unmatched_category = job_skill_data["技能类别"].isna().sum()
unmatched_job = job_skill_data["年薪_美元"].isna().sum()
print(f"未匹配技能类别记录数：{unmatched_category}")
print(f"未匹配职位记录数：{unmatched_job}")
if unmatched_category > 0 or unmatched_job > 0:
    raise ValueError("技能数据关联失败，请检查技能名称或职位ID。")

skill_analysis = (
    job_skill_data.groupby(["技能名称", "技能类别"])
    .agg(
        涉及职位数=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
    )
    .reset_index()
)
total_jobs = df["职位ID"].nunique()
skill_analysis["职位覆盖率"] = skill_analysis["涉及职位数"] / total_jobs * 100
skill_analysis = skill_analysis.sort_values("涉及职位数", ascending=False)

print("\n【TOP 20 技能需求分析】")
print(skill_analysis.head(20).round(2).to_string(index=False))

skill_category_analysis = (
    job_skill_data.groupby("技能类别")
    .agg(
        技能种类数=("技能名称", "nunique"),
        涉及职位数=("职位ID", "nunique"),
        职位技能关联数=("职位ID", "count"),
        平均年薪=("年薪_美元", "mean"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
    )
    .reset_index()
)
skill_category_analysis["职位覆盖率"] = skill_category_analysis["涉及职位数"] / total_jobs * 100
skill_category_analysis = skill_category_analysis.sort_values("涉及职位数", ascending=False)

print("\n【技能类别分布分析】")
print(skill_category_analysis.round(2).to_string(index=False))

job_category_skill_analysis = (
    job_skill_data.groupby(["岗位聚合大类", "技能类别"])
    .agg(
        涉及职位数=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        平均需求评分=("市场需求评分", "mean"),
    )
    .reset_index()
)
job_category_total = df.groupby("岗位聚合大类")["职位ID"].nunique().to_dict()
job_category_skill_analysis["岗位类别内覆盖率"] = job_category_skill_analysis.apply(
    lambda row: row["涉及职位数"] / job_category_total[row["岗位聚合大类"]] * 100,
    axis=1,
)
job_category_skill_analysis = job_category_skill_analysis.sort_values(
    ["岗位聚合大类", "涉及职位数"], ascending=[True, False]
)

print("\n【不同岗位类别的技能类别需求分析】")
print(job_category_skill_analysis.round(2).to_string(index=False))

skill_analysis.to_csv(OUTPUT_DIR / "技能总体需求分析.csv", index=False, encoding="utf-8-sig")
skill_category_analysis.to_csv(OUTPUT_DIR / "技能类别分布分析.csv", index=False, encoding="utf-8-sig")
job_category_skill_analysis.to_csv(OUTPUT_DIR / "岗位类别技能需求分析.csv", index=False, encoding="utf-8-sig")

# ============================================================
# 9. 企业招聘特征分析模块
# ============================================================
print("\n" + "=" * 65)
print("企业招聘特征分析")
print("=" * 65)

company_columns = [
    "公司规模", "行业", "职位ID", "年薪_美元",
    "市场需求评分", "同比需求增长率", "福利评分", "是否高薪岗位",
]
missing_columns = [col for col in company_columns if col not in df.columns]
if missing_columns:
    raise ValueError(f"企业分析所需字段不存在：{missing_columns}")

company_df = df[company_columns].copy()
print("\n【企业数据检查】")
print(f"职位总数：{company_df['职位ID'].nunique()}")
print(f"公司规模类别数：{company_df['公司规模'].nunique()}")
print(f"行业类别数：{company_df['行业'].nunique()}")
print(f"公司规模缺失值：{company_df['公司规模'].isna().sum()}")
print(f"行业缺失值：{company_df['行业'].isna().sum()}")

company_size_analysis = (
    company_df.groupby("公司规模")
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
        高薪岗位数量=("是否高薪岗位", "sum"),
        高薪岗位占比=("是否高薪岗位", "mean"),
    )
    .reset_index()
)
total_jobs = company_df["职位ID"].nunique()
company_size_analysis["职位占比"] = company_size_analysis["职位数量"] / total_jobs * 100
company_size_analysis["高薪岗位占比"] *= 100
company_size_analysis = company_size_analysis.sort_values("职位数量", ascending=False)

print("\n【不同公司规模招聘分析】")
print(company_size_analysis.round(2).to_string(index=False))

industry_analysis = (
    company_df.groupby("行业")
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
        高薪岗位数量=("是否高薪岗位", "sum"),
        高薪岗位占比=("是否高薪岗位", "mean"),
    )
    .reset_index()
)
industry_analysis["职位占比"] = industry_analysis["职位数量"] / total_jobs * 100
industry_analysis["高薪岗位占比"] *= 100
industry_analysis = industry_analysis.sort_values("职位数量", ascending=False)

print("\n【不同行业招聘分析】")
print(industry_analysis.round(2).to_string(index=False))

company_industry_analysis = (
    company_df.groupby(["公司规模", "行业"])
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
    )
    .reset_index()
)
company_industry_analysis["总体职位占比"] = company_industry_analysis["职位数量"] / total_jobs * 100
size_job_counts = company_df.groupby("公司规模")["职位ID"].nunique().to_dict()
company_industry_analysis["公司规模内行业占比"] = company_industry_analysis.apply(
    lambda row: row["职位数量"] / size_job_counts[row["公司规模"]] * 100,
    axis=1,
)
company_industry_analysis = company_industry_analysis.sort_values(
    ["公司规模", "职位数量"], ascending=[True, False]
)

print("\n【公司规模与行业交叉分析】")
print(company_industry_analysis.round(2).to_string(index=False))

company_size_analysis.to_csv(OUTPUT_DIR / "公司规模招聘分析.csv", index=False, encoding="utf-8-sig")
industry_analysis.to_csv(OUTPUT_DIR / "行业招聘分析.csv", index=False, encoding="utf-8-sig")
company_industry_analysis.to_csv(OUTPUT_DIR / "公司规模与行业交叉分析.csv", index=False, encoding="utf-8-sig")

# ============================================================
# 10. 岗位属性分析模块
# ============================================================
print("\n" + "=" * 65)
print("岗位属性分析")
print("=" * 65)

attribute_columns = ["是否高级岗位", "是否远程友好", "是否涉及LLM"]
required_columns = [
    "职位ID", "年薪_美元", "市场需求评分",
    "同比需求增长率", "福利评分", "是否高薪岗位",
]
missing_columns = [col for col in attribute_columns + required_columns if col not in df.columns]
if missing_columns:
    raise ValueError(f"岗位属性分析缺少字段：{missing_columns}")

attribute_df = df[attribute_columns + required_columns].copy()

print("\n【岗位属性数据检查】")
for col in attribute_columns:
    print(f"\n{col}原始取值分布：")
    print(attribute_df[col].value_counts(dropna=False).to_string())


def normalize_attribute(value):
    if pd.isna(value):
        return pd.NA
    if value in (1, True, "1", "是", "Yes", "yes"):
        return "是"
    if value in (0, False, "0", "否", "No", "no"):
        return "否"
    raise ValueError(f"发现无法识别的岗位属性值：{value}")


for col in attribute_columns:
    attribute_df[col] = attribute_df[col].apply(normalize_attribute)

print("\n【属性值标准化检查】")
for col in attribute_columns:
    print(f"\n{col}：")
    print(attribute_df[col].value_counts(dropna=False).to_string())

attribute_result_files = []
for col in attribute_columns:
    valid_data = attribute_df.dropna(subset=[col]).copy()
    valid_jobs = valid_data["职位ID"].nunique()

    result = (
        valid_data.groupby(col)
        .agg(
            职位数量=("职位ID", "nunique"),
            平均年薪=("年薪_美元", "mean"),
            中位数年薪=("年薪_美元", "median"),
            平均需求评分=("市场需求评分", "mean"),
            平均同比增长率=("同比需求增长率", "mean"),
            平均福利评分=("福利评分", "mean"),
            高薪岗位数量=("是否高薪岗位", "sum"),
            高薪岗位占比=("是否高薪岗位", "mean"),
        )
        .reset_index()
        .rename(columns={col: "属性状态"})
    )
    result["职位占比"] = result["职位数量"] / valid_jobs * 100
    result["高薪岗位占比"] *= 100
    result.insert(0, "分析属性", col)
    result.insert(1, "有效职位总数", valid_jobs)
    result = result.sort_values("属性状态", ascending=False)

    print(f"\n【{col}分析】")
    print(result.round(2).to_string(index=False))

    output_file = OUTPUT_DIR / f"{col}分析.csv"
    result.to_csv(output_file, index=False, encoding="utf-8-sig")
    attribute_result_files.append(output_file.name)

# 三种岗位属性交叉分析
cross_data = attribute_df.dropna(subset=attribute_columns).copy()
cross_total_jobs = cross_data["职位ID"].nunique()

attribute_cross_analysis = (
    cross_data.groupby(attribute_columns)
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
        高薪岗位数量=("是否高薪岗位", "sum"),
        高薪岗位占比=("是否高薪岗位", "mean"),
    )
    .reset_index()
)
attribute_cross_analysis["职位占比"] = attribute_cross_analysis["职位数量"] / cross_total_jobs * 100
attribute_cross_analysis["高薪岗位占比"] *= 100
attribute_cross_analysis = attribute_cross_analysis.sort_values("职位数量", ascending=False)

print("\n【三种岗位属性交叉分析】")
print(f"完整属性有效职位数：{cross_total_jobs}")
print(attribute_cross_analysis.round(2).to_string(index=False))

attribute_cross_analysis.to_csv(OUTPUT_DIR / "岗位属性交叉分析.csv", index=False, encoding="utf-8-sig")

print("\n岗位属性分析结果已导出：")
for file_name in attribute_result_files:
    print(file_name)
print("岗位属性交叉分析.csv")

# ============================================================
# 11. 岗位类别 × 经验年限交叉分析
# ============================================================
print("\n========== 岗位类别 × 经验年限交叉分析 ==========")

required_columns = [
    "职位ID", "细分岗位类别", "经验年限分组",
    "年薪_美元", "市场需求评分", "是否高薪岗位",
]
missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    raise ValueError(f"缺少必要字段：{missing_columns}")

cross_df = df[required_columns].copy()

if cross_df.isnull().any().any():
    raise ValueError("交叉分析所需字段存在缺失，请先检查数据。")
if cross_df["职位ID"].duplicated().any():
    raise ValueError("分析宽表中存在重复职位ID，请检查数据。")

if cross_df["是否高薪岗位"].dtype == bool:
    cross_df["高薪标记"] = cross_df["是否高薪岗位"].astype(int)
else:
    high_salary_mapping = {"是": 1, "否": 0, True: 1, False: 0, 1: 1, 0: 0}
    cross_df["高薪标记"] = cross_df["是否高薪岗位"].map(high_salary_mapping)

if cross_df["高薪标记"].isnull().any():
    raise ValueError("高薪岗位标记无法正确转换，请检查字段取值。")

cross_analysis = (
    cross_df.groupby(["细分岗位类别", "经验年限分组"], as_index=False)
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        高薪岗位数量=("高薪标记", "sum"),
    )
)

category_total = cross_analysis.groupby("细分岗位类别")["职位数量"].transform("sum")
cross_analysis["岗位类别内占比"] = cross_analysis["职位数量"] / category_total * 100

experience_total = cross_analysis.groupby("经验年限分组")["职位数量"].transform("sum")
cross_analysis["经验组内占比"] = cross_analysis["职位数量"] / experience_total * 100

cross_analysis["高薪岗位占比"] = cross_analysis["高薪岗位数量"] / cross_analysis["职位数量"] * 100

numeric_columns = ["平均年薪", "中位数年薪", "平均需求评分", "岗位类别内占比", "经验组内占比", "高薪岗位占比"]
cross_analysis[numeric_columns] = cross_analysis[numeric_columns].round(2)

# 必须与特征工程中生成的标签完全一致
experience_order = [
    "入门级（0-2年）",
    "中级（3-5年）",
    "高级（6-9年）",
    "首席（10年以上）"
]

# 检查实际标签是否全部包含在排序规则中
actual_experience_groups = (
    cross_analysis["经验年限分组"]
    .dropna()
    .unique()
    .tolist()
)

unexpected_groups = [
    group for group in actual_experience_groups
    if group not in experience_order
]

if unexpected_groups:
    raise ValueError(
        f"发现未定义的经验分组标签：{unexpected_groups}"
    )

# 转换为有序分类变量
cross_analysis["经验年限分组"] = pd.Categorical(
    cross_analysis["经验年限分组"],
    categories=experience_order,
    ordered=True
)

# 排序
cross_analysis = (
    cross_analysis
    .sort_values(
        ["细分岗位类别", "经验年限分组"]
    )
    .reset_index(drop=True)
)

# 检查转换后是否出现新的缺失值
if cross_analysis["经验年限分组"].isnull().any():
    raise ValueError("经验年限分组排序后出现NaN，请检查标签。")

output_path = OUTPUT_DIR / "岗位类别与经验年限交叉分析.csv"
cross_analysis.to_csv(output_path, index=False, encoding="utf-8-sig")

print("\n【岗位类别 × 经验年限交叉分析】")
print(cross_analysis.to_string(index=False))
print("\n交叉分析职位总数：", cross_df["职位ID"].nunique())
print("交叉分析组合数量：", len(cross_analysis))
print("结果已导出：", output_path)

# ============================================================
# 12. 时间维度分析模块
# ============================================================
print("\n" + "=" * 65)
print("时间维度分析")
print("=" * 65)

time_df = df.copy()
time_df["发布时间"] = pd.to_datetime(time_df["发布时间"], errors="coerce")
invalid_time_count = time_df["发布时间"].isna().sum()

print("\n【时间数据检查】")
print(f"总职位数：{len(time_df)}")
print(f"发布时间缺失或无法解析数量：{invalid_time_count}")
if invalid_time_count > 0:
    raise ValueError("发布时间存在缺失或无法解析的数据，请检查原始数据。")

time_df["发布年份"] = time_df["发布时间"].dt.year
time_df["发布月份"] = time_df["发布时间"].dt.month
time_df["年月"] = time_df["发布时间"].dt.to_period("M").astype(str)
time_df["年份季度"] = time_df["发布时间"].dt.to_period("Q").astype(str)

print(f"最早发布时间：{time_df['发布时间'].min()}")
print(f"最晚发布时间：{time_df['发布时间'].max()}")
print(f"覆盖月份数量：{time_df['年月'].nunique()}")

monthly_analysis = (
    time_df.groupby("年月")
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
        高薪岗位数量=("是否高薪岗位", "sum"),
        高薪岗位占比=("是否高薪岗位", "mean"),
    )
    .reset_index()
)
monthly_analysis["职位占比"] = monthly_analysis["职位数量"] / time_df["职位ID"].nunique() * 100
monthly_analysis["高薪岗位占比"] *= 100
monthly_analysis = monthly_analysis.sort_values("年月")

print("\n【月度招聘趋势分析】")
print(monthly_analysis.round(2).to_string(index=False))

yearly_analysis = (
    time_df.groupby("发布年份")
    .agg(
        职位数量=("职位ID", "nunique"),
        覆盖月份数=("年月", "nunique"),
        最早发布时间=("发布时间", "min"),
        最晚发布时间=("发布时间", "max"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
        高薪岗位数量=("是否高薪岗位", "sum"),
        高薪岗位占比=("是否高薪岗位", "mean"),
    )
    .reset_index()
)
yearly_analysis["高薪岗位占比"] *= 100
yearly_analysis = yearly_analysis.sort_values("发布年份")

print("\n【年度招聘情况分析】")
print(yearly_analysis.round(2).to_string(index=False))

quarterly_analysis = (
    time_df.groupby("年份季度")
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        中位数年薪=("年薪_美元", "median"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
    )
    .reset_index()
)
quarterly_analysis = quarterly_analysis.sort_values("年份季度")

print("\n【年份与季度招聘趋势分析】")
print(quarterly_analysis.round(2).to_string(index=False))

month_analysis = (
    time_df.groupby("发布月份")
    .agg(
        职位数量=("职位ID", "nunique"),
        平均年薪=("年薪_美元", "mean"),
        平均需求评分=("市场需求评分", "mean"),
        平均同比增长率=("同比需求增长率", "mean"),
        平均福利评分=("福利评分", "mean"),
    )
    .reset_index()
)
month_analysis = month_analysis.sort_values("发布月份")

print("\n【不同月份招聘情况分析】")
print(month_analysis.round(2).to_string(index=False))

monthly_analysis.to_csv(OUTPUT_DIR / "月度招聘趋势分析.csv", index=False, encoding="utf-8-sig")
yearly_analysis.to_csv(OUTPUT_DIR / "年度招聘情况分析.csv", index=False, encoding="utf-8-sig")
quarterly_analysis.to_csv(OUTPUT_DIR / "季度招聘趋势分析.csv", index=False, encoding="utf-8-sig")
month_analysis.to_csv(OUTPUT_DIR / "不同月份招聘情况分析.csv", index=False, encoding="utf-8-sig")

# 导出总体概况结果
overall_summary.to_csv(OUTPUT_DIR / "招聘市场总体指标.csv", index=False, encoding="utf-8-sig")
category_analysis.to_csv(OUTPUT_DIR / "岗位类别分析.csv", index=False, encoding="utf-8-sig")
country_analysis.to_csv(OUTPUT_DIR / "国家分布分析.csv", index=False, encoding="utf-8-sig")
work_mode_analysis.to_csv(OUTPUT_DIR / "工作模式分析.csv", index=False, encoding="utf-8-sig")

# ============================================================
# 13. 数值因素与薪资相关性分析
# ============================================================
print("\n" + "=" * 65)
print("数值因素与薪资相关性分析")
print("=" * 65)

target_column = "年薪_美元"
factor_columns = [
    "所需经验年限", "市场需求评分", "同比需求增长率",
    "福利评分", "AI技能薪资溢价百分比",
]
required_columns = [target_column] + factor_columns
missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    raise ValueError(f"薪资相关性分析缺少字段：{missing_columns}")

correlation_df = df[required_columns].copy()
for col in required_columns:
    correlation_df[col] = pd.to_numeric(correlation_df[col], errors="coerce")

correlation_results = []
for factor in factor_columns:
    valid_data = correlation_df[[target_column, factor]].dropna()
    sample_count = len(valid_data)
    if sample_count < 2:
        raise ValueError(f"{factor}有效样本不足，无法计算相关系数。")

    pearson_corr = valid_data[target_column].corr(valid_data[factor], method="pearson")
    spearman_corr = valid_data[target_column].corr(valid_data[factor], method="spearman")

    correlation_results.append({
        "分析因素": factor,
        "有效样本数": sample_count,
        "Pearson相关系数": pearson_corr,
        "Spearman相关系数": spearman_corr,
    })

salary_correlation = pd.DataFrame(correlation_results)
salary_correlation["相关系数绝对值"] = salary_correlation["Spearman相关系数"].abs()
salary_correlation = (
    salary_correlation
    .sort_values("相关系数绝对值", ascending=False)
    .drop(columns="相关系数绝对值")
    .reset_index(drop=True)
)
salary_correlation[["Pearson相关系数", "Spearman相关系数"]] = (
    salary_correlation[["Pearson相关系数", "Spearman相关系数"]].round(4)
)

print("\n【数值因素与年薪相关性分析】")
print(salary_correlation.to_string(index=False))

output_path = OUTPUT_DIR / "数值因素与薪资相关性分析.csv"
salary_correlation.to_csv(output_path, index=False, encoding="utf-8-sig")
print("\n结果已导出：", output_path)

# ============================================================
# 14. 分类因素与薪资差异检验
# ============================================================
print("\n" + "=" * 65)
print("分类因素与薪资差异检验")
print("=" * 65)

salary_column = "年薪_美元"
categorical_factors = [
    "最低教育水平", "公司规模", "行业", "细分岗位类别",
    "工作模式", "是否高级岗位", "是否远程友好", "是否涉及LLM",
]

required_columns = [salary_column] + categorical_factors
missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    raise ValueError(f"分类薪资分析缺少字段：{missing_columns}")

salary_test_df = df[required_columns].copy()
salary_test_df[salary_column] = pd.to_numeric(salary_test_df[salary_column], errors="coerce")

salary_group_results = []
salary_test_results = []

for factor in categorical_factors:
    temp_df = salary_test_df[[factor, salary_column]].dropna().copy()
    temp_df[factor] = temp_df[factor].astype(str)
    grouped = temp_df.groupby(factor, observed=True)

    group_values = []
    for group_name, group_data in grouped:
        salary_values = group_data[salary_column].values
        group_values.append(salary_values)
        salary_group_results.append({
            "分析因素": factor,
            "类别": group_name,
            "职位数量": len(salary_values),
            "平均年薪": salary_values.mean(),
            "中位数年薪": pd.Series(salary_values).median(),
            "薪资标准差": pd.Series(salary_values).std(),
        })

    group_count = len(group_values)
    sample_count = len(temp_df)
    if group_count < 2:
        print(f"{factor}：有效类别不足，跳过检验。")
        continue

    if group_count == 2:
        u_statistic, p_value = stats.mannwhitneyu(
            group_values[0], group_values[1],
            alternative="two-sided", method="auto",
        )
        n1 = len(group_values[0])
        n2 = len(group_values[1])
        effect_size = 2 * u_statistic / (n1 * n2) - 1
        method_name = "Mann-Whitney U检验"
        effect_name = "秩二列相关系数"
    else:
        h_statistic, p_value = stats.kruskal(*group_values)
        effect_size = max(0, (h_statistic - group_count + 1) / (sample_count - group_count))
        method_name = "Kruskal-Wallis检验"
        effect_name = "Epsilon-squared"
        u_statistic = h_statistic

    salary_test_results.append({
        "分析因素": factor,
        "类别数量": group_count,
        "有效样本数": sample_count,
        "检验方法": method_name,
        "统计量": u_statistic,
        "原始p值": p_value,
        "效应量名称": effect_name,
        "效应量": effect_size,
    })


def holm_adjust(p_values):
    p_values = list(p_values)
    total = len(p_values)
    sorted_indices = sorted(range(total), key=lambda i: p_values[i])
    adjusted = [0.0] * total
    previous_value = 0.0
    for rank, index in enumerate(sorted_indices):
        value = (total - rank) * p_values[index]
        value = min(1.0, value)
        value = max(previous_value, value)
        adjusted[index] = value
        previous_value = value
    return adjusted


salary_test_result_df = pd.DataFrame(salary_test_results)
salary_test_result_df["Holm校正p值"] = holm_adjust(salary_test_result_df["原始p值"])
salary_test_result_df["是否显著"] = (salary_test_result_df["Holm校正p值"] < 0.05).map({True: "是", False: "否"})
salary_test_result_df[["统计量", "原始p值", "Holm校正p值", "效应量"]] = (
    salary_test_result_df[["统计量", "原始p值", "Holm校正p值", "效应量"]].round(4)
)

salary_group_result_df = pd.DataFrame(salary_group_results)
salary_group_result_df[["平均年薪", "中位数年薪", "薪资标准差"]] = (
    salary_group_result_df[["平均年薪", "中位数年薪", "薪资标准差"]].round(2)
)

print("\n【分类因素薪资分组描述统计】")
print(salary_group_result_df.to_string(index=False))
print("\n【分类因素薪资差异检验】")
print(salary_test_result_df.to_string(index=False))

salary_group_result_df.to_csv(OUTPUT_DIR / "分类因素薪资分组描述.csv", index=False, encoding="utf-8-sig")
salary_test_result_df.to_csv(OUTPUT_DIR / "分类因素薪资差异检验.csv", index=False, encoding="utf-8-sig")

# ============================================================
# 15. 输出验收结果
# ============================================================
print("\n" + "=" * 65)
print("招聘市场总体概况分析完成")
print("=" * 65)
print(f"职位数量：{job_count}")
print(f"岗位类别数量：{len(category_analysis)}")
print(f"国家数量：{len(country_analysis)}")
print(f"工作模式数量：{len(work_mode_analysis)}")
print(f"\n分析结果保存目录：{OUTPUT_DIR}")
print("\n本次生成文件：")
for file_path in sorted(OUTPUT_DIR.glob("*.csv")):
    print(file_path.name)