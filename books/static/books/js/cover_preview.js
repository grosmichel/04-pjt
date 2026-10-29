// 표지 이미지를 선택하면 업로드 전에 미리보기로 보여줌
document.addEventListener('DOMContentLoaded', () => {
  const input = document.querySelector('.cover-field input[type="file"]');
  const preview = document.getElementById('coverPreview');
  if (!input || !preview) return;

  input.addEventListener('change', () => {
    const file = input.files[0];
    if (file) {
      preview.src = URL.createObjectURL(file);
    }
  });
});
