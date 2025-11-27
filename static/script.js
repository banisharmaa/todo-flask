// Prevent buttons of inline forms from behaving like regular links (just ensure normal behavior)
document.addEventListener('click', function(e){
  const el = e.target;
  if (el.tagName === 'BUTTON' && el.closest('form.inline')){
    // allow normal submit
  }
});
