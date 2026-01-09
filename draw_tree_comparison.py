#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
树可视化对比脚本
用于对比物种树和基因树的拓扑结构，判断水平转移
"""

import os
import sys
from Bio import Phylo
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt

def draw_tree_comparison():
    """绘制物种树和基因树的对比图"""
    
    # 文件路径
    species_tree_path = "Final_Species_Tree.tree"
    gene_tree_path = "gene_tree_results/tetB_tree.treefile"
    output_path = "00_Final_Results/Preview_Tree_Comparison.png"
    
    # 创建输出目录（如果不存在）
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # 创建图形
    fig = plt.figure(figsize=(20, 12))
    
    species_tree_exists = os.path.exists(species_tree_path)
    
    if species_tree_exists:
        # 如果两个树都存在，左右并排显示
        ax1 = fig.add_subplot(1, 2, 1)
        ax2 = fig.add_subplot(1, 2, 2)
        
        try:
            # 读取物种树
            species_tree = Phylo.read(species_tree_path, "newick")
            
            # 绘制物种树
            Phylo.draw(species_tree, axes=ax1, do_show=False)
            ax1.set_title("Species Tree (物种树)", fontsize=14, fontweight='bold')
            ax1.axis('off')
        except Exception as e:
            print(f"Warning: 无法绘制物种树: {e}")
            ax1.text(0.5, 0.5, f"Species Tree\nLoading Error:\n{str(e)}", 
                    ha='center', va='center', fontsize=12, 
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax1.set_title("Species Tree (Error)", fontsize=14)
            ax1.axis('off')
        
        try:
            # 读取基因树
            gene_tree = Phylo.read(gene_tree_path, "newick")
            
            # 绘制基因树
            Phylo.draw(gene_tree, axes=ax2, do_show=False)
            ax2.set_title("Gene Tree (tetB基因树)", fontsize=14, fontweight='bold')
            ax2.axis('off')
        except Exception as e:
            print(f"Warning: 无法绘制基因树: {e}")
            ax2.text(0.5, 0.5, f"Gene Tree\nLoading Error:\n{str(e)}", 
                    ha='center', va='center', fontsize=12,
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax2.set_title("Gene Tree (Error)", fontsize=14)
            ax2.axis('off')
            
    else:
        # 如果只有基因树，只显示基因树
        ax = fig.add_subplot(1, 1, 1)
        
        try:
            # 读取基因树
            gene_tree = Phylo.read(gene_tree_path, "newick")
            
            # 绘制基因树
            Phylo.draw(gene_tree, axes=ax, do_show=False)
            ax.set_title("Gene Tree (tetB基因树) - Species Tree Not Found", 
                        fontsize=14, fontweight='bold')
            ax.axis('off')
            
            # 添加说明文字
            fig.text(0.5, 0.02, 
                    "Note: Species tree file (Final_Species_Tree.tree) was not found. Only gene tree is displayed.",
                    ha='center', fontsize=10, style='italic', color='gray')
        except Exception as e:
            print(f"Error: 无法绘制基因树: {e}")
            ax.text(0.5, 0.5, f"Gene Tree\nLoading Error:\n{str(e)}", 
                   ha='center', va='center', fontsize=12,
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax.set_title("Gene Tree (Error)", fontsize=14)
            ax.axis('off')
    
    # 设置总标题
    fig.suptitle("Tree Comparison: Species Tree vs Gene Tree (tetB)", 
                fontsize=16, fontweight='bold', y=0.98)
    
    # 调整布局
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    
    # 保存图片
    try:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Success: 树对比图已保存到 {output_path}")
    except Exception as e:
        print(f"Error: 保存图片时出错: {e}")
        sys.exit(1)
    
    plt.close()

if __name__ == "__main__":
    draw_tree_comparison()

