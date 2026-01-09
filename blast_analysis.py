import os
import subprocess
import pandas as pd
from tqdm import tqdm
import argparse

# Configuration Defaults
GENOME_DIR = r"/mnt/d/Graduation_Project/all_fasta/"
QUERY_FILE = r"/mnt/d/Graduation_Project/target_genes.fasta"
OUTPUT_FILE = r"/mnt/d/Graduation_Project/gene_presence_heatmap.xlsx"

# Blast Parameters
E_VALUE_THRESH = 1e-5
PIDENT_THRESH = 30.0  # Percentage identity
QCOVS_THRESH = 50.0   # Query coverage per subject

def run_blast(query_path, subject_path, blast_tool="blastx"):
    """
    Runs BLAST and returns the output as a list of lines.
    Output format 6: qseqid sseqid pident length qcovs evalue
    """
    cmd = [
        blast_tool,
        "-query", query_path,
        "-subject", subject_path,
        "-outfmt", "6 qseqid sseqid pident length qcovs evalue"
    ]
    
    # Run blast command
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout.strip().split('\n')
    except subprocess.CalledProcessError as e:
        print(f"Error running blast on {subject_path}: {e}")
        return []
    except FileNotFoundError:
        print(f"Error: {blast_tool} executable not found. Please ensure it is in your system PATH.")
        return []

def parse_blast_output(blast_output, gene_list):
    """
    Parses BLAST output lines and determines presence of target genes.
    Returns a dictionary {gene_name: 1 or 0}
    """
    present_genes = set()
    
    for line in blast_output:
        if not line:
            continue
        parts = line.split('\t')
        if len(parts) < 6:
            continue
            
        qseqid = parts[0]
        # sseqid = parts[1] # Not used for presence/absence
        try:
            pident = float(parts[2])
            # length = int(parts[3])
            qcovs = float(parts[4])
            evalue = float(parts[5])
        except ValueError:
            continue

        # Filter hits
        if evalue <= E_VALUE_THRESH and pident >= PIDENT_THRESH and qcovs >= QCOVS_THRESH:
            present_genes.add(qseqid)
    
    # Create result dict
    result = {}
    for gene in gene_list:
        result[gene] = 1 if gene in present_genes else 0
    return result

def get_gene_names(fasta_path):
    """
    Extracts gene names from the query FASTA file.
    Assumes headers start with '>' and the ID is the first word.
    """
    genes = []
    if not os.path.exists(fasta_path):
        print(f"Warning: Query file not found: {fasta_path}")
        return []

    with open(fasta_path, 'r') as f:
        for line in f:
            if line.startswith('>'):
                # Extract ID (everything after > until first space)
                gene_id = line[1:].strip().split()[0]
                genes.append(gene_id)
    return genes

def main():
    parser = argparse.ArgumentParser(description="Automate BLAST search for target genes in genome files.")
    parser.add_argument("--genome_dir", default=GENOME_DIR, help="Directory containing genome files (.faa)")
    parser.add_argument("--query", default=QUERY_FILE, help="Target genes FASTA file")
    parser.add_argument("--output", default=OUTPUT_FILE, help="Output Excel file")
    parser.add_argument("--tool", default="blastn", choices=["blastp", "blastx", "blastn"], help="BLAST tool to use")
    
    args = parser.parse_args()

    # 1. Setup
    print(f"Starting BLAST analysis using {args.tool}...")
    print(f"Genomes: {args.genome_dir}")
    print(f"Query: {args.query}")
    
    if not os.path.exists(args.genome_dir):
        print("Error: Genome directory not found.")
        return
    if not os.path.exists(args.query):
        print("Error: Query file not found. Please provide 'target_genes.fasta'.")
        return

    # Get list of target genes
    target_genes = get_gene_names(args.query)
    if not target_genes:
        print("No target genes found in query file.")
        return
    print(f"Found {len(target_genes)} target genes: {target_genes}")

    # Get list of genome files
    genome_files = [f for f in os.listdir(args.genome_dir) if f.endswith(('.faa', '.fna', '.fasta'))]
    if not genome_files:
        print("No genome files found in the directory.")
        return
    print(f"Found {len(genome_files)} genome files to process.")

    # 2. Iterate and BLAST
    all_results = {} # {genome_name: {gene: 1/0, ...}}
    
    for genome_file in tqdm(genome_files, desc="Processing Genomes"):
        genome_path = os.path.join(args.genome_dir, genome_file)
        genome_name = os.path.splitext(genome_file)[0] # Remove extension
        
        # Run BLAST
        # Use absolute path for blastn if selected
        tool_cmd = args.tool
        if args.tool == "blastn":
            tool_cmd = "/usr/bin/blastn"
            
        blast_output = run_blast(args.query, genome_path, blast_tool=tool_cmd)
        
        # Parse Results
        gene_presence = parse_blast_output(blast_output, target_genes)
        
        all_results[genome_name] = gene_presence

    # 3. Export to Excel
    print("Exporting results to Excel...")
    df = pd.DataFrame.from_dict(all_results, orient='index')
    
    # Reorder columns to match target genes order (optional but nice)
    df = df[target_genes]
    
    # Save
    try:
        df.to_excel(args.output)
        print(f"Successfully saved heatmap data to: {args.output}")
    except Exception as e:
        print(f"Error saving Excel file: {e}")

if __name__ == "__main__":
    main()
