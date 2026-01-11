const maxValue = 10;
const threshold = 10;
let arrays = [];
let lastValue = 0;
let index = 0;

function processInput() {
  const input = document.getElementById("sensorInput").value;
  const sensorValue = parseInt(input);

  if (isNaN(sensorValue)) {
    alert("Please enter a valid number.");
    return;
  }

  if (Math.abs(sensorValue - lastValue) > threshold) {
    arrays[index] = sensorValue;
    lastValue = sensorValue;

    log(`New reading stored at index ${index}: ${sensorValue}`);
    index = (index + 1) % maxValue;
    displayArray();
  } else {
    log(
      `Ignored: Change (${Math.abs(
        sensorValue - lastValue
      )}) is below threshold (${threshold}).`
    );
  }

  document.getElementById("sensorInput").value = "";
}

function displayArray() {
  log("Last 10 stored values: [" + arrays.join(", ") + "]");
  log("------------------------------");
}

function log(message) {
  const logDiv = document.getElementById("log");
  logDiv.textContent += message + "\n";
}
