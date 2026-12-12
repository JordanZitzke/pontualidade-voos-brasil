# Ambiente de desenvolvimento

Como preparar a máquina para rodar o projeto, com os problemas encontrados e as soluções.

O README traz só os comandos do projeto. Este documento cobre a instalação das ferramentas, feita **uma vez por máquina**.

| Ferramenta | Versão usada | Papel |
|---|---|---|
| Python | 3.11 | Scripts, notebooks e dashboard |
| Docker Engine + Compose | 29.x / v5 | Roda o PostgreSQL sem instalá-lo no sistema |
| PostgreSQL | 18 (imagem `postgres:18`) | Banco com os schemas `raw`, `staging` e `marts` |

Bibliotecas Python e versões: [`requirements.txt`](../requirements.txt).

## Linux (Ubuntu 22.04 / Pop!_OS 22.04) — testado

### 1. Docker

Instalação pelo repositório oficial do Docker. A versão do repositório do Ubuntu (`docker.io`) costuma estar desatualizada.

```bash
# remover versões antigas ou não oficiais (pode dizer "not installed")
sudo apt remove docker.io docker-compose docker-doc podman-docker containerd runc

# chave do repositório oficial
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# repositório (no Pop!_OS, use "jammy" fixo: o Docker não reconhece o codinome próprio da distribuição)
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu jammy stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update

# Docker Engine + plugin Compose
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# usar o Docker sem sudo
sudo usermod -aG docker $USER
```

Depois do `usermod`, **faça logout e login** (ou reinicie) e teste:

```bash
groups                 # deve listar "docker"
docker run hello-world
docker compose version
```

### 2. Python

```bash
python3 --version      # precisa ser 3.11 ou superior
```

Daqui em diante, siga a seção **Como rodar** do [README](../README.md).

## Windows — a validar

> Ainda não testado neste projeto. Os passos seguem a documentação oficial.

1. Instalar o [Python 3.11+](https://www.python.org/downloads/windows/) e marcar **"Add python.exe to PATH"** no instalador.
2. Instalar o [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/). Ele usa o **WSL 2**, que pode exigir ativar a virtualização na BIOS e reiniciar o computador.
3. Abrir o Docker Desktop e esperar o status "Engine running" antes de usar `docker compose`.

## Problemas comuns

| Sintoma | Causa | Solução |
|---|---|---|
| `permission denied while trying to connect to the docker API at unix:///var/run/docker.sock` | O usuário entrou no grupo `docker`, mas a sessão ainda usa os grupos antigos. O terminal do VS Code herda os grupos de quando o VS Code abriu. | Logout e login, ou reiniciar. O `newgrp docker` resolve só no terminal onde é executado. |
| `psql` termina sem mostrar o resultado | A saída é larga e o `psql` abre o paginador (`less`), que limpa a tela ao sair. | Acrescentar `-P pager=off` ao comando. |
| Windows: `Activate.ps1 cannot be loaded because running scripts is disabled` | Política de execução do PowerShell. | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `port is already allocated` ao subir o banco | Já existe um PostgreSQL usando a porta 5432. | Trocar `POSTGRES_PORT` no `.env` (ex.: `5433`). |

## Comandos úteis do banco

```bash
docker compose up -d        # subir
docker compose ps           # ver estado (esperar "healthy")
docker compose down         # parar; os dados ficam no volume
docker compose down -v      # parar e APAGAR os dados
docker compose exec db psql -U pontualidade -d voos -P pager=off -c "select version();"
```
