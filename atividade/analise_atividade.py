import os
import json
import pandas as pd
import matplotlib.pyplot as plt
from git import Repo

REPOS = {
    "flask": "../repositorios/flask",
    "slam_toolbox": "../repositorios/slam_toolbox",
    "rtabmap_ros": "../repositorios/rtabmap_ros",
    "octomap": "../repositorios/octomap"
}
OUTPUT_DIR = "./resultados"
os.makedirs(OUTPUT_DIR, exist_ok=True)

for nome, caminho in REPOS.items():
    if not os.path.exists(caminho):
        print(f"[Pulando] Repositório {nome} não encontrado em {caminho}")
        continue
        
    print(f"Processando Atividade Mensal para: {nome}")
    repo = Repo(caminho)
    
    dados = []
    # Pega os commits de todas as branches remotas
    try:
        commits = repo.iter_commits(all=True)
    except Exception:
        commits = repo.iter_commits('HEAD')

    for commit in commits:
        dados.append({
            'author': commit.author.name,
            'date': commit.committed_datetime
        })
    if not dados:
        print(f"[Aviso] Nenhum commit encontrado para {nome}.")
        continue

    df = pd.DataFrame(dados)
    
    # Conversão segura para datetime e remoção de fuso horário
    df['date'] = pd.to_datetime(df['date'], errors='coerce', utc=True)
    
    if df['date'].dt.tz is not None:
        df['date'] = df['date'].dt.tz_localize(None)
        
    df['year_month'] = df['date'].dt.to_period('M')
    
    # Agrupamento mensal
    atividade = df.groupby('year_month').agg(
        unique_contributors=('author', 'nunique'),
        commit_count=('author', 'count')
    ).reset_index()
    
    atividade['year_month_str'] = atividade['year_month'].astype(str)
    
    # Salvar em JSON
    resultado = atividade[['year_month_str', 'unique_contributors', 'commit_count']].to_dict(orient="records")
    with open(os.path.join(OUTPUT_DIR, f"atividade_{nome}.json"), "w", encoding="utf-8") as f:
        json.dump(resultado, f, indent=4, ensure_ascii=False)
        
    plt.figure(figsize=(12, 6))
    
    x_vals = atividade['year_month_str'].tolist()
    y_vals = atividade['unique_contributors'].tolist()
    
    # Desenha o gráfico usando listas nativas do Python para evitar conflitos do Matplotlib com tipos do Pandas
    plt.plot(x_vals, y_vals, label='Contribuidores Únicos', color='purple', linewidth=2, marker='o', markersize=3)
    
    # Ajusta os rótulos do eixo X para não ficarem sobrepostos
    total_pontos = len(x_vals)
    passo = max(1, total_pontos // 12)  # Mostra no máximo 12 marcações no eixo X
    plt.xticks(range(0, total_pontos, passo), [x_vals[i] for i in range(0, total_pontos, passo)], rotation=45, ha='right')
    
    plt.xlabel("Ano-Mês", fontsize=12)
    plt.ylabel("Contribuidores Ativos", fontsize=12)
    plt.title(f"Evolução de Contribuidores Ativos Mensais - {nome}", fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.tight_layout()
    
    # Salva o arquivo PNG
    caminho_img = os.path.join(OUTPUT_DIR, f"grafico_atividade_{nome}.png")
    plt.savefig(caminho_img, dpi=300)
    plt.close()
    print(f"Gráfico salvo com sucesso em: {caminho_img}")

print("Métrica 3 concluída com sucesso!")