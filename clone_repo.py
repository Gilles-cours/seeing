from git import Repo
import os
import sys

def clone_seeing_repo():
    """Clone le dépôt seeing depuis GitHub"""

    # URL du dépôt
    repo_url = 'https://github.com/Gilles-cours/seeing.git'

    # Chemin de destination
    destination = 'C:/Prog/seeing'

    try:
        # Vérifier si le dossier existe déjà
        if os.path.exists(destination):
            print(f"⚠️  Le dossier {destination} existe déjà.")
            response = input("Voulez-vous continuer quand même ? (o/n): ")
            if response.lower() != 'o':
                print("Opération annulée.")
                return

        # Cloner le dépôt
        print(f"📥 Clonage de {repo_url}...")
        print(f"📁 Destination: {destination}")

        repo = Repo.clone_from(repo_url, destination, progress=CloneProgress())

        print("\n✅ Dépôt cloné avec succès !")
        print(f"📂 Le dépôt se trouve maintenant dans: {destination}")

        # Afficher quelques informations
        print(f"\n📊 Informations du dépôt:")
        print(f"  - Branche active: {repo.active_branch.name}")
        print(f"  - Dernier commit: {repo.head.commit.hexsha[:7]}")
        print(f"  - Auteur: {repo.head.commit.author.name}")

    except Exception as e:
        print(f"\n❌ Erreur lors du clonage: {e}")
        sys.exit(1)


class CloneProgress:
    """Affiche la progression du clonage"""
    def __call__(self, op_code, cur_count, max_count=None, message=''):
        if message:
            print(f"  {message}", end='\r')


if __name__ == "__main__":
    clone_seeing_repo()
