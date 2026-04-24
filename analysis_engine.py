import os
import random
import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import seaborn as sns
from conllu import parse

# Academic Color Palette
C_NL = "#2C3E50"  # Midnight Slate
C_RD = "#D35400"  # Burnt Sienna
C_LANG_PALETTE = ["#34495E", "#2980B9", "#27AE60", "#8E44AD"]

class DependencyDAGAnalyzer:
    """
    Analyzes structural properties of dependency trees and compares 
    them to random Directed Acyclic Graphs (DAGs).
    """
    def __init__(self, max_samples=1000):
        self.max_samples = max_samples
        self.lang_prefixes = {
            'English': 'en',
            'Hindi': 'hi',
            'Spanish': 'es',
            'Russian': 'ru'
        }
        self.results = []
        
        # PATH FIX: This finds the directory where this script is located
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        # This points to your 'data' folder relative to the script
        self.data_dir = os.path.join(self.base_dir, "data")

    def generate_random_dag(self, n):
        """Generates a random DAG with n nodes using topological ordering."""
        if n < 2: 
            return nx.DiGraph()
        G = nx.DiGraph()
        G.add_nodes_from(range(1, n + 1))
        p = 0.15 
        for i in range(1, n + 1):
            for j in range(i + 1, n + 1):
                if random.random() < p:
                    G.add_edge(i, j)
        return G

    def calculate_metrics(self, G):
        """Computes arity, depth, and density of graph G."""
        n = G.number_of_nodes()
        if n == 0: return [0, 0, 0]
        arity = np.mean([d for node, d in G.out_degree()])
        try:
            depth = nx.dag_longest_path_length(G)
        except:
            depth = 0
        possible_edges = (n * (n - 1)) / 2 if n > 1 else 1
        density = G.number_of_edges() / possible_edges
        return [arity, depth, density]

    def run_analysis(self):
        print(f"Starting analysis. Searching in: {self.data_dir}")
        
        if not os.path.exists(self.data_dir):
            print(f"Error: The folder '{self.data_dir}' was not found.")
            return

        # Look for files inside the data directory
        all_files = [f for f in os.listdir(self.data_dir) if f.endswith('.conllu')]
        
        if not all_files:
            print(f"Error: No .conllu files found in {self.data_dir}")
            return

        for lang, prefix in self.lang_prefixes.items():
            files = [f for f in all_files if f.startswith(prefix)]
            if not files: continue
            print(f"Processing {lang}...")
            sent_count = 0
            for filename in files:
                if sent_count >= self.max_samples: break
                
                # Use full path to open the file
                file_path = os.path.join(self.data_dir, filename)
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        sentences = parse(f.read())
                    for sent in sentences:
                        if sent_count >= self.max_samples: break
                        n = len(sent)
                        if n < 2: continue
                        nl_dag = nx.DiGraph()
                        for token in sent:
                            nl_dag.add_node(token['id'])
                            if token['head'] is not None and token['head'] != 0:
                                nl_dag.add_edge(token['head'], token['id'])
                        nl_m = self.calculate_metrics(nl_dag)
                        rd_dag = self.generate_random_dag(n)
                        rd_m = self.calculate_metrics(rd_dag)
                        for i, m_name in enumerate(['Arity', 'Depth', 'Density']):
                            self.results.append({'Lang': lang, 'Metric': m_name, 'Value': nl_m[i], 'Type': 'Natural Language'})
                            self.results.append({'Lang': lang, 'Metric': m_name, 'Value': rd_m[i], 'Type': 'Random DAG'})
                        sent_count += 1
                except Exception as e:
                    print(f"Error in {filename}: {e}")
                    continue
            print(f"Completed {sent_count} sentences.")

        if self.results:
            self.generate_visual_suite()

    def generate_visual_suite(self):
        """Generates a 4-row research dashboard with corrected Seaborn calls."""
        df = pd.DataFrame(self.results)
        df.to_csv("experiment_results.csv", index=False)
        
        print("Generating multi-panel dashboard...")
        metrics = ['Arity', 'Depth', 'Density']
        fig = plt.figure(figsize=(20, 24))
        gs = fig.add_gridspec(4, 3)

        # ROW 1: KDE Plots (Distribution)
        for i, metric in enumerate(metrics):
            ax = fig.add_subplot(gs[0, i])
            subset = df[df['Metric'] == metric]
            sns.kdeplot(data=subset, x='Value', hue='Type', ax=ax, fill=True, common_norm=False, palette=[C_NL, C_RD])
            ax.set_title(f'{metric} (KDE)', fontweight='bold')

        # ROW 2: Box Plots (Statistical Summary)
        for i, metric in enumerate(metrics):
            ax = fig.add_subplot(gs[1, i])
            subset = df[df['Metric'] == metric]
            sns.boxplot(data=subset, x='Value', y='Type', ax=ax, hue='Type', palette=[C_NL, C_RD], legend=False)
            ax.set_title(f'{metric} (Boxplot)', fontweight='bold')
            ax.set_ylabel('')

        # ROW 3: Violin Plots (Inter-language comparison)
        for i, metric in enumerate(metrics):
            ax = fig.add_subplot(gs[2, i])
            subset = df[(df['Metric'] == metric) & (df['Type'] == 'Natural Language')]
            sns.violinplot(data=subset, x='Lang', y='Value', ax=ax, hue='Lang', palette=C_LANG_PALETTE, legend=False)
            ax.set_title(f'Inter-language {metric}', fontweight='bold')
            ax.set_ylabel('')

        # ROW 4: Complexity Space (Scatter Plot)
        ax_scatter = fig.add_subplot(gs[3, :])
        nl_df = df[df['Type'] == 'Natural Language']
        pivot_df = nl_df.pivot_table(index='Lang', columns='Metric', values='Value').reset_index()
        sns.scatterplot(data=pivot_df, x='Arity', y='Depth', hue='Lang', s=300, ax=ax_scatter, palette=C_LANG_PALETTE)
        ax_scatter.set_title('Complexity Space: Depth vs Arity', fontweight='bold')
        ax_scatter.grid(True, linestyle='--', alpha=0.6)

        plt.suptitle('LE2: Structural Properties Analysis Dashboard', fontsize=24, fontweight='bold', y=0.96)
        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
        plt.savefig('research_dashboard.png', dpi=300)
        print("Output saved: experiment_results.csv, research_dashboard.png")
        plt.show()

if __name__ == "__main__":
    analyzer = DependencyDAGAnalyzer(max_samples=1000)
    analyzer.run_analysis()