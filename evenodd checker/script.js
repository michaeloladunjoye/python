// let word = prompt("enter");
// const words = ["scissors", "rock", "paper"];
// function getRandomWord() {
//   const randomIndex = Math.floor(Math.random() * words.length);
//   return words[randomIndex];
// }
// if (word === getRandomWord()) {
//   alert("it is a tie");
// } else if (word === "scissors" && getRandomWord() === "paper") {
//   alert("i lose i choose paper");
// } else if (word === "paper" && getRandomWord() === "scissors") {
//   alert("i win i choose scissors");
// } else if (word === "scissors" && getRandomWord() === "rock") {
//   alert("i win i choose rock");
// } else if (word === "rock" && getRandomWord() === "scissors") {
//   alert("i lose i choose scissors");
// } else if (word === "rock" && getRandomWord() === "paper") {
//   alert("i win i choose paper");
// } else if (word === "paper" && getRandomWord() === "rock") {
//   alert("i lose i choose rock");
// } else {
//   alert("error");
// }
// let num = prompt("enter year");

// if (num % 4 <= 0 && num % 100 > 0 && num % 400 <= 0) {
//   alert("it is a leap year");
// } else if (num % 4 > 0 && num % 100 < 0 && num % 400 > 0) {
//   alert("it is not a leap year");
// }
// let num=prompt("enter length");
// let a=0;
// let b=0;
// let c=0;
// for(let i=0;i<num;i++){
//   c=(a+b);
//   a=b;
//   b=c;
//   consol.log(a,b,c);
// }

let num=prompt("enter length");
let a =0;
let b =1;
for(let i=0;i<num;i++){
   array[i] =a;
  let next=a+b;
  a=b;
  b=next;
  
}