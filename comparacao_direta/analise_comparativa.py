import os
import json
import matplotlib.pyplot as plt
import numpy as np

REPOS = ["flask", "slam_toolbox", "rtabmap_ros", "octomap"]
dados_comparativos = []

for repo in REPOS:
    try:
        with open(f"bots/resultados/bots_{repo}.json", "r", encoding="utf-8") as f:
            bot_data = json.load(f)
        
        with open(f"bus_factor/resultados/bus_factor_{repo}.json", "r", encoding="utf-8") as f:
            bf_data = json.load(f)
            
        top_contrib_pct = bf_data["top_contribuidores"][0]["cumulative_percentage"] * 100
        
        dados_comparativos.append({
            "repositorio": repo,
            "total_commits": bot_data["total_commits"],
            "taxa_bots": bot_data["taxa_bots_porcentagem"],
            "bus_factor": bf_data["bus_factor_50_porcento"],
            "top_contrib_pct": top_contrib_pct
        })
    except Exception as e:
        print(f"Falha ao carregar dados do repositório {repo}: {e}")

OUTPUT_DIR = "comparacao_direta/resultados"
os.makedirs(OUTPUT_DIR, exist_ok=True)

repos_nomes = [d["repositorio"] for d in dados_comparativos]

# Taxa de Bots (%)
plt.figure(figsize=(9, 5))
taxas_bots = [d["taxa_bots"] for d in dados_comparativos]
barras = plt.bar(repos_nomes, taxas_bots, color=["#2c83a0", "#00c475", "#920597", "#0745a3"])
plt.ylabel("Taxa de Bots (%)", fontsize=12)
plt.title("Taxa de Commits de Bots entre Repositórios", fontsize=14)
plt.grid(axis='y', linestyle='--', alpha=0.6)

for barra in barras:
    yval = barra.get_height()
    plt.text(barra.get_x() + barra.get_width()/2.0, yval + 0.1, f"{yval:.2f}%", ha='center', va='bottom', fontsize=10)

plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "comparativo_taxa_bots.png"), dpi=300)
plt.close()

#  Concentração do Top 1 vs Bus Factor
fig, ax1 = plt.subplots(figsize=(10, 6))

x = np.arange(len(repos_nomes))
width = 0.35

top_pcts = [d["top_contrib_pct"] for d in dados_comparativos]
bus_factors = [d["bus_factor"] for d in dados_comparativos]

# Eixo esquerdo: Porcentagem do Top 1 Contribuidor
rects1 = ax1.bar(x - width/2, top_pcts, width, label='Concentração Top 1 (%)', color="#a02c53")
ax1.set_ylabel('Participação do Principal Autor (%)', color="#000000", fontsize=12)
ax1.tick_params(axis='y', labelcolor='#492ca0')
ax1.set_ylim(0, 105)

# Eixo direito: Bus Factor
ax2 = ax1.twinx()
rects2 = ax2.bar(x + width/2, bus_factors, width, label='Bus Factor (50%)', color="#852ca0")
ax2.set_ylabel('Bus Factor', color="#492ca0", fontsize=12)
ax2.tick_params(axis='y', labelcolor="#a02c53")
ax2.set_ylim(0, max(bus_factors) + 3)

plt.xticks(x, repos_nomes, fontsize=11)
plt.title("Concentração de Autoria vs. Bus Factor", fontsize=14)
fig.tight_layout()

plt.savefig(os.path.join(OUTPUT_DIR, "comparativo_concentracao_busfactor.png"), dpi=300)
plt.close()

print(f"Gráficos comparativos gerados na pasta: {OUTPUT_DIR}")

