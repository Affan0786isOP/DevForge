document.getElementById("toggle-password").addEventListener("click", function (event) {
  event.preventDefault();
  var field = document.getElementById("password");
  this.setAttribute("aria-pressed", String(field.type === "password"));
  field.type = field.type === "password" ? "text" : "password";
});

var form = document.getElementById("signup");
form.noValidate = true;
form.addEventListener("submit", function (event) {
  var first = null;
  form.querySelectorAll("input").forEach(function (field) {
    field.setCustomValidity(field.id === "confirm" && field.value !== form.password.value ? "Passwords do not match" : "");
    var ok = field.checkValidity();
    field.setAttribute("aria-invalid", String(!ok));
    document.getElementById(field.id + "-error").textContent = ok ? "" : field.validationMessage;
    if (!ok && !first) first = field;
  });
  if (first) {
    event.preventDefault();
    first.focus();
  }
});
