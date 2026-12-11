const API_URL = "http://127.0.0.1:5000/predict";

const NUMERIC_FIELDS = ["Age", "Current_semester", "CGPA", "Cost_without_study"];

const form = document.getElementById("student-form");
const resultBox = document.getElementById("result");
const submitButton = document.getElementById("submit-button");

function escapeHtml(text) {
    const element = document.createElement("span");
    element.textContent = String(text);
    return element.innerHTML;
}

function fieldLabel(name) {
    const label = document.querySelector(`label[for="${name}"]`);
    return label ? label.firstChild.textContent.trim() : name;
}

function buildPayload() {
    const payload = {};
    for (const [name, value] of new FormData(form)) {
        payload[name] = NUMERIC_FIELDS.includes(name) ? Number(value) : value;
    }
    return payload;
}

function markInvalidFields() {
    let firstInvalid = null;
    for (const field of form.elements) {
        if (!field.name) continue;
        const valid = field.checkValidity();
        field.classList.toggle("invalid", !valid);
        if (!valid && !firstInvalid) firstInvalid = field;
    }
    return firstInvalid;
}

function showResult(html, type) {
    resultBox.className = `result ${type}`;
    resultBox.innerHTML = html;
    resultBox.hidden = false;
    resultBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function showPrediction(data) {
    const positive = data.prediction === 1;
    const title = positive
        ? "Foram identificados sinais associados à depressão"
        : "Não foram identificados sinais associados à depressão";
    const advice = positive
        ? "Recomendo procurar o serviço de apoio psicológico da instituição para uma avaliação profissional."
        : "Este resultado não descarta a possibilidade de depressão. Em caso de dúvida, procure um profissional.";
    let probability = "";
    if (data.probability !== undefined) {
        const score = (data.probability * 100).toFixed(1).replace(".", ",");
        probability = `<p>Pontuação de risco estimada pelo modelo: <strong>${score}%</strong>.
           Ela serve para comparar perfis e não deve ser lida como a chance real de depressão.</p>`;
    }

    showResult(`<h2>${title}</h2>${probability}<p>${advice}</p>`, positive ? "positive" : "negative");
}

function showValidationErrors(errors) {
    const items = errors
        .map((error) => `<li>${escapeHtml(fieldLabel(error.loc?.[0] ?? ""))}: ${escapeHtml(error.msg)}</li>`)
        .join("");
    showResult(`<h2>Dados inválidos</h2><p>A API recusou os dados enviados:</p><ul>${items}</ul>`, "error");
}

function showError(message) {
    showResult(`<h2>Não foi possível fazer a triagem</h2><p>${message}</p>`, "error");
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const firstInvalid = markInvalidFields();
    if (firstInvalid) {
        const message = `Verifique o campo "${fieldLabel(firstInvalid.name)}": ${firstInvalid.validationMessage}`;
        showError(escapeHtml(message));
        firstInvalid.focus();
        return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Analisando...";

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(buildPayload()),
        });
        const data = await response.json();

        if (response.ok) {
            showPrediction(data);
        } else if (response.status === 422 && Array.isArray(data)) {
            showValidationErrors(data);
        } else {
            showError(`A API respondeu com o status ${response.status}.`);
        }
    } catch (error) {
        showError("Não consegui me conectar à API. Verifique se o back-end está rodando em http://127.0.0.1:5000.");
    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "Analisar";
    }
});

form.addEventListener("reset", () => {
    resultBox.hidden = true;
    resultBox.innerHTML = "";
    for (const field of form.elements) field.classList.remove("invalid");
});
