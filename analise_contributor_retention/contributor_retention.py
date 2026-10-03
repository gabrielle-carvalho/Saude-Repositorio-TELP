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
        
    print(f"\nProcessando Taxa de Retenção Anual para: {nome}")
    try:
        repo = Repo(caminho)
        # Extrai o histórico completo
        commits = list(repo.iter_commits(all=True))
    except Exception as e:
        # Fallback para caso de problemas com as referências all=True
        try:
            commits = list(repo.iter_commits('HEAD'))
        except Exception as e2:
            print(f"[Erro] Falha ao ler commits em {nome}: {e2}")
            continue
    
    dados = []
    for commit in commits:
        # trata email para minúsculas para unificar variações
        email = commit.author.email.lower().strip() if commit.author.email else "desconhecido"
        name = commit.author.name.strip() if commit.author.name else "Desconhecido"
        
        dados.append({
            'author_id': email,  # Identificador único
            'author_name': name, # Mantido para registro
            'date': commit.committed_datetime
        })

    if not dados:
        print(f"[Aviso] Nenhum commit processável encontrado para {nome}.")
        continue

    # Criação do DataFrame e extração do Ano
    df = pd.DataFrame(dados)
    df['date'] = pd.to_datetime(df['date'], errors='coerce', utc=True)
    df['year'] = df['date'].dt.year

    # Agrupamento por email para eliminar duplicações por variações de nome
    df_unico = df[['year', 'author_id']].drop_duplicates()

    # Ordena cronologicamente os anos com atividade
    anos = sorted(df_unico['year'].dropna().unique())

    resultados_anuais = []

    # Calcula a retenção comparando o ano atual com o ano seguinte
    for i in range(len(anos) - 1):
        ano_atual = anos[i]
        ano_seguinte = anos[i+1]

        # Conjunto de autores do ano Y e Y+1
        autores_atual = set(df_unico[df_unico['year'] == ano_atual]['author_id'])
        autores_seguinte = set(df_unico[df_unico['year'] == ano_seguinte]['author_id'])

        # Intersecção: quem estava no ano atual E no ano seguinte
        autores_retidos = autores_atual.intersection(autores_seguinte)

        total_atual = len(autores_atual)
        total_retidos = len(autores_retidos)
        
        # Previne divisão por zero
        taxa_retencao = (total_retidos / total_atual * 100) if total_atual > 0 else 0.0

        resultados_anuais.append({
            "ano": int(ano_atual),
            "total_contribuidores": total_atual,
            "contribuidores_retidos_ano_seguinte": total_retidos,
            "taxa_retencao_percentual": round(taxa_retencao, 2)
        })

    # Tratamento do último ano do projeto (não tem "ano seguinte" para comparar)
    ultimo_ano = anos[-1]
    total_ultimo = len(set(df_unico[df_unico['year'] == ultimo_ano]['author_id']))
    resultados_anuais.append({
        "ano": int(ultimo_ano),
        "total_contribuidores": total_ultimo,
        "contribuidores_retidos_ano_seguinte": 0,
        "taxa_retencao_percentual": None  # Anulado para não distorcer o gráfico
    })

    df_res = pd.DataFrame(resultados_anuais)

    # Salvar o relatório JSON
    resultado_json = {
        "repositorio": nome,
        "metrica": "Taxa de Retenção de Contribuidores (Ano a Ano)",
        "dados_anuais": resultados_anuais
    }
    
    with open(os.path.join(OUTPUT_DIR, f"retencao_{nome}.json"), "w", encoding="utf-8") as f:
        json.dump(resultado_json, f, indent=4, ensure_ascii=False)

    # Geração do Gráfico de Eixo Duplo (Dual-Axis Chart)
    # Excluímos o último ano da plotagem, pois sua taxa de retenção é "desconhecida" (o ano seguinte ainda não ocorreu)
    df_plot = df_res.dropna(subset=['taxa_retencao_percentual'])
    
    if df_plot.empty:
        print(f"[Aviso] Dados insuficientes para gerar gráfico de retenção em {nome}.")
        continue

    fig, ax1 = plt.subplots(figsize=(12, 6))

    x_vals = df_plot['ano'].astype(str).tolist()
    y_bar = df_plot['total_contribuidores'].tolist()
    y_line = df_plot['taxa_retencao_percentual'].tolist()

    # Eixo Esquerdo: Gráfico de Barras para a comunidade total (fornece contexto para a porcentagem)
    ax1.bar(x_vals, y_bar, color='#1f77b4', alpha=0.5, label='Total de Contribuidores')
    ax1.set_xlabel('Ano de Contribuição', fontsize=12)
    ax1.set_ylabel('Quantidade Absoluta de Contribuidores', fontsize=12, color='#1f77b4')
    ax1.tick_params(axis='y', labelcolor='#1f77b4')
    ax1.grid(axis='y', linestyle='--', alpha=0.3)

    # Eixo Direito: Gráfico de Linha para a Porcentagem de Retenção
    ax2 = ax1.twinx()
    ax2.plot(x_vals, y_line, color='#d62728', marker='o', linewidth=2.5, markersize=6, label='Retidos no Ano Seguinte (%)')
    ax2.set_ylabel('Taxa de Retenção (%)', fontsize=12, color='#d62728')
    ax2.tick_params(axis='y', labelcolor='#d62728')
    ax2.set_ylim(-5, 105) # Força a escala do eixo de 0 a 100%

    # Ajustes estéticos finais
    plt.title(f"Sustentabilidade da Comunidade: Taxa de Retenção Anual - {nome}", fontsize=14)
    fig.tight_layout()
    
    caminho_img = os.path.join(OUTPUT_DIR, f"grafico_retencao_{nome}.png")
    plt.savefig(caminho_img, dpi=300)
    plt.close()
    
    print(f"-> Sucesso: Arquivos de retenção gerados para {nome}.")

print("\nMétrica de Retenção de Contribuidores concluída com sucesso!")