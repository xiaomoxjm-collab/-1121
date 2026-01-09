import os

# 配置
input_file = "/mnt/d/Graduation_Project/gene_sequences_for_tree/tetB_Tetracycline.fasta"
output_file = "/mnt/d/Graduation_Project/gene_sequences_for_tree/tetB_Tetracycline_fixed.fasta"

print(f"🚑 正在修复重名问题: {input_file}")

seen_ids = {}
written_count = 0

with open(input_file, 'r') as f_in, open(output_file, 'w') as f_out:
    current_header = ""
    current_seq = ""
    
    # 简单的 FASTA 解析器
    for line in f_in:
        line = line.strip()
        if line.startswith(">"):
            # 如果之前读到了完整的序列，先处理上一条
            if current_header:
                base_id = current_header[1:] # 去掉 >
                
                # 核心逻辑：查重并改名
                if base_id in seen_ids:
                    seen_ids[base_id] += 1
                    new_id = f"{base_id}_copy{seen_ids[base_id]}" # 加上 _copy2
                else:
                    seen_ids[base_id] = 1
                    new_id = base_id
                
                f_out.write(f">{new_id}\n{current_seq}\n")
                written_count += 1

            # 开始新的一条
            current_header = line
            current_seq = ""
        else:
            current_seq += line

    # 别忘了最后一条
    if current_header:
        base_id = current_header[1:]
        if base_id in seen_ids:
            seen_ids[base_id] += 1
            new_id = f"{base_id}_copy{seen_ids[base_id]}"
        else:
            new_id = base_id
        f_out.write(f">{new_id}\n{current_seq}\n")
        written_count += 1

print("-" * 50)
print(f"✅ 修复完成！共处理 {written_count} 条序列。")
duplicates = {k:v for k,v in seen_ids.items() if v > 1}
print(f"🧬 发现有 {len(duplicates)} 个菌株携带多拷贝基因！")
print(f"📂 新文件已生成: {output_file}")