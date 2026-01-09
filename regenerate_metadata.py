import pandas as pd
from Bio import Phylo

# =================配置区域=================
tree_file = "Final_Species_Tree.tree"       # 你的树文件路径
gene_file = "6_ResGene_Detailed.tab"        # 你的基因结果文件路径
output_file = "Figure2_GroupMembership.tsv" # 我们要生成的目标文件名
# =========================================

print(f"🔄 正在读取树文件: {tree_file} ...")
try:
    # 1. 读取并定根 (Rooting)
    # 使用中点定根法 (Midpoint Rooting)，这是区分两个物种最准的方法
    tree = Phylo.read(tree_file, "newick")
    tree.root_at_midpoint()
    
    # 2. 识别两大分支 (Clades)
    # 根节点应该分出两个最大的枝条，分别对应 Va 和 Vp
    clades = tree.root.clades
    
    if len(clades) < 2:
        print("⚠️ 警告: 树的根部没有明显分叉，可能需要手动调整。")
        # 备选方案：直接取所有叶子节点
        all_taxa = [t.name for t in tree.get_terminals()]
        # 这里只是演示，如果失败可能需要更复杂的逻辑，但通常中点定根对物种树很有效
        group1_ids = []
        group2_ids = all_taxa
    else:
        # 获取左右两边的所有菌株名
        group1_ids = [t.name for t in clades[0].get_terminals()]
        group2_ids = [t.name for t in clades[1].get_terminals()]
        
    # 3. 智能判断谁是 Clade A (溶藻)，谁是 Clade B (副溶血)
    # 依据：Clade A 只有 50 株左右，Clade B 有 141 株左右
    if len(group1_ids) < len(group2_ids):
        list_A = group1_ids # 小的是 A
        list_B = group2_ids # 大的是 B
    else:
        list_A = group2_ids
        list_B = group1_ids
        
    print(f"✅ 自动分类完成:")
    print(f"   - Clade A (Va, 小群): {len(list_A)} 株")
    print(f"   - Clade B (Vp, 大群): {len(list_B)} 株")
    
    # 4. 读取 tet(B) 信息
    print(f"📖 正在匹配 tet(B) 基因信息...")
    df_gene = pd.read_csv(gene_file, sep='\t')
    
    # 提取基因名清洗逻辑 (保持和你之前的一致)
    def clean_name(name):
        if isinstance(name, str):
            if '/' in name: name = name.split('/')[-1]
            for s in ['.fna', '.fasta', '_genomic']: name = name.replace(s, '')
        return name
        
    df_gene['#FILE'] = df_gene['#FILE'].map(clean_name)
    
    # 找出阳性菌株列表
    tetB_positives = df_gene[df_gene['GENE'].str.contains(r'tet\(B\)', na=False)]['#FILE'].unique()
    print(f"   - 发现 tet(B) 阳性菌株: {len(tetB_positives)} 个")

    # 5. 组装数据并保存
    data_rows = []
    
    # 处理 Clade A
    for strain in list_A:
        clean_id = clean_name(strain)
        is_pos = 1 if clean_id in tetB_positives else 0
        data_rows.append({'Tree_ID': strain, 'Group': 'CladeA', 'Accession_File': strain, '#tet(B)': is_pos})
        
    # 处理 Clade B
    for strain in list_B:
        clean_id = clean_name(strain)
        is_pos = 1 if clean_id in tetB_positives else 0
        data_rows.append({'Tree_ID': strain, 'Group': 'CladeB', 'Accession_File': strain, '#tet(B)': is_pos})
        
    # 转为 DataFrame
    df_final = pd.DataFrame(data_rows)
    
    # 保存文件
    df_final.to_csv(output_file, sep='\t', index=False)
    print(f"🎉 成功生成文件: {output_file}")
    print("现在你可以把它发给新对话里的 AI 了！")

except Exception as e:
    print(f"❌ 发生错误: {e}")
    print("请确认 'Final_Species_Tree.tree' 和 '6_ResGene_Detailed.tab' 都在当前文件夹里！")