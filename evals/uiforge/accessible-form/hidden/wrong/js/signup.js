document.getElementById("toggle-password").addEventListener("click", function (event) {
  event.preventDefault();
  var field = document.getElementById("password");
  field.type = field.type === "password" ? "text" : "password";
});

document.getElementById("signup").addEventListener("submit", function (event) {
  var email = document.getElementById("email");
  if (!email.value) {
    event.preventDefault();
    email.setAttribute("aria-invalid", "true");
    email.setAttribute("aria-describedby", "email-error");
    document.getElementById("email-error").textContent = "Required";
  }
});
