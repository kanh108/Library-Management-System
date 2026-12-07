document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', () => {
    const button = form.querySelector('button[type="submit"], button:not([type])');
    if (button && !button.dataset.noLoading) {
      button.dataset.originalText = button.innerText;
      button.disabled = true;
      button.innerText = 'Please wait...';
      setTimeout(() => { button.disabled = false; button.innerText = button.dataset.originalText; }, 4000);
    }
  });
});
