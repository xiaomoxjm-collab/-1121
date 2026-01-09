import os
import subprocess

# --- 配置区域 ---
# 1. 你的“六大金刚”参考序列
query_file = "/mnt/d/Graduation_Project/target_genes.fasta"
# 2. 你的 191 个菌株仓库
genome_dir = "/mnt/d/Graduation_Project/all_fasta"
# 3. 结果存放文件夹 (会自动创建)
output_dir = "/mnt/d/Graduation_Project/gene_sequences_for_tree"

print(f"🚀 开始提取任务！正在扫描所有菌株...")

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# 1. 先搞清楚我们要提取谁 (读取 target_genes.fasta)
target_genes = []
with open(query_file, 'r') as f:
    for line in f:
        if line.startswith(">"):
            target_genes.append(line.strip()[1:]) # 去掉 >

print(f"📋 目标基因清单: {target_genes}")

# 准备文件句柄 (每个基因一个文件)
file_handles = {}
counts = {}
for gene in target_genes:
    # 文件名安全处理
    safe_name = gene.split('_')[0] + "_" + gene.split('_')[1] # 简化文件名，比如 tet(A)_Tetracycline
    safe_name = safe_name.replace("(", "").replace(")", "").replace("''", "") 
    f_path = os.path.join(output_dir, f"{safe_name}.fasta")
    file_handles[gene] = open(f_path, "w")
    counts[gene] = 0

# 2. 遍历所有菌株进行 BLAST 提取
genome_files = [f for f in os.listdir(genome_dir) if f.endswith(".fna") or f.endswith(".fasta")]

for idx, genome_file in enumerate(genome_files):
    genome_path = os.path.join(genome_dir, genome_file)
    strain_id = genome_file.replace(".fna", "").replace(".fasta", "")
    
    # 显示进度
    if idx % 20 == 0:
        print(f"⏳ 进度: {idx}/{len(genome_files)}...")

    # 核心：运行 BLAST 提取序列
    # -outfmt "6 qseqid sseq" 意思是：直接把 匹配到的基因名 和 对应的序列 打印出来
    cmd = [
        "blastn",
        "-query", query_file,
        "-subject", genome_path,
        "-outfmt", "6 qseqid sseq", 
        "-perc_identity", "90",      # 相似度要求 90% 以上
        "-max_target_seqs", "1"      # 每个基因只取一个最佳匹配
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0 and result.stdout:
        lines = result.stdout.strip().split("\n")
        for line in lines:
            if not line: continue
            cols = line.split("\t")
            found_gene = cols[0]
            sequence = cols[1] # 这就是我们要的 ATCG...
            
            # 写入对应的文件
            # 格式：>菌株名
            #       序列
            if found_gene in file_handles:
                file_handles[found_gene].write(f">{strain_id}\n{sequence}\n")
                counts[found_gene] += 1

# 3. 收尾
for handle in file_handles.values():
    handle.close()

print("-" * 50)
print("🎉 提取完成！各基因提取数量统计：")
for gene, count in counts.items():
    print(f"  - {gene}: {count} 条序列")

print(f"\n📂 结果都在这里: {output_dir}")
print("下一步：我们要对这些序列进行“多序列比对 (Alignment)”！")