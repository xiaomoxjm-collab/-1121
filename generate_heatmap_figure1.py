#!/usr/bin/env python3
"""
Generate a Nature-style resistance gene distribution heatmap (Figure 1)
Author: Generated for Graduation Project
Description: Creates a grouped heatmap with tet(B)-carrying strains highlighted
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import ListedColormap
import seaborn as sns
import os

# Set up matplotlib for publication-quality figures
plt.rcParams['font.family'] = 'Arial'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.linewidth'] = 0.8

print("=" * 60)
print("Generating Resistance Gene Distribution Heatmap (Figure 1)")
print("=" * 60)

# ============================================
# 自动检测运行环境并设置正确的路径
# ============================================
import platform
import sys

# 获取脚本所在目录作为基础路径
script_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = script_dir  # 脚本在 d:\Graduation_Project 目录下

print(f"工作目录: {base_dir}")

# ============================================
# 1. 读取详细耐药基因数据以找出携带 tet(B) 的菌株
# ============================================
print("\n1. 读取 6_ResGene_Detailed.tab 识别 tet(B) 菌株...")

detailed_file = os.path.join(base_dir, '00_Final_Results', '6_ResGene_Detailed.tab')
detailed_df = pd.read_csv(
    detailed_file,
    sep='\t',
    comment='#',
    names=['FILE', 'SEQUENCE', 'START', 'END', 'GENE', 'COVERAGE', 
           'COVERAGE_MAP', 'GAPS', '%COVERAGE', '%IDENTITY', 'DATABASE', 'ACCESSION']
)

# 提取菌株名（从文件路径中）
def extract_strain_name(file_path):
    basename = os.path.basename(str(file_path))
    name = basename.replace('_genomic.fna', '').replace('.fna', '')
    return name

detailed_df['Strain'] = detailed_df['FILE'].apply(extract_strain_name)

# 找出携带 tet(B) 的菌株
tetB_strains = detailed_df[detailed_df['GENE'] == 'tet(B)']['Strain'].unique().tolist()
print(f"   发现 {len(tetB_strains)} 个携带 tet(B) 的菌株")

# ============================================
# 2. 读取热图矩阵数据
# ============================================
print("\n2. 读取 gene_presence_heatmap.xlsx...")

heatmap_file = os.path.join(base_dir, 'gene_presence_heatmap.xlsx')
df = pd.read_excel(heatmap_file, index_col=0)

# 简化菌株名
df.index = [str(i).split('/')[-1].replace('_genomic.fna', '').replace('.fna', '') for i in df.index]

print(f"   矩阵大小: {df.shape[0]} 菌株 x {df.shape[1]} 基因")
print(f"   基因列表: {list(df.columns)}")

# 数据清洗
df = df.fillna(0).astype(int)

# ============================================
# 3. 分组：Group A (tet(B)+) vs Group B (tet(B)-)
# ============================================
print("\n3. 将菌株分为两组...")

# 匹配 tet(B) 菌株
heatmap_strains = list(df.index)
group_a_strains = []
group_b_strains = []

for strain in heatmap_strains:
    is_tetB = False
    for tetB_s in tetB_strains:
        # 通过 GCF 编号匹配
        if 'GCF_' in strain and 'GCF_' in tetB_s:
            parts_strain = strain.split('_')
            parts_tetB = tetB_s.split('_')
            if len(parts_strain) >= 2 and len(parts_tetB) >= 2:
                if parts_strain[0] == parts_tetB[0] and parts_strain[1] == parts_tetB[1]:
                    is_tetB = True
                    break
        if strain == tetB_s or strain in tetB_s or tetB_s in strain:
            is_tetB = True
            break
    
    if is_tetB:
        group_a_strains.append(strain)
    else:
        group_b_strains.append(strain)

print(f"   Group A (tet(B)+): {len(group_a_strains)} 菌株")
print(f"   Group B (tet(B)-): {len(group_b_strains)} 菌株")

# ============================================
# 4. 固定基因顺序
# ============================================
print("\n4. 重排列基因顺序...")

# 期望的基因顺序
gene_order_priority = ['tet(B)', 'tet(34)', 'tet(35)', 'blaCARB', 'qnrVC6', 'qnrVC5', 'qnrS5', 'blaCTX-M']

actual_columns = list(df.columns)
ordered_columns = []

for g in gene_order_priority:
    if g in actual_columns and g not in ordered_columns:
        ordered_columns.append(g)
    else:
        for col in actual_columns:
            if g in col and col not in ordered_columns:
                ordered_columns.append(col)

# 添加未匹配的列
for col in actual_columns:
    if col not in ordered_columns:
        ordered_columns.append(col)

df = df[ordered_columns]
print(f"   基因顺序: {list(df.columns)}")

# ============================================
# 5. 分组并排序
# ============================================
print("\n5. 组内按耐药基因数量降序排序...")

# Group A
group_a_df = df.loc[group_a_strains].copy()
group_a_df['total'] = group_a_df.sum(axis=1)
group_a_df = group_a_df.sort_values('total', ascending=False)
group_a_df = group_a_df.drop('total', axis=1)

# Group B
group_b_df = df.loc[group_b_strains].copy()
group_b_df['total'] = group_b_df.sum(axis=1)
group_b_df = group_b_df.sort_values('total', ascending=False)
group_b_df = group_b_df.drop('total', axis=1)

# ============================================
# 6. 创建 Nature 风格热图
# ============================================
print("\n6. 绘制热图...")

# 颜色定义
color_absence = '#F5F5F5'  # 浅灰色 (0)
color_presence_main = '#B22222'  # 砖红色 (1) - Group A
color_presence_bg = '#D3D3D3'  # 浅灰色 (1) - Group B

cmap_main = ListedColormap([color_absence, color_presence_main])
cmap_bg = ListedColormap([color_absence, color_presence_bg])

n_genes = len(df.columns)
n_group_a = len(group_a_df)
n_group_b = len(group_b_df)

# 计算图像尺寸
cell_width = 0.8  # 每个基因的宽度
cell_height_a = 0.4  # Group A 每行高度
cell_height_b = 0.08  # Group B 每行高度（压缩）

fig_width = n_genes * cell_width + 4  # 加上标签空间
group_a_height = n_group_a * cell_height_a
group_b_height = max(n_group_b * cell_height_b, 2)
fig_height = group_a_height + group_b_height + 2

# 创建图形
fig = plt.figure(figsize=(fig_width, fig_height))

# GridSpec 布局
gs = gridspec.GridSpec(2, 1, 
                       height_ratios=[n_group_a, max(n_group_b * 0.2, 3)],
                       hspace=0.15)

# ---- Group A: tet(B)+ 菌株 ----
ax1 = fig.add_subplot(gs[0])

im1 = ax1.imshow(group_a_df.values, aspect='equal', cmap=cmap_main, vmin=0, vmax=1)

# 添加网格线
ax1.set_xticks(np.arange(-0.5, n_genes, 1), minor=True)
ax1.set_yticks(np.arange(-0.5, n_group_a, 1), minor=True)
ax1.grid(which='minor', color='white', linewidth=1)
ax1.tick_params(which='minor', size=0)

# 设置标签
ax1.set_xticks(np.arange(n_genes))
ax1.set_xticklabels(group_a_df.columns, rotation=45, ha='right', fontsize=10, fontweight='bold')
ax1.set_yticks(np.arange(n_group_a))
ax1.set_yticklabels(group_a_df.index, fontsize=8)

ax1.set_title('Group A: tet(B)-positive strains (n={})'.format(n_group_a), 
              fontsize=12, fontweight='bold', loc='left', pad=10)

for spine in ax1.spines.values():
    spine.set_visible(False)

# 移除顶部x轴刻度（只在底部显示基因名）
ax1.tick_params(top=False, labeltop=False)

# ---- Group B: tet(B)- 菌株 ----
ax2 = fig.add_subplot(gs[1])

im2 = ax2.imshow(group_b_df.values, aspect='auto', cmap=cmap_bg, vmin=0, vmax=1)

# 添加网格线
ax2.set_xticks(np.arange(-0.5, n_genes, 1), minor=True)
ax2.set_yticks(np.arange(-0.5, n_group_b, 1), minor=True)
ax2.grid(which='minor', color='white', linewidth=0.5)
ax2.tick_params(which='minor', size=0)

# 隐藏 y 轴标签（菌株名）
ax2.set_yticks([])
ax2.set_yticklabels([])

# 设置 x 轴标签
ax2.set_xticks(np.arange(n_genes))
ax2.set_xticklabels(group_a_df.columns, rotation=45, ha='right', fontsize=10, fontweight='bold')

ax2.set_title('Group B: tet(B)-negative strains (n={})'.format(n_group_b), 
              fontsize=12, fontweight='bold', loc='left', pad=10)

for spine in ax2.spines.values():
    spine.set_visible(False)

# ============================================
# 7. 添加图例
# ============================================
from matplotlib.patches import Patch

legend_elements = [
    Patch(facecolor=color_presence_main, edgecolor='black', linewidth=0.5, label='Gene Present'),
    Patch(facecolor=color_absence, edgecolor='black', linewidth=0.5, label='Gene Absent')
]
fig.legend(handles=legend_elements, loc='upper right', frameon=True, fontsize=10, 
           bbox_to_anchor=(0.98, 0.98))

# ============================================
# 8. 保存图片
# ============================================
plt.tight_layout()

output_png = os.path.join(base_dir, 'Figure1_ResGene_Heatmap.png')
output_pdf = os.path.join(base_dir, 'Figure1_ResGene_Heatmap.pdf')

plt.savefig(output_png, dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig(output_pdf, dpi=300, bbox_inches='tight', facecolor='white')

print(f"\n✅ 图片已保存:")
print(f"   PNG: {output_png}")
print(f"   PDF: {output_pdf}")

print("\n" + "=" * 60)
print("热图生成完成！")
print("=" * 60)

plt.close()
