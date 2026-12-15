const toggle = document.querySelector('#toggleNav');
const nav = document.querySelector('#nav');
toggle.addEventListener('click', () => {
  toggle.setAttribute('aria-expanded', String(nav.classList.toggle('visible')));
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    nav.classList.remove('visible');
    toggle.setAttribute('aria-expanded', 'false');
  }
});

const add = document.querySelector('#addPhoto');
if (add) {
  const total = document.querySelector('#id_photos-TOTAL_FORMS');
  const max = Number(document.querySelector('#id_photos-MAX_NUM_FORMS').value);
  const list = document.querySelector('#photoList');
  const template = document.querySelector('#emptyPhoto');
  add.disabled = Number(total.value) >= max;
  add.onclick = () => {
    const i = Number(total.value);
    if (i >= max) return;
    list.insertAdjacentHTML('beforeend', template.innerHTML.replaceAll('__prefix__', String(i)));
    total.value = String(i + 1);
    add.disabled = i + 1 >= max;
    list.lastElementChild.querySelector('input[type=file]').focus();
  };
}
document.addEventListener('change', event => {
  if (event.target.type !== 'file') return;
  const input = event.target;
  const old = input.parentNode.querySelector('img.preview');
  if (old) { URL.revokeObjectURL(old.src); old.remove(); }
  const file = input.files[0];
  if (file && file.type.startsWith('image/')) {
    const img = new Image();
    img.alt = '所选图片预览';
    img.className = 'preview';
    img.src = URL.createObjectURL(file);
    input.after(img);
  }
});
