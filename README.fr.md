<p align="center">
  <img src="assets/banner.jpg" alt="Bannière de lanmark : cartographier son réseau local en une commande" width="900">
</p>

<p align="center">
  <a href="https://github.com/tokakuta/lanmark/actions/workflows/tests.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/tokakuta/lanmark/tests.yml?branch=main&label=tests&style=for-the-badge&color=00e5ff"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-00e5ff?style=for-the-badge&logo=python&logoColor=white">
  <a href="LICENSE"><img alt="Licence : MIT" src="https://img.shields.io/badge/licence-MIT-00e5ff?style=for-the-badge"></a>
</p>

# lanmark

[English version](README.md)

lanmark trouve les machines allumées d'un réseau IPv4 avec `fping`, scanne leurs 100 ports les plus courants avec `nmap` et affiche le résultat sous forme de tableau Markdown. C'est un seul fichier Python, sans dépendance hors de la bibliothèque standard.

```bash
lanmark 192.168.1.0/24 -o scan.md
```

<p align="center">
  <img src="assets/demo.svg" alt="Sortie réelle de lanmark sur 127.0.0.0/29 : six machines allumées, dont deux avec un port ouvert" width="900">
</p>

> [!NOTE]
> Le programme et son rapport sont en anglais. Cette page les décrit en français.

## Fonctionnement

![Pipeline : une plage réseau passe dans fping, les machines allumées passent dans nmap, les ports ouverts deviennent un rapport Markdown](assets/pipeline.svg)

1. `fping -a -g` pingue chaque adresse de la plage et garde celles qui répondent.
2. `nmap -T4 -F -oX -` scanne ces machines. lanmark lit sa sortie XML avec `xml.etree`.
3. Les machines sont triées par adresse et écrites dans un tableau Markdown. Celles sans port ouvert ont aussi leur ligne, pour montrer qu'elles ont répondu.

Si `fping` ou `nmap` manque, lanmark s'arrête et affiche la commande `apt install` correspondante.

## Démarrage rapide

```bash
# 1. Outils externes (Debian / Ubuntu / Raspberry Pi OS)
sudo apt install fping nmap

# 2. lanmark
git clone https://github.com/tokakuta/lanmark.git
cd lanmark
pipx install .        # ou : pip install .

# 3. Scan
lanmark 192.168.1.0/24
```

> [!TIP]
> Pas besoin d'installer pour essayer : `python3 lanmark.py 192.168.1.0/24` marche directement depuis le clone.

## Utilisation

```text
usage: lanmark [-h] [-o OUTPUT] [-d REPORT] network
```

| Commande | Résultat |
|---|---|
| `lanmark 192.168.1.0/24` | Affiche le rapport dans le terminal |
| `lanmark 192.168.1.0/24 -o scan.md` | Écrit le rapport dans `scan.md` |
| `lanmark 192.168.1.0/24 --diff scan.md` | Ajoute au rapport les changements depuis `scan.md` |
| `lanmark 192.168.1.42/24` | Adresse de machine acceptée : scanne `192.168.1.0/24` |
| `sudo "$(command -v lanmark)" 192.168.1.0/24` | En root, nmap fait un scan SYN plus rapide et plus fiable (sudo ne voit pas `~/.local/bin`) |

Tu ne connais pas ta plage ? `ip -4 addr` l'affiche (par exemple `inet 192.168.1.42/24`).

## Comparer deux scans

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
0 3 * * * $HOME/.local/bin/lanmark 192.168.1.0/24 --diff ~/scan.md -o ~/scan.md
```

> [!NOTE]
> Le premier lancement a besoin d'un point de départ : lance une fois `lanmark 192.168.1.0/24 -o ~/scan.md`.

## Limites

- IPv4 seulement, jusqu'à un réseau `/16` (65 536 adresses).
- Les 100 ports les plus courants seulement (`nmap -F`) : un service sur un port inhabituel n'apparaîtra pas.
- Les machines qui bloquent le ping (ICMP) ne sont pas détectées par `fping`, donc pas scannées.

## Développement

```bash
python3 -m unittest -v
```

Les tests couvrent les parseurs de fping et de nmap, le rapport, `--diff` et la vérification de la saisie. [GitHub Actions](.github/workflows/tests.yml) les lance sur Python 3.11 à 3.15 pour chaque pull request.

## Cadre légal

> [!CAUTION]
> Ne scanne que tes propres réseaux, ou avec une autorisation écrite. Un scan non autorisé peut être un délit : article 323-1 du Code pénal en France, Computer Misuse Act au Royaume-Uni, CFAA aux États-Unis.

## Pourquoi j’ai écrit lanmark

1. Apprendre
    - J'ai écrit lanmark pour comprendre comment fonctionnent la découverte de machines et le scan de ports. nmap et ndiff font déjà tout ça ; en refaire une petite version m'a appris comment fping et nmap rendent leurs résultats, et comment piloter des outils système depuis Python en lisant leur sortie XML.

2. Obsidian
    - Je prends mes notes dans Obsidian et je voulais y ranger mes scans réseau. La sortie de nmap est peu lisible dans une note : lanmark écrit un tableau Markdown que je dépose directement dans mon coffre et que je peux comparer d'une fois sur l'autre.
  
3. Surveiller mon réseau
    - Je lance lanmark chaque nuit avec cron sur mon réseau domestique. Avec `--diff`, le rapport se termine par ce qui a changé depuis la veille : un nouvel appareil ou un port nouvellement ouvert saute aux yeux sans relire tout le tableau.

## Licence

[MIT](LICENSE) © Tokakuta. Problème de sécurité : voir [SECURITY.md](SECURITY.md).
