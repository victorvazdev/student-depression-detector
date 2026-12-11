"""Esquemas de entrada e saída da API, validados com Pydantic."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StudentInput(BaseModel):
    """Atributos de um estudante, com os mesmos valores das categorias do dataset."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "Age": 21,
                "Current_semester": 5,
                "CGPA": 3.2,
                "Cost_without_study": 8000,
                "Gender": "Female",
                "Family_background": "Middle class",
                "Relationship_status": "Single",
                "Marital_status": "Unmarried",
                "Living_style": "Family",
                "friend_circle": "Yes",
                "Home_division": "Dhaka",
            }
        },
    )

    Age: int = Field(ge=16, le=80, description="Idade em anos")
    Current_semester: int = Field(ge=0, le=20, description="Semestre atual")
    CGPA: float = Field(ge=0, le=4, description="Média acumulada (escala de 0 a 4)")
    Cost_without_study: int = Field(ge=0, description="Custo de vida mensal, sem os gastos com estudo")
    Gender: Literal["Female", "Male"] = Field(description="Gênero")
    Family_background: Literal["Lower Middle class", "Middle class", "Rich class"] = Field(
        description="Classe socioeconômica da família"
    )
    Relationship_status: Literal["Complicated", "In a Relationship", "Single"] = Field(
        description="Situação de relacionamento"
    )
    Marital_status: Literal["Married", "Separated", "Unmarried"] = Field(description="Estado civil")
    Living_style: Literal["Bachelor", "Family"] = Field(description="Mora sozinho (Bachelor) ou com a família")
    friend_circle: Literal["No", "Yes"] = Field(description="Tem círculo de amigos")
    Home_division: Literal[
        "Barisal", "Chittagong", "Dhaka", "Khulna", "Mymensingh", "Rajshahi", "Rangpur", "Sylhet"
    ] = Field(description="Divisão administrativa de origem")


class PredictionResponse(BaseModel):
    """Resultado da triagem."""

    prediction: Literal[0, 1] = Field(description="Classe prevista: 1 indica sinais de depressão")
    label: Literal["No", "Yes"] = Field(description="Classe prevista no formato do dataset")
    probability: float | None = Field(
        default=None, ge=0, le=1, description="Probabilidade estimada da classe Yes, se o modelo a fornecer"
    )
