
from pathlib import Path
import pandas as pd

# ==========================================
# 1. 路径配置
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_DIR
    / "output"
    / "ai_jobs_market_clean.csv"
)

OUTPUT_DIR = PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BRIDGE_PATH = OUTPUT_DIR / "bridge_job_skills.csv"
SKILL_DIM_PATH = OUTPUT_DIR / "dim_skills.csv"


# ==========================================
# 2. 读取清洗后的职位数据
# ==========================================

df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

print("=" * 60)
print("职位技能字段拆分")
print("=" * 60)

print(f"原始职位数量：{len(df)}")


# ==========================================
# 3. 拆分技能字段
# ==========================================

skill_records = []

for _, row in df[["职位ID", "所需技能"]].iterrows():

    job_id = row["职位ID"]
    skill_text = row["所需技能"]

    if pd.isna(skill_text):
        continue

    # 按 | 拆分技能
    skills = str(skill_text).split("|")

    # 去除空格、空值和重复技能
    skills = list(dict.fromkeys(
        skill.strip()
        for skill in skills
        if skill.strip() and skill.strip() != "未知"
    ))

    # 建立职位与技能的关联
    for skill in skills:

        skill_records.append({
            "职位ID": job_id,
            "技能名称": skill
        })


# ==========================================
# 4. 生成职位技能关联表
# ==========================================

bridge_df = pd.DataFrame(
    skill_records,
    columns=["职位ID", "技能名称"]
)

# 再次去重，防止同一职位重复关联同一技能
bridge_df = bridge_df.drop_duplicates(
    subset=["职位ID", "技能名称"]
)

print("\n【技能拆分结果】")
print(f"技能关联记录数：{len(bridge_df)}")
print(f"涉及职位数量：{bridge_df['职位ID'].nunique()}")
print(f"不同技能数量：{bridge_df['技能名称'].nunique()}")


# ==========================================
# 5. 生成技能维度表
# ==========================================

skill_dim = (
    bridge_df[["技能名称"]]
    .drop_duplicates()
    .sort_values("技能名称")
    .reset_index(drop=True)
)

skill_dim.insert(
    0,
    "技能ID",
    range(1, len(skill_dim) + 1)
)

# ==========================================
# 5.1 技能类别映射
# ==========================================

skill_category_mapping = {
    # 编程语言与开发工具
    "APIs": "编程语言与开发工具",
    "C++": "编程语言与开发工具",
    "Git": "编程语言与开发工具",
    "Python": "编程语言与开发工具",

    # 数据工程与数据库
    "Airflow": "数据工程与数据库",
    "ETL": "数据工程与数据库",
    "Feature Stores": "数据工程与数据库",
    "SQL": "数据工程与数据库",
    "Spark": "数据工程与数据库",
    "Storage": "数据工程与数据库",
    "Vector DBs": "数据工程与数据库",
    "dbt": "数据工程与数据库",

    # 数据分析与统计研究
    "Advanced Statistics": "数据分析与统计研究",
    "Causal Inference": "数据分析与统计研究",
    "Data Analysis": "数据分析与统计研究",
    "Data Visualization": "数据分析与统计研究",
    "Mathematics": "数据分析与统计研究",
    "Research": "数据分析与统计研究",
    "Statistics": "数据分析与统计研究",

    # 机器学习与深度学习
    "BERT": "机器学习与深度学习",
    "CNNs": "机器学习与深度学习",
    "Deep Learning": "机器学习与深度学习",
    "ML": "机器学习与深度学习",
    "ML Algorithms": "机器学习与深度学习",
    "MLflow": "机器学习与深度学习",
    "NLP": "机器学习与深度学习",
    "Neural Networks": "机器学习与深度学习",
    "PyTorch": "机器学习与深度学习",
    "Scikit-learn": "机器学习与深度学习",
    "TensorFlow": "机器学习与深度学习",
    "Text Processing": "机器学习与深度学习",
    "Transformers": "机器学习与深度学习",

    # LLM与生成式AI
    "Diffusion Models": "LLM与生成式AI",
    "Embeddings": "LLM与生成式AI",
    "Fine-tuning": "LLM与生成式AI",
    "LLM Fine-tuning": "LLM与生成式AI",
    "LLMs": "LLM与生成式AI",
    "Prompt Design": "LLM与生成式AI",
    "Prompt Engineering": "LLM与生成式AI",
    "RAG": "LLM与生成式AI",
    "Tool Use": "LLM与生成式AI",

    # AI应用开发与集成
    "AutoGen": "AI应用开发与集成",
    "GenAI APIs": "AI应用开发与集成",
    "Hugging Face": "AI应用开发与集成",
    "LangChain": "AI应用开发与集成",
    "LLM APIs": "AI应用开发与集成",
    "LLM Integration": "AI应用开发与集成",
    "Search Systems": "AI应用开发与集成",

    # 云计算与DevOps
    "CI/CD": "云计算与DevOps",
    "Cloud": "云计算与DevOps",
    "Cloud (AWS/GCP/Azure)": "云计算与DevOps",
    "Docker": "云计算与DevOps",
    "Kubernetes": "云计算与DevOps",
    "Linux": "云计算与DevOps",
    "MLOps": "云计算与DevOps",

    # 系统架构与工程
    "CUDA": "系统架构与工程",
    "Deployment": "系统架构与工程",
    "Distributed Systems": "系统架构与工程",
    "Enterprise Architecture": "系统架构与工程",
    "GPU Computing": "系统架构与工程",
    "Monitoring": "系统架构与工程",
    "Networking": "系统架构与工程",
    "System Design": "系统架构与工程",
    "Testing": "系统架构与工程",

    # 计算机视觉与机器人
    "Computer Vision": "计算机视觉与机器人",
    "Control Systems": "计算机视觉与机器人",
    "Image Processing": "计算机视觉与机器人",
    "OpenCV": "计算机视觉与机器人",
    "Planning Systems": "计算机视觉与机器人",
    "ROS": "计算机视觉与机器人",
    "Simulation": "计算机视觉与机器人",
    "Vision-Language Models": "计算机视觉与机器人",

    # AI安全、治理与合规
    "AI Literacy": "AI安全、治理与合规",
    "AI Policy": "AI安全、治理与合规",
    "Auditing": "AI安全、治理与合规",
    "Cybersecurity": "AI安全、治理与合规",
    "EU AI Act": "AI安全、治理与合规",
    "Ethics Frameworks": "AI安全、治理与合规",
    "Legal Knowledge": "AI安全、治理与合规",
    "ML Security": "AI安全、治理与合规",
    "Red Teaming": "AI安全、治理与合规",
    "Risk Analysis": "AI安全、治理与合规",
    "Risk Assessment": "AI安全、治理与合规",
    "Risk Management": "AI安全、治理与合规",

    # 业务管理与通用能力
    "Agile": "业务管理与通用能力",
    "Business Analysis": "业务管理与通用能力",
    "Communication": "业务管理与通用能力",
    "Documentation": "业务管理与通用能力",
    "Leadership": "业务管理与通用能力",
    "Problem Solving": "业务管理与通用能力",
    "Product Strategy": "业务管理与通用能力",
    "Publishing": "业务管理与通用能力",
    "Stakeholder Mgmt": "业务管理与通用能力"
}

# 检查技能映射完整性
unclassified_skills = (
    set(skill_dim["技能名称"])
    - set(skill_category_mapping.keys())
)

extra_skills = (
    set(skill_category_mapping.keys())
    - set(skill_dim["技能名称"])
)

if unclassified_skills:
    raise ValueError(f"存在未分类技能：{sorted(unclassified_skills)}")

if extra_skills:
    raise ValueError(f"存在多余映射技能：{sorted(extra_skills)}")

# 增加技能类别
skill_dim["技能类别"] = skill_dim["技能名称"].map(
    skill_category_mapping
)

print("\n【技能分类统计】")
print(skill_dim["技能类别"].value_counts().to_string())

print("\n未分类技能数量：", skill_dim["技能类别"].isna().sum())
print("技能类别数量：", skill_dim["技能类别"].nunique())

print("\n【技能维度统计】")
print(f"技能种类数量：{len(skill_dim)}")

print("\n技能出现次数 TOP 15：")

skill_top = (
    bridge_df["技能名称"]
    .value_counts()
    .head(15)
)

print(skill_top.to_string())


# ==========================================
# 6. 导出数据
# ==========================================

bridge_df.to_csv(
    BRIDGE_PATH,
    index=False,
    encoding="utf-8-sig"
)

skill_dim.to_csv(
    SKILL_DIM_PATH,
    index=False,
    encoding="utf-8-sig"
)


# ==========================================
# 7. 输出验收结果
# ==========================================

print("\n" + "=" * 60)
print("技能字段拆分完成")
print("=" * 60)

print(f"职位技能关联表：{BRIDGE_PATH}")
print(f"技能维度表：{SKILL_DIM_PATH}")

print("\n关联表前10条记录：")
print(bridge_df.head(10).to_string(index=False))
