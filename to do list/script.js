const taskInput = document.getElementById('taskInput');
const taskList = document.getElementById('taskList');

function addTask() {

  const li = document.createElement('li');
  li.innerHTML = `
    <h3 onclick="toggleTask(this)">${taskInput.value}</h3>
    <div>
      <button onclick="deleteTask(this)">Delete</button>
    </div>
  `;
  taskList.appendChild(li);
  taskInput.value =""; // Clear input
}

function toggleTask() {
  spanElement.classList.toggle('completed');
}

function deleteTask(buttonElement) {
  const li = buttonElement.parentElement.parentElement;
  taskList.removeChild(li);
}