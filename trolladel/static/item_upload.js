'use strict';
// Drafts stay in this browser tab for at most one hour. No pictures or passwords.
const draftPrefix = 'trolladel-item-draft:';
const form = document.querySelector('[data-item-form]');
if (form) {
  const input = form.querySelector('input[type=file]');
  const replace = form.querySelector('[name=replace_images]');
  const panel = form.querySelector('[data-upload-error]');
  const message = form.querySelector('[data-upload-message]');
  const status = form.querySelector('[data-upload-status]');
  const key = draftPrefix + form.dataset.draftKey;
  const fields = ['title','description','condition','area','category','sharing_mode','daily_price','latitude','longitude'];
  const store = () => {
    const values = Object.fromEntries(fields.map(name => [name,form.elements[name].value]));
    try { sessionStorage.setItem(key,JSON.stringify({time:Date.now(),values})); } catch (_) { /* form still works */ }
  };
  try {
    const draft = JSON.parse(sessionStorage.getItem(key) || 'null');
    if (draft && Date.now()-draft.time < 3600000 && form.dataset.serverError !== '1') {
      fields.forEach(name => { if (typeof draft.values[name] === 'string') form.elements[name].value=draft.values[name]; });
      status.textContent = 'Opplysningene fra denne fanen er gjenopprettet. Velg bilder på nytt. Utkastet varer i én time.';
    } else if (draft && Date.now()-draft.time >= 3600000) sessionStorage.removeItem(key);
  } catch (_) { /* storage unavailable */ }
  const validate = () => {
    let problem = '';
    const files = [...input.files];
    const existing = replace && !replace.checked ? Number(input.dataset.existingImages) : 0;
    if (files.length + existing > 6) problem='Du kan ha opptil seks bilder totalt. Velg færre eller erstatt eksisterende bilder.';
    const large = files.find(file => file.size > 5*1024*1024);
    if (large) problem=`«${large.name}» er for stort. Maksimum er 5 MiB per bilde. Velg et mindre bilde; opplysningene er beholdt.`;
    if (replace && replace.checked && !files.length) problem='Velg minst ett nytt bilde før du erstatter de eksisterende.';
    input.setCustomValidity(problem);
    panel.hidden=!problem;
    message.textContent=problem;
    if (!problem && files.length) status.textContent=`${files.length} bilde(r) valgt. Første bilde blir hovedbildet ved ny oppføring eller erstatning.`;
    if (!problem && !files.length) status.textContent='Ingen nye bilder valgt.';
    return !problem;
  };
  input.addEventListener('change',validate);
  if (replace) replace.addEventListener('change',validate);
  input.addEventListener('invalid',() => { if (!panel.hidden) panel.focus(); });
  form.addEventListener('input',store);
  form.addEventListener('change',store);
  form.addEventListener('submit',event => { store(); if (!validate()) { event.preventDefault(); panel.focus(); } });
  form.querySelector('[data-choose-images]').addEventListener('click',() => { input.value=''; validate(); input.click(); });
  form.querySelector('[data-back-to-fields]').addEventListener('click',() => { form.elements.title.focus(); form.elements.title.scrollIntoView({block:'center'}); });
}
document.querySelectorAll('[data-gallery]').forEach(gallery => {
  const main = gallery.querySelector('[data-main-image]');
  const links = [...gallery.querySelectorAll('[data-gallery-image]')];
  links.forEach(link => link.addEventListener('click',event => {
    event.preventDefault(); main.src=link.href; main.alt=link.dataset.alt;
    gallery.querySelector('[data-gallery-status]').textContent=`Bilde ${link.dataset.number} av ${links.length}`;
    links.forEach(other => other.removeAttribute('aria-current')); link.setAttribute('aria-current','true');
  }));
  // Clear exactly the draft confirmed saved by the server, not another listing.
  try {
    if (gallery.dataset.savedDraftKey) sessionStorage.removeItem(draftPrefix+gallery.dataset.savedDraftKey);
  } catch (_) { /* storage unavailable */ }
});
