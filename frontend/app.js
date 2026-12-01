const form = document.querySelector("#patient-form");
const result = document.querySelector("#result");
const submitButton = document.querySelector("#submit-button");
const apiUrl = "http://127.0.0.1:8000/predict";

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  result.hidden = true;
  result.removeAttribute("data-kind");
  submitButton.disabled = true;
  submitButton.textContent = "Evaluando…";

  const formData = new FormData(form);
  const patient = Object.fromEntries(formData.entries());
  for (const field of [
    "edad",
    "imc",
    "glucosa_mg_dl",
    "presion_sistolica",
    "colesterol_mg_dl",
    "horas_sueno",
  ]) {
    patient[field] = Number(patient[field]);
  }

  try {
    const response = await fetch(apiUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(patient),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "No fue posible obtener la evaluación.");
    }

    const heading = document.createElement("h2");
    heading.textContent = data.prediction === 1 ? "Riesgo estimado: elevado" : "Riesgo estimado: bajo";
    const probability = document.createElement("p");
    probability.textContent = `Probabilidad estimada: ${data.probability_percent}%`;
    const message = document.createElement("p");
    message.textContent = data.message;
    result.replaceChildren(heading, probability, message);
  } catch (error) {
    result.textContent = error instanceof Error
      ? error.message
      : "No se pudo conectar con el servidor. Verifica que la API esté activa.";
    result.dataset.kind = "error";
  } finally {
    result.hidden = false;
    submitButton.disabled = false;
    submitButton.textContent = "Evaluar riesgo";
  }
});
