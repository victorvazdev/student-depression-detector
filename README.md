# Student Depression Detector

MVP da disciplina **Engenharia de Sistemas de Software Inteligentes** (Pós-graduação em Engenharia de Software, PUC-Rio).

Desenvolvi um modelo de **classificação binária supervisionada** que faz a triagem de sinais de depressão em estudantes universitários a partir de dados acadêmicos, pessoais e sociais, e uma aplicação full stack que usa esse modelo para fazer predições.

> ⚠️ **Aviso ético:** este projeto é um exercício acadêmico. O resultado é uma **triagem automática e não um diagnóstico**; somente um profissional de saúde mental pode avaliar um quadro de depressão. Se você precisa conversar com alguém, o **CVV** atende gratuitamente pelo telefone **188** ou em [cvv.org.br](https://cvv.org.br).

## Links

- **Notebook no Google Colab:** [abrir no Colab](https://colab.research.google.com/github/victorvazdev/student-depression-detector/blob/main/notebook/student_depression_detector.ipynb)
- **Vídeo de apresentação:** [assistir no YouTube](https://youtu.be/zyoqIz8K1z4)

## Componentes

1. **Notebook** (`notebook/`): carga do dataset, análise exploratória, pré-processamento, comparação de algoritmos (KNN, árvore de decisão, Naive Bayes e SVM), otimização de hiperparâmetros, avaliação, exportação do modelo, análise dos resultados, reflexão sobre desenvolvimento de software seguro e conclusão.
2. **Back-end** (`backend/`): API em Flask que carrega o modelo exportado e expõe a rota `POST /predict`, com documentação Swagger e validação dos dados com Pydantic.
3. **Testes** (`backend/tests/`): testes com PyTest que barram um modelo com desempenho abaixo dos limiares definidos e verificam a rota `/predict`.
4. **Front-end** (`frontend/`): formulário em HTML, CSS e JavaScript puro que envia os dados para a API e exibe o resultado.

## Resultado

O dataset tem 4.464 estudantes de Bangladesh (73% sem depressão e 27% com depressão). Removi a coluna `Health_condition` por suspeita de vazamento de informação: ela separava quase perfeitamente as duas classes. O modelo final é um **Gaussian Naive Bayes** com padronização, escolhido pelo recall, já que numa triagem deixar de identificar um estudante em risco é o erro mais grave.

| Métrica (conjunto de teste) | Valor |
|---|---|
| Recall | 0,762 |
| Precisão | 0,361 |
| F1 | 0,490 |
| Acurácia | 0,573 |

A análise completa está nas seções 14 a 16 do notebook.

## Estrutura

```
student-depression-detector/
├── data/
│   └── Student_Depression_Dataset.csv
├── notebook/
│   └── student_depression_detector.ipynb
├── backend/
│   ├── app.py               # rotas da API
│   ├── schemas.py           # validação de entrada e saída (Pydantic)
│   ├── model.py             # carga do modelo e predição
│   ├── ml_artifacts/        # modelo exportado e conjunto de teste
│   ├── tests/
│   │   └── test_model.py    # testes de desempenho e da API
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── scripts.js
└── requirements-notebook.txt
```

## Como executar

Desenvolvi e testei o projeto com Python 3.15. A versão do scikit-learn (1.9.1) precisa ser a mesma no notebook e no back-end, porque o modelo foi serializado com ela.

### Back-end

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

A API sobe em `http://127.0.0.1:5000`. A documentação Swagger fica em `http://127.0.0.1:5000/openapi/swagger`, onde é possível testar a rota `/predict`.

### Testes

Com o ambiente do back-end ativado:

```bash
cd backend
pytest
```

Os limiares mínimos (recall 0,70, precisão 0,30, F1 0,45 e acurácia 0,50) e a justificativa de cada um estão no início de `backend/tests/test_model.py`.

Para trocar o modelo, basta substituir `backend/ml_artifacts/model.joblib` e rodar `pytest`: se o novo modelo não atingir algum dos limiares, o teste falha e o modelo não deve ser implantado.

### Front-end

Com o back-end rodando, abra o arquivo `frontend/index.html` no navegador. Também é possível servi-lo localmente:

```bash
cd frontend
python -m http.server 5500
```

e acessar `http://127.0.0.1:5500`.

### Notebook

A forma mais simples é abrir pelo [link do Colab](https://colab.research.google.com/github/victorvazdev/student-depression-detector/blob/main/notebook/student_depression_detector.ipynb): o notebook carrega o dataset por URL e instala a versão correta do scikit-learn na primeira célula. Para executar localmente:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-notebook.txt
jupyter notebook notebook/student_depression_detector.ipynb
```

## Limitações

- Os dados são de estudantes de Bangladesh e podem não representar estudantes brasileiros.
- A API aceita valores plausíveis fora das faixas vistas no treino (por exemplo, idade acima de 28 anos); nesses casos o modelo extrapola.
- As probabilidades do Naive Bayes são extremas e devem ser lidas como uma pontuação de risco, não como a chance real de depressão.
- Os dados informados na aplicação não são armazenados nem registrados em log.
