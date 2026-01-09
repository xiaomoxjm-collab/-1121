import matplotlib.pyplot as plt
from Bio import Phylo
import os

# 定义我们要检查的路径
files_to_check = {
    "Species Tree": "00_Final_Results/1_Species_Tree.tree",
    "Gene Tree": "00_Final_Results/2_Gene_Tree_tetB.tree"
}

print("--- 检查文件状态 ---")
for name, path in files_to_check.items():
    if os.path.exists(path):
        print(f"✅ {name} 已就位: {path}")
    else:
        print(f"❌ {name} 缺失！请检查 00_Final_Results 文件夹。")

# 开始绘图
fig, axes = plt.subplots(1, 2, figsize=(26, 12))

for i, (name, path) in enumerate(files_to_check.items()):
    if os.path.exists(path):
        try:
            tree = Phylo.read(path, "newick")
            Phylo.draw(tree, axes=axes[i], do_show=False)
            color = "blue" if "Species" in name else "red"
            axes[i].set_title(f"{i+1}. {name}", fontsize=22, color=color, pad=20)
        except Exception as e:
            axes[i].text(0.5, 0.5, f"读取失败:\n{e}\n(请确保是Newick格式)", ha='center')
    else:
        axes[i].text(0.5, 0.5, f"找不到文件:\n{path}", ha='center', color='orange', fontsize=15)

plt.tight_layout()
output_img = "00_Final_Results/Final_Comparison_Success.png"
plt.savefig(output_img, dpi=300)
print(f"\n🎉 绘图尝试完成！请去查看: {output_img}")