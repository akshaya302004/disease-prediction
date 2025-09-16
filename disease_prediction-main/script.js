<script>
document.addEventListener('DOMContentLoaded', function() {
  // Password visibility toggle
  document.querySelectorAll('.password-toggle').forEach(toggle => {
    toggle.addEventListener('click', function() {
      const input = this.parentElement.querySelector('input');
      const icon = this.querySelector('i');

      if (input && icon) {
        if (input.type === 'password') {
          input.type = 'text';
          icon.classList.remove('fa-eye');
          icon.classList.add('fa-eye-slash');
        } else {
          input.type = 'password';
          icon.classList.remove('fa-eye-slash');
          icon.classList.add('fa-eye');
        }
      }
    });
  });

  // Form submission (safe check)
  const form = document.getElementById('signupForm');
  const modalEl = document.getElementById('signupModal');

  if (form && modalEl) {
    form.addEventListener('submit', function(e) {
      e.preventDefault();
      alert('Sign up successful!');

      // Make sure Bootstrap is available
      if (typeof bootstrap !== 'undefined' && bootstrap.Modal.getInstance) {
        const modal = bootstrap.Modal.getInstance(modalEl);
        if (modal) modal.hide();
      }
    });
  }
});
</script>