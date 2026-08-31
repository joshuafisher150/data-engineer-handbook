# Setup

Written for a **Chromebook running the Linux (Crostini) container**, with VS Code. If you're
on plain Ubuntu/Debian, skip §1 — everything else is identical.

---

## 1. Chromebook Linux container

If Linux isn't on yet: **Settings → Advanced → Developers → Linux development environment →
Turn on.** When it asks for disk size, give it **at least 20 GB** — the default 10 GB will
run out once you have Python packages, Docker images, and a couple of datasets. You can
resize later in the same settings page, but it's less annoying to do now.

Open **Terminal** and install the basics:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y \
    git curl wget unzip build-essential \
    python3 python3-pip python3-venv \
    openjdk-17-jdk
```

Check what you're working with — this matters later:

```bash
python3 --version          # want 3.10+; Debian bookworm ships 3.11
java -version              # want 17 (PySpark 3.5 supports 8, 11, or 17)
dpkg --print-architecture  # amd64 or arm64
nproc && free -h           # cores and RAM
```

### Two Chromebook gotchas

**Architecture.** Many Chromebooks are **arm64**, not amd64. Almost everything here works
fine on ARM (Python, OpenJDK, Spark), but occasionally a Docker image or a `.deb` won't have
an ARM build. If `dpkg --print-architecture` says `arm64`, grab ARM builds when a download
page offers a choice.

**Files don't cross the boundary automatically.** Anything you download in the Chrome
browser lands in Chrome OS's **Downloads**, which is a *different filesystem* from your
Linux home directory. In the Files app, right-click the file → **"Copy to Linux files."**
Then it shows up in `~/`. Everyone hits this once.

---

## 2. Connect to GitHub and create the repo

The `gh` CLI is by far the easiest path — it handles authentication *and* creates the repo
in one command, no SSH keys, no tokens to paste.

### Install the GitHub CLI

```bash
sudo mkdir -p -m 755 /etc/apt/keyrings
wget -qO- https://cli.github.com/packages/githubcli-archive-keyring.gpg \
  | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null
sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" \
  | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null
sudo apt update && sudo apt install gh -y
```

### Authenticate

```bash
gh auth login
```

Answer: **GitHub.com** → **HTTPS** → **Yes** (authenticate Git with your GitHub
credentials) → **Login with a web browser**.

It prints a one-time code like `ABCD-1234`. Copy it, press Enter, and a browser tab opens on
the ChromeOS side. Paste the code, authorize, come back to the terminal.

> If the browser doesn't open automatically (common on Crostini), `gh` also prints the URL —
> open `https://github.com/login/device` in Chrome manually and enter the code there.

Verify:

```bash
gh auth status
```

### Tell git who you are

```bash
git config --global user.name  "Joshua Fisher"
git config --global user.email "joshuafisher150@gmail.com"
git config --global init.defaultBranch main
```

> Use the same email as your GitHub account, or your commits won't be linked to your
> profile — and the green-squares commit history is part of the evidence here.

### Create the repo and push

From inside the `data-intelligence-fast-track` folder:

```bash
cd ~/data-intelligence-fast-track

git init
git add .
git commit -m "Initial commit: fast-track data engineering curriculum"

gh repo create data-intelligence-fast-track \
    --private \
    --source=. \
    --remote=origin \
    --push
```

That single `gh repo create` makes the GitHub repo, wires up `origin`, and pushes. Done.

```bash
gh repo view --web    # opens it in the browser
```

**Private or public?** Start **private**. It currently contains a target-employer analysis
and interview strategy — not something to have indexed while you're interviewing. Once the
capstone is built and you've stripped the job-specific docs, flip it public as a portfolio
piece:

```bash
gh repo edit --visibility public --accept-visibility-change-consequences
```

### Daily rhythm from here

```bash
git add -A
git commit -m "week 2: incremental load with watermark"
git push
```

Commit **daily and small**. The req names source control explicitly, and a hiring manager
who opens your repo sees a 10-week history of steady work. That reads as trajectory, which
is exactly what an Engineer I req is buying.

### If you'd rather use SSH keys

```bash
ssh-keygen -t ed25519 -C "joshuafisher150@gmail.com"     # Enter through the prompts
eval "$(ssh-agent -s)" && ssh-add ~/.ssh/id_ed25519
gh ssh-key add ~/.ssh/id_ed25519.pub --title "chromebook-crostini"
ssh -T git@github.com                                     # expect a success greeting
```

(`gh ssh-key add` needs `gh auth login` done first. Without `gh`, paste the contents of
`~/.ssh/id_ed25519.pub` into GitHub → Settings → SSH and GPG keys.)

---

## 3. VS Code

On a Chromebook, VS Code installs **inside** the Linux container and runs as a Linux app.

```bash
# Pick the build matching `dpkg --print-architecture`
# amd64: https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-x64
# arm64: https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-arm64

cd ~/Downloads   # or wherever you copied it to Linux files
sudo apt install ./code_*.deb
code .
```

Extensions worth having:

| Extension | Why |
|---|---|
| **Python** (Microsoft) | interpreter selection, debugging |
| **Pylance** | fast type checking and autocomplete |
| **Ruff** | the linter/formatter this repo is configured for |
| **Jupyter** | for exploration only — the real work goes in `.py` files |
| **GitLens** | makes git history legible |
| **Docker** | manage the compose stack |
| **SQL Server (mssql)** | connect to SQL Server directly, relevant to the target stack |

Point VS Code at the project's virtualenv: **Ctrl+Shift+P → "Python: Select Interpreter" →
`./.venv/bin/python`**. If you skip this, the editor lints against system Python and shows
false import errors for everything.

---

## 4. Python environment

```bash
cd ~/data-intelligence-fast-track

python3 -m venv .venv
source .venv/bin/activate          # you need this in every new terminal
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .                   # makes `import dentalpipe` work anywhere
```

Or just `make setup`.

Verify:

```bash
python -c "import pandas, pyspark; print(pandas.__version__, pyspark.__version__)"
python -m dentalpipe.generate --out data/raw --patients 2000
pytest
```

> **Install PySpark last, and only when you reach Week 5.** It pulls a few hundred MB and
> needs the JDK. There's no reason to fight it during Week 1.

**Tip:** add `source ~/data-intelligence-fast-track/.venv/bin/activate` to your `~/.bashrc`
if you get tired of typing it, or install `direnv`.

---

## 5. Docker (needed from Week 8)

Docker runs in Crostini, but it's a container inside a VM, so it's slower and hungrier than
on a normal Linux box.

```bash
sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER
# Log out of the Linux container and back in (or: sudo systemctl restart docker)
docker run --rm hello-world
```

Then:

```bash
make up      # Postgres, Kafka, MinIO, MLflow
make down
```

**If your Chromebook has 8 GB of RAM or less**, don't try to run the whole stack at once.
Start only what you need:

```bash
docker compose up -d postgres        # weeks 2-4
docker compose up -d kafka           # week 9
```

---

## 6. When the Chromebook isn't enough

Spark on a low-RAM ARM Chromebook is painful. That's a hardware limit, not a you problem,
and there are good free ways around it. Any of these is *also* closer to how you'd actually
work at PDS:

| Option | Good for | Notes |
|---|---|---|
| **Microsoft Fabric trial** | Weeks 5–7, and the actual target stack | A trial capacity gives you a real Lakehouse, Spark notebooks, Data Factory pipelines, and Power BI. **This is the single most job-relevant environment you can practice in.** Sign up with a work or personal Microsoft account. |
| **Google Colab** | Weeks 5–6 | Free, browser-based, `pip install pyspark` works in a Colab cell. Fine for learning the DataFrame API. |
| **Databricks free tier** | Weeks 5–6, 9 | Managed Spark notebooks plus MLflow built in. (Community Edition has been replaced by a newer free tier — check the current signup.) |
| **DuckDB** | Weeks 3–4, 8 | `pip install duckdb`. Runs analytical SQL over Parquet/CSV on a laptop, fast, no JVM, no cluster. Not on the req, but an outstanding tool for local development and a good thing to have an opinion about. |
| **A cheap cloud VM** | anything | An Azure/GCP free-tier VM gives you a real amd64 Linux box. Overkill unless you hit a wall. |

**Do the Fabric trial.** Even a few hours in it means you can say "I've built a pipeline in
Fabric" instead of "I've read about Fabric," and it's a preferred qualification on the req.

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: dentalpipe` | You didn't `pip install -e .`, or the venv isn't active |
| `JAVA_HOME is not set` (Spark) | `export JAVA_HOME=$(dirname $(dirname $(readlink -f $(which java))))` — add to `~/.bashrc` |
| Spark job hangs or the container dies | Not enough RAM. Shrink the dataset, or `.config("spark.driver.memory", "2g")` |
| `pip install` killed | Out of memory. `pip install --no-cache-dir <pkg>`, one at a time |
| `permission denied` on docker | You skipped `usermod -aG docker $USER`, or didn't restart the container |
| VS Code shows import errors but code runs | Wrong interpreter selected — see §3 |
| No space left on device | Resize the Linux disk in ChromeOS Settings; `docker system prune -a` |
| Downloaded file isn't in `~/` | It's in ChromeOS Downloads — "Copy to Linux files" in the Files app |
