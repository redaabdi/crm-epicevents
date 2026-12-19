# EpicEvents CRM

EpicEvents est un CRM (Customer Relationship Management) en ligne de commande développé pour Epic Events, une entreprise qui organise des évènements (fêtes, réunions professionnelles, manifestations hors les murs). Il permet de gérer les clients, les contrats et les évènements, tout en facilitant la communication entre les trois départements de l'entreprise : **gestion**, **commercial** et **support**.

## Prérequis

Pour exécuter ce projet, vous devez avoir les outils suivants installés :
- **Python** : Version 3.9 ou supérieure.
- **pip** : Le gestionnaire de paquets de Python (généralement installé avec Python).
- **PostgreSQL** : La base de données utilisée par l'application.
- **pgAdmin** : Interface graphique pour configurer et consulter la base PostgreSQL.
- **Git** : Outil de contrôle de version pour cloner le dépôt.
- **Terminal** : Un terminal comme Command Prompt (Windows), Terminal (macOS), ou un shell Linux.

## Installer et lancer EpicEvents

### 1. Cloner ce dépôt Github en local

Dans votre terminal, tapez :
```bash
git clone https://github.com/redaabdi/crm-epicevents
cd crm-epicevents
```

### 2. Créer et activer un environnement virtuel

- Sous Windows :
  ```bash
  python -m venv venv
  ```
- Sous macOS / Linux :
  ```bash
  python3 -m venv venv
  ```

Activez-le :
- Sous Windows :
  ```bash
  venv\Scripts\activate
  ```
- Sous macOS / Linux :
  ```bash
  source venv/bin/activate
  ```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Installer et configurer PostgreSQL

#### 4.1 Installer PostgreSQL et pgAdmin

- Sous macOS (avec [Homebrew](https://brew.sh)) :
  ```bash
  brew install postgresql@18
  brew install --cask pgadmin4
  ```
- Sous Windows / Linux : installez PostgreSQL et pgAdmin depuis [postgresql.org] et [pgadmin.org]

#### 4.2 Démarrer le serveur PostgreSQL

Sous macOS :
```bash
brew services start postgresql@18
```
Vous pouvez stopper le serveur avec :
```bash
brew services stop postgresql@18
```

#### 4.3 Se connecter au serveur avec le superutilisateur

Ouvrez pgAdmin, puis faites un clic droit sur **Servers → Register → Server...** :
- Onglet **General** : donnez un nom à la connexion, par exemple `postgres-superuser`.
- Onglet **Connection** :
  - Host name/address : `localhost`
  - Port : `5432`
  - Maintenance database : `postgres`
  - Username : le nom du superutilisateur (avec Homebrew, c'est votre nom d'utilisateur macOS ; son mot de passe est vide par défaut)

#### 4.4 Créer le rôle de l'application

Dans pgAdmin, avec la connexion superutilisateur : clic droit sur **Login/Group Roles → Create → Login/Group Role...**
- Onglet **General** : nom du rôle, par exemple `epicevents_admin`.
- Onglet **Definition** : choisissez un mot de passe.
- Onglet **Privileges** : activez **Can login?**.

#### 4.5 Créer la base de données

Toujours avec la connexion superutilisateur : clic droit sur **Databases → Create → Database...**
- Database : `epicevents`
- Owner : le rôle créé à l'étape précédente (`epicevents_admin`)

#### 4.6 Ajouter une connexion avec le nouveau rôle

Refaites **Add New Server** pour vous connecter avec les identifiants de l'application :
- Onglet **General** : par exemple `epicevents`.
- Onglet **Connection** : Host `localhost`, Port `5432`, Maintenance database `epicevents`, Username `epicevents_admin` et son mot de passe.

Si la connexion fonctionne, la base est prête. Les tables sont créées automatiquement à l'étape 6, et vous pourrez les consulter dans pgAdmin avec cette connexion (**epicevents → Schemas → public → Tables**).

### 5. Configurer le fichier `.env`

L'application lit sa configuration dans un fichier `.env` à placer **à la racine du projet** (au même niveau que `epicevents.py`). Il n'est pas versionné : vous devez le créer vous-même.

```env
DB_USER=epicevents_admin
DB_PASSWORD=le_mot_de_passe_du_role
DB_HOST=localhost
DB_PORT=5432
DB_NAME=epicevents
JWT_SECRET=une_longue_chaine_aleatoire
```

| Variable | Rôle |
|---|---|
| `DB_USER`, `DB_PASSWORD` | Nom et mot de passe du rôle créé à l'étape 4.4 (et non ceux du superutilisateur) |
| `DB_HOST`, `DB_PORT` | Adresse du serveur PostgreSQL (le port vaut 5432 par défaut) |
| `DB_NAME` | Nom de la base créée à l'étape 4.5 |
| `JWT_SECRET` | Clé secrète qui signe les jetons de connexion. Sans elle, l'application refuse de démarrer |

### 6. Créer le premier utilisateur

Cette commande crée les tables, les trois départements (`gestion`, `commercial`, `support`), puis vous demande les informations d'un premier collaborateur du département **gestion** :

```bash
python epicevents.py createuser
```

Elle ne fonctionne qu'une seule fois : dès qu'un collaborateur existe, les suivants se créent depuis l'application.

### 7. Lancer l'application

```bash
python epicevents.py
```

Connectez-vous avec l'email et le mot de passe du collaborateur créé.

## Fonctionnalités principales

- Se connecter et se déconnecter (session par jeton JWT valable 8 heures)
- Consulter tous les clients, contrats, évènements et collaborateurs (lecture seule pour tous)
- Créer, modifier et supprimer des collaborateurs
- Créer et modifier des clients, des contrats et des évènements
- Filtrer les contrats (non signés, non entièrement payés) et les évènements (sans support associé, les miens)
- Associer un collaborateur du support à un évènement

## Droits par département

Chaque collaborateur n'a accès qu'aux actions dont il a besoin (principe du moindre privilège). Les menus n'affichent que les options autorisées.

| Département | Actions possibles |
|---|---|
| **Gestion** | Créer, modifier et supprimer des collaborateurs ; créer et modifier tous les contrats ; afficher les évènements sans support ; associer un support à un évènement |
| **Commercial** | Créer des clients et modifier ses propres clients ; modifier les contrats de ses clients ; filtrer ses contrats ; créer un évènement pour un de ses clients ayant un contrat signé |
| **Support** | Afficher ses évènements ; modifier les évènements dont il est responsable |


## Technologies utilisées

Python, SQLAlchemy, PostgreSQL (psycopg2), PyJWT, Argon2, python-dotenv, Rich.

## Crédits

Réda Abdi pour le projet de back-end sécurisé « CRM Epic Events », dans le cadre de la formation « Développeur d'applications Python » de OpenClassrooms.