# Discogs Web Scraper

## Sobre o Projeto
Este projeto é um script de automação e web scraping realizado em Python. O objetivo é acessar o banco de dados musical Discogs, buscar por uma lista predefinida de artistas, navegar pelas discografias e extrair dados como: informações do perfil do artista, álbuns, gravadoras, ano de lançamento e faixas. 

O resultado da extração é salvo em um arquivo .jsonl.

## Jornada de Desenvolvimento e Decisões Técnicas
A construção deste projeto foi um processo iterativo, focado em resolver problemas progressivamente. Durante o desenvolvimento, as seguintes decisões e adaptações foram necessárias:

* **De HTML Estático para Selenium:** A ideia inicial era utilizar bibliotecas de requisição simples. No entanto, o site do Discogs utiliza carregamento sob demanda para listar os álbuns. Para contornar isso, adotei o Selenium WebDriver para simular o comportamento humano, inserindo comandos de scroll na página antes da extração.
* **XPath:** Inicialmente, tentei localizar elementos utilizando as classes CSS geradas pelo site. Percebi que essas classes são dinâmicas (ex: `class="info_LD8Q1"`) e poderiam quebrar fácil. Estudei e apliquei a busca por XPath e atributos constantes (como `href*='/master/'`), tornando o robô menos frágil a mudanças visuais no discogs.
* **Abordagem Procedural:** Embora tenha estudado a implementação via Programação Orientada a Objetos (Classes), optei por estruturar a versão final do código em funções procedurais. Isso tornou o fluxo de execução principal mais legível para o meu nível técnico atual e facilitou o isolamento de erros durante os testes.

## Fluxo e Organização do Código
O script está organizado de forma sequencial, coordenado pela função `main()`. O fluxo de execução funciona da seguinte maneira:

1. **Configuração Inicial:** O navegador Chrome é iniciado com um tamanho de janela em Full HD, para evitar que o site mude seu formato visual e esconda os links que o script precisa encontrar.
2. **Resolução de CAPTCHA:** O script acessa a página inicial do Discogs e pausa, aguardando que o usuário resolva manualmente o CAPTCHA.
3. **Busca dos artistas:** Para cada artista na lista de configuração, o script busca o nome e localiza o link oficial do perfil.
4. **Extração de Perfil:** Acessa a página do artista e extrai dados básicos (nome, sites, membros/nome real).
5. **Coleta de Discos:** Rola a página até o final para ativar o carregamento completo da discografia e captura os links dos álbuns.
6. **Extração Profunda:** Entra na página de cada álbum coletado, extraindo informações sobre eles, suas faixas e durações.
7. **Persistência:** Finaliza o loop e salva a lista de dicionários no arquivo `resultado_discogs.jsonl`.

## Pontos de Melhoria
Tenho ciência de que o código cumpre o objetivo, mas possui uma margem para evolução. Os principais pontos identificados para melhorias futuras são:

* **Integração com Banco de Dados:** Atualmente os dados são salvos em um arquivo de texto estruturado. O próximo passo seria integrar a função de salvamento com um banco relacional, como SQLite ou PostgreSQL, criando tabelas normalizadas para Artistas, Álbuns e Faixas.
* **Refatoração:** O código possui múltiplos blocos `try/except` repetitivos para garantir que o script não quebre caso um dado falte na página (ex: um álbum sem ano de lançamento). Isso poderia ser melhorado criando funções utilitárias centralizadas para extração segura de texto.
* **Performance e Headless:** O uso do Selenium abre o navegador. Para escalar o projeto, seria necessário adaptar o código para rodar em modo sem interface gráfica de forma indetectável pelas proteções do site, ou migrar partes da extração para APIs internas do site.

## Como Executar e Testar

### Pré-requisitos
* Python 3.8 ou superior instalado.
* Navegador Google Chrome atualizado.
* Git para clonagem do repositório.

### Passo a Passo da Instalação

1. Clone o repositório e acesse a pasta do projeto:
git clone https://github.com/Caio-vieira0301/discogs-web-scraper.git
cd discogs-web-scraper

2. Crie e ative um ambiente virtual:
# No Windows:
python -m venv .venv
.\.venv\Scripts\activate

# No Linux/macOS:
python3 -m venv .venv
source .venv/bin/activate

3. Instale a biblioteca necessária:
pip install selenium

4. Execute o script principal:
python discogs_scraper.py

**Durante o teste prático, por conta das políticas de segurança do Discogs, ao iniciar o script, uma janela do Google Chrome será aberta. 
* É necessário resolver manualmente o desafio CAPTCHA exibido na tela. 
* Após confirmar que a página inicial do site carregou completamente, volte ao terminal e pressione a tecla ENTER.
* O robô iniciará a coleta e, ao finalizar, gerará o arquivo `resultado_discogs.jsonl` na raiz do projeto com os dados extraídos.