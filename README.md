## Como Executar a Aplicação

### 1 - Pré-requisitos e instalação de dependências
A aplicação demanda ao menos o interpretador **Python** na **versão 3.10 (testado em Python 3.12)** instalado e, ademais, requer a instalação das dependências do projeto, tais como: `streamlit`, `pandas`, `requests` e `altair`, além de `pytest` para os testes).

## Procedimento para a instalação de todas as dependências necessárias:

```bash
pip install -r requirements.txt
```

### 2 - Execução do painel interativo (**Streamlit**)

Na raiz do repositório do projeto, inicie a aplicação com o framework Streamlit a partir do seguinte comando:

```streamlit run main.py```

Ao proceder, o framework iniciará execução no localhost na porta pré-configurada ou especificada no argumento do comando imediatamente anterior. Após isso, o usuário verá a tela da aplicação em seu navegador, a qual é composta por: uma visualização principal - ao todo são quatro visualizações - e uma barra lateral à esquerda - contendo o menu de navegação e os parâmetros interativos das visualizações.

#### As visualizações disponíveis são:

**-- Visualização Tabular --**
    📚 Idiomas mais lidos: consulta livros por ano de publicação e ordena decrescentemente pela frequência de idiomas, indicando amostras de obras redigidas nesses idiomas e autores que escreveram nestas línguas.
    Parâmetros interativos disponíveis ao usuário: Ano de primeira publicação do livro e quantidade de livros analisados pela aplicação, a qual determinará a quantidade de resultados requeridos na chamada da API, o que impacta no desempenho da aplicação e na conformidade de uso das APIs da OpenLibrary.

**-- Gráfico de Colunas --**
    📊 Edições por Assunto: calcula a média de edições por faixa temporal (bin_size) para um assunto (subject), exibindo tabela pivotada e gráfico de barras.
    Parâmetros interativos disponíveis ao usuário: Assunto (Subject) do livro, tal qual como aparece nos resultados de buscas da API de Subjects (_Ipsis litteris_), pois a requisição dos livros será realizada por meio dela; Intervalo de tempo em anos: categorização intervalar do espaço temporal dos anos de publicações das obras do assunto especificado.

**-- Gráfico de Barras Empilhadas --**
    🏛️ Edições por Autor e Assunto (Subject): busca autores por ano de nascimento, agrega obras por assunto e macroárea de assunto - através da tabela de mapeamento dedicada: SUBJECT_MAPPING_TABLE - e exibe o gráfico empilhado, no qual cada componente representa uma macroárea, permitindo a comparação entre autores e identificando quais tipos de assuntos levaram os autores a terem maiores publicações.
    Parâmetros interativos disponíveis ao usuário: Ano de Nascimento do Autor; quantidade de autores a serem exibidos na visualização; máximo de obras por autor (quantidade de livros analisados pela aplicação, a qual determinará a quantidade de resultados requeridos na chamada da API, o que impacta no desempenho da aplicação e na conformidade de uso das APIs da OpenLibrary).
    
**-- Gráfico de Dispersão --**
    🌐 Publicações vs. Línguas: relaciona, por autor, o total de edições publicadas com a quantidade de idiomas distintos das obras dos autores em um gráfico de dispersão. Recebe os mesmos parâmetros interativos do usuário que a exibição anterior (Edições por Autor e Assunto).


### 3 - Execução dos testes unitários

Parâmetro -v (_verbose_): exibe os resultados de cada teste na saída padrão, indicando o teste realizado.

PYTHONPATH: variável de ambiente criada temporariamente, somente para o comando atual, que define o caminho da raiz do projeto, a fim dos testes serem encontrados devidamente pelo pytest. Portanto, **o seguinte comando deve ser executado na raiz do projeto:**

```PYTHONPATH=. pytest -v```
