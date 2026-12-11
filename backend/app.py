"""API de triagem de sinais de depressão em estudantes."""

from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag

from model import load_model, predict
from schemas import PredictionResponse, StudentInput

info = Info(
    title="Student Depression Detector",
    version="1.0.0",
    description=(
        "Triagem de sinais de depressão em estudantes universitários. Não substitui avaliação profissional."
    ),
)
app = OpenAPI(__name__, info=info)
CORS(app)

model = load_model()

home_tag = Tag(name="Documentação", description="Redireciona para a documentação da API")
prediction_tag = Tag(name="Predição", description="Classificação de um estudante pelo modelo treinado")


@app.get("/", tags=[home_tag])
def home():
    return redirect("/openapi")


@app.post("/predict", tags=[prediction_tag], responses={200: PredictionResponse})
def predict_student(body: StudentInput):
    """Classifica um estudante. Os dados recebidos não são armazenados nem registrados em log."""
    result = PredictionResponse(**predict(model, body.model_dump()))
    return result.model_dump(exclude_none=True)


if __name__ == "__main__":
    app.run(debug=False)
