# AI 职位招聘数据分析

基于 AI 职位招聘数据完成数据探索、质量检查、清洗、特征工程、技能拆分映射、招聘市场统计分析，并通过 Power BI 展示分析结果。

## 项目流程

```text
原始数据 data/ai_jobs_market.csv
  -> 数据探索与质量检查
  -> 数据清洗
  -> 职位特征工程
  -> 招聘需求/薪资特征加工
  -> 技能拆分与映射
  -> 市场分析与统计检验
  -> MySQL 数据存储 / SQL 查询分析
  -> Power BI 可视化
```

## 目录结构

- `data/`：原始招聘数据，保留原始文件名。
- `scripts/数据清洗/`：`data_profile.py`、`data_quality_check.py`、`data_clean.py`。
- `scripts/特征工程/`：`job_feature_engineering.py`、`analysis_feature_engineering.py`。
- `scripts/技能处理/`：`skill_processing.py`。
- `scripts/市场分析/`：`market_analysis.py`。
- `scripts/辅助检查/`：`cheack.py`（原有辅助检查脚本，保留并改为相对路径）。
- `output/`：清洗数据、特征工程数据、技能关联/维度表、数据质量输出及市场分析结果。
- `sql/ai_jobs_analysis.sql`：原 SQL 文件，保留原始文件名及内容。
- `powerbi/AI Job Market Analytics Dashboard.pbix`：原 Power BI 文件，保留原始文件名。

## Python 脚本执行顺序

在项目根目录或任意工作目录均可执行，脚本通过 `__file__` 定位项目根目录：

1. `python scripts/数据清洗/data_profile.py`
2. `python scripts/数据清洗/data_quality_check.py`
3. `python scripts/数据清洗/data_clean.py`
4. `python scripts/特征工程/job_feature_engineering.py`
5. `python scripts/特征工程/analysis_feature_engineering.py`
6. `python scripts/技能处理/skill_processing.py`
7. `python scripts/市场分析/market_analysis.py`
8. `python scripts/辅助检查/cheack.py`（可选的结果抽查）

建议环境：Python 3、pandas、scipy。按本机环境安装脚本所需依赖。

## 数据与 Power BI

- 原始数据、输出 CSV 的文件名保持原样。
- Power BI 文件本身未改动。若连接本机 MySQL，换电脑后需要重新配置数据源和凭据。
- 发布公开仓库前，请确认原始数据集的许可证允许公开再分发。

## SQL 文件说明

`sql/ai_jobs_analysis.sql` 是从原项目直接保留的 SQL 文件，未改写、未替换、未另造 INSERT 文件。请以文件本身内容为准；如果另有包含业务查询分析语句的 SQL 文件未包含在原始压缩包，请单独补充后再纳入仓库。

## 路径调整说明

因 Python 脚本移动到了 `scripts/` 子目录，脚本中的项目根目录定位已统一改为基于 `Path(__file__).resolve().parents[2]`。数据输入路径和输出路径仍以项目根目录为基准。`market_analysis.py` 的分析结果输出路径同步调整为 `output/数据分析/`，与仓库内分析结果统一。`cheack.py` 原先的个人电脑绝对路径已改为项目相对路径。
