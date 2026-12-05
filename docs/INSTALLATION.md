# Installation

Prérequis : Python 3.10 ou plus récent, Git. Aucune bibliothèque à installer.

## 1. Cloner

```bash
git clone https://github.com/auceps-dev-team/Awesome-Open-source-projet
cd Awesome-Open-source-projet
python -m aosp find "facturation" -n 5        # vérifie que tout fonctionne
python -m unittest discover -s tests
```

Facultatif : `pip install -e .` ajoute les commandes `aosp` et `oss-find` au terminal.

## 2. Rendre le catalogue disponible à Claude Code partout

**Windows (PowerShell)**

```powershell
$repo = "C:\Users\<vous>\source\Awesome-Open-source-projet"
[Environment]::SetEnvironmentVariable("AOSP_HOME", $repo, "User")
New-Item -ItemType Directory -Force "$HOME\.claude\skills\find-reference", "$HOME\.claude\commands" | Out-Null
Copy-Item "$repo\.claude\skills\find-reference\SKILL.md" "$HOME\.claude\skills\find-reference\"
Copy-Item "$repo\.claude\commands\reference.md" "$HOME\.claude\commands\"
Add-Content "$HOME\.claude\CLAUDE.md" "`n@$($repo -replace '\\','/')/CLAUDE.md"
```

**macOS / Linux**

```bash
repo="$HOME/src/Awesome-Open-source-projet"
echo "export AOSP_HOME=\"$repo\"" >> ~/.bashrc
mkdir -p ~/.claude/skills/find-reference ~/.claude/commands
cp "$repo/.claude/skills/find-reference/SKILL.md" ~/.claude/skills/find-reference/
cp "$repo/.claude/commands/reference.md" ~/.claude/commands/
printf '\n@%s/CLAUDE.md\n' "$repo" >> ~/.claude/CLAUDE.md
```

Rouvrez le terminal, puis dans n'importe quel projet : `/reference prise de rendez-vous pour cliniques`.

## 3. Mise à jour automatique (GitHub)

Le workflow `.github/workflows/update.yml` tourne chaque lundi : collecte incrémentale, enrichissement GraphQL avec le `GITHUB_TOKEN` fourni par Actions, reconstruction, README, contrôle, puis commit. Il faut autoriser l'écriture : *Settings → Actions → General → Workflow permissions → Read and write*.
