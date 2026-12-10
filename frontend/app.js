const form = document.querySelector("#patient-form");
const result = document.querySelector("#result");
const submitButton = document.querySelector("#submit-button");
const apiUrl = "/predict";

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

    const isElevated = data.prediction === 1;
    const riskLabel = isElevated ? "Elevado" : "Bajo";
    const probabilityPercent = Number(data.probability_percent);
    const reportHeader = document.createElement("div");
    reportHeader.className = "report-top";

    const reportLabel = document.createElement("p");
    reportLabel.className = "report-label";
    reportLabel.textContent = "Informe de tamizaje";

    const riskBadge = document.createElement("span");
    riskBadge.className = "risk-badge";
    riskBadge.textContent = `Riesgo ${riskLabel.toLowerCase()}`;
    reportHeader.append(reportLabel, riskBadge);

    const heading = document.createElement("h2");
    heading.textContent = `Riesgo estimado: ${riskLabel.toLowerCase()}`;

    const probability = document.createElement("p");
    probability.className = "probability";
    probability.textContent = "Probabilidad estimada: ";
    const probabilityValue = document.createElement("strong");
    probabilityValue.textContent = `${probabilityPercent}%`;
    probability.append(probabilityValue);

    const progressTrack = document.createElement("div");
    progressTrack.className = "progress-track";
    progressTrack.setAttribute("role", "progressbar");
    progressTrack.setAttribute("aria-label", "Probabilidad estimada");
    progressTrack.setAttribute("aria-valuemin", "0");
    progressTrack.setAttribute("aria-valuemax", "100");
    progressTrack.setAttribute("aria-valuenow", String(probabilityPercent));
    const progressFill = document.createElement("div");
    progressFill.className = "progress-fill";
    progressFill.style.width = `${Math.min(100, Math.max(0, probabilityPercent))}%`;
    progressTrack.append(progressFill);

    const message = document.createElement("p");
    message.className = "result-message";
    message.textContent = data.message;

    const recommendation = document.createElement("p");
    recommendation.className = "recommendation";
    const recommendationTitle = document.createElement("strong");
    recommendationTitle.textContent = "Siguiente paso: ";
    recommendation.append(recommendationTitle, document.createTextNode(
      isElevated
        ? "comparte este resultado con un profesional de la salud para recibir orientación personalizada."
        : "mantén hábitos saludables y continúa con tus controles preventivos habituales."
    ));

    result.dataset.kind = "success";
    result.dataset.risk = isElevated ? "high" : "low";
    result.replaceChildren(
      reportHeader,
      heading,
      probability,
      progressTrack,
      message,
      recommendation
    );
  } catch (error) {
    result.textContent = error instanceof Error
      ? error.message
      : "No se pudo conectar con el servidor. Verifica que la API esté activa.";
    result.dataset.kind = "error";
    result.removeAttribute("data-risk");
  } finally {
    result.hidden = false;
    submitButton.disabled = false;
    submitButton.textContent = "Evaluar riesgo";
  }
});
