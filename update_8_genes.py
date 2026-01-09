import urllib.request
import time

# 1. 目标文件路径
output_file = "/mnt/d/Graduation_Project/target_genes.fasta"

# 2. 定义“参考图定制版”基因库 (根据 image_d23466.png 挑选)
genes = {
    # --- 稳如泰山组 (保留) ---
    "tet(B)_Tetracycline": "AF326777.1",  # 参考图中柱子很高
    "sul2_Sulfonamide": "J01773.1",       # 参考图中柱子很高
    "tet(A)_Tetracycline": "AY196695.1",
    "sul1_Sulfonamide": "U12338.2",
    
    # --- 换人组 (根据参考图 image_d23466.png 新选) ---
    
    # 1. mph(A): 大环内酯类 (参考图中紫色高柱)
    "mph(A)_Macrolide": "U36578.1",
    
    # 2. aph(3'')-Ib: 氨基糖苷类 (StrB, 参考图中常见)
    "aph(3'')-Ib_Aminoglycoside": "AF321551.1",
    
    # 3. qnrVC5: 弧菌特有的喹诺酮耐药 (比 qnrS1 更对口)
    "qnrVC5_Fluoroquinolone": "EU436855.1",
    
    # 4. blaCARB: 既然 CARB 家族这么大，我们保留一个代表性的
    # 还是留着 qnrS1 吧，双保险
    "qnrS1_Fluoroquinolone": "AB187515.1"
}

print("Based on your reference chart, updating to the TRUE top genes...")
print("-" * 50)

with open(output_file, "w") as f:
    for gene_name, accession_id in genes.items():
        print(f"Downloading: {gene_name} ({accession_id})...")
        try:
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&id={accession_id}&rettype=fasta&retmode=text"
            with urllib.request.urlopen(url, timeout=30) as response:
                data = response.read().decode('utf-8')
                lines = data.strip().split('\n')
                if lines:
                    lines[0] = f">{gene_name}"
                    f.write('\n'.join(lines) + '\n')
                    print(f"OK: {gene_name}")
            time.sleep(1) 
        except Exception as e:
            print(f"ERROR {gene_name}: {e}")

print("-" * 50)
print(f"Done! Saved to: {output_file}")