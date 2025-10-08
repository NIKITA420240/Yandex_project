document.getElementById('translate').addEventListener('click', () => {
    document.getElementById('status').textContent = 'Перевод...';
    chrome.tabs.query({active: true, currentWindow: true}, (tabs) => {
    chrome.tabs.sendMessage(tabs[0].id, {type: 'TRANSLATE_PAGE'}, (resp) => {
    document.getElementById('status').textContent = resp && resp.ok ? 'Готово!' : 'Ошибка';
    });
    });
    });