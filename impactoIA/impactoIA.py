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
        
    print(f"Processando Métrica de Impacto de IA para: {nome}")
    repo = Repo(caminho)
    
    dados = []
    try:
        commits = repo.iter_commits(all=True)
    except Exception:
        commits = repo.iter_commits('HEAD')

    for commit in commits:
        dados.append({
            'date': commit.committed_datetime,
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
    
    # ---------------------------------------------------------
    # Cálculo do Impacto da IA Generativa (Pré vs Pós 2023)
    # ---------------------------------------------------------
    df_pre_ia = df[df['date'] < '2023-01-01']
    df_pos_ia = df[df['date'] >= '2023-01-01']

    # Calcula a média mensal contando o tamanho de cada grupo (mês)
    media_mensal_pre = df_pre_ia.groupby('year_month').size().mean() if not df_pre_ia.empty else 0
    media_mensal_pos = df_pos_ia.groupby('year_month').size().mean() if not df_pos_ia.empty else 0
    
    variacao_percentual = 0
    if media_mensal_pre > 0:
        variacao_percentual = ((media_mensal_pos - media_mensal_pre) / media_mensal_pre) * 100

    # ---------------------------------------------------------
    # Geração do Gráfico Comparativo
    # ---------------------------------------------------------
    plt.figure(figsize=(8, 6))
    
    categorias = ['Pré-IA (Até Dez/2022)', 'Pós-IA (Jan/2023 em diante)']
    valores = [media_mensal_pre, media_mensal_pos]
    cores = ['#4C72B0', '#DD8452']
    
    bars = plt.bar(categorias, valores, color=cores, edgecolor='black', alpha=0.8)
    
    # Adiciona os rótulos de dados no topo de cada barra
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + (max(valores) * 0.02), 
                 f'{yval:.1f}', ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    # Adiciona uma caixa de texto com a variação percentual
    cor_texto = 'green' if variacao_percentual >= 0 else 'red'
    sinal = '+' if variacao_percentual >= 0 else ''
    plt.text(0.5, 0.9, f'Variação: {sinal}{variacao_percentual:.1f}%', 
             ha='center', va='center', transform=plt.gca().transAxes, 
             fontsize=12, fontweight='bold', color=cor_texto,
             bbox=dict(facecolor='white', edgecolor='gray', alpha=0.9, boxstyle='round,pad=0.5'))
    
    plt.title(f"Impacto da IA Generativa na Frequência de Commits\nRepositório: {nome}", fontsize=14, pad=20)
    plt.ylabel("Média de Commits por Mês", fontsize=12)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    
    # Salvar Gráfico
    caminho_img = os.path.join(OUTPUT_DIR, f"grafico_impacto_ia_{nome}.png")
    plt.savefig(caminho_img, dpi=300)
    plt.close()
    
    # ---------------------------------------------------------
    # Salvar Resultados JSON
    # ---------------------------------------------------------
    resultados = {
        "ia_media_commits_mensal_pre_2023": round(media_mensal_pre, 2),
        "ia_media_commits_mensal_pos_2023": round(media_mensal_pos, 2),
        "ia_variacao_percentual_commits": round(variacao_percentual, 2),
    }
    
    caminho_saida = os.path.join(OUTPUT_DIR, f"metricas_inovacao_ia_{nome}.json")
    with open(caminho_saida, "w", encoding="utf-8") as f:
        json.dump(resultados, f, indent=4, ensure_ascii=False)
        
    print(f"Concluído! Gráfico: {caminho_img} | Dados: {caminho_saida}\n")