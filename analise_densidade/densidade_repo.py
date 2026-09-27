import os
import json
import matplotlib.pyplot as plt

REPOS = ["flask", "slam_toolbox", "rtabmap_ros", "octomap"]
OUTPUT_DIR = "analise_densidade/resultados_comparativos"
os.makedirs(OUTPUT_DIR, exist_ok=True)

for repo in REPOS:
    caminho_bf = f"bus_factor/resultados/bus_factor_{repo}.json"
    if not os.path.exists(caminho_bf):
        continue
        
    with open(caminho_bf, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    total = data["total_commits"]
    top_10 = data["top_contribuidores"]
    
    # pega top 5 autores e calcula o resto
    autores = [item["author"] for item in top_10[:5]]
    commits = [item["commit_count"] for item in top_10[:5]]
    
    soma_top_5 = sum(commits)
    outros = total - soma_top_5
    
    autores.append("Outros / Comunidade")
    commits.append(outros)
    
    # Convertendo para percentagem do todo (%)
    porcentagens = [(c / total) * 100 for c in commits]
    
    # gráfico de barras horizontais
    plt.figure(figsize=(10, 5))
    barras = plt.barh(autores[::-1], porcentagens[::-1], color='#2b5c8f')
    plt.xlabel("Percentagem do Total de Commits (%)", fontsize=12)
    plt.title(f"Peso Relativo ao Todo - {repo.upper()} (Total: {total} commits)", fontsize=14)
    plt.xlim(0, 100)
    plt.grid(axis='x', linestyle='--', alpha=0.6)
    
    # add os valores nas barras
    for barra in barras:
        xval = barra.get_width()
        plt.text(xval + 1, barra.get_y() + barra.get_width()/2.0, f"{xval:.1f}%", va='center', fontsize=10)
        
    plt.tight_layout()
    caminho_img = os.path.join(OUTPUT_DIR, f"proporcao_todo_{repo}.png")
    plt.savefig(caminho_img, dpi=300)
    plt.close()

print(f"Gráficos de proporção em relação ao todo gerados em: {OUTPUT_DIR}")