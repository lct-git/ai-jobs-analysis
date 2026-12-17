
from pathlib import Path
import pandas as pd

# 1. 读取数据
PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_DIR
    / "data"
    / "ai_jobs_market.csv"
)

df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 180)

print("=" * 70)
print("异常字段深入分析")
print("=" * 70)


# 2. 经验等级分布
print("\n【一、经验等级分布】")

print(
    df["经验等级"]
    .value_counts(dropna=False)
    .to_string()
)


# 3. 不同经验等级对应的实际经验年限
print("\n【二、经验等级与所需经验年限交叉分析】")

experience_table = pd.crosstab(
    df["经验等级"],
    df["所需经验年限"],
    margins=True
)

print(experience_table.to_string())


# 4. 不同经验等级的经验年限统计
print("\n【三、各经验等级的经验年限统计】")

experience_stats = (
    df.groupby("经验等级")["所需经验年限"]
    .agg(
        职位数量="count",
        平均经验年限="mean",
        最低经验年限="min",
        最高经验年限="max",
        中位数="median"
    )
    .round(2)
)

print(experience_stats.to_string())


# 5. 年薪与薪资上下限的统计
print("\n【四、薪资字段统计】")

salary_columns = [
    "年薪_美元",
    "薪资下限_美元",
    "薪资上限_美元"
]

print(
    df[salary_columns]
    .describe()
    .round(2)
    .to_string()
)


# 6. 年薪超出薪资上限的比例
print("\n【五、年薪与薪资上限关系】")

salary_result = pd.Series({
    "年薪低于薪资下限": (
        df["年薪_美元"] < df["薪资下限_美元"]
    ).sum(),

    "年薪处于薪资区间": (
        (df["年薪_美元"] >= df["薪资下限_美元"])
        & (df["年薪_美元"] <= df["薪资上限_美元"])
    ).sum(),

    "年薪高于薪资上限": (
        df["年薪_美元"] > df["薪资上限_美元"]
    ).sum()
})

print(salary_result.to_string())

print("\n对应比例：")
print(
    (salary_result / len(df) * 100)
    .round(2)
    .astype(str)
    .add("%")
    .to_string()
)


# 7. 检查薪资等级与年薪的对应关系
print("\n【六、薪资等级与年薪统计】")

salary_level_stats = (
    df.groupby("薪资等级")["年薪_美元"]
    .agg(
        职位数量="count",
        平均年薪="mean",
        最低年薪="min",
        最高年薪="max",
        中位数="median"
    )
    .round(2)
)

print(salary_level_stats.to_string())


# 8. 检查不同经验等级的薪资情况
print("\n【七、经验等级与年薪关系】")

level_salary_stats = (
    df.groupby("经验等级")["年薪_美元"]
    .agg(
        职位数量="count",
        平均年薪="mean",
        最低年薪="min",
        最高年薪="max"
    )
    .round(2)
)

print(level_salary_stats.to_string())


print("\n" + "=" * 70)
print("异常字段分析完成")
print("=" * 70)
