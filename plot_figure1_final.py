import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import Patch
import os

# ================= 配置区域 =================
# 自动寻找输入文件（兼容 .xlsx 和 .csv）
heat_files = ['gene_presence_heatmap.xlsx', 'gene_presence_heatmap.xlsx - Sheet1.csv']
detail_files = ['00_Final_Results/6_ResGene_Detailed.tab', '6_ResGene_Detailed.tab']

output_file = 'Figure1_Stratified_Heatmap.png'
# ===========================================

print("🚀 正在启动绘图程序...")

# 1. 智能加载数据
heat_file = next((f for f in heat_files if os.path.exists(f)), None)
detail_file = next((f for f in detail_files if os.path.exists(f)), None)

if not heat_file or not detail_file:
    print(f"❌ 错误：找不到数据文件！\n请确保目录中有以下文件之一: {heat_files}\n以及: {detail_files}")
    exit()

print(f"✅ 读取矩阵文件: {heat_file}")
print(f"✅ 读取详情文件: {detail_file}")

# 读取数据
if heat_file.endswith('.csv'):
    df_heat = pd.read_csv(heat_file, index_col=0)
else:
    df_heat = pd.read_excel(heat_file, index_col=0)
    
df_detail = pd.read_csv(detail_file, sep='\t')

# 2. 数据清洗函数
def clean_name(name):
    name = str(name).split('/')[-1]
    for s in ['.fna', '.fasta', '_genomic', '.csv', '.xlsx']: 
        name = name.replace(s, '')
    return name

df_heat.index = df_heat.index.map(clean_name)
df_detail['#FILE'] = df_detail['#FILE'].map(clean_name)
df_heat = df_heat.fillna(0).astype(int)

# 3. 核心逻辑：找出携带 tet(B) 的菌株
tetB_strains = df_detail[df_detail['GENE'].str.contains('tet\(B\)', na=False, regex=True)]['#FILE'].unique()
print(f"🔍 发现 {len(tetB_strains)} 株携带 tet(B) 的核心菌株。")

# 4. 数据拆分 (Focus Group vs Background Group)
df_focus = df_heat.loc[df_heat.index.isin(tetB_strains)].copy()
df_background = df_heat.loc[~df_heat.index.isin(tetB_strains)].copy()

# 5. 排序优化
# 组内按耐药基因总数排序
for df in [df_focus, df_background]:
    df['sum'] = df.sum(axis=1)
    df.sort_values('sum', ascending=False, inplace=True)
    df.drop(columns='sum', inplace=True)

# 基因列排序：tet(B)放第一，其他按字母或逻辑排序
cols = list(df_heat.columns)
# 尝试把 tet(B), tet(34), tet(35) 移到前面
priority = ['tet(B)', 'tet(34)', 'tet(35)']
sorted_cols = [c for c in priority if c in cols] + [c for c in cols if c not in priority]
df_focus = df_focus[sorted_cols]
df_background = df_background[sorted_cols]

# 6. 绘图布局 (上下两层)
# 高度比：Focus组给多点空间显示名字，Background组压缩
fig = plt.figure(figsize=(10, 14)) 
gs = gridspec.GridSpec(2, 1, height_ratios=[len(df_focus)*0.8, len(df_background)*0.15], hspace=0.15)

cmap = ['#F5F5F5', '#B22222'] # 象牙白 vs 砖红

# --- 上半部分：核心组 (显示名字) ---
ax0 = plt.subplot(gs[0])
sns.heatmap(df_focus, cmap=cmap, cbar=False, linewidths=1, linecolor='white',
            yticklabels=True, xticklabels=False, ax=ax0)
ax0.set_title('Group A: tet(B)-Positive Strains (Focus)', loc='left', fontsize=14, weight='bold', pad=10)
ax0.set_ylabel('')
plt.setp(ax0.get_yticklabels(), rotation=0, fontsize=9)

# --- 下半部分：背景组 (隐藏名字) ---
ax1 = plt.subplot(gs[1])
sns.heatmap(df_background, cmap=cmap, cbar=False, linewidths=0.1, linecolor='white',
            yticklabels=False, xticklabels=True, ax=ax1)
ax1.set_title(f'Group B: Background Strains (n={len(df_background)})', loc='left', fontsize=12, pad=10)
ax1.set_ylabel('Others', fontsize=10)
plt.setp(ax1.get_xticklabels(), rotation=45, ha='right', fontsize=11, weight='bold')

# 图例
legend_elements = [Patch(facecolor='#F5F5F5', edgecolor='gray', label='Absent'),
                   Patch(facecolor='#B22222', edgecolor='gray', label='Present')]
ax0.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(1.01, 1), title="Status", frameon=False)

# 保存
plt.tight_layout()
plt.savefig(output_file, dpi=300, bbox_inches='tight')
print(f"✅ 绘图完成！图片已保存为: {output_file}")