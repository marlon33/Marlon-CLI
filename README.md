# Marlon CLI

Uma CLI simples para Linux que reúne informações do computador, ferramentas de diagnóstico e automações úteis em um único comando.

O **Marlon CLI** foi pensado para ser útil tanto para usuários comuns quanto para desenvolvedores e pessoas que administram o próprio ambiente Linux. Você não precisa usar todos os recursos: instale a ferramenta e utilize apenas os comandos que fizerem sentido para você.

## O que é possível fazer

| Comando | Para que serve | Perfil |
| --- | --- | --- |
| `marlon` | Exibe um resumo do computador | Todos |
| `marlon status` | CPU, memória, disco, bateria, temperatura, IP, Docker e atualizações | Todos |
| `marlon disks` | Mostra discos físicos, partições, montagem e espaço utilizado | Todos |
| `marlon ports` | Lista portas TCP abertas e, quando possível, seus processos | Intermediário |
| `marlon downloads` | Organiza arquivos de uma pasta automaticamente por tipo | Todos |
| `marlon dev` | Mostra as ferramentas de desenvolvimento instaladas e suas versões | Desenvolvedores |
| `marlon dependencies` | Localiza pastas `node_modules` e `vendor` e calcula o espaço utilizado | Desenvolvedores |
| `marlon docker` | Exibe containers e uso de disco do Docker | Docker |
| `marlon docker stop` | Para e remove todos os containers e redes não utilizadas, preservando imagens e volumes | Docker |
| `marlon docker clean` | Remove recursos Docker que não estão sendo utilizados | Docker |
| `marlon docker nuke` | Remove containers, imagens, volumes, redes e caches do Docker | Avançado |

> [!IMPORTANT]
> Alguns comandos do Docker são destrutivos. Leia a seção **Segurança dos comandos Docker** antes de utilizar `clean` ou `nuke`.

---

## Compatibilidade

O projeto foi desenvolvido para **Linux**.

Ele utiliza recursos e comandos comuns do ambiente Linux, como `lsblk`, `ss`/`netstat` e, quando disponível, `apt`.

Distribuições baseadas em Debian/Ubuntu, como Ubuntu, Linux Mint, Pop!_OS e Zorin OS, são o cenário mais compatível atualmente.

Algumas informações podem aparecer como indisponíveis dependendo do hardware, da distribuição ou dos programas instalados. Por exemplo:

- temperatura depende dos sensores expostos pelo sistema;
- bateria não estará disponível em computadores sem bateria;
- consulta de atualizações usa `apt`;
- informações de portas dependem de `ss` ou `netstat`;
- recursos Docker exigem Docker instalado e acessível pelo usuário.

---

## Requisitos

### Obrigatórios

- Linux
- Python 3
- suporte a ambientes virtuais (`venv`)
- acesso a um terminal

As dependências Python são instaladas automaticamente pelo instalador:

- `rich`
- `psutil`

### Opcionais

Alguns recursos dependem de programas externos:

- Docker — para os comandos `marlon docker`
- `ss` ou `netstat` — para `marlon ports`
- `lsblk` — para `marlon disks`
- APT — para exibir a quantidade de atualizações disponíveis
- PHP, Composer, Node.js, npm, Git e Docker — apenas para que `marlon dev` consiga mostrar suas versões

A ausência de uma ferramenta opcional não impede o uso dos demais recursos da CLI.

---

# Instalação

Clone ou baixe este repositório e, dentro da pasta do projeto, execute:

```bash
chmod +x install.sh
./install.sh
```

O instalador:

1. verifica se o Python 3 está disponível;
2. cria um ambiente virtual em `~/.local/share/marlon-cli/venv`;
3. instala as dependências Python;
4. cria o comando `marlon` em `~/.local/bin`;
5. adiciona `~/.local/bin` ao `PATH` quando necessário.

Depois da instalação, abra um novo terminal ou recarregue a configuração do shell.

Para Bash:

```bash
source ~/.bashrc
```

Para Zsh:

```bash
source ~/.zshrc
```

Teste a instalação:

```bash
marlon --help
```

Para consultar a versão:

```bash
marlon --version
```

---

## Escolhendo outro nome para o comando

Você não precisa utilizar `marlon` como nome do comando.

Durante a instalação:

```bash
./install.sh --alias mc
```

Depois:

```bash
mc --help
```

Também é possível definir o alias por variável de ambiente:

```bash
MARLON_CLI_ALIAS=syskit ./install.sh
```

E utilizar:

```bash
syskit status
```

Os exemplos exibidos pela ajuda da CLI passam a utilizar automaticamente o alias escolhido.

---

# Primeiros passos

Para quem acabou de instalar, estes são bons comandos para conhecer a ferramenta.

### Visão geral do computador

```bash
marlon
```

ou:

```bash
marlon status
```

Exibe informações como:

- sistema operacional;
- hostname;
- uso de CPU;
- temperatura, quando disponível;
- memória;
- espaço do disco `/`;
- bateria;
- estado do Docker;
- IP local;
- atualizações disponíveis em sistemas com APT;
- tempo ligado (uptime);
- usuário atual.

### Ver discos e partições

```bash
marlon disks
```

Mostra os discos físicos encontrados e informações como sistema de arquivos, ponto de montagem, capacidade, espaço utilizado e espaço livre.

### Descobrir portas abertas

```bash
marlon ports
```

Mostra portas TCP em escuta.

Algumas informações de processo podem exigir permissões administrativas:

```bash
sudo marlon ports
```

Use `sudo` somente quando realmente precisar dessas informações adicionais.

---

# Organizador de arquivos

O comando `downloads` organiza arquivos por extensão.

Por padrão ele utiliza:

```text
~/Downloads
```

Antes de mover qualquer coisa, é recomendado executar uma simulação:

```bash
marlon downloads --dry-run
```

A simulação mostra o que aconteceria sem alterar os arquivos.

Para executar a organização:

```bash
marlon downloads
```

Os arquivos são separados em categorias como:

- Imagens
- Documentos
- Planilhas
- Apresentacoes
- Compactados
- Videos
- Audios
- Instaladores
- Codigos
- Fontes
- Torrents
- Outros

Arquivos ocultos e diretórios são ignorados.

Se já existir um arquivo com o mesmo nome no destino, a CLI não sobrescreve o arquivo existente. Um novo nome é criado automaticamente.

Por exemplo:

```text
foto.jpg
foto_1.jpg
foto_2.jpg
```

## Organizar outra pasta

Você também pode escolher qualquer outra pasta:

```bash
marlon downloads --folder "$HOME/Documentos"
```

Sempre faça uma simulação primeiro quando estiver utilizando o comando em uma pasta importante:

```bash
marlon downloads --folder "$HOME/Documentos" --dry-run
```

---

# Ferramentas para desenvolvedores

## Verificar ambiente de desenvolvimento

```bash
marlon dev
```

A CLI verifica atualmente:

- PHP
- Composer
- Node.js
- npm
- Python
- Git
- Docker

Ferramentas não instaladas aparecem como **Não instalado**.

O comando apenas consulta as ferramentas; ele não instala, atualiza ou remove nenhuma delas.

---

## Encontrar `node_modules` e `vendor`

Projetos JavaScript/TypeScript e PHP podem acumular vários gigabytes em dependências.

Para analisar o diretório atual:

```bash
marlon dependencies
```

Também existe o alias:

```bash
marlon deps
```

Para analisar uma pasta específica:

```bash
marlon dependencies "$HOME/Projetos"
```

A CLI procura por:

```text
node_modules
vendor
```

e mostra:

- caminho;
- tipo;
- quantidade de arquivos;
- espaço ocupado.

Ela **não remove essas pastas**.

### Exportar relatório CSV

```bash
marlon dependencies "$HOME/Projetos" --csv "$HOME/relatorio.csv"
```

Isso permite analisar os resultados posteriormente em Excel, LibreOffice Calc ou outra ferramenta compatível com CSV.

---

# Docker

Os comandos Docker só funcionam quando:

1. Docker está instalado;
2. o daemon do Docker está em execução;
3. o usuário atual possui permissão para acessar o Docker.

Para consultar o estado atual:

```bash
marlon docker
```

A CLI mostra os containers existentes, incluindo:

- nome;
- imagem;
- status;
- portas.

Também exibe o uso de espaço calculado pelo Docker.

---

## `marlon docker stop`

```bash
marlon docker stop
```

Este comando funciona como uma desmontagem **global** do ambiente Docker local.

Ele:

- para todos os containers;
- remove todos os containers;
- remove redes personalizadas que ficaram sem uso;
- preserva imagens;
- preserva volumes;
- preserva cache de build.

O comportamento é semelhante à ideia de `docker compose down`, porém não está limitado ao projeto Compose do diretório atual: ele atua sobre **todos os containers do Docker local**.

> [!WARNING]
> Se você possui containers de vários projetos rodando ao mesmo tempo, todos eles serão afetados.

Os volumes são preservados, portanto bancos de dados armazenados corretamente em volumes Docker não são removidos por este comando.

---

## `marlon docker clean`

```bash
marlon docker clean
```

Executa uma limpeza de recursos Docker não utilizados.

Pode remover:

- containers parados;
- imagens não utilizadas;
- volumes não utilizados;
- redes não utilizadas;
- cache de build.

> [!WARNING]
> Embora o comando preserve recursos em uso, volumes sem vínculo com containers existentes podem ser removidos. Verifique seu ambiente antes de executá-lo.

---

## `marlon docker nuke`

```bash
marlon docker nuke
```

Este é o comando mais destrutivo da CLI.

Ele foi criado para situações em que você realmente deseja zerar o ambiente Docker local.

Pode remover:

- todos os containers;
- todas as imagens;
- todos os volumes;
- bancos de dados armazenados nesses volumes;
- redes personalizadas;
- cache de build.

Por segurança, a CLI solicita duas confirmações antes de continuar.

Para automações, existe:

```bash
marlon docker nuke --yes
```

> [!CAUTION]
> `--yes` ignora as confirmações interativas. Não utilize esse parâmetro sem ter certeza de que os dados Docker podem ser apagados.

---

# Segurança dos comandos Docker

Uma forma simples de entender os três comandos:

| Comando | Containers | Imagens | Volumes | Redes sem uso | Build cache |
| --- | --- | --- | --- | --- | --- |
| `docker stop` | Remove | Mantém | Mantém | Remove | Mantém |
| `docker clean` | Remove parados | Remove não utilizadas | Remove não utilizados | Remove | Remove |
| `docker nuke` | Remove tudo | Remove tudo | **Remove tudo** | Remove | Remove |

Para uso cotidiano:

```text
Preciso apenas desmontar meus containers
        ↓
marlon docker stop

Quero recuperar espaço de recursos sem uso
        ↓
marlon docker clean

Quero apagar completamente meu ambiente Docker
        ↓
marlon docker nuke
```

Se houver dados importantes em bancos PostgreSQL, MySQL, MariaDB ou outros serviços, mantenha backups independentemente da utilização de volumes Docker.

---

# Ajuda

A ajuda geral está disponível em:

```bash
marlon --help
```

Cada comando possui sua própria documentação:

```bash
marlon status --help
marlon disks --help
marlon ports --help
marlon downloads --help
marlon dependencies --help
marlon docker --help
marlon docker stop --help
marlon docker clean --help
marlon docker nuke --help
```

---

# Exemplos rápidos

### Usuário comum

```bash
# Como está meu computador?
marlon

# Quanto espaço meus discos possuem?
marlon disks

# Organizar Downloads sem alterar nada primeiro
marlon downloads --dry-run

# Organizar de verdade
marlon downloads
```

### Desenvolvedor

```bash
# Conferir ferramentas instaladas
marlon dev

# Descobrir dependências pesadas
marlon deps "$HOME/Projetos"

# Gerar relatório
marlon deps "$HOME/Projetos" --csv "$HOME/dependencias.csv"

# Ver portas locais
marlon ports
```

### Docker

```bash
# Consultar containers
marlon docker

# Desmontar todos os containers preservando imagens e volumes
marlon docker stop

# Limpar recursos sem uso
marlon docker clean
```

---

# Estrutura do projeto

```text
.
├── install.sh
├── marlon.py
├── requirements.txt
├── LICENSE
├── README.md
└── marlon_cli
    ├── __init__.py
    ├── help.py
    ├── main.py
    ├── utils.py
    └── commands
        ├── dependencies.py
        ├── dev.py
        ├── disks.py
        ├── docker.py
        ├── downloads.py
        ├── ports.py
        └── status.py
```

---

# Desenvolvimento

Novos comandos podem ser adicionados em `marlon_cli/commands/`.

Fluxo básico:

1. crie um módulo para o comando;
2. implemente `register(subparsers)`;
3. implemente o handler do comando;
4. importe o módulo em `marlon_cli/main.py`;
5. registre o comando em `build_parser()`;
6. adicione descrição, opções e exemplos à ajuda;
7. atualize este README quando o comportamento público da CLI mudar.

Procure manter comandos destrutivos claramente identificados e, quando apropriado, protegidos por confirmação.

---

# Solução de problemas

## `marlon: command not found`

Verifique se `~/.local/bin` está no `PATH`:

```bash
echo "$PATH"
```

Você pode recarregar seu shell:

```bash
source ~/.bashrc
```

ou:

```bash
source ~/.zshrc
```

Depois tente:

```bash
marlon --help
```

## Docker não está acessível

Teste:

```bash
docker info
```

Se esse comando também falhar, o problema está na instalação, no serviço ou nas permissões do Docker, e não no Marlon CLI.

## Temperatura aparece como indisponível

Nem todo hardware ou ambiente virtual expõe sensores de temperatura de uma forma que o `psutil` consiga consultar. Isso não afeta os demais comandos.

## Atualizações mostram `APT não encontrado`

A consulta atual de atualizações utiliza APT. Em distribuições que usam outro gerenciador de pacotes, o restante do Marlon CLI continua funcionando normalmente.

## `ports` não mostra o processo

O sistema pode restringir informações sobre processos pertencentes a outros usuários. Quando necessário:

```bash
sudo marlon ports
```

---

# Privacidade

O Marlon CLI executa suas operações localmente.

O código atual não implementa envio de métricas, telemetria ou informações do computador para um servidor externo.

O comando de status tenta determinar o IP local através da interface de rede utilizada pelo sistema, mas não envia um relatório ou histórico dessas informações.

---

# Contribuindo

Contribuições, correções e novas ideias são bem-vindas.

Antes de enviar alterações:

1. mantenha os comandos simples e previsíveis;
2. evite ações destrutivas sem avisos claros;
3. mantenha compatibilidade com usuários que não possuem ferramentas opcionais;
4. atualize a ajuda e o README quando adicionar ou alterar comandos;
5. não inclua tokens, senhas, arquivos pessoais ou outros segredos no repositório.

---

# Licença

Distribuído sob a licença MIT. Consulte o arquivo `LICENSE` para mais informações.
