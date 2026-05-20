const nameInput = document.getElementById("name-input");
const startButton = document.getElementById("startButton");
const messageArea = document.getElementById("messageArea");

function showMessage(text, type) {
  messageArea.innerHTML = "";

  const messageBox = document.createElement("div");
  messageBox.className = type;
  messageBox.textContent = text;

  messageArea.appendChild(messageBox);
}

function handleStartClick() {
  const name = nameInput.value.trim();

  if (name) {
    showMessage(
      `${name}\uB2D8, \uD658\uC601\uD569\uB2C8\uB2E4! AI \uD611\uC5C5 \uAC1C\uBC1C \uC2E4\uC2B5\uC744 \uC2DC\uC791\uD569\uB2C8\uB2E4.`,
      "success"
    );
  } else {
    showMessage(
      "\uC774\uB984\uC744 \uC785\uB825\uD55C \uB4A4 \uB2E4\uC2DC \uC2DC\uB3C4\uD574\uC8FC\uC138\uC694",
      "warning"
    );
  }
}

startButton.addEventListener("click", handleStartClick);
