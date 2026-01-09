import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

# 1. 设置文件路径 (请确保文件名与 D 盘中一致)
input_file = 'gene_presence_heatmap.xlsx' 
output_png = 'Figure1_Heatmap_Final.png'

print(f"开始读取数据: {input_file}")

# 2. 读取数据
df = pd.read_excel(input_file, index_col=0)

# 3. 数据清洗：简化菌株名，只保留 GCF 编号
df.index = [str(i).split('/')[-1].replace('_genomic.fna', '').replace('.fna', '') for i in df.index]

# 4. 数据预处理
df = df.fillna(0).astype(int)
df['sum'] = df.sum(axis=1)
df = df.sort_values(by='sum', ascending=False).drop(columns='sum')

# 将 tet(B) 放在首位展示
if 'tet(B)' in df.columns:
    cols = ['tet(B)'] + [c for c in df.columns if c != 'tet(B)']
    df = df[cols]

# 5. 绘图设置 (30是高度，如果觉得挤，可以改成40或50)
plt.figure(figsize=(12, 30)) 
cmap = ListedColormap(['#F5F5F5', '#C0392B']) # 浅灰 vs 深红

print("正在生成高清热图...")
sns.heatmap(df, cmap=cmap, cbar=False, linewidths=0.5, linecolor='white', yticklabels=True)

# 6. 美化修饰
plt.title('Distribution of AMR Genes in 191 Vibrio Strains', fontsize=18, weight='bold')
plt.xticks(rotation=45, ha='right', fontsize=10)
plt.yticks(fontsize=7) # 191个菌株，字号不能太大
plt.tight_layout()

# 7. 保存
plt.savefig(output_png, dpi=300, bbox_inches='tight')
print(f"✅ 大功告成！图片已保存为: {output_png}")