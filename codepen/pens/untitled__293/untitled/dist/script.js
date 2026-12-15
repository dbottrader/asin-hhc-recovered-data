function saveGlyph(id, data) {

  localStorage.setItem(id, JSON.stringify(data));

  refreshMemoryList();

}

function loadSavedGlyphs() {

  Object.keys(localStorage).forEach(id => {

    try { memory[id] = JSON.parse(localStorage.getItem(id)); }

    catch(e) {}

  });

  refreshMemoryList();

}

window.addEventListener('load', loadSavedGlyphs);
saveGlyph('NEW_GLYPH_ID', currentGlyphObject);