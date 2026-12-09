# KitRedes

**Plataforma de apoio ao ensino prático de Redes de Computadores**

O KitRedes é uma aplicação web desenvolvida como projeto acadêmico do curso de Análise e Desenvolvimento de Sistemas do Instituto Federal Baiano – Campus Guanambi.

O sistema tem como finalidade apoiar atividades práticas de ensino de Redes de Computadores por meio da organização de equipamentos, kits educacionais e atividades didáticas.

A plataforma permite que professores organizem os recursos utilizados nas práticas e que estudantes consultem as atividades e suas orientações.

---

## 1. Objetivos do projeto

- Organizar os equipamentos utilizados nas aulas práticas de Redes de Computadores.
- Gerenciar kits educacionais compostos por diferentes equipamentos.
- Disponibilizar atividades práticas para os estudantes.
- Apresentar objetivos, descrições, organização e produtos esperados das atividades.
- Permitir o gerenciamento de informações de acordo com o perfil de acesso.
- Apoiar o processo de ensino e aprendizagem por meio de uma plataforma web.

## 2. Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python 3.13.9 | Linguagem de programação |
| Django 6.0.8 | Framework web |
| SQLite | Banco de dados durante o desenvolvimento |
| HTML5 | Estrutura das páginas |
| CSS3 | Estilização |
| JavaScript | Recursos de interação |
| Bootstrap 5.3.8 | Componentes e responsividade |
| Bootstrap Icons | Ícones da interface |
| Git e GitHub | Versionamento e colaboração |

## 3. Funcionalidades

### 3.1. Área administrativa

- Acesso administrativo ao sistema.
- Visualização do painel administrativo.
- Gerenciamento das solicitações de cadastro de professores.
- Aprovação e recusa de solicitações de acesso.
- Administração dos registros e permissões do sistema.

### 3.2. Área do professor

- Cadastro e solicitação de acesso.
- Configurações do perfil.
- Gerenciamento de categorias.
- Cadastro, consulta, edição e exclusão de equipamentos.
- Cadastro e gerenciamento de kits educacionais.
- Associação de equipamentos aos kits.
- Cadastro e gerenciamento de atividades práticas.
- Organização de etapas para as atividades, quando necessário.

### 3.3. Área do estudante

- Cadastro de estudantes.
- Acesso por matrícula e senha.
- Painel do estudante.
- Consulta das atividades práticas disponíveis.
- Visualização dos detalhes das atividades.
- Consulta dos kits utilizados, objetivos, descrições, organização e produtos esperados.
- Visualização das etapas e imagens, quando cadastradas pelo professor.

As etapas são complementares e não obrigatórias para o cadastro de uma atividade.

## 4. Organização do projeto

A aplicação está organizada em um projeto Django chamado `config` e uma aplicação principal chamada `equipamentos`.

Estrutura simplificada:

```text
estoque_redes/
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── equipamentos/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   ├── permissoes.py
│   ├── tests.py
│   │
│   ├── static/
│   │   └── css/
│   │       └── estilo.css
│   │
│   └── templates/
│       ├── administração/
│       ├── aluno/
│       ├── professor/
│       ├── equipamentos/
│       │   ├── atividades/
│       │   ├── categorias/
│       │   ├── etapas/
│       │   └── kits/
│       │
│       └── HTML/
│           └── BASE/
│
├── media/
├── manage.py
├── db.sqlite3
└── README.md
```

*Observação: arquivos adicionais de configuração, dependências e controle de versão podem existir na raiz do projeto.*

## 5. Modelagem de dados

O sistema utiliza modelos Django para representar as principais entidades da aplicação.

- **Categoria:** organiza os equipamentos em categorias.
- **Equipamento:** armazena os dados dos equipamentos disponíveis.
- **Kit:** representa um conjunto de equipamentos utilizado nas atividades.
- **ItemKit:** estabelece a relação entre kits e equipamentos, incluindo suas quantidades.
- **Atividade:** representa uma atividade prática associada a um kit.
- **Etapa:** permite dividir uma atividade em instruções menores, com possibilidade de adicionar imagens.
- **Perfil:** armazena informações complementares dos usuários, como matrícula e tipo de acesso.
- **AutorizacaoAcesso:** controla informações relacionadas à autorização de acesso.
- **CodigoVerificacao:** auxilia no processo de verificação de cadastro.
- **SolicitacaoProfessor:** registra solicitações de acesso de professores.

## 6. Requisitos para execução

Para executar o projeto localmente, é necessário ter:

- Python 3.13 ou compatível.
- pip.
- Git.
- Um editor de código, como Visual Studio Code.

## 7. Instalação e configuração

### 7.1. Clonar o repositório

```bash
git clone https://github.com/MilenaPiresTech/kitredes.git
```

### 7.2. Entrar na pasta do projeto

```bash
cd kitredes
```

### 7.3. Criar um ambiente virtual

```bash
python -m venv venv
```

### 7.4. Ativar o ambiente virtual

No Windows:

```bash
venv\Scripts\activate
```

### 7.5. Instalar as dependências

Caso o projeto tenha um arquivo `requirements.txt`:

```bash
pip install -r requirements.txt
```

Caso ainda não tenha esse arquivo, instale as dependências necessárias, incluindo Django e Pillow para o suporte a imagens:

```bash
pip install Django==6.0.8 Pillow
```

### 7.6. Aplicar as migrações

```bash
python manage.py migrate
```

### 7.7. Criar um superusuário

```bash
python manage.py createsuperuser
```

Esse comando permite criar uma conta administrativa para acessar o painel do Django.

### 7.8. Executar o servidor

```bash
python manage.py runserver
```

O sistema ficará disponível localmente em:

http://127.0.0.1:8000/

## 8. Principais endereços

| Página | Endereço |
|---|---|
| Página inicial | `/inicio/` |
| Login | `/login/` |
| Cadastro de aluno | `/cadastro/aluno/` |
| Cadastro de professor | `/cadastro/professor/` |
| Painel do aluno | `/aluno/painel/` |
| Atividades do aluno | `/aluno/atividades/` |
| Configurações do professor | `/configuracoes/` |
| Categorias | `/categorias/` |
| Equipamentos | `/equipamentos/` |
| Kits | `/kits/` |
| Atividades | `/atividades/` |
| Etapas | `/etapas/` |
| Login administrativo | `/administracao/login/` |
| Painel administrativo | `/administracao/painel/` |
| Administração Django | `/admin/` |

## 9. Banco de dados

Durante o desenvolvimento, o projeto utiliza SQLite.

O banco de dados é gerenciado pelo sistema de migrações do Django.

Sempre que houver alterações nos modelos, utilize:

```bash
python manage.py makemigrations
```

Em seguida:

```bash
python manage.py migrate
```

**Importante:** não exclua o banco de dados para resolver problemas de migração sem antes verificar a origem do erro e realizar um backup.

## 10. Testes

O projeto possui testes automatizados organizados no arquivo:

```text
equipamentos/tests.py
```

Para executar os testes:

```bash
python manage.py test
```

Para verificar possíveis problemas de configuração:

```bash
python manage.py check
```

## 11. Versionamento e colaboração

O desenvolvimento utiliza Git e GitHub para controle de versões e colaboração entre os integrantes.

Recomenda-se que cada integrante:

1. Atualize sua cópia local antes de iniciar alterações.
2. Trabalhe nas funcionalidades atribuídas.
3. Realize commits identificando as alterações realizadas.
4. Envie suas atualizações para o repositório remoto.
5. Verifique possíveis conflitos antes de integrar alterações.

Comandos principais:

```bash
git pull origin main
```

```bash
git add .
```

```bash
git commit -m "Descrição das alterações"
```

```bash
git push origin main
```

Repositório oficial:

https://github.com/MilenaPiresTech/kitredes

## 12. Considerações finais

O KitRedes busca contribuir para a organização e o desenvolvimento de atividades práticas no ensino de Redes de Computadores, aproximando os conteúdos teóricos da utilização de equipamentos e recursos reais.

A plataforma foi desenvolvida com Django e tecnologias web, priorizando a organização das informações, o controle de acesso e a disponibilização de materiais de apoio aos estudantes.

---

## 🎥 Vídeo de apresentação

[Assistir à apresentação do KitRedes no YouTube](https://youtu.be/Za_c7UhTWH4)

## 📄 Documentação do projeto

O documento completo do projeto está disponível na pasta `docs`.

[Visualizar PDF do projeto](docs/NOME_DO_ARQUIVO.pdf)

**Projeto acadêmico — Análise e Desenvolvimento de Sistemas**

**Instituto Federal Baiano — Campus Guanambi**