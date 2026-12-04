import os
import json
import matplotlib.pyplot as plt

REPOS = ["flask", "slam_toolbox", "rtabmap_ros", "octomap"]
OUTPUT_DIR = "comparacao_direta/resultados"
os.makedirs(OUTPUT_DIR, exist_ok=True)

densidades = []

for repo in REPOS:
    caminho_bf = f"bus_factor/resultados/bus_factor_{repo}.json"
    caminho_bot = f"bots/resultados/bots_{repo}.json"
    
    if not os.path.exists(caminho_bf) or not os.path.exists(caminho_bot):
        continue
        
    with open(caminho_bf, "r", encoding="utf-8") as f:
        bf_data = json.load(f)
    with open(caminho_bot, "r", encoding="utf-8") as f:
        bot_data = json.load(f)
        
    total_commits = bot_data["total_commits"]
    total_contribuidores = len(bf_data["top_contribuidores"])
    
    # Razão de commits por contribuidor listado nas Top 10 referências
    densidade = total_commits / total_contribuidores if total_contribuidores > 0 else 0
    
    densidades.append({
        "repositorio": repo,
        "densidade": densidade,
        "total_commits": total_commits,
        "contribuidores_analisados": total_contribuidores
    })

repos_nomes = [d["repositorio"] for d in densidades]
valores_densidade = [d["densidade"] for d in densidades]

plt.figure(figsize=(9, 5))
barras = plt.bar(repos_nomes, valores_densidade, color=['#9467bd', '#8c564b', '#e377c2', '#7f7f7f'])
plt.ylabel("Média de Commits por Contribuidor", fontsize=12)
plt.title("Métrica 3: Densidade de Colaboração (Carga Média por Autor)", fontsize=14)
plt.grid(axis='y', linestyle='--', alpha=0.6)

for barra in barras:
    yval = barra.get_height()
    plt.text(barra.get_x() + barra.get_width()/2.0, yval + 1, f"{yval:.1f}", ha='center', va='bottom', fontsize=10)

plt.tight_layout()
caminho_saida = os.path.join(OUTPUT_DIR, "metrica_3_densidade_colaboracao.png")
plt.savefig(caminho_saida, dpi=300)
plt.close()

print(f"Gráfico da Métrica 3 salvo com sucesso em: {caminho_saida}")