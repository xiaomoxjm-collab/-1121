import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os

# 1. 自动寻找文件 (处理文件名偏差)
possible_files = ['gene_presence_heatmap.xlsx', 'gene_presence_heatmap.xlsx - Sheet1.csv']
input_file = None

for f in possible_files:
    if os.path.exists(f):
        input_file = f
        break

if not input_file:
    print("❌ 错误：在当前目录下没找到数据文件！请确保你在 D:/Graduation_Project/ 运行。")
    exit()

print(f"✅ 找到文件: {input_file}，开始绘图...")

# 2. 读取数据
if input_file.endswith('.csv'):
    df = pd.read_csv(input_file, index_col=0)
else:
    df = pd.read_excel(input_file, index_col=0)

# 3. 数据预处理
df.index = [str(i).split('/')[-1].replace('_genomic.fna', '').replace('.fna', '') for i in df.index]
df = df.fillna(0).astype(int)

# 4. 尝试聚类绘图
try:
    print("🎨 正在生成聚类图...")
    # 如果数据太稀疏导致聚类失败，这里会报错，所以加个 try
    g = sns.clustermap(df, cmap=['#F5F5F5', '#B22222'], figsize=(10, 25), linewidths=0.2)
    g.savefig('Figure1_Beautiful_Final.png', dpi=300)
    print("🚀 绘图成功！请查看 Figure1_Beautiful_Final.png")
except Exception as e:
    print(f"❌ 聚类绘图失败，原因是: {e}")
    print("💡 备选方案：正在生成普通热图...")
    plt.figure(figsize=(10, 25))
    sns.heatmap(df, cmap=['#F5F5F5', '#B22222'], cbar=False)
    plt.savefig('Figure1_Simple_Heatmap.png')
    print("🚀 已生成普通热图作为备份。")