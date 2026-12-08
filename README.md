# LogiJovem

Sistema web desenvolvido com Django para apoiar jovens aprendizes que atuam na área de logística de supermercados.

## Objetivo

Facilitar a organização da rotina de trabalho, apoiar o aprendizado e centralizar informações importantes para os aprendizes.

## Funcionalidades

- Consulta e organização de produtos e estoque.
- Leitura e consulta de códigos de barras.
- Organização de escalas, jornadas e pausas.
- Orientações sobre atividades e procedimentos.
- Comunicação e avisos.
- Registro de ocorrências.
- Consulta de filiais.
- Recursos de acessibilidade.

## Tecnologias

- Python
- Django 6.1.3
- HTML
- CSS
- JavaScript
- SQLite (ambiente local)

## Como executar

1. Clone este repositório.
2. Crie e ative um ambiente virtual.
3. Instale as dependências:

   `pip install -r requirements.txt`

4. Configure a variável de ambiente `DJANGO_SECRET_KEY`.
5. Execute as migrações:

   `python manage.py migrate`

6. Inicie o servidor:

   `python manage.py runserver`

## Configuração da chave secreta

No PowerShell, gere uma chave local com:

`$env:DJANGO_SECRET_KEY = python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`

Não compartilhe nem publique sua chave secreta.

## Status

Projeto em desenvolvimento.
