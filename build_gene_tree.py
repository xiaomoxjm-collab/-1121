import os
import subprocess

# --- 配置区域 ---
# 输入文件：刚才提取出来的 tet(B) 序列文件
input_file = "/mnt/d/Graduation_Project/gene_sequences_for_tree/tetB_Tetracycline.fasta"
# 输出目录
output_dir = "/mnt/d/Graduation_Project/gene_tree_results"
# 任务名称
job_name = "tetB_tree"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

print(f"🚀 开始构建基因树！目标基因: tet(B)")
print(f"📂 工作目录: {output_dir}")

# Step 1: 多序列比对 (MAFFT)
# ---------------------------------------------------------
alignment_file = os.path.join(output_dir, f"{job_name}.aln")
print("\n[Step 1/2] 正在进行多序列比对 (MAFFT)...")
# 命令含义: --auto (自动选择最佳模式) 输入 > 输出
cmd_mafft = f"mafft --auto {input_file} > {alignment_file}"

try:
    # 运行 mafft
    subprocess.run(cmd_mafft, shell=True, check=True)
    print(f"✅ 比对完成！文件已生成: {alignment_file}")
except subprocess.CalledProcessError:
    print("❌ MAFFT 运行失败！请检查是否已安装 mafft (conda install -c bioconda mafft)")
    exit()

# Step 2: 构建进化树 (IQ-TREE)
# ---------------------------------------------------------
print("\n[Step 2/2] 正在构建最大似然进化树 (IQ-TREE)...")
print("☕ 这可能需要几分钟，请耐心等待...")

# 命令含义:
# -s : 输入的比对文件
# -m MFP : 自动寻找最佳进化模型 (ModelFinder)
# -bb 1000 : 运行 1000 次超快自展值分析 (Bootstrap)，这是论文里必须有的可靠性数据
# -nt AUTO : 自动使用所有 CPU 核心加速
# -pre : 输出文件的前缀
cmd_iqtree = [
    "iqtree",
    "-s", alignment_file,
    "-m", "MFP",
    "-bb", "1000",
    "-nt", "AUTO",
    "-pre", os.path.join(output_dir, job_name)
]

try:
    subprocess.run(cmd_iqtree, check=True)
    print("-" * 50)
    print(f"🎉 基因树构建成功！")
    print(f"🌳 最终树文件: {os.path.join(output_dir, job_name + '.treefile')}")
    print("👉 这个 .treefile 就是你要去和物种树对比的文件！")
except FileNotFoundError:
     print("❌ 找不到 iqtree 命令！请检查是否已安装 (conda install -c bioconda iqtree)")
except subprocess.CalledProcessError:
     print("❌ IQ-TREE 运行报错，请检查输入数据。")