import pandas as pd
import os

# 定义文件路径
p_file = "00_Final_Results/5_Plasmid_Results.tab"
g_file = "00_Final_Results/6_ResGene_Detailed.tab"

if os.path.exists(p_file) and os.path.exists(g_file):
    df_p = pd.read_csv(p_file, sep='\t')
    df_g = pd.read_csv(g_file, sep='\t')

    # 1. 提取所有携带 tet(B) 的菌株列表
    tetB_strains = df_g[df_g['GENE'].str.contains('tet\(B\)', na=False)]['#FILE'].unique()
    
    # 2. 在这些携带 tet(B) 的菌株里，看看它们有没有质粒
    match = df_p[df_p['#FILE'].isin(tetB_strains)]

    if not match.empty:
        print("\n💡 【菌株水平关联发现】")
        print("以下菌株同时携带了 tet(B) 和 质粒元件：")
        print("-" * 60)
        # 整理出 菌株 - 基因 - 质粒 的对应关系
        for strain in tetB_strains:
            plasmids = df_p[df_p['#FILE'] == strain]['GENE'].tolist()
            if plasmids:
                s_name = strain.split('/')[-1]
                print(f"菌株: {s_name} | 携带质粒: {', '.join(plasmids)}")
        print("-" * 60)
    else:
        print("\n⚠️ 即使在菌株水平，也未发现 tet(B) 与扫描到的质粒共存。")
        print("建议检查：是否需要降低 abricate 的 --minid 阈值（比如设为 70）来搜寻更隐蔽的质粒片段。")
else:
    print("文件不存在，请检查路径。")