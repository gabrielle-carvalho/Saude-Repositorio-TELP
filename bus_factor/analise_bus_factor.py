import os
import json
import pandas as pd
import matplotlib.pyplot as plt
from git import Repo

# Caminhos dos repositórios locais
REPOS = {
    "flask": "../repositorios/flask",
    "slam_toolbox": "../repositorios/slam_toolbox",
    "rtabmap_ros": "../repositorios/rtabmap_ros",
    "octomap": "../repositorios/octomap"
}

OUTPUT_DIR = "./resultados"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def extrair_commits(caminho):
    repo = Repo(caminho)
    dados = [{'author': c.author.name} for c in repo.iter_commits('--all')]
    return pd.DataFrame(dados)

for nome, caminho in REPOS.items():
    if not os.path.exists(caminho):
        print(f"[Pulando] Repositório {nome} não encontrado em {caminho}")
        continue
        
    print(f"Processando Bus Factor para: {nome}")
    df = extrair_commits(caminho)
    
    # Cálculo do Bus Factor
    commits_por_autor = df['author'].value_counts().reset_index()
    commits_por_autor.columns = ['author', 'commit_count']
    total_commits = commits_por_autor['commit_count'].sum()
    
    commits_por_autor['cumulative_sum'] = commits_por_autor['commit_count'].cumsum()
    commits_por_autor['cumulative_percentage'] = commits_por_autor['cumulative_sum'] / total_commits
    
    bus_factor = len(commits_por_autor[commits_por_autor['cumulative_percentage'] <= 0.50]) + 1
    
    # Salvar resultados em JSON
    resultado = {
        "repositorio": nome,
        "total_commits": int(total_commits),
        "bus_factor_50_porcento": int(bus_factor),
        "top_contribuidores": commits_por_autor.head(10).to_dict(orient="records")
    }
    
    with open(os.path.join(OUTPUT_DIR, f"bus_factor_{nome}.json"), "w", encoding="utf-8") as f:
        json.dump(resultado, f, indent=4, ensure_ascii=False)
        
    # Gerar Gráfico de Barras dos Top 10 autores
    plt.figure(figsize=(10, 5))
    top10 = commits_por_autor.head(10)
    plt.barh(top10['author'][::-1], top10['commit_count'][::-1], color='skyblue')
    plt.xlabel("Número de Commits")
    plt.title(f"Top 10 Contribuidores - {nome} (Bus Factor: {bus_factor})")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"grafico_bus_factor_{nome}.png"))
    plt.close()

print("Métrica 1 concluída com sucesso!")