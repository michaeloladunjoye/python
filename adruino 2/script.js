let array = [];

function processInput() {
  const input = document.getElementById("sensorInput").value;
  const sensorValue = parseInt(input);
  addnumder(sensorValue);
  console.log(array);
  console.log(array.length);
}

function addnumder(newNumber) {
  if (array.length >= 10) {
    array.shift();
  }
  array.push(newNumber);
}
