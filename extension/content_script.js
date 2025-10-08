function collectSegments() {
    const selectors = ['h1','h2','h3','h4','p','button','a','label','span'];
    const nodes = [];
    
    selectors.forEach(sel => {
        document.querySelectorAll(sel).forEach(el => {
            const text = el.textContent.trim();
            if (text.length > 0) {
                const role = sel.startsWith('h') ? 'heading' : sel;
                let id = el.getAttribute('data-wt-id');
                if (!id) {
                    id = 'wt-' + Math.random().toString(36).slice(2,9);
                    el.setAttribute('data-wt-id', id);
                }
                nodes.push({id, role, text});
            }
        });
    });
    return nodes;
}
    
    
function applyTranslations(translations) {
    Object.entries(translations).forEach(([id, text]) => {
        const el = document.querySelector(`[data-wt-id="${id}"]`);
        if (el) el.textContent = text;
    });
}
    
    
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg.type === 'TRANSLATE_PAGE') {
        const segs = collectSegments();
        
        fetch('http://localhost:8000/translate', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({segments: segs})
        })
        .then(r => r.json())
        .then(data => {
            applyTranslations(data.translations);
            sendResponse({ok: true});
        })
        .catch(err => {
            console.error(err);
            sendResponse({ok: false, err: String(err)});
        });
        
        return true; // Для асинхронного response
    }
});