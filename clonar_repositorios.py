import os

from git import Repo


REPOS_DIR = "./repositorios"

REPOS = {
    "flask": "https://github.com/pallets/flask.git",
    "slam_toolbox": "https://github.com/SteveMacenski/slam_toolbox.git",
    "rtabmap_ros": "https://github.com/introlab/rtabmap_ros.git",
    "octomap": "https://github.com/OctoMap/octomap.git",
}


os.makedirs(REPOS_DIR, exist_ok=True)


def clonar_repositorios():
    for nome, url in REPOS.items():
        caminho = os.path.join(REPOS_DIR, nome)

        if os.path.exists(caminho):
            print(f"[OK] {nome} já existe em {caminho}")
            continue

        print(f"[CLONANDO] {nome}")
        print(f"URL: {url}")

        try:
            Repo.clone_from(url, caminho)
            print(f"[OK] {nome} clonado com sucesso\n")

        except Exception as e:
            print(f"[ERRO] Não foi possível clonar {nome}: {e}\n")


if __name__ == "__main__":
    clonar_repositorios()