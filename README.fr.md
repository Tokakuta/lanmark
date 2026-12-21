<p align="center">
  <img src="assets/banner.jpg" alt="Bannière de netscan : cartographier son réseau local en une commande" width="900">
</p>

<p align="center">
  <a href="https://github.com/tokakuta/netscan/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/tokakuta/netscan/tests.yml?branch=main&label=tests&style=for-the-badge&color=00e5ff"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-00e5ff?style=for-the-badge&logo=python&logoColor=white">
  <a href="LICENSE"><img alt="Licence : MIT" src="https://img.shields.io/badge/licence-MIT-00e5ff?style=for-the-badge"></a>
  <img alt="Zéro dépendance" src="https://img.shields.io/badge/d%C3%A9pendances-0-ff2bd6?style=for-the-badge">
  <img alt="Plateforme : Linux" src="https://img.shields.io/badge/plateforme-Linux-0b0f1a?style=for-the-badge&logo=linux&logoColor=white">
</p>

# netscan

[English version](README.md)

**netscan** cartographie un réseau local en une commande. Il trouve les machines allumées avec `fping`, scanne leurs ports les plus courants avec `nmap` et écrit le résultat dans un rapport Markdown propre, prêt à coller dans des notes, une issue ou un audit.

```bash
netscan 192.168.1.0/24 -o scan.md
```

<p align="center">
  <img src="assets/demo.svg" alt="Sortie réelle de netscan sur 127.0.0.0/29 : six machines allumées, dont deux avec un port ouvert" width="900">
</p>

> [!NOTE]
> Le programme et son rapport sont en anglais. Cette page les décrit en français.

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Fonctionnement](#fonctionnement)
- [Démarrage rapide](#démarrage-rapide)
- [Utilisation](#utilisation)
- [Surveiller son réseau](#surveiller-son-réseau)
- [Limites](#limites)
- [Développement](#développement)
- [Organisation du dépôt](#organisation-du-dépôt)
- [Cadre légal](#cadre-légal)
- [Licence](#licence)

## Fonctionnalités

| | |
|---|---|
| **Découverte rapide** | `fping` pingue toute la plage en un passage et ne garde que les machines qui répondent. |
| **Scan de ports** | `nmap -T4 -F` scanne les 100 ports les plus courants de chaque machine allumée. |
| **Rapport Markdown** | Un tableau : machine, port, protocole, service. Affiché ou écrit dans un fichier. |
| **Saisie contrôlée** | IPv4 seulement, `/16` maximum, une adresse comme `192.168.1.42/24` est convertie en réseau. |
| **Détection des changements** | `--diff` compare avec un rapport précédent : nouvelles machines, machines disparues, ports ouverts et fermés. |
| **Erreurs claires** | Un outil manque ? netscan donne la commande exacte pour l'installer. |
| **Zéro dépendance** | Bibliothèque standard de Python uniquement. Testé de Python 3.11 à 3.15. |

## Fonctionnement

![Pipeline : une plage réseau passe dans fping, les machines allumées passent dans nmap, les ports ouverts deviennent un rapport Markdown](assets/pipeline.svg)

1. **Découverte** : `fping -a -g` pingue chaque adresse de la plage.
2. **Scan de ports** : `nmap -T4 -F -oX -` scanne les machines allumées ; sa sortie XML est lue avec `xml.etree`.
3. **Rapport** : les machines sont triées par adresse et présentées dans un tableau Markdown. Celles sans port ouvert y figurent aussi.

## Démarrage rapide

```bash
# 1. Outils externes (Debian / Ubuntu / Raspberry Pi OS)
sudo apt install fping nmap

# 2. netscan
git clone https://github.com/tokakuta/netscan.git
cd netscan
pipx install .        # ou : pip install .

# 3. Scan
netscan 192.168.1.0/24
```

> [!TIP]
> Pas besoin d'installer pour essayer : `python3 netscan.py 192.168.1.0/24` marche directement depuis le clone.

## Utilisation

```text
usage: netscan [-h] [-o OUTPUT] [-d REPORT] network
```

| Commande | Résultat |
|---|---|
| `netscan 192.168.1.0/24` | Affiche le rapport dans le terminal |
| `netscan 192.168.1.0/24 -o scan.md` | Écrit le rapport dans `scan.md` |
| `netscan 192.168.1.0/24 --diff scan.md` | Ajoute au rapport les changements depuis `scan.md` |
| `netscan 192.168.1.42/24` | Adresse de machine acceptée : scanne `192.168.1.0/24` |
| `sudo "$(command -v netscan)" 192.168.1.0/24` | En root, nmap fait un scan SYN plus rapide et plus fiable (sudo ne voit pas `~/.local/bin`) |

Tu ne connais pas ta plage ? `ip -4 addr` l'affiche (par exemple `inet 192.168.1.42/24`).

## Surveiller son réseau

`--diff` lit un rapport précédent et ajoute ce qui a changé (le rapport reste en anglais) :

```markdown
## Changes since previous scan

- **New host** 192.168.1.57 (22/tcp ssh)
- Host gone: 192.168.1.12
- **New open port** 192.168.1.1 443/tcp https
- Port closed: 192.168.1.1 80/tcp http
```

Tu peux utiliser le même fichier pour `--diff` et `-o` : l'ancien rapport est lu avant le scan, puis remplacé. Lance-le chaque nuit avec cron pour repérer les appareils inconnus :

```cron
0 3 * * * $HOME/.local/bin/netscan 192.168.1.0/24 --diff ~/scan.md -o ~/scan.md
```

> [!NOTE]
> Le premier lancement a besoin d'un point de départ : lance une fois `netscan 192.168.1.0/24 -o ~/scan.md`.

## Limites

- IPv4 seulement, jusqu'à un réseau `/16` (65 536 adresses).
- Les 100 ports les plus courants seulement (`nmap -F`) : un service sur un port inhabituel n'apparaîtra pas.
- Les machines qui bloquent le ping (ICMP) ne sont pas détectées par `fping`, donc pas scannées.

## Développement

```bash
python3 -m unittest -v
```

Les tests couvrent les parseurs de fping et de nmap, le rapport et la validation de la saisie. Ils tournent à chaque push et pull request via [GitHub Actions](.github/workflows/tests.yml), et [Dependabot](.github/dependabot.yml) garde les actions à jour.

## Organisation du dépôt

```text
netscan/
├── netscan.py           # tout l'outil : découverte, scan, rapport, CLI
├── test_netscan.py      # tests unitaires
├── pyproject.toml       # packaging : installe la commande `netscan`
├── assets/              # bannière, schéma, capture de sortie, aperçu social
├── .github/
│   ├── workflows/tests.yml
│   └── dependabot.yml
├── README.md, README.fr.md
├── SECURITY.md          # signaler une faille
└── LICENSE              # MIT
```

## Cadre légal

> [!CAUTION]
> Ne scanne que tes propres réseaux, ou avec une autorisation écrite. Un scan non autorisé peut être un délit : article 323-1 du Code pénal en France, Computer Misuse Act au Royaume-Uni, CFAA aux États-Unis.

## Licence

[MIT](LICENSE) © Tokakuta. Problème de sécurité : voir [SECURITY.md](SECURITY.md).
