#!/bin/bash

# 1. 创建输出目录
mkdir -p annotation_tetB

# 2. 从表格里提取那 18 个菌株的文件名
# 假设你的 6_ResGene_Detailed.tab 就在当前目录
echo "正在提取 tet(B) 阳性菌株名单..."
grep "tet(B)" 6_ResGene_Detailed.tab | cut -f1 | sort | uniq > tetB_strains_list.txt

# 3. 循环运行 Prokka
input_dir="all_fasta"  # 你的序列文件夹名字
output_dir="annotation_tetB"

while read filename; do
    # 去掉文件名后缀，作为简短的 ID
    sample_id=$(echo "$filename" | sed 's/_genomic.fna//g' | sed 's/.fna//g')
    
    echo "🚀 正在注释: $sample_id ..."
    
    # 运行 Prokka (fast模式，几分钟跑完一个)
    # 自动寻找 all_fasta 里的对应文件
    # 注意：如果文件名在 tab 里和文件夹里完全一致，直接用
    prokka --outdir "$output_dir/$sample_id" --prefix "$sample_id" --locustag "$sample_id" --force --fast "$input_dir/$filename"

done < tetB_strains_list.txt

echo "✅ 所有 18 个菌株注释完成！GFF 文件在 annotation_tetB 文件夹里。"