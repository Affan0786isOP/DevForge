document.getElementById("toggle-password").addEventListener("click", function (event) {
  event.preventDefault();
  var field = document.getElementById("password");
  field.type = field.type === "password" ? "text" : "password";
});
