# Marlon CLI

CLI para Linux com métricas do sistema, utilitários de desenvolvimento e automações locais.

## Recursos

- Painel geral do sistema.
- Discos físicos e partições.
- Containers e limpeza do Docker.
- Portas TCP em escuta.
- Versões das ferramentas de desenvolvimento.
- Organização da pasta Downloads.
- Localização de pastas `node_modules` e `vendor`.
- Ajuda detalhada com exemplos para cada comando.

## Instalação

```bash
chmod +x install.sh
./install.sh
```

O comando padrão será:

```bash
marlon --help
```

### Escolher outro alias

O nome do comando pode ser definido durante a instalação:

```bash
./install.sh --alias mc
mc --help
```

Também é possível usar uma variável de ambiente:

```bash
MARLON_CLI_ALIAS=syskit ./install.sh
syskit --help
```

O alias escolhido também será exibido automaticamente nas telas de ajuda.

## Ajuda

Ajuda geral:

```bash
marlon --help
```

Ajuda de um comando específico:

```bash
marlon docker --help
marlon docker nuke --help
marlon downloads --help
marlon dependencies --help
```

## Exemplos

```bash
marlon
marlon status
marlon disks
marlon docker
marlon docker clean
marlon dev
marlon ports
marlon downloads --dry-run
marlon downloads --folder "$HOME/Downloads"
marlon dependencies "$HOME/Projetos"
marlon deps "$HOME/Projetos" --csv "$HOME/relatorio.csv"
```

## Publicação no GitHub

```bash
git init
git add .
git commit -m "Initial public release"
git branch -M main
git remote add origin URL_DO_REPOSITORIO
git push -u origin main
```

O projeto inclui `.gitignore` e licença MIT. Revise o histórico antes de publicar para garantir que nenhum segredo, token ou arquivo pessoal tenha sido commitado.

## Desenvolvimento

1. Crie um módulo em `marlon_cli/commands/`.
2. Implemente uma função `register(subparsers)`.
3. Importe o módulo em `marlon_cli/main.py`.
4. Registre o comando em `build_parser()`.
5. Inclua descrição, opções e exemplos na ajuda do comando.

## Licença

Distribuído sob a licença MIT.
