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

PADROES_BOT = ['bot', 'dependabot', 'github-actions', 'renovate', 'ci', 'action']

for nome, caminho in REPOS.items():
    if not os.path.exists(caminho):
        continue
        
    print(f"Processando Índice de Bots para: {nome}")
    repo = Repo(caminho)
    dados = [{'author': c.author.name, 'email': c.author.email} for c in repo.iter_commits('--all')]
    df = pd.DataFrame(dados)
    
    def eh_bot(row):
        texto = f"{row['author']} {row['email']}".lower()
        return any(p in texto for p in PADROES_BOT)
        
    df['is_bot'] = df.apply(eh_bot, axis=1)
    
    total = len(df)
    total_bots = int(df['is_bot'].sum())
    total_humanos = total - total_bots
    taxa_bots = (total_bots / total) * 100 if total > 0 else 0
    
    # Salvar em JSON
    resultado = {
        "repositorio": nome,
        "total_commits": total,
        "commits_humanos": total_humanos,
        "commits_bots": total_bots,
        "taxa_bots_porcentagem": round(taxa_bots, 2)
    }
    
    with open(os.path.join(OUTPUT_DIR, f"bots_{nome}.json"), "w", encoding="utf-8") as f:
        json.dump(resultado, f, indent=4, ensure_ascii=False)
        
    # Gerar Gráfico de Pizza
    plt.figure(figsize=(6, 6))
    plt.pie([total_humanos, total_bots], labels=['Humanos', 'Bots / Automação'], 
            autopct='%1.1f%%', colors=['#66b3ff', '#ff9999'], startangle=90)
    plt.title(f"Proporção de Bots vs Humanos - {nome}")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"grafico_bots_{nome}.png"))
    plt.close()

print("Métrica 2 concluída com sucesso!")